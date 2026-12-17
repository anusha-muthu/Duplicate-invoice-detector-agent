import copy
import tempfile
import unittest
from pathlib import Path

from services.invoices import InvoiceSnapshot
from services.review_queue import PENDING, ReviewQueue, StaleReview, case_key


class ReviewQueueTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "mock-queue.json"
        self.queue = ReviewQueue(self.path)
        self.case = InvoiceSnapshot.load().lookup("invoice", "C-401")["cases"][0]

    def test_repeat_scan_preserves_status_and_audit_in_a_fresh_instance(self):
        created, = self.queue.upsert([self.case], "fixture-v1")
        self.assertEqual(created["status"], PENDING)
        self.assertEqual(created["review_team"], "Finance Management")
        key = created["case_id"]
        self.queue.review(key, 0, "Under review", "Check supplier")
        reloaded = ReviewQueue(self.path)
        updated, = reloaded.upsert([self.case], "fixture-v2")
        self.assertEqual(updated["case_id"], key)
        self.assertEqual(updated["snapshot_id"], "fixture-v2")
        self.assertEqual(updated["status"], "Under review")
        self.assertEqual(len(reloaded.list_cases()), 1)
        audit, = updated["audit"]
        self.assertEqual(audit["prior_status"], PENDING)
        self.assertEqual(audit["note"], "Check supplier")
        self.assertTrue(audit["timestamp"].endswith("+00:00"))

    def test_case_identity_and_stale_review(self):
        reversed_case = copy.deepcopy(self.case)
        reversed_case["records"].reverse()
        self.assertEqual(case_key(reversed_case), case_key(self.case))
        key = self.queue.upsert([self.case], "fixture-v1")[0]["case_id"]
        self.queue.review(key, 0, "Confirmed duplicate")
        with self.assertRaises(StaleReview):
            self.queue.review(key, 0, "Misclassified by the agent")
        with self.assertRaises(ValueError):
            self.queue.review(key, 1, "Paid")
        result = self.queue.review(key, 1, "Misclassified by the agent")
        self.assertEqual(result["revision"], 2)
        self.assertEqual(len(self.queue.get(key)["audit"]), 2)
