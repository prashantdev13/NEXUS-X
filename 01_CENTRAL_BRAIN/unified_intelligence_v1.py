import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def load_module(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)

    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module: {module_name}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


conversation_module = load_module(
    "nexus_conversation_v2",
    ROOT / "02_INTELLIGENCE" / "conversation_engine_v2.py"
)

brain_module = load_module(
    "nexus_brain_v2",
    ROOT / "01_CENTRAL_BRAIN" / "brain_controller_v2.py"
)

memory_module = load_module(
    "nexus_memory_v2",
    ROOT / "03_UNIFIED_MEMORY" / "memory_engine_v2.py"
)


class NexusUnifiedIntelligence:

    def __init__(self):
        self.conversation = conversation_module.ConversationEngine()
        self.brain = brain_module.NexusBrain()

    def show_status(self):
        report = self.brain.get_status()

        print("\n========== NEXUS SYSTEM STATUS ==========")
        print("System:", report["name"])
        print("Version:", report["version"])
        print("Brain:", report["brain_status"])
        print("Health:", report["system_health"])
        print("Active modules:", ", ".join(report["active_modules"]))
        print("=========================================\n")

    def search_memory(self, query):
        results = memory_module.search_memories(query)

        if not results:
            print("NEXUS: Koi matching memory nahi mili.")
            return

        print(f"\nNEXUS: {len(results)} matching memory mili.")

        for memory in results:
            print("-", memory["category"] + ":", memory["content"])

    def run(self):
        print("=" * 50)
        print("     NEXUS X UNIFIED INTELLIGENCE V1")
        print("=" * 50)
        print("Conversation Engine: CONNECTED")
        print("Central Brain: CONNECTED")
        print("Memory Engine: CONNECTED (READ ONLY)")
        print("\nCommands:")
        print("brain status")
        print("memory search <query>")
        print("exit")

        while True:
            user_input = input("\nYou: ").strip()

            if user_input.casefold() == "exit":
                print("NEXUS: Unified session ended.")
                break

            if user_input.casefold() == "brain status":
                try:
                    self.show_status()
                except Exception as error:
                    print("NEXUS: Brain status error:", error)

            elif user_input.casefold().startswith("memory search "):
                query = user_input[len("memory search "):].strip()

                if query:
                    try:
                        self.search_memory(query)
                    except Exception as error:
                        print("NEXUS: Memory search error:", error)
                else:
                    print("NEXUS: Search query enter karein.")

            else:
                print("NEXUS:", self.conversation.process(user_input))


if __name__ == "__main__":
    try:
        NexusUnifiedIntelligence().run()
    except Exception as error:
        print("NEXUS INITIALIZATION ERROR:", error)
