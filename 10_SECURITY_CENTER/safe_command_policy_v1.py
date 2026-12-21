class SafeCommandPolicy:

    BLOCKED_COMMANDS = {
        "format",
        "diskpart",
        "reg",
        "bcdedit",
        "shutdown",
        "Remove-Item",
        "rmdir",
        "del",
        "erase"
    }

    def check(self, command):
        if not isinstance(command, str) or not command.strip():
            return {
                "allowed": False,
                "reason": "Empty or invalid command"
            }

        first_word = command.strip().split()[0].casefold()

        blocked = {item.casefold() for item in self.BLOCKED_COMMANDS}

        if first_word in blocked:
            return {
                "allowed": False,
                "reason": "Restricted command"
            }

        return {
            "allowed": False,
            "reason": "Command execution is disabled in this version"
        }
