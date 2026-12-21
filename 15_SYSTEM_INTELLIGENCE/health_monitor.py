import json
import shutil
from pathlib import Path

import psutil


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT_ROOT / "15_SYSTEM_INTELLIGENCE" / "health_report.json"


def check_system_health():
    memory = psutil.virtual_memory()
    disk = shutil.disk_usage(PROJECT_ROOT)
    cpu_usage = psutil.cpu_percent(interval=1)

    ram_available = round(memory.available / (1024 ** 3), 2)
    ram_total = round(memory.total / (1024 ** 3), 2)
    disk_free = round(disk.free / (1024 ** 3), 2)
    disk_percent = round((disk.used / disk.total) * 100, 2)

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
        "system_status": status,
        "cpu": {
            "usage_percent": cpu_usage
        },
        "memory": {
            "total_gb": ram_total,
            "available_gb": ram_available,
            "usage_percent": memory.percent
        },
        "disk": {
            "free_gb": disk_free,
            "usage_percent": disk_percent
        },
        "warnings": warnings
    }


def main():
    report = check_system_health()

    REPORT_FILE.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n========== NEXUS X SYSTEM HEALTH ==========\n")
    print(json.dumps(report, indent=4))
    print("\nHealth report saved successfully.")
    print("\n========== HEALTH CHECK COMPLETE ==========\n")


if __name__ == "__main__":
    main()
