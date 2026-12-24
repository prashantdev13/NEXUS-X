from pathlib import Path


class NexusV67SelfDevelopmentEngine:
    VERSION = "6.7.0"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False
    AUTOMATIC_MEMORY_WRITE = False
    LIVE_AI_DEFAULT = False

    def __init__(self, runtime, project_root):
        self.runtime = runtime
        self.root = Path(project_root).resolve()
        self.sessions = []

        engine = getattr(runtime, "engine", None)
        runtime_root = getattr(engine, "root", None)

        if runtime_root is not None:
            if Path(runtime_root).resolve() != self.root:
                raise ValueError("Runtime project root mismatch")

        coordinator = getattr(runtime, "coordinator", None)
        if not callable(getattr(coordinator, "run", None)):
            raise ValueError("Compatible V5 coordinator is required")

        if not callable(getattr(engine, "_safe_path", None)):
            raise ValueError("Compatible V5 engine path validator is required")

    @classmethod
    def from_v5_runtime(cls, project_root, connector=None):
        from nexus_v5_runtime_v1 import NexusV5RuntimeV1

        root = Path(project_root).resolve()
        runtime = NexusV5RuntimeV1(
            project_root=root,
            connector=connector
        )
        return cls(runtime=runtime, project_root=root)

    def _validate_target(self, relative_path):
        if not isinstance(relative_path, str) or not relative_path.strip():
            raise ValueError("A project-relative draft path is required")

        requested = Path(relative_path)

        if requested.is_absolute() or ".." in requested.parts:
            raise ValueError("Unsafe draft path")

        target = (self.root / requested).resolve()

        try:
            target.relative_to(self.root)
        except ValueError as exc:
            raise ValueError("Draft path outside NEXUS project blocked") from exc

        validated = self.runtime.engine._safe_path(relative_path)

        if Path(validated).resolve() != target:
            raise ValueError("Runtime path validation mismatch")

        return target

    def health(self):
        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "integration": "V5_COORDINATOR",
            "live_ai_default": self.LIVE_AI_DEFAULT,
            "automatic_memory_write": self.AUTOMATIC_MEMORY_WRITE,
            "file_application_allowed": self.FILE_APPLICATION_ALLOWED,
            "execution_allowed": self.EXECUTION_ALLOWED,
            "session_count": len(self.sessions),
        }

    def submit_task(
        self,
        description,
        model,
        relative_path,
        allow_live=False
    ):
        if not isinstance(description, str) or not description.strip():
            return {"status": "INVALID_TASK", "execution_allowed": False}

        description = description.strip()

        if len(description) > 5000:
            return {"status": "INVALID_TASK", "reason": "TASK_TOO_LARGE"}

        if not isinstance(model, str) or not model.strip():
            return {"status": "INVALID_MODEL", "execution_allowed": False}

        try:
            target = self._validate_target(relative_path)
        except (ValueError, OSError, TypeError) as exc:
            return {
                "status": "INVALID_TARGET",
                "reason": str(exc),
                "execution_allowed": False,
            }

        if allow_live is not True:
            return {
                "status": "LIVE_AI_OPT_IN_REQUIRED",
                "target": str(target),
                "coordinator_called": False,
                "execution_allowed": False,
                "file_application_allowed": False,
                "automatic_memory_write": False,
            }

        try:
            result = self.runtime.coordinator.run(
                description=description,
                model=model.strip(),
                relative_path=relative_path,
            )
        except Exception as exc:
            return {
                "status": "WORKFLOW_ERROR",
                "reason": type(exc).__name__,
                "execution_allowed": False,
                "file_application_allowed": False,
            }

        if not isinstance(result, dict):
            return {
                "status": "INVALID_WORKFLOW_RESPONSE",
                "execution_allowed": False,
            }

        session = {
            "description": description,
            "model": model.strip(),
            "target": str(target),
            "workflow_status": result.get("status", "UNKNOWN"),
            "draft_id": (
                result.get("development", {}).get("draft_id")
                if isinstance(result.get("development"), dict)
                else None
            ),
        }

        self.sessions.append(session)
        self.sessions = self.sessions[-1000:]

        return {
            "status": "DRAFT_WORKFLOW_COMPLETED",
            "workflow": result,
            "session": dict(session),
            "automatic_memory_write": False,
            "file_application_allowed": False,
            "execution_allowed": False,
        }

    def history(self, limit=50):
        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit must be an integer")

        if limit < 1 or limit > 1000:
            raise ValueError("Limit outside allowed range")

        return [dict(item) for item in self.sessions[-limit:]]

    def self_test(self):
        checks = {
            "version_available": self.VERSION == "6.7.0",
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "file_application_disabled": self.FILE_APPLICATION_ALLOWED is False,
            "automatic_memory_disabled": self.AUTOMATIC_MEMORY_WRITE is False,
            "live_ai_default_disabled": self.LIVE_AI_DEFAULT is False,
            "runtime_coordinator_connected": callable(
                getattr(self.runtime.coordinator, "run", None)
            ),
        }

        try:
            self._validate_target("25_SELF_DEVELOPMENT_V6_7/draft.py")
            checks["project_path_allowed"] = True
        except Exception:
            checks["project_path_allowed"] = False

        try:
            self._validate_target("../outside.py")
            checks["path_traversal_blocked"] = False
        except (ValueError, OSError, TypeError):
            checks["path_traversal_blocked"] = True

        return {
            "status": "PASS" if all(checks.values()) else "FAIL",
            "passed": sum(checks.values()),
            "failed": sum(not value for value in checks.values()),
            "checks": checks,
        }
