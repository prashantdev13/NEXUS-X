import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent.parent

CONFIG = ROOT / "17_CONFIG" / "nexus.json"
HARDWARE = ROOT / "15_SYSTEM_INTELLIGENCE" / "hardware_report.json"
HEALTH = ROOT / "15_SYSTEM_INTELLIGENCE" / "health_report.json"


def read_json(path):
    if not path.is_file():
        raise FileNotFoundError(f"Missing file: {path}")

    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


class NexusBrain:

    def __init__(self):
        self.config = read_json(CONFIG)
        self.hardware = read_json(HARDWARE)
        self.health = read_json(HEALTH)

    def get_status(self):
        memory = self.hardware.get("memory", {})
        health = self.health

        return {
            "name": self.config["system"]["name"],
            "version": self.config["system"]["version"],
            "brain_status": "ONLINE",
            "system_health": health.get("system_status", "UNKNOWN"),
            "timestamp": datetime.now().astimezone().isoformat(),
            "hardware": {
                "ram_total_gb": memory.get("total_gb"),
                "ram_available_gb": memory.get("available_gb"),
                "gpu": self.hardware.get("gpu", [])
            },
            "performance": {
                "cpu_usage_percent": health.get("cpu", {}).get("usage_percent"),
                "ram_usage_percent": health.get("memory", {}).get("usage_percent"),
                "disk_usage_percent": health.get("disk", {}).get("usage_percent"),
                "disk_free_gb": health.get("disk", {}).get("free_gb")
            },
            "warnings": health.get("warnings", []),
            "runtime": self.config.get("runtime", {}),
            "active_modules": [
                "CENTRAL_BRAIN",
                "SYSTEM_INTELLIGENCE",
                "HEALTH_MONITOR"
            ]
        }

    def start(self):
        report = self.get_status()

        print("\n========== NEXUS X CENTRAL BRAIN V2 ==========\n")
        print(json.dumps(report, indent=4))
        print("\n========== INITIALIZATION COMPLETE ==========\n")


def main():
    try:
        NexusBrain().start()
    except (FileNotFoundError, json.JSONDecodeError, KeyError, OSError) as error:
        print(f"\nNEXUS BRAIN ERROR: {error}")


if __name__ == "__main__":
    main()
