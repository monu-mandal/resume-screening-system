import json

BRAIN_FILE = "data/skills_brain.json"


def load_brain():
    with open(BRAIN_FILE, "r") as f:
        data = json.load(f)
    return data["occupations"], set(data["all_skills"])


OCCUPATIONS, ALL_SKILLS = load_brain()