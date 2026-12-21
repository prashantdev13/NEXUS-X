import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import psutil


def get_gpu_info():
    if platform.system() != "Windows":
        return ["GPU detection currently supports Windows only."]

    try:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False
        )

        if result.returncode == 0 and result.stdout.strip():
            return [name.strip() for name in result.stdout.splitlines() if name.strip()]

    except (subprocess.TimeoutExpired, OSError):
        pass

    return ["GPU information unavailable"]


def detect_hardware():
    memory = psutil.virtual_memory()
    disk = shutil.disk_usage(Path.cwd())

    total_ram = round(memory.total / (1024 ** 3), 2)
    available_ram = round(memory.available / (1024 ** 3), 2)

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
            "available_gb": available_ram,
            "used_percent": memory.percent
        },
        "gpu": get_gpu_info(),
        "storage": {
            "drive": str(Path.cwd().anchor),
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2)
        },
        "recommendations": {
            "low_resource_mode": total_ram < 16,
            "max_active_models": 1 if total_ram < 16 else 2
        }
    }


if __name__ == "__main__":
    report = detect_hardware()
    print("\n========== NEXUS X HARDWARE REPORT ==========\n")
    print(json.dumps(report, indent=4))
    print("\n========== DETECTION COMPLETE ==========\n")
