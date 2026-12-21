
import sys
from pathlib import Path

class CoreCapabilityIntegration:

    def __init__(self, project_root=None):
        self.root = Path(project_root or Path(__file__).resolve().parents[1]).resolve()

        folders = [
            "04_SKILL_CENTER",
            "05_DEVICE_CONTROL",
            "06_MULTIMODAL",
            "08_KNOWLEDGE_LAB",
            "11_INTERFACE",
        ]

        for folder in folders:
            path = str(self.root / folder)
            if path not in sys.path:
                sys.path.insert(0, path)

        from skill_manager_v1 import SkillManager
        from device_inventory_v1 import get_device_inventory
        from multimodal_input_manager_v1 import classify_media
        from media_metadata_reader_v1 import read_media_metadata
        from knowledge_search_v1 import search_index
        from nexus_cli_v1 import process_command
        from interface_controller_v1 import InterfaceController

        self.skill_manager = SkillManager()
        self.get_device_inventory = get_device_inventory
        self.classify_media = classify_media
        self.read_media_metadata = read_media_metadata
        self.search_index = search_index
        self.process_command = process_command
        self.interface = InterfaceController(self.root)

    def get_status(self):
        return {
            "integration": "READY",
            "skills": "CONNECTED",
            "device_inventory": "CONNECTED",
            "multimodal": "CONNECTED",
            "knowledge_search": "CONNECTED",
            "cli": "CONNECTED",
            "interface": "CONNECTED",
        }

    def list_skills(self):
        return self.skill_manager.list_skills()

    def run_skill(self, name):
        return self.skill_manager.run_skill(name)

    def scan_devices(self):
        return self.get_device_inventory(self.root)

    def classify_file(self, file_path):
        return self.classify_media(file_path)

    def read_media(self, file_path):
        return self.read_media_metadata(file_path)

    def search_knowledge(self, index, query, limit=10):
        return self.search_index(index, query, limit)

    def command(self, command):
        return self.process_command(command)

    def interface_status(self):
        return self.interface.get_status()
