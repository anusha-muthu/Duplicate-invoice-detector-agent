import unittest

from services.invoices import InvoiceSnapshot


class InvoiceTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = InvoiceSnapshot.load()

    def test_full_scan_has_decimal_totals_distinct_from_uncertainty(self):
        scan = self.snapshot.lookup("scan")
        self.assertEqual(scan["snapshot_id"], "fictional-invoices-v1")
        self.assertEqual(scan["exposure"]["totals"], {"EUR": "120.25", "USD": "200.00"})
        self.assertEqual(scan["exposure"]["uncertain_components"], 3)
        components = scan["exposure"]["components"]
        self.assertEqual(components[0]["counted_record_ids"], ["R-01", "R-02"])
        self.assertEqual(components[0]["settled_record_ids"], ["R-03"])
        self.assertEqual(components[0]["excluded"]["R-04"], "voided")
        self.assertEqual(components[0]["excluded"]["R-05"], "ineligible")
        repeat = next(case for case in scan["cases"] if case["identifier"] == "a-101")
        self.assertEqual(repeat["exposure"]["totals"], {"USD": "200.00"})
        self.assertIn("invoice_number", repeat["comparisons"][0]["matched"])
        overlap = next(case for case in scan["cases"] if case["rule"] == "possible_match"
                       and case["records"][0]["record_id"] == "R-01")
        self.assertEqual(overlap["exposure"]["totals"], {"USD": "0"})
        self.assertEqual(overlap["exposure"]["components"][0]["attributed_elsewhere"], ["R-01", "R-02"])
        self.assertEqual(components[2]["baseline_record_id"], "R-10")

    def test_exact_identifier_preserves_conflicts(self):
        result = self.snapshot.lookup("invoice", "C-401", "invoice_id")
        case, = result["cases"]
        self.assertEqual(case["rule"], "repeated_identifier")
        self.assertEqual(case["confidence"], "low")
        self.assertEqual(case["comparisons"][0]["differing"], [
            "invoice_number", "supplier", "billing_period", "invoice_date", "amount", "currency",
        ])
        self.assertEqual(case["records"][1]["invoice_id"], "c-401")

    def test_pair_evidence_distinguishes_indirect_links(self):
        case, = self.snapshot.lookup("supplier", "SUP-5", "supplier_id")["cases"]
        self.assertEqual(case["links"], [("R-14", "R-15"), ("R-15", "R-16")])
        self.assertEqual(case["comparisons"][1]["direct_link"], False)
        self.assertEqual(case["comparisons"][1]["differing"], ["invoice_identifier", "invoice_number", "billing_period"])

    def test_distinct_targets_and_empty_results(self):
        result = self.snapshot.lookup("invoice", " VS-950 ", "invoice_number")
        self.assertEqual([row["record_id"] for row in result["records"]], ["R-10", "R-11"])
        self.assertEqual(len(result["cases"]), 1)
        self.assertEqual(self.snapshot.lookup("invoice", "R-06", "record_id")["outcome"], "empty")
        self.assertEqual(self.snapshot.lookup("invoice", "missing")["outcome"], "not_found")
        self.assertEqual(self.snapshot.lookup("supplier", "Quill Supply")["choices"], [
            {"kind": "supplier_id", "value": "sup-2"}, {"kind": "supplier_id", "value": "sup-3"},
        ])
        supplier = self.snapshot.lookup("supplier", "SUP-2")
        self.assertEqual([row["record_id"] for row in supplier["records"]], ["R-08"])
        self.assertEqual([row["record_id"] for row in supplier["cases"][0]["records"]], ["R-08", "R-09"])
        self.assertEqual(self.snapshot.lookup("scan", "target")["outcome"], "invalid_arguments")

    def test_possible_group_exact_amount_and_date(self):
        rows = [
            dict(record_id=str(index), invoice_id=str(index), supplier_id="supplier", currency="USD",
                 invoice_date=day, amount=cost, status="unpaid")
            for index, (day, cost) in enumerate([
                ("2026-01-01", "50"), ("2026-01-01", "50.00"),
                ("2026-01-01", "50.01"), ("2026-01-02", "50.00"), ("2026-01-01", None),
            ])
        ]
        snapshot = InvoiceSnapshot({"snapshot_id": "test", "records": rows})
        case, = snapshot.lookup("scan")["cases"]
        self.assertEqual(case["links"], [("0", "1")])
