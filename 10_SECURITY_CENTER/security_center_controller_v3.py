from security_center_integration_v2 import SecurityCenterIntegrationV2

class SecurityCenterControllerV3:

    def __init__(self):
        self.integration = SecurityCenterIntegrationV2()

    def get_status(self):
        result = self.integration.check_modules()

        return {
            "system": "NEXUS X SECURITY CENTER",
            "version": "3.0",
            "status": "READY" if result["available"] == result["total"] else "PARTIAL",
            "total_modules": result["total"],
            "available_modules": result["available"],
            "module_details": result["modules"]
        }

    def display_status(self):
        status = self.get_status()

        print("=" * 48)
        print("       NEXUS X SECURITY CENTER V3")
        print("=" * 48)
        print("Status:", status["status"])
        print("Available:", status["available_modules"])
        print("Total:", status["total_modules"])


if __name__ == "__main__":
    SecurityCenterControllerV3().display_status()
