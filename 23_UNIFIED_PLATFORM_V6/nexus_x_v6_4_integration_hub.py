from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

for folder in (
    "22_AGENT_PLATFORM_V5",
    "22_AGENT_PLATFORM_V4",
    "14_MODEL_CENTER",
):
    path = str(ROOT / folder)
    if path not in sys.path:
        sys.path.insert(0, path)

V6_DIR = str(Path(__file__).resolve().parent)
if V6_DIR not in sys.path:
    sys.path.insert(0, V6_DIR)

from nexus_x_v6_3_1_integration_hub import (
    NexusXUnifiedPlatformV63,
)


class NexusXUnifiedPlatformV64(NexusXUnifiedPlatformV63):
    """
    V6.4 runtime integration layer.

    Research remains preparation-only until a real provider
    is connected. Ollama health is checked only on request.

    File application and code execution remain disabled.
    """

    VERSION = "6.4.0"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False

    def check_ai_runtime(self):
        if self.connector is None:
            return {
                "status": "NOT_CONNECTED",
                "runtime_checked": False,
                "execution_allowed": False,
            }

        try:
            result = self.connector.check_status()

            if not isinstance(result, dict):
                return {
                    "status": "INVALID_RESPONSE",
                    "runtime_checked": True,
                    "execution_allowed": False,
                }

            return {
                **result,
                "runtime_checked": True,
                "execution_allowed": False,
            }

        except Exception as exc:
            return {
                "status": "ERROR",
                "error_type": type(exc).__name__,
                "runtime_checked": True,
                "execution_allowed": False,
            }

    def health(self, check_ai=False):
        base = super().health(check_ai=False)

        ai_health = {"status": "NOT_CHECKED"}
        if check_ai:
            ai_health = self.check_ai_runtime()

        research_health = base.get(
            "research", {"status": "NOT_CONNECTED"}
        )

        research_connected = (
            research_health.get("status")
            in ("ONLINE", "READY", "CONNECTED")
            and research_health.get("live_research") is True
            and research_health.get("network_access") is True
        )

        ai_connected = ai_health.get("status") == "ONLINE"

        ready = (
            base.get("secure_facade", {}).get("status") == "READY"
            and base.get("memory", {}).get("status") == "ONLINE"
            and research_connected
            and ai_connected
            and not base.get("initialization_errors")
        )

        return {
            **base,
            "version": self.VERSION,
            "status": "READY" if ready else "PARTIAL",
            "research": {
                **research_health,
                "live_research": research_connected,
                "provider_verified": research_connected,
            },
            "ai": ai_health,
            "runtime_policy": {
                "ai_runtime_check_requested": check_ai,
                "code_generation_execution": False,
                "file_application_allowed": False,
                "code_execution_allowed": False,
                "dual_approval_required": True,
            },
        }

    def prepare_research(self, query):
        result = super().prepare_research(query)

        if not isinstance(result, dict):
            return {"status": "INVALID_RESEARCH_RESPONSE"}

        result["research_performed"] = False
        result["live_research"] = False
        result["provider_connected"] = False

        if result.get("status") == "REQUEST_PREPARED":
            result["status"] = "PREPARATION_ONLY"

        return result

    def self_test(self):
        base = super().self_test()

        checks = dict(base.get("checks", {}))
        checks.update({
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "file_application_disabled": (
                self.FILE_APPLICATION_ALLOWED is False
            ),
            "runtime_check_available": callable(
                getattr(self.connector, "check_status", None)
            ),
            "research_not_falsely_connected": (
                self.research_agent is None
                or self.research_agent.health().get("live_research")
                is not True
            ),
        })

        passed = sum(value is True for value in checks.values())

        return {
            "status": "PASS" if passed == len(checks) else "PARTIAL",
            "version": self.VERSION,
            "tests_passed": passed,
            "tests_total": len(checks),
            "checks": checks,
            "execution_allowed": False,
            "file_application_allowed": False,
        }


if __name__ == "__main__":
    import json

    platform = NexusXUnifiedPlatformV64()

    print("DEFAULT HEALTH")
    print(json.dumps(platform.health(), indent=2))

    print("SELF TEST")
    print(json.dumps(platform.self_test(), indent=2))
