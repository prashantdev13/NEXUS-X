import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "17_CONFIG" / "nexus.json"
BRAIN = ROOT / "01_CENTRAL_BRAIN" / "brain_controller_v2.py"

def main():
    print("=" * 48)
    print("       NEXUS X SAFE STARTUP V2")
    print("=" * 48)

    if not CONFIG.is_file() or not BRAIN.is_file():
        print("[ERROR] Config or Brain file missing.")
        return 1

    try:
        with CONFIG.open("r", encoding="utf-8-sig") as file:
            settings = json.load(file)

        if not isinstance(settings, dict):
            print("[ERROR] Invalid configuration structure.")
            return 1

        system = settings.get("system", {})
        print("System:", system.get("name", "NEXUS X"))
        print("Version:", system.get("version", "Unknown"))

        for name in (
            "15_SYSTEM_INTELLIGENCE/hardware_report.json",
            "15_SYSTEM_INTELLIGENCE/health_report.json"
        ):
            report = ROOT / name
            print(
                "[AVAILABLE]" if report.is_file() else "[OPTIONAL REPORT MISSING]",
                name
            )

        answer = input("\nStart Central Brain V2? Type YES: ").strip()
        if answer != "YES":
            print("Launch cancelled. No changes made.")
            return 0

        result = subprocess.run(
            [sys.executable, str(BRAIN)],
            cwd=str(ROOT),
            check=False
        )
        print("Brain exit code:", result.returncode)
        return result.returncode

    except (OSError, json.JSONDecodeError) as error:
        print("[ERROR]", error)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
