class SafeDeviceController:
    ALLOWED_SIMULATIONS = {"scan_devices", "refresh_inventory", "show_device_status"}

    def simulate_action(self, action):
        if action not in self.ALLOWED_SIMULATIONS:
            return {"status": "DENIED", "reason": "Action is not on simulation allowlist"}
        return {
            "status": "SIMULATED_ONLY",
            "action": action,
            "message": "No device, driver, setting, or operating-system change was made."
        }
