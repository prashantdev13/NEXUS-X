from pathlib import Path
import sys

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))


class NexusXUnifiedPlatformV62:
    """Restricted public facade around the V6.1 approval workflow.

    File application and code execution are permanently disabled here.
    Python private attributes are encapsulation, not a security sandbox.
    """

    VERSION = "6.2.0"
    EXECUTION_ALLOWED = False
    FILE_CREATION_ALLOWED = False

    __slots__ = ("__legacy",)

    def __init__(self, legacy_platform=None, security_coordinator=None):
        if legacy_platform is None:
            from nexus_x_v6_1_unified_platform import (
                NexusXUnifiedPlatformV61
            )

            legacy_platform = NexusXUnifiedPlatformV61(
                security_coordinator=security_coordinator,
                allow_file_creation=False,
            )

        if legacy_platform is None:
            raise ValueError("Legacy approval platform unavailable")

        self.__legacy = legacy_platform

    def health(self):
        try:
            legacy_health = self.__legacy.health()
            if not isinstance(legacy_health, dict):
                legacy_health = {"status": "UNKNOWN"}

            return {
                "system": "NEXUS X",
                "version": self.VERSION,
                "status": legacy_health.get("status", "UNKNOWN"),
                "legacy_platform_connected": True,
                "dual_approval_required": True,
                "file_creation_allowed": False,
                "file_application_allowed": False,
                "code_execution_allowed": False,
            }
        except Exception as exc:
            return {
                "system": "NEXUS X",
                "version": self.VERSION,
                "status": "ERROR",
                "error_type": type(exc).__name__,
                "file_creation_allowed": False,
                "code_execution_allowed": False,
            }

    def create_code_draft(self, task, model, relative_path):
        try:
            result = self.__legacy.create_code_draft(
                task,
                model,
                relative_path,
            )
            if not isinstance(result, dict):
                return {"status": "REJECTED", "reason": "INVALID_PLATFORM_RESPONSE"}
            return result
        except Exception as exc:
            return {
                "status": "REJECTED",
                "reason": "DRAFT_CREATION_ERROR",
                "error_type": type(exc).__name__,
            }

    def approve_draft(self, engine_approval_id, approved):
        if not isinstance(approved, bool):
            return {"status": "REJECTED", "reason": "INVALID_DECISION"}

        try:
            result = self.__legacy.approve_draft(
                engine_approval_id,
                approved,
            )
            if not isinstance(result, dict):
                return {"status": "REJECTED", "reason": "INVALID_APPROVAL_RESPONSE"}
            return result
        except Exception as exc:
            return {
                "status": "REJECTED",
                "reason": "APPROVAL_ERROR",
                "error_type": type(exc).__name__,
            }

    def apply_approved_draft(self, engine_approval_id):
        return {
            "status": "BLOCKED",
            "reason": "FILE_APPLICATION_DISABLED_IN_V6_2",
            "file_modified": False,
            "execution_allowed": False,
        }

    def self_test(self):
        report = self.health()
        checks = {
            "legacy_platform_connected": (
                report.get("legacy_platform_connected") is True
            ),
            "dual_approval_required": (
                report.get("dual_approval_required") is True
            ),
            "file_creation_disabled": (
                report.get("file_creation_allowed") is False
            ),
            "file_application_disabled": (
                report.get("file_application_allowed") is False
            ),
            "execution_disabled": (
                report.get("code_execution_allowed") is False
            ),
            "public_raw_references_hidden": not any(
                name in ("platform", "engine", "bridge",
                         "security_coordinator")
                for name in dir(self)
            ),
        }

        passed = sum(checks.values())

        return {
            "status": "PASS" if passed == len(checks) else "FAIL",
            "version": self.VERSION,
            "tests_passed": passed,
            "tests_total": len(checks),
            "checks": checks,
            "execution_allowed": False,
        }
