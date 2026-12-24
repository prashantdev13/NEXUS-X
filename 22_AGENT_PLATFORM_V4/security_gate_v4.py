import ast
from pathlib import Path


class SecurityGateV4:
    VERSION = "4.0.0"
    EXECUTION_ALLOWED = False

    BLOCKED_PATTERNS = [
        "shutil.rmtree",
        "os.system(",
        "subprocess.Popen",
        "Remove-Item",
        "format c:",
        "eval(",
        "exec("
    ]

    def inspect(self, content):
        if not isinstance(content, str):
            return {"status": "INVALID_CONTENT"}

        found = [
            item for item in self.BLOCKED_PATTERNS
            if item.lower() in content.lower()
        ]

        syntax_status = "NOT_PYTHON"
        try:
            ast.parse(content)
            syntax_status = "PYTHON_SYNTAX_VALID"
        except SyntaxError:
            if content.strip():
                syntax_status = "PYTHON_SYNTAX_INVALID"

        return {
            "status": "REVIEW_REQUIRED" if found else "REVIEW_CLEAR",
            "risk_indicators": found,
            "syntax": syntax_status,
            "approval_required": True,
            "execution_allowed": False
        }

    def check_path(self, project_root, requested_path):
        root = Path(project_root).resolve()
        target = (root / requested_path).resolve()

        try:
            target.relative_to(root)
        except ValueError:
            return {"status": "BLOCKED", "reason": "OUTSIDE_PROJECT"}

        return {"status": "PROJECT_PATH_ALLOWED"}
