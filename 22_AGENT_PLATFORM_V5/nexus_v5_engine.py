from pathlib import Path
from dataclasses import dataclass, asdict
import ast
import hashlib
import json
import uuid


@dataclass
class Task:
    task_id: str
    description: str
    status: str = "PLANNED"
    stages: tuple = (
        "UNDERSTAND",
        "PLAN",
        "GENERATE_DRAFT",
        "REVIEW",
        "HUMAN_APPROVAL",
        "APPLY",
        "VERIFY",
    )


class NexusV5Engine:
    VERSION = "5.0.0"
    EXECUTION_ALLOWED = False

    def __init__(self, project_root=None):
        self.root = Path(
            project_root or Path(__file__).parent
        ).resolve()

        self.drafts = {}
        self.approvals = {}
        self.audit = []

        self.ai_status = "NOT_CONNECTED"

    def _record(self, event, details=None):
        self.audit.append({
            "event": event,
            "details": details or {},
        })

    def health(self):
        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "ai": self.ai_status,
            "code_drafts": len(self.drafts),
            "pending_approvals": sum(
                1 for x in self.approvals.values()
                if x["status"] == "PENDING"
            ),
            "execution_allowed": False,
        }

    def prepare_task(self, description):
        if not isinstance(description, str):
            raise ValueError("Task must be text")

        description = description.strip()

        if not description or len(description) > 5000:
            raise ValueError("Invalid task description")

        task = Task(
            task_id=str(uuid.uuid4()),
            description=description,
        )

        self._record("TASK_PLANNED", {
            "task_id": task.task_id,
        })

        return asdict(task)

    def prepare_code_draft(self, task_id, relative_path, code):
        if not isinstance(code, str):
            raise ValueError("Code must be text")

        if len(code) > 200000:
            raise ValueError("Draft too large")

        path = self._safe_path(relative_path)

        draft_id = str(uuid.uuid4())
        digest = hashlib.sha256(
            code.encode("utf-8")
        ).hexdigest()

        self.drafts[draft_id] = {
            "task_id": task_id,
            "path": str(path),
            "code": code,
            "sha256": digest,
        }

        self._record("DRAFT_CREATED", {
            "draft_id": draft_id,
            "path": str(path),
        })

        return {
            "status": "DRAFT_READY",
            "draft_id": draft_id,
            "sha256": digest,
            "path": str(path),
            "ai_generated": False,
            "note": "AI is not connected. Code was supplied to the draft interface.",
        }

    def review_draft(self, draft_id):
        draft = self.drafts.get(draft_id)

        if not draft:
            raise ValueError("Draft not found")

        path = Path(draft["path"])
        errors = []

        if path.suffix.lower() == ".py":
            try:
                ast.parse(draft["code"])
            except SyntaxError as exc:
                errors.append(
                    f"Python syntax error at line {exc.lineno}: {exc.msg}"
                )

        result = {
            "status": "PASS" if not errors else "FAIL",
            "errors": errors,
            "execution_performed": False,
        }

        self._record("DRAFT_REVIEWED", {
            "draft_id": draft_id,
            "status": result["status"],
        })

        return result

    def request_approval(self, draft_id):
        draft = self.drafts.get(draft_id)

        if not draft:
            raise ValueError("Draft not found")

        review = self.review_draft(draft_id)

        if review["status"] != "PASS":
            raise ValueError("Draft review failed")

        approval_id = str(uuid.uuid4())

        self.approvals[approval_id] = {
            "draft_id": draft_id,
            "sha256": draft["sha256"],
            "status": "PENDING",
        }

        self._record("APPROVAL_REQUESTED", {
            "approval_id": approval_id,
        })

        return {
            "status": "PENDING",
            "approval_id": approval_id,
            "message": "Explicit human approval required.",
        }

    def approve(self, approval_id):
        item = self.approvals.get(approval_id)

        if not item:
            raise ValueError("Approval not found")

        if item["status"] != "PENDING":
            raise ValueError("Approval is not pending")

        item["status"] = "APPROVED"

        self._record("HUMAN_APPROVED", {
            "approval_id": approval_id,
        })

        return {"status": "APPROVED"}

    def _safe_path(self, relative_path):
        if not isinstance(relative_path, str):
            raise ValueError("Invalid path")

        requested = Path(relative_path)

        if requested.is_absolute():
            raise ValueError("Absolute paths are blocked")

        if ".." in requested.parts:
            raise ValueError("Parent traversal is blocked")

        target = (self.root / requested).resolve()

        try:
            target.relative_to(self.root)
        except ValueError:
            raise ValueError("Path outside V5 project blocked")

        return target

    def apply_approved_draft(self, approval_id):
        item = self.approvals.get(approval_id)

        if not item or item["status"] != "APPROVED":
            raise PermissionError("Human approval required")

        draft = self.drafts[item["draft_id"]]

        current_hash = hashlib.sha256(
            draft["code"].encode("utf-8")
        ).hexdigest()

        if current_hash != item["sha256"]:
            raise ValueError("Draft integrity check failed")

        target = self._safe_path(
            str(Path(draft["path"]).relative_to(self.root))
        )

        target.parent.mkdir(parents=True, exist_ok=True)

        if target.exists():
            raise FileExistsError(
                "Existing files are never overwritten"
            )

        # Exclusive creation: existing files cannot be replaced.
        with target.open("x", encoding="utf-8") as handle:
            handle.write(draft["code"])

        item["status"] = "APPLIED"

        self._record("DRAFT_APPLIED", {
            "approval_id": approval_id,
            "path": str(target),
        })

        return {
            "status": "CREATED",
            "path": str(target),
            "execution_performed": False,
        }

    def get_audit(self):
        return list(self.audit)

    def self_test(self):
        checks = {
            "health_available": self.health()["status"] == "ONLINE",
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "safe_path_inside": self._safe_path("safe_test.py").is_relative_to(self.root),
        }

        try:
            self._safe_path("../outside.py")
            checks["path_traversal_blocked"] = False
        except ValueError:
            checks["path_traversal_blocked"] = True

        return {
            "status": "PASS" if all(checks.values()) else "FAIL",
            "passed": sum(checks.values()),
            "failed": sum(not x for x in checks.values()),
            "checks": checks,
        }


if __name__ == "__main__":
    engine = NexusV5Engine()
    print(json.dumps(engine.health(), indent=2))
    print(json.dumps(engine.self_test(), indent=2))
