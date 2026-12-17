"""Persistent mock review queue for the single-process demo."""
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock


PENDING = "Pending management review"
REVIEW_STATUSES = {"Under review", "Confirmed duplicate", "Misclassified by the agent"}
DEFAULT_PATH = Path(__file__).resolve().parents[1] / ".local" / "invoice-review-queue.json"


class StaleReview(ValueError):
    """The reviewer edited an older version of this case."""


def case_key(case):
    identity = [
        case["rule"], case.get("identifier"),
        sorted(record["record_id"] for record in case["records"]),
    ]
    return "CASE-" + hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:16]


class ReviewQueue:
    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)
        self.lock = Lock()

    def _load(self):
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}

    def _save(self, cases):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=self.path.parent, mode="w", encoding="utf-8", delete=False
        ) as temporary:
            filename = Path(temporary.name)
            try:
                json.dump(cases, temporary, indent=2, ensure_ascii=False)
                temporary.write("\n")
                temporary.flush()
                os.fsync(temporary.fileno())
                temporary.close()
                filename.replace(self.path)
            finally:
                filename.unlink(missing_ok=True)

    def list_cases(self):
        with self.lock:
            return list(self._load().values())

    def get(self, key):
        with self.lock:
            return self._load()[key]

    def upsert(self, cases, snapshot_id):
        if not cases:
            return []
        with self.lock:
            stored = self._load()
            accepted = []
            for case in cases:
                key = case_key(case)
                entry = stored.setdefault(key, {
                    "case_id": key, "status": PENDING, "review_team": "Finance Management",
                    "revision": 0, "audit": [],
                })
                entry.update(snapshot_id=snapshot_id, evidence=case)
                accepted.append(entry)
            self._save(stored)
            return accepted

    def review(self, key, revision, status, note=""):
        if status not in REVIEW_STATUSES:
            raise ValueError("Choose an available review status.")
        if not isinstance(note, str) or len(note) > 500:
            raise ValueError("Notes can contain up to 500 characters.")
        with self.lock:
            stored = self._load()
            case = stored[key]
            if revision != case["revision"]:
                raise StaleReview("This case was updated. Refresh it before trying again.")
            case["audit"].append({
                "case_id": key, "prior_status": case["status"], "status": status,
                "note": note.strip(),
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            })
            case["status"] = status
            case["revision"] += 1
            self._save(stored)
            return case
