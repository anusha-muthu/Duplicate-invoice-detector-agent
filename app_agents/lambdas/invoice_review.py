"""IAT invoice tool and grounded response checks for the configured graph."""
import ipaddress
import json
import os
import re
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import yaml
from iat_agent.interfaces.interfaces import ConfigCrate, InputCrate
from iat_agent.lambdas.lambda_type import LambdaFunction
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from services.invoices import InvoiceSnapshot


MODEL = "qwen3:1.7b"
InvoiceOperation = Literal["scan", "invoice", "supplier"]
GRAPH = "duplicate_invoice_review"
URL_VARIABLE = "DUPLICATE_INVOICE_OLLAMA_URL"
CONFIG = Path(__file__).resolve().parents[2] / "resources/agent-config.yaml"
INVOICE_REFERENCE = re.compile(
    r"(?<![\w-])(?!SUP[\s/_-])([A-Z]{1,5})[ \t]*[-/_ ][ \t]*(\d{1,8})(?![\w-])", re.IGNORECASE,
)
COMPARISON = re.compile(
    r"\b(?:compare|contrast|versus|differences?\s+between|side[- ]by[- ]side)\b|\bvs\.?(?=\s+[A-Z])",
    re.IGNORECASE,
)
ALTERNATIVE = re.compile(r"\b(?:either|or)\b", re.IGNORECASE)
NEGATIVE_COMPARISON = re.compile(
    r"\b(?:do not|don['’]t|never|without)\s+(?:compar(?:e|ing)|contrast(?:ing)?)\b", re.IGNORECASE,
)
INVOICE_FIELD = re.compile(r"\b(invoice\s+id|invoice\s+number|record\s+id)\s*[:=#]?\s*$", re.IGNORECASE)
LOOKUP_TARGET_KINDS = {
    "invoice": {"", "invoice_id", "invoice_number", "record_id"},
    "supplier": {"", "supplier_id", "supplier_name"},
}


def _answer_format(name, outcome, record_ids):
    return {
        "type": "json_schema",
        "json_schema": {
            "name": name,
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "outcome": {"type": "string", "enum": [outcome]},
                    "record_ids": record_ids,
                },
                "required": ["outcome", "record_ids"],
                "additionalProperties": False,
            },
        },
    }


NO_RECORD_IDS = {"type": "array", "items": {"type": "string"}, "maxItems": 0}
CLARIFICATION_RESPONSE_FORMAT = _answer_format(
    "invoice_clarification", "clarify_invoice", NO_RECORD_IDS,
)


class GroundingError(ValueError):
    """A model response could not be correlated with the invoice evidence."""


class InvoiceReview(LambdaFunction):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.snapshot = InvoiceSnapshot.load()

    def __call__(self, operation: str = "", target: str = "", target_kind: str = "") -> dict:
        values = (value if isinstance(value, str) else "" for value in (operation, target, target_kind))
        return self.snapshot.lookup(*values)


def _is_comparison(question):
    return bool(
        COMPARISON.search(question) and not ALTERNATIVE.search(question) and not NEGATIVE_COMPARISON.search(question)
    )


def _requires_invoice_choice(messages):
    if not messages or not isinstance(messages[-1], HumanMessage):
        return False
    question = messages[-1].text
    return len(_invoice_references(question)) > 1 and not _is_comparison(question)


def _invoice_references(text):
    return {(prefix.upper(), number) for prefix, number in INVOICE_REFERENCE.findall(text)}


def _comparison_references(question):
    return _invoice_references(question) if _is_comparison(question) else None


def _current_question(messages):
    return next((message.text for message in reversed(messages) if isinstance(message, HumanMessage)), "")


def _explicit_invoice_hint(question):
    references = list(INVOICE_REFERENCE.finditer(question))
    if len(references) != 1 or _is_comparison(question):
        return question
    reference = references[0]
    field = INVOICE_FIELD.search(question[:reference.start()])
    if field is None:
        return question
    arguments = {
        "operation": "invoice",
        "target": reference.group(),
        "target_kind": "_".join(field.group(1).lower().split()),
    }
    return question + "\nUse these invoice_review argument names: " + json.dumps(arguments) + "."


def _without_tools(request, response_format, **overrides):
    return request.override(
        tools=[],
        tool_choice=None,
        model_settings={**request.model_settings, "response_format": response_format},
        **overrides,
    )


def _verify_tool_free_response(response):
    messages = response.result
    # Reject unexpected calls before LangGraph gets the chance to dispatch them.
    if (
        len(messages) != 1 or not isinstance(messages[0], AIMessage)
        or messages[0].tool_calls or messages[0].invalid_tool_calls
    ):
        raise GroundingError("The model attempted a tool call during a tool-free response.")
    return response


