import json
from datetime import datetime, timezone


class ConversationEngine:
    def __init__(self):
        self.system_name = "NEXUS X"
        self.version = "1.0"
        self.session_started = datetime.now(timezone.utc).isoformat()
        self.history = []

    def process(self, user_input):
        message = user_input.strip()

        if not message:
            return "Please enter a message."

        lowered = message.casefold()

        if lowered in ("hello", "hi", "hey", "namaste"):
            response = "Hello! Main NEXUS X hoon. Main aapki kya help kar sakta hoon?"

        elif "your name" in lowered or "tumhara naam" in lowered:
            response = "Mera naam NEXUS X hai."

        elif "status" in lowered:
            response = "NEXUS X Conversation Engine ONLINE hai."

        elif lowered in ("help", "madad"):
            response = "Aap hello, status, help ya exit type kar sakte hain."

        else:
            response = "Maine aapka message receive kiya hai. Advanced AI model integration abhi development mein hai."

        self.history.append({
            "user": message,
            "assistant": response,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        return response

    def run(self):
        print("=" * 45)
        print("       NEXUS X CONVERSATION ENGINE")
        print("=" * 45)
        print("Version:", self.version)
        print("Type 'help' for commands. Type 'exit' to quit.")

        while True:
            user_input = input("\nYou: ").strip()

            if user_input.casefold() == "exit":
                print("NEXUS: Session ended. Goodbye!")
                break

            print("NEXUS:", self.process(user_input))


if __name__ == "__main__":
    engine = ConversationEngine()
    engine.run()
