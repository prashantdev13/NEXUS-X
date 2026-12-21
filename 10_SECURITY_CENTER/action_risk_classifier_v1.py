class ActionRiskClassifier:

    SAFE_ACTIONS = {
        "read_project_file",
        "search_memory",
        "show_status"
    }

    SENSITIVE_ACTIONS = {
        "save_memory",
        "modify_project_file",
        "run_command"
    }

    BLOCKED_ACTIONS = {
        "delete_system_file",
        "format_drive",
        "modify_registry"
    }

    def classify(self, action):
        if not isinstance(action, str) or not action.strip():
            return {"risk": "UNKNOWN", "allowed": False}

        action = action.strip().casefold()

        if action in self.BLOCKED_ACTIONS:
            return {"risk": "BLOCKED", "allowed": False}

        if action in self.SENSITIVE_ACTIONS:
            return {
                "risk": "SENSITIVE",
                "allowed": False,
                "reason": "Explicit approval required"
            }

        if action in self.SAFE_ACTIONS:
            return {"risk": "LOW", "allowed": True}

        return {
            "risk": "UNKNOWN",
            "allowed": False,
            "reason": "Unrecognized action"
        }
