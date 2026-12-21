from pathlib import Path

class SafePathGuard:

    def __init__(self):
        self.project_root = Path(__file__).resolve().parent.parent

    def check_path(self, target):
        try:
            target_path = Path(target)

            if not target_path.is_absolute():
                target_path = self.project_root / target_path

            resolved = target_path.resolve()
            resolved.relative_to(self.project_root)

            return {
                "allowed": True,
                "path": str(resolved),
                "reason": "Inside NEXUS project"
            }

        except (ValueError, OSError, RuntimeError):
            return {
                "allowed": False,
                "path": str(target),
                "reason": "Outside project or invalid path"
            }