def _verify_clarification(response):
    _verify_tool_free_response(response)
    if grounded_result(response.result)["outcome"] != "clarify_invoice":
        raise GroundingError("The model did not ask which invoice to look up.")
    return response


def _compact_tool_message(message, operation):
    if not isinstance(message, ToolMessage) or message.name != "invoice_review" or message.status != "success":
        return None
    try:
        result = json.loads(message.content)
        if (
            result["operation"] != operation or result["outcome"] not in {"evidence", "empty", "not_found", "ambiguous"}
            or not isinstance(result["cases"], list) or not isinstance(result["records"], list)
            or not isinstance(result["snapshot_id"], str)
        ):
            return None
        case_records = [record for case in result["cases"] for record in case["records"]]
        records = (case_records or result["records"]) if operation == "scan" else case_records + result["records"]
        record_ids = sorted({record["record_id"] for record in records})
        summary = {
            "operation": operation,
            "snapshot_id": result["snapshot_id"],
            "evidence_status": result["outcome"],
            "record_ids": record_ids,
        }
    except (ValueError, TypeError, KeyError):
        return None
    return message.model_copy(update={"content": json.dumps(summary, separators=(",", ":"))}), record_ids


def _valid_evidence_arguments(args):
    operation = args.get("operation")
    target = args.get("target", "")
    target_kind = args.get("target_kind", "")
    if operation == "scan":
        return target == target_kind == ""
    return (
        operation in LOOKUP_TARGET_KINDS and isinstance(target, str) and bool(target.strip())
        and isinstance(target_kind, str) and target_kind in LOOKUP_TARGET_KINDS[operation]
    )


def _comparison_complete(expected, arguments):
    completed = set()
    named_targets = len(expected) >= 2
    for args in arguments:
        if args.get("operation") != "invoice" or not _valid_evidence_arguments(args):
            raise GroundingError("A comparison only accepts invoice lookups for the named targets.")
        if not named_targets:
            continue
        match = INVOICE_REFERENCE.fullmatch(args["target"].strip())
        target = (match[1].upper(), match[2]) if match else None
        if target not in expected:
            raise GroundingError("A comparison returned a lookup for an invoice the reviewer did not name.")
        completed.add(target)
    return named_targets and completed == expected


def _evidence_answer_request(request):
    if not request.messages or not isinstance(request.messages[-1], ToolMessage):
        return request

    calls = {}
    model_messages = []
    record_ids = set()
    arguments = []
    for message in request.messages:
        if isinstance(message, AIMessage):
            calls.update({call["id"]: call for call in message.tool_calls if call.get("id")})
        elif isinstance(message, ToolMessage):
            call = calls.pop(message.tool_call_id, None)
            if not call or call["name"] != "invoice_review" or not _valid_evidence_arguments(call["args"]):
                return request
            operation = call["args"]["operation"]
            evidence = _compact_tool_message(message, operation)
            if evidence is None:
                return request
            message, cited = evidence
            arguments.append(call["args"])
            record_ids.update(cited)
        model_messages.append(message)

    expected = _comparison_references(_current_question(request.messages))
    if expected is not None and not _comparison_complete(expected, arguments):
        return request
    if calls:
        return request

    citations = {
        "type": "array", "items": {"type": "string", "enum": sorted(record_ids)}, "minItems": 1,
    } if record_ids else NO_RECORD_IDS
    response_format = _answer_format("invoice_evidence_answer", "tool_result", citations)
    return _without_tools(request, response_format, messages=model_messages)


class CompactInvoiceScan(AgentMiddleware):
    """Limit model tool access during clarification and final evidence turns."""

    def wrap_model_call(self, request, handler):
        if _requires_invoice_choice(request.messages):
            return _verify_clarification(handler(_without_tools(request, CLARIFICATION_RESPONSE_FORMAT)))
        outbound = _evidence_answer_request(request)
        response = handler(outbound)
        return _verify_tool_free_response(response) if outbound is not request else response

    async def awrap_model_call(self, request, handler):
        if _requires_invoice_choice(request.messages):
            return _verify_clarification(await handler(_without_tools(request, CLARIFICATION_RESPONSE_FORMAT)))
        outbound = _evidence_answer_request(request)
        response = await handler(outbound)
        return _verify_tool_free_response(response) if outbound is not request else response


