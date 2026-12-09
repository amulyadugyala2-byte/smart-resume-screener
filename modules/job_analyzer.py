
import re
from modules.skill_knowledge_base import SKILL_KNOWLEDGE_BASE


def analyze_job_description(job_description):

    if not isinstance(job_description, str):
        raise TypeError("Job description must be a string.")

    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    text = job_description.lower()

    required_skills = {}

    for category, skills in SKILL_KNOWLEDGE_BASE.items():

        matched = []

        for skill_name, aliases in skills.items():

            terms = [skill_name.lower()] + aliases

            for term in terms:

                pattern = (
                    r"(?<![a-z0-9])"
                    + re.escape(term)
                    + r"(?![a-z0-9])"
                )

                if re.search(pattern, text):
                    matched.append(skill_name)
                    break

        if matched:
            required_skills[category] = sorted(set(matched))

    return required_skills
