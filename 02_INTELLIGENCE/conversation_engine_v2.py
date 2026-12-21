import re
from datetime import datetime, timezone


class ConversationEngine:
    def __init__(self):
        self.system_name = "NEXUS X"
        self.version = "2.0"
        self.session_started = datetime.now(timezone.utc).isoformat()
        self.history = []

    def process(self, user_input):
        message = user_input.strip()

        if not message:
            return "Please enter a message."

        lowered = re.sub(r"\s+", " ", message.casefold()).strip()
        words = set(re.findall(r"\w+", lowered))

        if words.intersection({"hello", "hi", "hey", "namaste", "namaskar"}):
            response = "Namaste! Main NEXUS X hoon. Bataiye, main aapki kya help kar sakta hoon?"

        elif any(term in lowered for term in (
            "tumhara naam", "aapka naam", "your name", "who are you",
            "tum kaun ho", "aap kaun ho"
        )):
            response = "Mera naam NEXUS X hai. Main aapka personal AI system hoon."

        elif any(term in lowered for term in (
            "status", "system status", "system ki sthiti"
        )):
            response = "NEXUS X Conversation Engine V2 ONLINE hai."

        elif words.intersection({"help", "madad", "commands"}):
            response = (
                "Main greetings, name, status aur help commands samajh sakta hoon. "
                "Advanced AI model integration abhi development mein hai."
            )

        elif any(term in lowered for term in (
            "kaise ho", "how are you", "aap kaise hain"
        )):
            response = "Main bilkul ready hoon! Aapki help ke liye taiyar hoon."

        else:
            response = (
                "Maine aapka message receive kiya hai. "
                "Is sawaal ka jawab dene ke liye advanced AI integration abhi baaki hai."
            )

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
