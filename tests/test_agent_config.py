import json
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from langchain.agents.middleware import ModelRequest, ModelResponse
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import ValidationError

from app_agents.lambdas.invoice_review import (
    GRAPH, MODEL, URL_VARIABLE, CompactInvoiceScan, GroundingError, InvoiceReview,
    grounded_result, load_config, query_invoices,
)


class AgentTests(unittest.TestCase):
    def test_config_crate_resolves_local_provider_and_approved_graph(self):
        for origin, endpoint in (
            ("http://127.0.0.1:11434", "http://127.0.0.1:11434/v1"),
            ("http://localhost:11434/", "http://127.0.0.1:11434/v1"),
            ("http://[::1]:11434", "http://[::1]:11434/v1"),
        ):
            with self.subTest(origin=origin), patch.dict("os.environ", {URL_VARIABLE: origin}):
                config = load_config()
                self.assertEqual(set(config.llms), {"local_qwen"})
                llm = config.llms["local_qwen"]
                self.assertEqual((llm.provider, llm.model, llm.endpoint), ("openai", MODEL, endpoint))
                self.assertFalse(llm.model_kwargs.use_responses_api)
                self.assertEqual(llm.model_kwargs.openai_proxy, "")
        self.assertEqual(config.graphs[GRAPH]["primary"], {
            "start": ["invoice_agent"], "invoice_agent": ["end"],
        })
        self.assertEqual(config.agents["invoice_agent"].tools, ["invoice_review"])
        middleware, = config.agents["invoice_agent"].agent_kwargs["middleware"]
        self.assertIs(middleware.middleware_class, CompactInvoiceScan)
        arguments = config.lambdas["invoice_review"].lambda_schema
        self.assertEqual(set(arguments.model_fields), {
            "operation", "target", "target_kind",
        })
        self.assertEqual(arguments.model_json_schema()["properties"]["operation"]["enum"], [
            "scan", "invoice", "supplier",
        ])
        with self.assertRaises(ValidationError):
            arguments.model_validate({"operation": "tool_result", "target": "", "target_kind": ""})

    def test_only_bare_loopback_http_origins_accepted(self):
        for url in (
            "", "http://example.com:11434", "https://localhost:11434", "http://8.8.8.8:11434",
            "http://172.28.128.1:11434", "http://127.0.0.1", "http://127.0.0.1:123456",
            "http://127.0.0.1:11434/v1", "http://127.0.0.1:11434?", "http://127.0.0.1:11434#",
            "http://127.0.0.1:11434@public.example", "http://user@127.0.0.1:11434",
            "http://[::1:11434",
        ):
            with self.subTest(url=url), patch.dict("os.environ", {URL_VARIABLE: url}):
                with self.assertRaises(ValueError):
                    load_config()

    def test_invoice_adapter_and_grounded_response_parsing(self):
        args = dict(operation="invoice", target="C-401", target_kind="invoice_id")
        call = AIMessage(content="", tool_calls=[{"name": "invoice_review", "args": args, "id": "test-call"}])
        response = ToolMessage(content=json.dumps(InvoiceReview()(**args)), tool_call_id="test-call")
        answer = AIMessage(content='{"outcome":"tool_result","record_ids":["R-08","R-09"]}')
        result = grounded_result([call, response, answer])
        self.assertEqual(result["record_ids"], ["R-08", "R-09"])
        self.assertEqual(result["tool_calls"][0]["tool_call_id"], "test-call")
        bad = AIMessage(content='{"outcome":"tool_result","record_ids":["OTHER"]}')
        with self.assertRaises(GroundingError):
            grounded_result([call, response, bad])
        with self.assertRaises(GroundingError):
            grounded_result([answer])


