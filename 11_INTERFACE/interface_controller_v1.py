from pathlib import Path

class InterfaceController:
    def __init__(self, project_root=None):
        self.project_root = Path(project_root or Path(__file__).resolve().parents[1])

    def get_status(self):
        return {
            "system": "NEXUS X",
            "interface": "CLI",
            "status": "READY",
            "project_folder_exists": self.project_root.is_dir()
        }
