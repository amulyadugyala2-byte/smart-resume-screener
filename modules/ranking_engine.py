
def calculate_final_score(
    skill_score,
    text_score,
    experience_score,
    project_score
):
    """
    Calculate weighted candidate ranking score.
    All component scores must be between 0 and 100.
    """

    scores = {
        "skill_match": skill_score,
        "text_similarity": text_score,
        "experience_relevance": experience_score,
        "project_relevance": project_score
    }

    for name, score in scores.items():
        if not isinstance(score, (int, float)) or not 0 <= score <= 100:
            raise ValueError(
                f"{name} must be a number between 0 and 100."
            )

    weights = {
        "skill_match": 0.40,
        "text_similarity": 0.30,
        "experience_relevance": 0.20,
        "project_relevance": 0.10
    }

    contributions = {
        name: round(score * weights[name], 2)
        for name, score in scores.items()
    }

    final_score = round(sum(contributions.values()), 2)

    return {
        "final_score": final_score,
        "component_scores": scores,
        "weighted_contributions": contributions
    }
