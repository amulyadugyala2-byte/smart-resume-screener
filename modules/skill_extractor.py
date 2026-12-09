
import re
from modules.skill_knowledge_base import SKILL_KNOWLEDGE_BASE


def extract_skills(text):
    """
    Identify skills using the predefined skill knowledge base.
    Returns detected skills grouped by category.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    searchable_text = text.lower()
    extracted_skills = {}

    for category, skills in SKILL_KNOWLEDGE_BASE.items():

        matched_skills = []

        for canonical_name, aliases in skills.items():

            terms = [canonical_name.lower()] + aliases

            for term in terms:
                pattern = (
                    r"(?<![a-z0-9])"
                    + re.escape(term)
                    + r"(?![a-z0-9])"
                )

                if re.search(pattern, searchable_text):
                    matched_skills.append(canonical_name)
                    break

        if matched_skills:
            extracted_skills[category] = sorted(set(matched_skills))

    return extracted_skills


def get_all_skills(extracted_skills):
    """Return a flat list of all detected skills."""

    return sorted({
        skill
        for skills in extracted_skills.values()
        for skill in skills
    })
