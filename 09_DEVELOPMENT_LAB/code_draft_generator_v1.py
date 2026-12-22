class CodeDraftGenerator:

    def create_draft(self, filename, code):

        if not isinstance(filename, str) or not filename.strip():
            return {"status": "INVALID_FILENAME"}

        if not isinstance(code, str) or not code.strip():
            return {"status": "INVALID_CODE"}

        if len(filename) > 180 or len(code) > 20000:
            return {"status": "INPUT_TOO_LONG"}

        if "/" in filename or "\\" in filename or ".." in filename:
            return {"status": "INVALID_FILENAME"}

        if not filename.endswith(".py"):
            return {"status": "PYTHON_FILE_REQUIRED"}

        return {
            "status": "DRAFT_READY",
            "filename": filename,
            "code": code,
            "saved_to_disk": False,
            "approval_required": True
        }
