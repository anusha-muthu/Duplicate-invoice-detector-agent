"""Read-only evidence and exposure calculations for the fictional snapshot."""
import json
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import combinations
from pathlib import Path


FIXTURE = Path(__file__).resolve().parents[1] / "resources/fixtures/invoices.json"
REPEATED = "Duplicate detected — pending management review"
POSSIBLE = "Possible duplicate — management review required"
INELIGIBLE = {"voided", "ineligible"}
FIELDS = ("invoice_identifier", "invoice_number", "supplier", "billing_period", "invoice_date", "amount", "currency")
MATCH_FIELDS = {"supplier", "billing_period", "invoice_date", "amount", "currency"}


def normalize(value):
    return " ".join(str(value).split()).casefold() if value is not None else ""


def invoice_number(value):
    return re.sub(r"[\s./_-]+", "", normalize(value))


def invoice_identifier(record):
    return normalize(record.get("invoice_id")) or invoice_number(record.get("invoice_number"))


def amount(value):
    try:
        parsed = Decimal(str(value))
        return parsed if parsed.is_finite() else None
    except InvalidOperation:
        return None


def currency(value):
    value = normalize(value).upper()
    return value if re.fullmatch("[A-Z]{3}", value) else None


def iso_date(value):
    try:
        return date.fromisoformat(value) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value or "") else None
    except ValueError:
        return None


def period(value):
    return value if iso_date(f"{value}-01") else None


def components(nodes, links):
    adjacency = {node: set() for node in nodes}
    for left, right in links:
        adjacency[left].add(right)
        adjacency[right].add(left)
    remaining = set(nodes)
    while remaining:
        pending = [min(remaining)]
        group = set()
        while pending:
            node = pending.pop()
            if node in remaining:
                remaining.remove(node)
                group.add(node)
                pending.extend(adjacency[node] & remaining)
        yield sorted(group)


