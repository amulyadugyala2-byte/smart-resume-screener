
import re

from modules.skill_extractor import extract_skills
from modules.nlp_processor import calculate_text_similarity


PROJECT_HEADINGS = {
    "projects",
    "academic projects",
    "personal projects",
    "technical projects",
    "project experience"
}

STOP_HEADINGS = {
    "education",
    "certifications",
    "skills",
    "technical skills",
    "work history",
    "work experience",
    "professional experience",
    "employment history",
    "languages",
    "awards",
    "references"
}



def extract_project_section(text):
    lines = text.splitlines()
    collecting = False
    project_lines = []

    for line in lines:
        cleaned = " ".join(
            line.replace("\u00a0", " ").split()
        ).lower().strip(":")

        if cleaned in PROJECT_HEADINGS:
            collecting = True
            continue

        if collecting and cleaned in STOP_HEADINGS:
            break

        if collecting and line.strip():
            project_lines.append(
                line.replace("\u00a0", " ").strip()
            )

    return "\n".join(project_lines)


def extract_project_entries(project_text):
    """
    Split project section into entries using common
    bullet points and numbered headings.
    """

    if not project_text.strip():
        return []

    lines = project_text.splitlines()
    projects = []
    current_project = []

    for line in lines:

        stripped = line.strip()

        if not stripped:
            continue

        is_new_project = bool(
            re.match(r"^(?:[-*•]|\d+[.)])\s+", stripped)
        )

        if is_new_project:

            if current_project:
                projects.append(" ".join(current_project))

            current_project = [
                re.sub(r"^(?:[-*•]|\d+[.)])\s+", "", stripped)
            ]

        else:
            current_project.append(stripped)

    if current_project:
        projects.append(" ".join(current_project))

    return projects


def analyze_projects(resume_text, job_description):
    """Analyze projects and their relevance to a job."""

    project_section = extract_project_section(resume_text)

    if not project_section:
        return {
            "evidence_available": False,
            "project_count": 0,
            "projects": [],
            "detected_skills": {},
            "project_relevance": None,
            "message": "No project section found in resume."
        }

    projects = extract_project_entries(project_section)

    detected_skills = extract_skills(project_section)

    relevance = calculate_text_similarity(
        project_section,
        job_description
    )

    return {
        "evidence_available": True,
        "project_count": len(projects),
        "projects": projects,
        "detected_skills": detected_skills,
        "project_relevance": relevance,
        "message": "Project analysis completed."
    }