class ScanContextTests(unittest.IsolatedAsyncioTestCase):
    async def test_successful_scan_has_a_tool_free_final_turn_and_preserves_original_evidence(self):
        tool = InvoiceReview()
        scan_content = json.dumps(tool(operation="scan"))
        full_scan = json.loads(scan_content)
        scan_call = AIMessage(content="", tool_calls=[{
            "name": "invoice_review", "args": {"operation": "scan"}, "id": "scan-call",
        }])
        scan = ToolMessage(content=scan_content, name="invoice_review", tool_call_id="scan-call")
        tools = [{"type": "function", "function": {"name": "invoice_review"}}]
        request = ModelRequest(
            model=FakeListChatModel(responses=[""]), messages=[scan_call, scan],
            tools=tools, model_settings={"temperature": 0},
        )

        reply = ModelResponse(result=[AIMessage(content='{"outcome":"tool_result","record_ids":["R-08"]}')])
        capture = AsyncMock(return_value=reply)
        self.assertIs(await CompactInvoiceScan().awrap_model_call(request, capture), reply)
        model_request = capture.await_args.args[0]
        self.assertIs(model_request.messages[0], scan_call)
        self.assertEqual(request.tools, tools)
        self.assertEqual(model_request.tools, [])
        self.assertEqual(model_request.model_settings["temperature"], 0)
        response_format = model_request.model_settings["response_format"]
        self.assertEqual(response_format["type"], "json_schema")
        self.assertTrue(response_format["json_schema"]["strict"])
        schema = response_format["json_schema"]["schema"]
        expected_ids = sorted({row["record_id"] for case in full_scan["cases"] for row in case["records"]})
        self.assertEqual(schema["properties"], {
            "outcome": {"type": "string", "enum": ["tool_result"]},
            "record_ids": {"type": "array", "items": {"type": "string", "enum": expected_ids}, "minItems": 1},
        })
        self.assertEqual(set(schema["required"]), {"outcome", "record_ids"})
        self.assertFalse(schema["additionalProperties"])
        compact_scan = model_request.messages[1]
        self.assertEqual(json.loads(compact_scan.content), {
            "operation": "scan",
            "snapshot_id": full_scan["snapshot_id"],
            "evidence_status": "evidence",
            "record_ids": expected_ids,
        })
        self.assertEqual(compact_scan.tool_call_id, scan.tool_call_id)
        self.assertIs(request.messages[1], scan)
        self.assertEqual(scan.content, scan_content)
        answer = AIMessage(content=json.dumps({"outcome": "tool_result", "record_ids": expected_ids[:1]}))
        self.assertEqual(grounded_result([scan_call, scan, answer])["tool_calls"][0]["result"], full_scan)
        for wrong_outcome, record_ids in (("evidence", expected_ids[:1]), ("tool_result", ["invented"])):
            invalid_answer = AIMessage(content=json.dumps({"outcome": wrong_outcome, "record_ids": record_ids}))
            with self.assertRaises(GroundingError):
                grounded_result([scan_call, scan, invalid_answer])

    async def test_initial_queries_and_invalid_results_keep_the_original_request(self):
        tool = InvoiceReview()
        cases = [
            [HumanMessage(content="Scan the snapshot.")],
        ]
        for args, content in (
            ({"operation": "scan", "target_kind": "snapshot"}, None),
            ({"operation": "scan"}, "malformed JSON"),
            ({"operation": "scan"}, '{"operation":"scan","outcome":"evidence","cases":[],"records":null}'),
        ):
            call = AIMessage(content="", tool_calls=[{"name": "invoice_review", "args": args, "id": "call"}])
            result = ToolMessage(
                content=content if content is not None else json.dumps(tool(**args)),
                name="invoice_review", tool_call_id="call",
            )
            cases.append([call, result])

        async def capture(model_request):
            return model_request

        for messages in cases:
            with self.subTest(messages=messages):
                request = ModelRequest(
                    model=FakeListChatModel(responses=[""]), messages=messages,
                    tools=[{"type": "function", "function": {"name": "invoice_review"}}],
                )
                self.assertIs(await CompactInvoiceScan().awrap_model_call(request, capture), request)
        for messages in cases[1:]:
            with self.subTest(messages=messages), self.assertRaises(GroundingError):
                grounded_result([*messages, AIMessage(content='{"outcome":"tool_result","record_ids":[]}')])

    async def test_comparison_finalizes_only_after_both_requested_invoices(self):
        arguments = {"operation": "invoice", "target": "C-401", "target_kind": ""}
        call = AIMessage(content="", tool_calls=[{
            "id": "invoice-call", "name": "invoice_review", "args": arguments,
        }])
        evidence = json.dumps(InvoiceReview()(**arguments))
        tool = ToolMessage(content=evidence, name="invoice_review", tool_call_id="invoice-call")
        other_arguments = {**arguments, "target": "A-101"}
        other_call = AIMessage(content="", tool_calls=[{
            "id": "other-invoice-call", "name": "invoice_review", "args": other_arguments,
        }])
        other_tool = ToolMessage(
            content=json.dumps(InvoiceReview()(**other_arguments)), name="invoice_review", tool_call_id="other-invoice-call",
        )
        tools = [{"type": "function", "function": {"name": "invoice_review"}}]
        reply = ModelResponse(result=[AIMessage(content='{"outcome":"tool_result","record_ids":["R-08"]}')])

        for question, result_messages, terminal in (
            ("Look up this invoice target: C-401", [call, tool], True),
            ("Compare A-101 and C-401 and tell me which looks duplicated.", [call, tool], False),
            ("Compare A-101 and C-401.", [call, tool, other_call, other_tool], True),
            ("Compare A-101 and C-401.",
             [call.model_copy(update={"tool_calls": call.tool_calls + other_call.tool_calls}), tool, other_tool], True),
        ):
            with self.subTest(question=question):
                request = ModelRequest(
                    model=FakeListChatModel(responses=[""]), tools=tools,
                    messages=[HumanMessage(content=question), *result_messages],
                )
                handler = AsyncMock(return_value=reply)
                self.assertIs(await CompactInvoiceScan().awrap_model_call(request, handler), reply)
                outbound = handler.await_args.args[0]
                self.assertEqual(outbound.tools, [] if terminal else tools)
                if terminal:
                    citations = outbound.model_settings["response_format"]["json_schema"]["schema"]["properties"]
                    expected_ids = citations["record_ids"]["items"]["enum"]
                    self.assertIn("R-08", expected_ids)
                    self.assertIn("R-09", expected_ids)
                    if other_tool in result_messages:
                        self.assertIn("R-01", expected_ids)
                    self.assertEqual(tool.content, evidence)
                    accepted = grounded_result([*request.messages, *reply.result])
                    self.assertEqual(
                        [entry["result"] for entry in accepted["tool_calls"]],
                        [json.loads(message.content) for message in result_messages if isinstance(message, ToolMessage)],
                    )
                else:
                    self.assertIs(outbound, request)
                    with self.assertRaisesRegex(GroundingError, "missing evidence"):
                        grounded_result([*request.messages, *reply.result])

    async def test_comparison_rejects_unrelated_results_before_finalization(self):
        adapter = InvoiceReview()
        tools = [{"type": "function", "function": {"name": "invoice_review"}}]
        reply = AIMessage(content='{"outcome":"tool_result","record_ids":["R-08","R-09"]}')

        def evidence(call_id, operation, target="", target_kind=""):
            args = {"operation": operation, "target": target, "target_kind": target_kind}
            return [
                AIMessage(content="", tool_calls=[{"id": call_id, "name": "invoice_review", "args": args}]),
                ToolMessage(content=json.dumps(adapter(**args)), name="invoice_review", tool_call_id=call_id),
            ]

        supplier = evidence("supplier", "supplier", "SUP-2", "supplier_id")
        scan = evidence("scan", "scan")
        requested_invoice = evidence("requested", "invoice", "C-401", "invoice_id")
        unrelated_invoice = evidence("out-of-scope", "invoice", "A-102", "invoice_id")
        for question, prior in (
            ("Compare A-101 and C-401.", supplier),
            ("Compare A-101 and C-401.", scan),
            ("Compare A-101 and C-401.", [*requested_invoice, *supplier]),
            ("Compare A-101 and C-401.", [*scan, *requested_invoice]),
            ("Compare A-101 and C-401.", unrelated_invoice),
            ("Compare the invoices.", supplier),
            ("Compare invoice C-401 with the other one.", scan),
        ):
            with self.subTest(question=question, prior=prior):
                request = ModelRequest(
                    model=FakeListChatModel(responses=[""]), tools=tools,
                    messages=[HumanMessage(content=question), *prior],
                )
                handler = AsyncMock(return_value=ModelResponse(result=[reply]))
                with self.assertRaisesRegex(GroundingError, "comparison"):
                    await CompactInvoiceScan().awrap_model_call(request, handler)
                handler.assert_not_awaited()
                with self.assertRaisesRegex(GroundingError, "comparison"):
                    grounded_result([*request.messages, reply])

        request = ModelRequest(
            model=FakeListChatModel(responses=[""]), tools=tools,
            messages=[HumanMessage(content="Compare the invoices."), *requested_invoice],
        )
        handler = AsyncMock(return_value=ModelResponse(result=[reply]))
        await CompactInvoiceScan().awrap_model_call(request, handler)
        self.assertIs(handler.await_args.args[0], request)
        self.assertEqual(grounded_result([*request.messages, reply])["record_ids"], ["R-08", "R-09"])

    async def test_final_grounding_uses_current_question_without_relying_on_pipeline_history(self):
        arguments = {"operation": "invoice", "target": "C-401", "target_kind": "invoice_id"}
        call = AIMessage(content="", tool_calls=[{
            "id": "invoice-call", "name": "invoice_review", "args": arguments,
        }])
        tool = ToolMessage(
            content=json.dumps(InvoiceReview()(**arguments)), name="invoice_review", tool_call_id="invoice-call",
        )
        reply = AIMessage(content='{"outcome":"tool_result","record_ids":["R-08","R-09"]}')
        pipeline = SimpleNamespace(lowcode_pipeline_async=AsyncMock(return_value=SimpleNamespace(output={
            "messages": [call, tool, reply],
        })))
        with self.assertRaisesRegex(GroundingError, "missing evidence"):
            await query_invoices(pipeline, "Compare A-101 and C-401.", "request")
        result = await query_invoices(pipeline, "C-401", "follow-up", {
            "kind": "invoice", "question": "Compare A-101 and C-401.", "prompt": "Which invoice?",
        })
        self.assertEqual(result["record_ids"], ["R-08", "R-09"])

    async def test_supplier_finalization_only_cites_original_and_linked_tool_evidence(self):
        arguments = {"operation": "supplier", "target": "SUP-2", "target_kind": "supplier_id"}
        call = AIMessage(content="", tool_calls=[{
            "id": "supplier-call", "name": "invoice_review", "args": arguments,
        }])
        evidence = json.dumps(InvoiceReview()(**arguments))
        tool = ToolMessage(content=evidence, name="invoice_review", tool_call_id="supplier-call")
        request = ModelRequest(
            model=FakeListChatModel(responses=[""]),
            tools=[{"type": "function", "function": {"name": "invoice_review"}}],
            tool_choice="auto",
            messages=[HumanMessage(content="Look up supplier SUP-2."), call, tool],
        )
        answer = AIMessage(content='{"outcome":"tool_result","record_ids":["R-08","R-09"]}')
        handler = AsyncMock(return_value=ModelResponse(result=[answer]))
        await CompactInvoiceScan().awrap_model_call(request, handler)
        outbound = handler.await_args.args[0]
        self.assertEqual(outbound.tools, [])
        self.assertIsNone(outbound.tool_choice)
        properties = outbound.model_settings["response_format"]["json_schema"]["schema"]["properties"]
        self.assertEqual(properties, {
            "outcome": {"type": "string", "enum": ["tool_result"]},
            "record_ids": {"type": "array", "items": {"type": "string", "enum": ["R-08", "R-09"]}, "minItems": 1},
        })
        self.assertEqual(json.loads(outbound.messages[-1].content)["record_ids"], ["R-08", "R-09"])
        self.assertEqual(tool.content, evidence)
        original = grounded_result([call, tool, answer])
        self.assertEqual(original["record_ids"], ["R-08", "R-09"])
        self.assertEqual(original["tool_calls"][0]["result"], json.loads(evidence))

        for content in (
            '{"outcome":"evidence","record_ids":["R-08","R-09"]}',
            '{"outcome":"tool_result","record_ids":["invented"]}',
        ):
            with self.subTest(content=content), self.assertRaises(GroundingError):
                grounded_result([call, tool, AIMessage(content=content)])
        for attempted in (
            answer.model_copy(update={"tool_calls": call.tool_calls}),
            answer.model_copy(update={"invalid_tool_calls": [{
                "id": "malformed-call", "name": "invoice_review", "args": "{", "error": "invalid JSON",
            }]}),
        ):
            with self.subTest(attempted=attempted), self.assertRaises(GroundingError):
                await CompactInvoiceScan().awrap_model_call(request, AsyncMock(return_value=ModelResponse(result=[
                    attempted,
                ])))


