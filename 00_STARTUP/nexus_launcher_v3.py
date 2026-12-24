from pathlib import Path
import json
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CENTRAL_BRAIN = PROJECT_ROOT / "01_CENTRAL_BRAIN"

if not CENTRAL_BRAIN.is_dir():
    raise SystemExit("CENTRAL_BRAIN folder missing. Startup blocked.")

sys.path.insert(0, str(CENTRAL_BRAIN))

from master_integration_controller_v2 import MasterIntegrationControllerV2

def main():
    controller = MasterIntegrationControllerV2()
    report = controller.get_system_status()

    report["launcher"] = "NEXUS X READ-ONLY LAUNCHER V3"
    report["launcher_mode"] = "READ_ONLY"
    report["file_creation_allowed"] = False
    report["code_execution_allowed"] = False

    print(json.dumps(report, indent=4, ensure_ascii=False))

    return 0 if report["modules_ready_for_review"] == report["modules_total"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
