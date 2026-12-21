from pathlib import Path

class NexusSecurityCenter:
    def __init__(self):
        self.project_root = Path(__file__).resolve().parent.parent
        self.approval_required = True
        self.unrestricted_shell = False

    def get_status(self):
        return {
            "security_center": "ONLINE",
            "approval_required": self.approval_required,
            "unrestricted_shell": self.unrestricted_shell,
            "project_boundary": str(self.project_root),
            "automatic_deletion": False,
            "system_modification": False
        }

    def display_status(self):
        print("\n========== NEXUS SECURITY CENTER ==========")

        for key, value in self.get_status().items():
            print(f"{key}: {value}")

        print("===========================================\n")


if __name__ == "__main__":
    NexusSecurityCenter().display_status()
