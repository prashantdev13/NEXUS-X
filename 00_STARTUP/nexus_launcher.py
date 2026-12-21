import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CONFIG = ROOT / "17_CONFIG" / "nexus.json"
HARDWARE = ROOT / "15_SYSTEM_INTELLIGENCE" / "hardware_report.json"
HEALTH = ROOT / "15_SYSTEM_INTELLIGENCE" / "health_report.json"
BRAIN = ROOT / "01_CENTRAL_BRAIN" / "brain_controller_v2.py"


def main():
    print("=" * 45)
    print("          NEXUS X STARTUP LAUNCHER")
    print("=" * 45)

    required_files = [CONFIG, HARDWARE, HEALTH, BRAIN]

    missing = [file for file in required_files if not file.is_file()]

    if missing:
        print("\n[WARNING] Required files are missing:")
        for file in missing:
            print(f" - {file.relative_to(ROOT)}")
        print("\nPlease generate the missing reports first.")
        return 1

    try:
        with CONFIG.open("r", encoding="utf-8") as file:
            settings = json.load(file)

        system_name = settings.get("system", {}).get("name", "NEXUS X")
        version = settings.get("system", {}).get("version", "Unknown")

        print(f"\nSystem: {system_name}")
        print(f"Version: {version}")
        print("\n[OK] Configuration loaded")
        print("[OK] Hardware report found")
        print("[OK] Health report found")
        print("\n[STARTING] Central Brain V2...\n")

        result = subprocess.run(
            [sys.executable, str(BRAIN)],
            cwd=ROOT,
            check=False
        )

        print("\n" + "=" * 45)
        print(f"NEXUS X launcher finished. Exit code: {result.returncode}")
        return result.returncode

    except (OSError, json.JSONDecodeError) as error:
        print(f"\n[ERROR] {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
