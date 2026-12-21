from datetime import datetime, timezone

class SecurityIncidentHandler:

    def create_incident(self, category, description):
        if not isinstance(category, str) or not category.strip():
            return {"status": "REJECTED", "reason": "Invalid category"}

        if not isinstance(description, str) or not description.strip():
            return {"status": "REJECTED", "reason": "Invalid description"}

        return {
            "status": "OPEN",
            "category": category.strip(),
            "description": description.strip(),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "automatic_response": False,
            "requires_human_review": True
        }
