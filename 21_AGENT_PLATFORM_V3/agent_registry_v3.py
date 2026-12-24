class AgentRegistryV3:
    VERSION = "3.0.0"

    def __init__(self):
        self.agents = {
            "PLANNER": "CONNECTED",
            "RESEARCHER": "FOUNDATION_ONLY",
            "DEVELOPER": "OLLAMA_OPTIONAL",
            "REVIEWER": "CONNECTED",
            "TESTER": "CONNECTED",
            "MEMORY": "RUNTIME_V7",
            "APPROVAL": "HUMAN_CONTROLLED"
        }

    def health(self):
        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "agents": dict(self.agents),
            "execution_allowed": False
        }
