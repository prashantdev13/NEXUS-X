class SelfReviewEngine:

    RISK_INDICATORS = [
        "subprocess",
        "os.system",
        "shutil.rmtree",
        "Remove-Item",
        "eval(",
        "exec("
    ]

    def review_draft(self, draft):

        if not isinstance(draft, dict):
            return {"status": "INVALID_DRAFT"}

        if draft.get("status") != "DRAFT_READY":
            return {"status": "INVALID_DRAFT_STATUS"}

        filename = draft.get("filename")
        code = draft.get("code")

        if not isinstance(filename, str) or not filename.endswith(".py"):
            return {"status": "INVALID_FILENAME"}

        if not isinstance(code, str) or not code.strip():
            return {"status": "INVALID_CODE"}

        findings = []

        for indicator in self.RISK_INDICATORS:
            if indicator.lower() in code.lower():
                findings.append(indicator)

        return {
            "status": "REVIEW_COMPLETE",
            "filename": filename,
            "risk_indicators": findings,
            "manual_review_required": True,
            "execution_allowed": False,
            "approval_required": True
        }
