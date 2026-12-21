SKILLS = {
    "show_status": {"risk": "LOW", "description": "Show NEXUS status"},
    "list_skills": {"risk": "LOW", "description": "List registered skills"},
    "help": {"risk": "LOW", "description": "Show available commands"},
}

def get_skills():
    return dict(SKILLS)

def get_skill(name):
    return SKILLS.get(name)
