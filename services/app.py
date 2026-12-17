"""Loopback ASGI entrypoint for fictional invoice review."""

import asyncio
import logging
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
from typing import Literal
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app_agents.lambdas.invoice_review import GroundingError, MODEL, load_config, query_invoices
from services.review_queue import ReviewQueue, StaleReview, case_key


STATIC = Path(__file__).resolve().parent / "static"
LOG = logging.getLogger(__name__)
CLARIFICATION_PROMPTS = {
    "invoice": "Which invoice should I look up? Enter its record ID, invoice ID, or invoice number.",
    "supplier": "Which supplier should I look up? Enter its supplier ID or exact name.",
}


class Choice(BaseModel):
    kind: Literal["supplier_id", "supplier_name", "invoice_id", "invoice_number", "record_id"]
    value: str = Field(min_length=1, max_length=100)


class Clarification(BaseModel):
    kind: Literal["invoice", "supplier"]
    question: str = Field(min_length=1, max_length=500)
    choices: list[Choice] = Field(default_factory=list, max_length=20)
    selected: Choice | None = None

    def context(self):
        prompt = CLARIFICATION_PROMPTS[self.kind]
        options = ", ".join(f"{choice.kind}: {choice.value}" for choice in self.choices)
        if options:
            prompt += f" Choices: {options}."
        if self.selected:
            prompt += f" Use the chosen identifier of type {self.selected.kind}."
        return {
            "kind": self.kind,
            "question": self.question,
            "prompt": prompt,
            "target_kind": self.selected.kind if self.selected else "",
        }


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    clarification: Clarification | None = None


class Disposition(BaseModel):
    status: Literal["Under review", "Confirmed duplicate", "Misclassified by the agent"]
    revision: int = Field(ge=0, strict=True)
    note: str = Field(default="", max_length=500)


class ModelUnavailable(Exception):
    """A local model prerequisite has not been met."""


def create_app(queue=None, query_model=None):
    """Create the production app, with isolated queue and query seams for tests."""
    review_queue = queue if queue is not None else ReviewQueue()

    @asynccontextmanager
    async def lifespan(application):
        async with AsyncExitStack() as resources:
            application.state.pipeline = None
            application.state.pipeline_lock = asyncio.Lock()
            application.state.pipeline_resources = resources
            yield

    application = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    application.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    application.mount("/static", StaticFiles(directory=STATIC), name="static")

    async def run_local_query(question, request_id, clarification):
        state = application.state
        async with state.pipeline_lock:
            if state.pipeline is None:
                try:
                    config = load_config()
                except ValueError as error:
                    raise ModelUnavailable("A loopback Ollama URL is required.") from error
                from iat_agent.pipelines.pipeline import IATAgentPipeline

                model_kwargs = config.llms["local_qwen"].model_kwargs
                # The client must connect directly to loopback and never follow redirects.
                async with AsyncExitStack() as connection:
                    model_kwargs.http_client = connection.enter_context(httpx.Client(trust_env=False))
                    model_kwargs.http_async_client = await connection.enter_async_context(
                        httpx.AsyncClient(trust_env=False)
                    )
                    pipeline = await IATAgentPipeline.instantiate(config)
                    state.pipeline = await connection.enter_async_context(pipeline)
                    await state.pipeline_resources.enter_async_context(connection.pop_all())
        return await query_invoices(state.pipeline, question, request_id, clarification)

    @application.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    @application.post("/api/query")
    async def query(payload: Query):
        question = payload.question.strip()
        if not question:
            raise HTTPException(422, "Enter an invoice review question.")
        request_id = uuid4().hex
        context = payload.clarification.context() if payload.clarification else None
        try:
            result = await (query_model or run_local_query)(question, request_id, context)
        except ModelUnavailable as error:
            raise HTTPException(503, detail={"message": str(error), "request_id": request_id}) from error
        except GroundingError as error:
            raise HTTPException(
                502, detail={"message": "The model response could not be verified against invoice evidence.",
                             "request_id": request_id},
            ) from error
        except Exception as error:
            status = getattr(error, "status_code", None)
            LOG.warning("Local invoice model failed for request %s (%s)", request_id, type(error).__name__)
            message = (
                "The local Ollama endpoint declined authorization." if status in {401, 403}
                else "The local Ollama model could not complete the request. Check the endpoint and try again."
            )
            raise HTTPException(503, detail={"message": message, "request_id": request_id}) from error

        if result["model"] != MODEL:
            raise HTTPException(502, "The response did not come from the approved local model.")
        calls = result["tool_calls"]
        if not calls and result["outcome"] == "tool_result":
            raise HTTPException(502, "The local model returned no verified invoice tool result.")

        follow_up = None
        if result["outcome"] in {"clarify_invoice", "clarify_supplier"}:
            kind = result["outcome"].removeprefix("clarify_")
            follow_up = {"kind": kind, "choices": []}
        for call in calls:
            evidence = call["result"]
            if evidence["outcome"] == "ambiguous":
                follow_up = {"kind": evidence["operation"], "choices": evidence["choices"]}
                break

        cases = {}
        if follow_up:
            follow_up = {
                **follow_up,
                "question": payload.clarification.question if payload.clarification else question,
                "prompt": CLARIFICATION_PROMPTS[follow_up["kind"]],
            }
        else:
            by_snapshot = {}
            for call in calls:
                evidence = call["result"]
                by_snapshot.setdefault(evidence["snapshot_id"], {}).update(
                    {case_key(case): case for case in evidence["cases"]}
                )
            for snapshot_id, unique in by_snapshot.items():
                for case in review_queue.upsert(unique.values(), snapshot_id):
                    cases[case["case_id"]] = case

        return {**result, "request_id": request_id, "cases": list(cases.values()), "clarification": follow_up}

    @application.get("/api/cases")
    def cases():
        return {"cases": review_queue.list_cases()}

    @application.get("/api/cases/{case_id}")
    def case(case_id: str):
        try:
            return review_queue.get(case_id)
        except KeyError as error:
            raise HTTPException(404, "The case was not found.") from error

    @application.post("/api/cases/{case_id}/review")
    def review(case_id: str, disposition: Disposition):
        try:
            return review_queue.review(case_id, disposition.revision, disposition.status, disposition.note)
        except KeyError as error:
            raise HTTPException(404, "The case was not found.") from error
        except StaleReview as error:
            raise HTTPException(409, str(error)) from error
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    return application


app = create_app()
