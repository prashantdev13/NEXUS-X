import ast
import re
from pathlib import Path

from nexus_v6_7_self_development_engine import (
    NexusV67SelfDevelopmentEngine,
)


class NexusV671CodeDraftGuard:
    VERSION = "6.7.1"

    def __init__(self, connector):
        if not callable(getattr(connector, "generate_code", None)):
            raise ValueError("Connector must provide generate_code")
        self.connector = connector

    def __getattr__(self, name):
        return getattr(self.connector, name)

    @staticmethod
    def normalize_python(code):
        if not isinstance(code, str) or not code.strip():
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": "EMPTY_CODE",
                "code": None,
            }

        text = code.strip()

        fences = list(re.finditer(
            r"```(?:python|py)?[ \t]*\r?\n(.*?)```",
            text,
            flags=re.IGNORECASE | re.DOTALL,
        ))

        if fences:
            if len(fences) != 1:
                return {
                    "status": "INVALID_CODE_DRAFT",
                    "reason": "MULTIPLE_CODE_BLOCKS",
                    "code": None,
                }
            text = fences[0].group(1).strip()
        elif "```" in text:
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": "MALFORMED_MARKDOWN_FENCE",
                "code": None,
            }

        if not text:
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": "EMPTY_CODE_AFTER_NORMALIZATION",
                "code": None,
            }

        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": "PYTHON_SYNTAX_INVALID",
                "line": exc.lineno,
                "detail": exc.msg,
                "code": None,
            }

        # A standalone dictionary is valid Python syntax, but it is not
        # an acceptable generated code draft for this workflow.
        if (
            len(tree.body) == 1
            and isinstance(tree.body[0], ast.Expr)
            and isinstance(tree.body[0].value, ast.Dict)
        ):
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": "NON_EXECUTABLE_DICTIONARY_OUTPUT",
                "code": None,
            }

        return {
            "status": "DRAFT_GENERATED",
            "code": text,
            "normalization": "MARKDOWN_FENCE_REMOVED_AND_AST_VALIDATED",
            "execution_performed": False,
        }

    def generate_code(self, model, task):
        try:
            result = self.connector.generate_code(model=model, task=task)
        except Exception as exc:
            return {
                "status": "AI_UNAVAILABLE",
                "reason": type(exc).__name__,
                "code": None,
                "execution_performed": False,
            }

        if not isinstance(result, dict):
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": "INVALID_CONNECTOR_RESPONSE",
                "code": None,
                "execution_performed": False,
            }

        if result.get("status") != "DRAFT_GENERATED":
            return {
                **result,
                "code": None,
                "execution_performed": False,
            }

        normalized = self.normalize_python(result.get("code"))

        if normalized["status"] != "DRAFT_GENERATED":
            return {
                "status": "INVALID_CODE_DRAFT",
                "reason": normalized.get("reason"),
                "line": normalized.get("line"),
                "detail": normalized.get("detail"),
                "code": None,
                "execution_performed": False,
            }

        return {
            **result,
            **normalized,
            "model": result.get("model", model),
            "execution_performed": False,
        }


class NexusV671SelfDevelopmentEngine(NexusV67SelfDevelopmentEngine):
    VERSION = "6.7.1"

    @classmethod
    def from_local_ollama(
        cls,
        project_root,
        model_timeout=60,
    ):
        from nexus_v6_ollama_connector import NexusOllamaConnectorV6
        from nexus_v5_runtime_v1 import NexusV5RuntimeV1

        root = Path(project_root).resolve()
        connector = NexusOllamaConnectorV6(
            request_timeout=model_timeout,
            health_timeout=5,
        )
        guarded_connector = NexusV671CodeDraftGuard(connector)

        runtime = NexusV5RuntimeV1(
            project_root=root,
            connector=guarded_connector,
        )

        return cls(runtime=runtime, project_root=root)

    def submit_task(
        self,
        description,
        model,
        relative_path,
        allow_live=False,
    ):
        result = super().submit_task(
            description=description,
            model=model,
            relative_path=relative_path,
            allow_live=allow_live,
        )

        if result.get("status") != "DRAFT_WORKFLOW_COMPLETED":
            return result

        workflow = result.get("workflow", {})
        workflow_status = workflow.get("status")

        if workflow_status == "REVIEW_FAILED":
            result["status"] = "REVIEW_FAILED"
        elif workflow_status == "AI_UNAVAILABLE":
            result["status"] = "AI_UNAVAILABLE"
        elif workflow_status == "AWAITING_HUMAN_APPROVAL":
            result["status"] = "AWAITING_HUMAN_APPROVAL"
        else:
            result["status"] = "DEVELOPMENT_FAILED"

        result["version"] = self.VERSION
        result["execution_allowed"] = False
        result["file_application_allowed"] = False
        result["automatic_memory_write"] = False

        return result
