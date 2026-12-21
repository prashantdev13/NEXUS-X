class SecurityEventMonitor:

    def __init__(self):
        self.events = []

    def inspect(self, event_type, details=""):
        if not isinstance(event_type, str) or not event_type.strip():
            return {
                "detected": False,
                "reason": "Invalid event"
            }

        event = {
            "type": event_type.strip(),
            "details": str(details),
            "status": "RECORDED"
        }

        self.events.append(event)

        return {
            "detected": True,
            "event": event
        }

    def get_events(self):
        return list(self.events)
