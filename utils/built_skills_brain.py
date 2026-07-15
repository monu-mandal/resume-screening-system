import pandas as pd
import json

OCCUPATION_FILE = "data/occupation_data.txt"
SOFTWARE_SKILLS_FILE = "data/Software Skills.txt"
KNOWLEDGE_FILE = "data/Knowledge.txt"
OUTPUT_FILE = "data/skills_brain.json"
MAX_OCCUPATIONS = 250
KNOWLEDGE_IMPORTANCE_THRESHOLD = 3.5


def build_brain():
    occ_df = pd.read_csv(OCCUPATION_FILE, sep="\t")
    occ_df = occ_df.head(MAX_OCCUPATIONS)

    software_df = pd.read_csv(SOFTWARE_SKILLS_FILE, sep="\t")
    knowledge_df = pd.read_csv(KNOWLEDGE_FILE, sep="\t")
    knowledge_df = knowledge_df[
        (knowledge_df["Scale ID"] == "IM") &
        (knowledge_df["Data Value"] >= KNOWLEDGE_IMPORTANCE_THRESHOLD)
    ]

    brain = {}
    all_skills = set()

    for _, row in occ_df.iterrows():
        soc_code = row["O*NET-SOC Code"]
        title = row["Title"]

        skills_for_job = set()

        matching_software = software_df[software_df["O*NET-SOC Code"] == soc_code]
        for example in matching_software["Workplace Example"]:
            skills_for_job.add(str(example).lower())

        matching_knowledge = knowledge_df[knowledge_df["O*NET-SOC Code"] == soc_code]
        for element_name in matching_knowledge["Element Name"]:
            skills_for_job.add(str(element_name).lower())

        brain[title] = sorted(skills_for_job)
        all_skills.update(skills_for_job)

    output = {"occupations": brain, "all_skills": sorted(all_skills)}
    with open(OUTPUT_FILE, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Built brain: {len(brain)} occupations, {len(all_skills)} unique skills")


if __name__ == "__main__":
    build_brain()