def load_config():
    """Resolve a loopback-only Ollama origin to its compatibility API."""
    endpoint = os.environ.get(URL_VARIABLE, "")
    error_message = f"{URL_VARIABLE} must be a bare loopback Ollama HTTP origin with a port."
    try:
        location = urlsplit(endpoint)
        host = location.hostname
        address = ipaddress.ip_address("127.0.0.1" if host == "localhost" else host)
        port = location.port
    except (TypeError, ValueError):
        raise ValueError(error_message) from None
    if (
        not address.is_loopback or not port or location.scheme != "http" or location.username is not None
        or location.path not in {"", "/"} or "?" in endpoint or "#" in endpoint
    ):
        raise ValueError(error_message)
    authority = f"[{address}]" if address.version == 6 else str(address)
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    config["llms"]["local_qwen"]["endpoint"] = f"http://{authority}:{port}/v1"
    return ConfigCrate.model_validate(config)


def grounded_result(messages, *, question=None):
    calls = {}
    results = []
    final = messages[-1] if messages else None
    for message in messages:
        if isinstance(message, AIMessage):
            calls.update({call["id"]: call for call in message.tool_calls if call.get("id")})
        if isinstance(message, ToolMessage):
            call = calls.get(message.tool_call_id)
            if not call or call["name"] != "invoice_review" or message.status != "success":
                raise GroundingError("The invoice tool response did not match a successful model tool call.")
            try:
                payload = json.loads(message.content)
            except (ValueError, TypeError) as error:
                raise GroundingError("The invoice tool returned an invalid JSON result.") from error
            args = call["args"]
            if (
                not isinstance(payload, dict)
                or payload.get("operation") != args.get("operation")
                or payload.get("outcome") not in {"evidence", "empty", "not_found", "ambiguous"}
                or not isinstance(payload.get("records"), list)
                or not isinstance(payload.get("cases"), list)
                or not isinstance(payload.get("snapshot_id"), str)
            ):
                raise GroundingError("The invoice tool result did not support the requested operation.")
            results.append({
                "tool_call_id": message.tool_call_id, "arguments": args, "result": payload,
            })
    expected = _comparison_references(_current_question(messages) if question is None else question)
    if expected is not None:
        complete = _comparison_complete(expected, (item["arguments"] for item in results))
        if len(expected) >= 2 and not complete:
            raise GroundingError("The comparison is missing evidence for a named invoice.")
    try:
        if not isinstance(final, AIMessage) or final.tool_calls:
            raise ValueError("The agent stopped before its final response.")
        answer = json.loads(final.text)
        outcome = answer["outcome"]
        cited = answer["record_ids"]
        if (
            not isinstance(cited, list)
            or any(not isinstance(record_id, str) for record_id in cited)
            or set(answer) != {"outcome", "record_ids"}
        ):
            raise ValueError("Invalid reference format.")
    except (TypeError, ValueError, KeyError) as error:
        raise GroundingError("The model did not return the documented evidence response.") from error
    if results:
        returned = {
            record["record_id"]
            for item in results
            for record in item["result"]["records"] + [
                row for case in item["result"]["cases"] for row in case["records"]
            ]
        }
        if outcome != "tool_result" or not set(cited).issubset(returned) or (returned and not cited):
            raise GroundingError("The model did not cite records from the invoice tool result.")
    elif cited or outcome not in {"clarify_invoice", "clarify_supplier", "out_of_scope"}:
        raise GroundingError("The model did not successfully invoke the invoice tool.")
    return {"outcome": outcome, "record_ids": cited, "tool_calls": results, "model": MODEL}


async def query_invoices(pipeline, question, request_id, clarification=None):
    original_question = question
    messages = []
    if clarification:
        messages.extend([
            HumanMessage(content=clarification["question"]),
            AIMessage(content=clarification["prompt"]),
        ])
        target_kind = clarification.get("target_kind", "")
        question = f"Look up this {clarification['kind']} target: {question}"
        if clarification["kind"] == "invoice":
            question += '\nCall invoice_review with operation "invoice".'
        if target_kind:
            question += f'\nUse target_kind "{target_kind}" as selected.'
        else:
            question += '\nUse target_kind "" for this bare target so the tool can match supported identifier types.'
    else:
        question = _explicit_invoice_hint(question)
    messages.append(HumanMessage(content=question))
    response = await pipeline.lowcode_pipeline_async(
        InputCrate(pipeline_placeholders={"messages": messages}),
        predefined_runtime_graph_label=GRAPH,
        runtime_config={"thread_id": request_id},
        framework_config={"recursion_limit": 12},
    )
    return grounded_result(response.output.get("messages", []), question=original_question)
