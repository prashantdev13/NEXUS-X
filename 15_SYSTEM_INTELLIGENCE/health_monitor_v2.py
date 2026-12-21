import json
import shutil
from datetime import datetime
from pathlib import Path

import psutil

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_ROOT / "15_SYSTEM_INTELLIGENCE"

def check_system_health():
    memory = psutil.virtual_memory()
    disk = shutil.disk_usage(PROJECT_ROOT)
    cpu_usage = psutil.cpu_percent(interval=1)

    disk_percent = round(disk.used / disk.total * 100, 2)
    warnings = []

    if memory.percent >= 90:
        warnings.append("Critical RAM usage")
    elif memory.percent >= 80:
        warnings.append("High RAM usage")

    if cpu_usage >= 90:
        warnings.append("Critical CPU usage")
    elif cpu_usage >= 80:
        warnings.append("High CPU usage")

    if disk_percent >= 95:
        warnings.append("Critical disk usage")
    elif disk_percent >= 90:
        warnings.append("Low disk space")

    if memory.percent >= 90 or cpu_usage >= 90 or disk_percent >= 95:
        status = "CRITICAL"
    elif warnings:
        status = "WARNING"
    else:
        status = "HEALTHY"

    return {
        "timestamp": datetime.now().astimezone().isoformat(),
        "system_status": status,
        "cpu": {"usage_percent": cpu_usage},
        "memory": {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "usage_percent": memory.percent
        },
        "disk": {
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "usage_percent": disk_percent
        },
        "warnings": warnings
    }

def main():
    report = check_system_health()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = REPORT_DIR / f"health_report_v2_{timestamp}.json"

    try:
        with report_file.open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print(json.dumps(report, indent=4))
        print("\nNew report saved:", report_file.name)

    except FileExistsError:
        print("[SAFE STOP] Report already exists. Nothing overwritten.")
        return 1
    except OSError as error:
        print("[ERROR] Report could not be saved:", error)
        return 1

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
