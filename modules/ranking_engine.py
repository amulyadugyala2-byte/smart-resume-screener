
def calculate_final_score(
    skill_score,
    text_score,
    experience_score=None,
    project_score=None
):
    """
    Calculate an evidence-aware weighted candidate score.

    Unavailable components are excluded and the remaining
    weights are normalized. Evidence coverage is reported.
    """

    weights = {
        "skill_match": 0.40,
        "text_similarity": 0.30,
        "experience_relevance": 0.20,
        "project_relevance": 0.10
    }

    scores = {
        "skill_match": skill_score,
        "text_similarity": text_score,
        "experience_relevance": experience_score,
        "project_relevance": project_score
    }

    available_scores = {}

    for name, score in scores.items():

        if score is None:
            continue

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError(
                f"{name} must be between 0 and 100 or None."
            )

        available_scores[name] = float(score)

    available_weight = sum(
        weights[name] for name in available_scores
    )

    if available_weight == 0:
        raise ValueError("No valid scoring evidence is available.")

    raw_contributions = {
        name: round(score * weights[name], 2)
        for name, score in available_scores.items()
    }

    normalized_contributions = {
        name: round(
            contribution / available_weight, 2
        )
        for name, contribution in raw_contributions.items()
    }

    final_score = round(
        sum(raw_contributions.values()) / available_weight,
        2
    )

    return {
        "final_score": final_score,
        "component_scores": available_scores,
        "weighted_contributions": raw_contributions,
        "normalized_contributions": normalized_contributions,
        "evidence_coverage": round(available_weight * 100, 2),
        "excluded_components": [
            name for name, score in scores.items()
            if score is None
        ]
    }
