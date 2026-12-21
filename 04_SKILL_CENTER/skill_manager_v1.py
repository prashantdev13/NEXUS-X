from skill_registry_v1 import get_skills, get_skill

class SkillManager:
    def list_skills(self):
        return get_skills()

    def validate_skill(self, name):
        skill = get_skill(name)
        if skill is None:
            return {"status": "DENIED", "reason": "Unknown skill"}
        return {"status": "APPROVED_FOR_SIMULATION", "skill": name, "details": skill}

    def run_skill(self, name):
        result = self.validate_skill(name)
        if result["status"] != "APPROVED_FOR_SIMULATION":
            return result
        return {
            "status": "SAFE_STUB",
            "message": "Skill registered; no external action was executed.",
            "skill": name
        }
