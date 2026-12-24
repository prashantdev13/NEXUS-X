class SecurityGateV3:
    VERSION = "3.0.0"
    EXECUTION_ALLOWED = False

    def inspect(self, content):
        if not isinstance(content, str):
            return {"status": "REJECTED", "reason": "INVALID_CONTENT"}

        blocked = [
            "shutil.rmtree",
            "os.system(",
            "subprocess.Popen",
            "Remove-Item",
            "format c:",
            "eval(",
            "exec("
        ]

        found = [item for item in blocked if item.lower() in content.lower()]

        return {
            "status": "REVIEW_REQUIRED" if found else "REVIEW_CLEAR",
            "risk_indicators": found,
            "approval_required": True,
            "execution_allowed": False
        }

    def check_project_path(self, project_root, requested_path):
        from pathlib import Path

        root = Path(project_root).resolve()
        target = (root / requested_path).resolve()

        try:
            target.relative_to(root)
        except ValueError:
            return {
                "status": "BLOCKED",
                "reason": "OUTSIDE_PROJECT",
                "execution_allowed": False
            }

        return {
            "status": "PROJECT_PATH_ALLOWED",
            "execution_allowed": False
        }
