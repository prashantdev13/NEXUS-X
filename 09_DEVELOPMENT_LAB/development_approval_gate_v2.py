import hashlib


class DevelopmentApprovalGate:

    def __init__(self):
        self.pending_approvals = {}

    def request_approval(self, draft):

        if not isinstance(draft, dict):
            return {"status": "INVALID_DRAFT"}

        if draft.get("status") != "DRAFT_READY":
            return {"status": "INVALID_DRAFT_STATUS"}

        filename = draft.get("filename")
        code = draft.get("code")

        if not isinstance(filename, str) or not filename.endswith(".py"):
            return {"status": "INVALID_FILENAME"}

        if "/" in filename or "\\" in filename or ".." in filename:
            return {"status": "INVALID_FILENAME"}

        if not isinstance(code, str) or not code.strip():
            return {"status": "INVALID_CODE"}

        code_hash = hashlib.sha256(
            code.encode("utf-8")
        ).hexdigest()

        key = (filename, code_hash)
        self.pending_approvals[key] = "PENDING"

        return {
            "status": "APPROVAL_REQUIRED",
            "filename": filename,
            "code_hash": code_hash,
            "execution_allowed": False
        }

    def resolve_approval(self, filename, code, approved):

        if not isinstance(filename, str) or not isinstance(code, str):
            return {"status": "INVALID_INPUT"}

        if not isinstance(approved, bool):
            return {"status": "INVALID_APPROVAL"}

        code_hash = hashlib.sha256(
            code.encode("utf-8")
        ).hexdigest()

        key = (filename, code_hash)

        if key not in self.pending_approvals:
            return {"status": "NO_MATCHING_APPROVAL"}

        self.pending_approvals[key] = (
            "APPROVED" if approved else "REJECTED"
        )

        return {
            "status": self.pending_approvals[key],
            "filename": filename,
            "code_hash": code_hash,
            "execution_allowed": False
        }
