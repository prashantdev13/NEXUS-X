import json
import platform
import shutil
import sys
from pathlib import Path

import psutil

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def detect_hardware():
    memory = psutil.virtual_memory()
    disk = shutil.disk_usage(PROJECT_ROOT)

    total_ram = round(memory.total / (1024 ** 3), 2)

    return {
        "system": {
            "operating_system": platform.system(),
            "version": platform.version(),
            "architecture": platform.machine(),
            "python_version": sys.version.split()[0]
        },
        "cpu": {
            "name": platform.processor() or "Unknown",
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "usage_percent": psutil.cpu_percent(interval=1)
        },
        "memory": {
            "total_gb": total_ram,
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "used_percent": memory.percent
        },
        "gpu": [
            "Not queried in safe V2 mode"
        ],
        "storage": {
            "project_drive": str(PROJECT_ROOT.anchor),
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2)
        },
        "recommendations": {
            "low_resource_mode": total_ram < 16,
            "max_active_models": 1 if total_ram < 16 else 2
        }
    }

if __name__ == "__main__":
    print(json.dumps(detect_hardware(), indent=4))
