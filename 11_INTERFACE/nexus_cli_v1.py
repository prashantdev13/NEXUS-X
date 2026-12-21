COMMANDS = {
    "help": "Show available commands",
    "status": "Show interface status",
    "exit": "Exit the CLI"
}

def process_command(command):
    if not isinstance(command, str):
        return {"status": "INVALID", "message": "Command must be text"}
    value = command.strip().lower()
    if value == "help":
        return {"status": "OK", "commands": COMMANDS}
    if value == "status":
        return {"status": "OK", "system": "NEXUS X", "interface": "READY"}
    if value == "exit":
        return {"status": "EXIT"}
    return {"status": "UNKNOWN_COMMAND", "message": "Type help for commands"}
