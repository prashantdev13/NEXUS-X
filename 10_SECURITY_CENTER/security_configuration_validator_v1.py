class SecurityConfigurationValidator:

    REQUIRED_SETTINGS = {
        "require_approval_for_sensitive_actions": True,
        "allow_unrestricted_shell": False,
        "automatic_deletion": False,
        "system_modification": False,
        "external_file_access": False,
        "command_execution": False
    }

    def validate(self, config):
        if not isinstance(config, dict):
            return {
                "status": "INVALID_CONFIG",
                "missing": list(self.REQUIRED_SETTINGS)
            }

        errors = []

        for key, expected in self.REQUIRED_SETTINGS.items():
            if key not in config:
                errors.append(key)
            elif config[key] is not expected:
                errors.append(key)

        return {
            "status": "VALID" if not errors else "SECURITY_CHECK_FAILED",
            "errors": errors
        }
