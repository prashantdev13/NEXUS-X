from importlib import import_module

class SecurityCenterIntegration:

    MODULES = [
        "security_center_v1",
        "security_policy_v1",
        "permission_manager_v1",
        "safe_path_guard_v1",
        "input_validator_v1",
        "action_risk_classifier_v1",
        "safe_command_policy_v1",
        "security_config_v1",
        "security_event_monitor_v1",
        "security_dashboard_v1",
        "security_approval_manager_v1",
        "file_integrity_monitor_v1",
        "security_incident_handler_v1",
        "security_access_controller_v1",
        "security_backup_verifier_v1",
        "security_permission_logger_v1",
        "security_backup_inventory_v1",
        "security_file_access_monitor_v1",
        "security_configuration_validator_v1",
        "security_report_generator_v1"
    ]

    def check_modules(self):
        results = {}

        for module_name in self.MODULES:
            try:
                import_module("." + module_name, package=__package__)
                results[module_name] = "AVAILABLE"
            except Exception as error:
                results[module_name] = "ERROR: " + str(error)

        return {
            "total": len(results),
            "available": sum(
                status == "AVAILABLE" for status in results.values()
            ),
            "modules": results
        }
