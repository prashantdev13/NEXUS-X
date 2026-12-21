import platform
from pathlib import Path

def get_device_inventory(project_root=None):
    result = {
        "platform": platform.system(),
        "platform_release": platform.release(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_cores": None,
        "memory_total_gb": None,
        "memory_available_gb": None,
        "status": "PARTIAL"
    }
    try:
        import psutil
        memory = psutil.virtual_memory()
        result["cpu_cores"] = psutil.cpu_count(logical=True)
        result["memory_total_gb"] = round(memory.total / (1024 ** 3), 2)
        result["memory_available_gb"] = round(memory.available / (1024 ** 3), 2)
        result["status"] = "OK"
    except ImportError:
        result["note"] = "Install psutil only if approved; basic inventory remains available."
    if project_root:
        path = Path(project_root)
        if path.exists():
            result["project_drive"] = str(path.resolve().anchor)
    return result
