import json
from pathlib import Path
from datetime import datetime


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CONFIG_FILE = PROJECT_ROOT / "17_CONFIG" / "nexus.json"
HARDWARE_FILE = PROJECT_ROOT / "15_SYSTEM_INTELLIGENCE" / "hardware_report.json"


def load_json(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    with file_path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


class NexusBrain:

    def __init__(self):
        self.config = load_json(CONFIG_FILE)
        self.hardware = load_json(HARDWARE_FILE)

    def get_status(self):
        system = self.config.get("system", {})
        memory = self.hardware.get("memory", {})
        recommendations = self.hardware.get("recommendations", {})

        return {
            "name": system.get("name", "NEXUS X"),
            "version": system.get("version", "Unknown"),
            "status": "ONLINE",
            "timestamp": datetime.now().astimezone().isoformat(),
            "hardware": {
                "ram_total_gb": memory.get("total_gb"),
                "ram_available_gb": memory.get("available_gb"),
                "low_resource_mode": recommendations.get(
                    "low_resource_mode", True
                )
            },
            "runtime": self.config.get("runtime", {}),
            "active_modules": [
                "CENTRAL_BRAIN",
                "SYSTEM_INTELLIGENCE"
            ]
        }

    def start(self):
        print("\n========== NEXUS X CENTRAL BRAIN ==========\n")

        report = self.get_status()

        print(json.dumps(report, indent=4))

        print("\n========== BRAIN INITIALIZATION COMPLETE ==========\n")


def main():
    try:
        brain = NexusBrain()
        brain.start()

    except (FileNotFoundError, json.JSONDecodeError, OSError) as error:
        print(f"\nNEXUS BRAIN ERROR: {error}")


if __name__ == "__main__":
    main()