class ClarificationContextTests(unittest.IsolatedAsyncioTestCase):
    async def test_explicit_invoice_id_uses_the_existing_tool_argument_names(self):
        response = SimpleNamespace(output={
            "messages": [AIMessage(content='{"outcome":"clarify_invoice","record_ids":[]}')],
        })
        pipeline = SimpleNamespace(lowcode_pipeline_async=AsyncMock(return_value=response))
        question = "Show the possible duplicate invoices for invoice ID C-401."
        await query_invoices(pipeline, question, "request")
        inputs = pipeline.lowcode_pipeline_async.await_args.args[0]
        content = inputs.pipeline_placeholders["messages"][-1].content
        self.assertEqual(content.splitlines()[0], question)
        hint = content.split("argument names: ", 1)[1].removesuffix(".")
        self.assertEqual(json.loads(hint), {
            "operation": "invoice", "target": "C-401", "target_kind": "invoice_id",
        })

    async def test_invoice_alternatives_ask_the_model_without_offering_lookup_tools(self):
        answer = ModelResponse(result=[AIMessage(content='{"outcome":"clarify_invoice","record_ids":[]}')])
        tools = [{"type": "function", "function": {"name": "invoice_review"}}]
        for question in (
            "I want to review either invoice ID A-101 or invoice ID C-401. Ask which one to look up first.",
            "Please check aw 101 and c-401.",
            "Look up R-01 or DOC-08. Do not compare them.",
        ):
            with self.subTest(question=question):
                request = ModelRequest(
                    model=FakeListChatModel(responses=[""]), tools=tools,
                    messages=[HumanMessage(content=question)],
                )
                handler = AsyncMock(return_value=answer)
                self.assertIs(await CompactInvoiceScan().awrap_model_call(request, handler), answer)
                outbound = handler.await_args.args[0]
                self.assertEqual(outbound.tools, [])
                self.assertEqual(outbound.messages, request.messages)
                schema = outbound.model_settings["response_format"]["json_schema"]["schema"]
                self.assertEqual(schema["properties"]["outcome"]["enum"], ["clarify_invoice"])
                self.assertEqual(schema["properties"]["record_ids"]["maxItems"], 0)
                self.assertEqual(grounded_result(answer.result)["tool_calls"], [])

        attempted_lookup = ModelResponse(result=[AIMessage(content="", tool_calls=[{
            "id": "premature", "name": "invoice_review",
            "args": {"operation": "invoice", "target": "A-101"},
        }])])
        with self.assertRaises(GroundingError):
            await CompactInvoiceScan().awrap_model_call(request, AsyncMock(return_value=attempted_lookup))

        for question in (
            "Compare invoice A-101 and C-401.",
            "What is the difference between A-101 and C-401?",
            "Look up possible duplicates for supplier SUP-2.",
        ):
            with self.subTest(question=question):
                request = ModelRequest(
                    model=FakeListChatModel(responses=[""]), tools=tools,
                    messages=[HumanMessage(content=question)],
                )
                handler = AsyncMock(side_effect=lambda outbound: outbound)
                self.assertIs(await CompactInvoiceScan().awrap_model_call(request, handler), request)

    async def test_bare_follow_up_carries_the_pending_lookup_type_to_the_model(self):
        response = SimpleNamespace(output={
            "messages": [AIMessage(content='{"outcome":"clarify_invoice","record_ids":[]}')],
        })
        pipeline = SimpleNamespace(lowcode_pipeline_async=AsyncMock(return_value=response))
        for kind, target in (("invoice", "C-401"), ("supplier", "SUP-2")):
            with self.subTest(kind=kind):
                await query_invoices(pipeline, target, "request", {
                    "kind": kind, "question": "Look up a target", "prompt": "Which one?",
                })
                inputs = pipeline.lowcode_pipeline_async.await_args.args[0]
                messages = inputs.pipeline_placeholders["messages"]
                invoice_instruction = '\nCall invoice_review with operation "invoice".' if kind == "invoice" else ""
                self.assertEqual(messages[-1].content, (
                    f"Look up this {kind} target: {target}{invoice_instruction}\n"
                    'Use target_kind "" for this bare target so the tool can match supported identifier types.'
                ))
