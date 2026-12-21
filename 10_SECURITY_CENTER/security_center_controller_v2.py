from security_center_integration_v1 import SecurityCenterIntegration

class SecurityCenterControllerV2:

    def __init__(self):
        self.integration = SecurityCenterIntegration()

    def get_status(self):
        result = self.integration.check_modules()

        return {
            "system": "NEXUS X SECURITY CENTER",
            "version": "2.0",
            "status": "READY" if result["available"] == result["total"] else "PARTIAL",
            "total_modules": result["total"],
            "available_modules": result["available"],
            "module_details": result["modules"]
        }

    def display_status(self):
        status = self.get_status()

        print("=" * 48)
        print("       NEXUS X SECURITY CENTER V2")
        print("=" * 48)
        print("Status:", status["status"])
        print("Available:", status["available_modules"])
        print("Total:", status["total_modules"])

        for name, result in status["module_details"].items():
            print(name, ":", result)


if __name__ == "__main__":
    controller = SecurityCenterControllerV2()
    controller.display_status()
