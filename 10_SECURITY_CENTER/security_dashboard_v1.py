from pathlib import Path

class SecurityDashboard:

    def __init__(self):
        self.security_folder = Path(__file__).resolve().parent

    def get_report(self):
        files = [
            "security_center_v1.py",
            "security_policy_v1.py",
            "security_audit_logger_v1.py",
            "permission_manager_v1.py",
            "safe_path_guard_v1.py",
            "input_validator_v1.py",
            "action_risk_classifier_v1.py",
            "safe_command_policy_v1.py",
            "security_config_v1.py",
            "security_event_monitor_v1.py"
        ]

        return {
            "module": "NEXUS SECURITY CENTER",
            "total_components": len(files),
            "existing_components": [
                name for name in files
                if (self.security_folder / name).is_file()
            ],
            "missing_components": [
                name for name in files
                if not (self.security_folder / name).is_file()
            ]
        }

    def display(self):
        report = self.get_report()

        print("\n========== SECURITY DASHBOARD ==========")
        print("Module:", report["module"])
        print("Total components:", report["total_components"])
        print("Existing:", len(report["existing_components"]))

        for name in report["existing_components"]:
            print("[FOUND]", name)

        for name in report["missing_components"]:
            print("[MISSING]", name)

        print("========================================\n")


if __name__ == "__main__":
    SecurityDashboard().display()
