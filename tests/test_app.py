"""Offline browser API checks using isolated queue storage and query fixtures."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app_agents.lambdas.invoice_review import GroundingError, MODEL, URL_VARIABLE
from services.app import create_app
from services.invoices import InvoiceSnapshot
from services.review_queue import ReviewQueue


def evidence(operation="scan", target="", kind=""):
    fixture = InvoiceSnapshot.load().lookup(operation, target, kind)
    return {
        "outcome": "tool_result",
        "record_ids": [row["record_id"] for row in fixture["records"]],
        "tool_calls": [{
            "tool_call_id": "offline-test-call",
            "arguments": {"operation": operation, "target": target, "target_kind": kind},
            "result": fixture,
        }],
        "model": MODEL,
    }


class BrowserAPITest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.queue = ReviewQueue(Path(temp.name) / "reviews.json")

    def browser(self, query=None):
        return TestClient(create_app(self.queue, query), base_url="http://127.0.0.1")

    def test_browser_and_queue_remain_available_without_a_loopback_endpoint(self):
        with self.browser() as browser, patch.dict("os.environ", {URL_VARIABLE: ""}):
            page = browser.get("/")
            self.assertEqual(page.status_code, 200)
            self.assertIn("Invoice review question", page.text)
            for asset in ("/static/app.js", "/static/styles.css"):
                self.assertEqual(browser.get(asset).status_code, 200)
            self.assertEqual(browser.get("/api/cases").json(), {"cases": []})
            query = browser.post("/api/query", json={"question": "Scan snapshot"})
            self.assertEqual(query.status_code, 503)
            self.assertIn("loopback Ollama URL is required", query.json()["detail"]["message"])
            self.assertEqual(browser.get("/api/cases").json(), {"cases": []})
            self.assertEqual(browser.get("/static/reviews.json").status_code, 404)

    def test_scan_review_stale_request_and_rescan(self):
        async def offline_scan(question, request_id, context):
            return evidence()

        with self.browser(offline_scan) as browser:
            query = {"question": "Scan for duplicates"}
            first = browser.post("/api/query", json=query)
            self.assertEqual(first.status_code, 200)
            result = first.json()
            self.assertEqual(result["model"], MODEL)
            self.assertTrue(result["request_id"])
            self.assertTrue(result["tool_calls"][0]["result"]["exposure"]["totals"])
            case = result["cases"][0]
            case_url = "/api/cases/" + case["case_id"]
            self.assertEqual(browser.get(case_url).json()["review_team"], "Finance Management")

            review = {"revision": 0, "status": "Under review", "note": "<b>Check dates</b>"}
            updated = browser.post(case_url + "/review", json=review)
            self.assertEqual(updated.status_code, 200)
            self.assertEqual(updated.json()["audit"][0]["note"], review["note"])
            self.assertEqual(browser.post(case_url + "/review", json=review).status_code, 409)
            self.assertEqual(browser.post(case_url + "/review", json={**review, "status": "Paid"}).status_code, 422)

            again = browser.post("/api/query", json=query).json()
            saved = next(entry for entry in again["cases"] if entry["case_id"] == case["case_id"])
            self.assertEqual(saved["status"], "Under review")
            self.assertEqual(len(saved["audit"]), 1)
            self.assertEqual(len(browser.get("/api/cases").json()["cases"]), len(result["cases"]))

    def test_clarification_and_bare_follow_up(self):
        snapshot = InvoiceSnapshot.load()
        ambiguous_name = next(
            name for name, ids in snapshot.supplier_ids.items() if len(ids) > 1
        )

        async def offline_query(question, request_id, context):
            if context is None:
                return evidence("supplier", ambiguous_name, "supplier_name")
            self.assertEqual(context["kind"], "supplier")
            self.assertEqual(context["question"], "Look up " + ambiguous_name)
            self.assertIn("supplier_id", context["prompt"])
            self.assertEqual(context["target_kind"], "supplier_id")
            return evidence("supplier", question, "supplier_id")

        with self.browser(offline_query) as browser:
            payload = {"question": "Look up " + ambiguous_name}
            initial = browser.post("/api/query", json=payload).json()
            clarification = initial["clarification"]
            self.assertEqual(clarification["kind"], "supplier")
            self.assertTrue(clarification["choices"])
            self.assertEqual(initial["cases"], [])

            choice = clarification["choices"][0]
            reply = browser.post("/api/query", json={
                "question": choice["value"], "clarification": {**clarification, "selected": choice},
            })
            self.assertEqual(reply.status_code, 200)
            self.assertIsNone(reply.json()["clarification"])
            self.assertEqual(reply.json()["tool_calls"][0]["arguments"]["target"], choice["value"])

    def test_no_match_and_explicit_comparison(self):
        async def offline_comparison(question, request_id, context):
            found = evidence("invoice", "A-101", "invoice_id")
            missing = evidence("invoice", "UNKNOWN", "invoice_id")
            return {**found, "tool_calls": found["tool_calls"] + missing["tool_calls"]}

        with self.browser(offline_comparison) as browser:
            answer = browser.post("/api/query", json={"question": "Compare A-101 to UNKNOWN"}).json()
            self.assertEqual([item["result"]["outcome"] for item in answer["tool_calls"]], ["evidence", "not_found"])
            self.assertTrue(answer["cases"])
            self.assertEqual(browser.get("/api/cases/unknown").status_code, 404)
            self.assertEqual(browser.post("/api/query", json={"question": "   "}).status_code, 422)

    def test_grounding_failure_does_not_create_a_case_or_disclose_diagnostics(self):
        async def ungrounded(question, request_id, context):
            raise GroundingError("Internal diagnostic")

        with self.browser(ungrounded) as browser:
            response = browser.post("/api/query", json={"question": "Scan snapshot"})
            self.assertEqual(response.status_code, 502)
            self.assertNotIn("Internal diagnostic", response.text)
            self.assertEqual(browser.get("/api/cases").json()["cases"], [])