class InvoiceSnapshot:
    def __init__(self, source):
        self.snapshot_id = source["snapshot_id"]
        self.records = {record["record_id"]: record for record in source["records"]}
        if len(self.records) != len(source["records"]):
            raise ValueError("Invoice records need unique record IDs")
        self.supplier_ids = defaultdict(set)
        for record in self.records.values():
            supplier_id = normalize(record.get("supplier_id"))
            if supplier_id:
                self.supplier_ids[normalize(record.get("supplier_name"))].add(supplier_id)
        self.cases = self._cases()
        self.exposure = self._exposure(self.cases)
        attributed = set()
        for case in self.cases:
            ids = {row["record_id"] for row in case["records"]}
            case["exposure"] = self._scope_exposure(ids, attributed)
            attributed.update(
                key for component in case["exposure"]["components"]
                for key in component["counted_record_ids"]
            )

    @classmethod
    def load(cls, path=FIXTURE):
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def _supplier(self, record):
        direct = normalize(record.get("supplier_id"))
        candidates = self.supplier_ids.get(normalize(record.get("supplier_name")), set())
        return direct or (next(iter(candidates)) if len(candidates) == 1 else None)

    def _compare(self, left, right):
        def fields(record):
            return {
                "invoice_identifier": invoice_identifier(record) or None,
                "invoice_number": invoice_number(record.get("invoice_number")) or None,
                "supplier": self._supplier(record),
                "billing_period": period(record.get("billing_period")),
                "invoice_date": iso_date(record.get("invoice_date")),
                "amount": amount(record.get("amount")),
                "currency": currency(record.get("currency")),
            }

        a, b = fields(self.records[left]), fields(self.records[right])
        basis = "billing_period" if a["billing_period"] and b["billing_period"] else "invoice_date"
        result = {"records": [left, right], "date_basis": basis}
        for name, select in (
            ("matched", lambda x, y: x is not None and x == y),
            ("differing", lambda x, y: x is not None and y is not None and x != y),
            ("missing", lambda x, y: x is None or y is None),
        ):
            result[name] = [field for field in FIELDS if select(a[field], b[field])]
        return result

    def _case(self, rule, ids, links, identifier=None):
        supporting = set(map(tuple, links))
        compared = [self._compare(left, right) for left, right in combinations(ids, 2)]
        for item in compared:
            item["direct_link"] = tuple(item["records"]) in supporting
        if rule == "repeated_identifier":
            conflict = any(MATCH_FIELDS.intersection(item["differing"]) for item in compared)
            incomplete = any(
                {"supplier", item["date_basis"], "amount", "currency"}.intersection(item["missing"])
                for item in compared
            )
            confidence = "low" if conflict else "moderate" if incomplete else "high"
        else:
            confidence = "moderate" if all(item["direct_link"] for item in compared) else "low"
        return {
            "rule": rule,
            "identifier": identifier,
            "classification": REPEATED if rule == "repeated_identifier" else POSSIBLE,
            "confidence": confidence,
            "records": [self.records[key] for key in ids],
            "links": links,
            "comparisons": compared,
        }

    def _cases(self):
        repeated = defaultdict(list)
        for key, record in sorted(self.records.items()):
            identifier = invoice_identifier(record)
            if identifier:
                repeated[identifier].append(key)
        cases = [
            self._case("repeated_identifier", ids, list(combinations(ids, 2)), identifier)
            for identifier, ids in repeated.items() if len(ids) > 1
        ]
        links = []
        for left, right in combinations(sorted(self.records), 2):
            if invoice_identifier(self.records[left]) == invoice_identifier(self.records[right]):
                continue
            if not all(invoice_identifier(self.records[key]) for key in (left, right)):
                continue
            comparison = self._compare(left, right)
            required = {"supplier", comparison["date_basis"], "amount", "currency"}
            if required.issubset(comparison["matched"]):
                links.append((left, right))
        for ids in components({key for pair in links for key in pair}, links):
            keys = set(ids)
            cases.append(self._case("possible_match", ids, [pair for pair in links if keys.issuperset(pair)]))
        return cases

    def _exposure(self, cases):
        ids = {row["record_id"] for case in cases for row in case["records"]}
        links = [pair for case in cases for pair in case["links"]]
        details = []
        for keys in components(ids, links):
            rows = [self.records[key] for key in keys]
            detail = {
                "record_ids": keys, "counted_record_ids": [], "excluded": {},
                "baseline_record_id": None, "settled_record_ids": [],
            }
            statuses = {row["record_id"]: normalize(row.get("status")) for row in rows}
            active = [row for row in rows if statuses[row["record_id"]] not in INELIGIBLE]
            detail["excluded"].update({key: status for key, status in statuses.items() if status in INELIGIBLE})
            estimates = [self._compare(a, b) for a, b in combinations(keys, 2)]
            reasons = set()
            if any(status not in INELIGIBLE | {"paid", "unpaid"} for status in statuses.values()):
                reasons.add("Unknown accounting status")
            for row in active:
                value = amount(row.get("amount"))
                if value is None or value <= 0 or currency(row.get("currency")) is None:
                    reasons.add("Unknown or invalid payable amount or currency")
            for match in estimates:
                required = {"supplier", match["date_basis"], "amount", "currency"}
                if not required.issubset(match["matched"]):
                    reasons.add("Evidence cannot establish one consistent obligation")
            if reasons:
                detail.update(status="uncertain", reasons=sorted(reasons))
            else:
                unpaid = [row for row in active if statuses[row["record_id"]] == "unpaid"]
                paid = [row["record_id"] for row in active if statuses[row["record_id"]] == "paid"]
                detail["settled_record_ids"] = paid
                detail["excluded"].update({key: "paid" for key in paid})
                if unpaid and not paid:
                    baseline = min(unpaid, key=lambda row: (iso_date(row.get("invoice_date")) or date.max, row["record_id"]))
                    detail["baseline_record_id"] = baseline["record_id"]
                    unpaid.remove(baseline)
                value = sum((amount(row["amount"]) for row in unpaid), Decimal(0))
                money = currency(active[0]["currency"]) if active else None
                detail.update(status="estimated", currency=money, amount=format(value, "f"))
                detail["counted_record_ids"] = [row["record_id"] for row in unpaid]
            details.append(detail)
        return details

    def _scope_exposure(self, visible, previously_attributed=()):
        totals = defaultdict(Decimal)
        details = []
        for component in self.exposure:
            ids = visible.intersection(component["record_ids"])
            if not ids:
                continue
            item = dict(component, record_ids=sorted(ids), shared_component=len(ids) < len(component["record_ids"]))
            item["excluded"] = {key: reason for key, reason in component["excluded"].items() if key in ids}
            item["settled_record_ids"] = [key for key in component["settled_record_ids"] if key in ids]
            if item["baseline_record_id"] not in ids:
                item["baseline_record_id"] = None
            if item["status"] == "estimated":
                counted = set(component["counted_record_ids"]) & ids
                item["attributed_elsewhere"] = sorted(counted.intersection(previously_attributed))
                item["counted_record_ids"] = sorted(counted.difference(previously_attributed))
                value = sum((amount(self.records[key]["amount"]) for key in item["counted_record_ids"]), Decimal(0))
                item["amount"] = format(value, "f")
                if item["currency"]:
                    totals[item["currency"]] += value
            details.append(item)
        return {
            "totals": {code: format(value, "f") for code, value in sorted(totals.items())},
            "uncertain_components": sum(item["status"] == "uncertain" for item in details),
            "components": details,
        }

    def lookup(self, operation, target="", target_kind=""):
        result = {"snapshot_id": self.snapshot_id, "operation": operation, "cases": [], "records": []}
        if operation == "scan" and not target and not target_kind:
            records = list(self.records.values())
        elif operation == "invoice" and normalize(target) and target_kind in {"", "record_id", "invoice_id", "invoice_number"}:
            fields = [target_kind] if target_kind else ["record_id", "invoice_id", "invoice_number"]
            matches = {
                field: [row for row in self.records.values()
                        if (number := (invoice_number if field == "invoice_number" else normalize)(row.get(field)))
                        and number == (invoice_number if field == "invoice_number" else normalize)(target)]
                for field in fields
            }
            options = [group for group in matches.values() if group]
            if options and any(group != options[0] for group in options[1:]):
                choices = [{"kind": field, "value": target} for field, group in matches.items() if group]
                return dict(result, outcome="ambiguous", choices=choices)
            records = options[0] if options else []
        elif operation == "supplier" and normalize(target) and target_kind in {"", "supplier_id", "supplier_name"}:
            key = normalize(target)
            ids = set() if target_kind == "supplier_id" else self.supplier_ids.get(key, set())
            if len(ids) > 1:
                choices = [{"kind": "supplier_id", "value": supplier_id} for supplier_id in sorted(ids)]
                return dict(result, outcome="ambiguous", choices=choices)
            records = [
                row for row in self.records.values()
                if (target_kind != "supplier_name" and self._supplier(row) == key)
                or (target_kind != "supplier_id" and normalize(row.get("supplier_name")) == key)
            ]
        else:
            return dict(result, outcome="invalid_arguments")
        ids = {row["record_id"] for row in records}
        cases = [case for case in self.cases if any(row["record_id"] in ids for row in case["records"])]
        outcome = "not_found" if operation != "scan" and not records else "evidence" if cases else "empty"
        visible = {row["record_id"] for case in cases for row in case["records"]}
        return dict(result, outcome=outcome, records=records, cases=cases, exposure=self._scope_exposure(visible))
