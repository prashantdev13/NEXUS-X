class DevelopmentApprovalGate:

    def __init__(self):
        self.pending_approvals = {}

    def request_approval(self, draft):

        if not isinstance(draft, dict):
            return {"status": "INVALID_DRAFT"}

        if draft.get("status") != "DRAFT_READY":
            return {"status": "INVALID_DRAFT_STATUS"}

        filename = draft.get("filename")

        if not isinstance(filename, str) or not filename.endswith(".py"):
            return {"status": "INVALID_FILENAME"}

        if not isinstance(draft.get("code"), str) or not draft["code"].strip():
            return {"status": "INVALID_CODE"}

        self.pending_approvals[filename] = "PENDING"

        return {
            "status": "APPROVAL_REQUIRED",
            "filename": filename,
            "execution_allowed": False
        }

    def resolve_approval(self, filename, approved):

        if filename not in self.pending_approvals:
            return {"status": "NO_PENDING_APPROVAL"}

        if not isinstance(approved, bool):
            return {"status": "INVALID_APPROVAL"}

        self.pending_approvals[filename] = (
            "APPROVED" if approved else "REJECTED"
        )

        return {
            "status": self.pending_approvals[filename],
            "filename": filename,
            "execution_allowed": False
        }
