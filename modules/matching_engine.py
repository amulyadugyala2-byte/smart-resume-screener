
def calculate_skill_match(candidate_skills, required_skills):
    """
    Compare candidate skills with job requirements.

    Returns:
        Matching percentage
        Matched skills
        Missing skills
        Category-wise results
    """

    candidate_set = {
        skill.lower()
        for skills in candidate_skills.values()
        for skill in skills
    }

    required_set = {
        skill.lower()
        for skills in required_skills.values()
        for skill in skills
    }

    if not required_set:
        raise ValueError("No required skills found in job description.")

    matched = candidate_set.intersection(required_set)
    missing = required_set - candidate_set

    score = (len(matched) / len(required_set)) * 100

    category_results = {}

    for category, skills in required_skills.items():

        category_required = set(skills)

        category_matched = [
            skill for skill in skills
            if skill.lower() in candidate_set
        ]

        category_missing = [
            skill for skill in skills
            if skill.lower() not in candidate_set
        ]

        category_score = (
            len(category_matched) / len(category_required) * 100
            if category_required else 0
        )

        category_results[category] = {
            "matched": category_matched,
            "missing": category_missing,
            "score": round(category_score, 2)
        }

    return {
        "match_percentage": round(score, 2),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "total_required_skills": len(required_set),
        "total_matched_skills": len(matched),
        "category_results": category_results
    }
