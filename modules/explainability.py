
def generate_explanation(
    matching_result,
    ranking_result
):
    """
    Generate a transparent candidate ranking explanation.
    """

    explanation = {
        "final_score": ranking_result["final_score"],

        "matched_skills": matching_result["matched_skills"],

        "missing_skills": matching_result["missing_skills"],

        "component_analysis": {}
    }

    component_names = {
        "skill_match": "Required Skill Match",
        "text_similarity": "Resume Text Similarity",
        "experience_relevance": "Experience Relevance",
        "project_relevance": "Project Relevance"
    }

    for key, score in ranking_result["component_scores"].items():

        contribution = ranking_result[
            "weighted_contributions"
        ][key]

        explanation["component_analysis"][key] = {
            "name": component_names[key],
            "score": score,
            "weighted_contribution": contribution
        }

    return explanation


def display_explanation(explanation):

    print("\n========== CANDIDATE EXPLANATION ==========")

    print("\nFinal Score:",
          explanation["final_score"], "%")

    print("\nMatched Skills:")

    for skill in explanation["matched_skills"]:
        print(" +", skill)

    print("\nMissing Skills:")

    for skill in explanation["missing_skills"]:
        print(" -", skill)

    print("\nScore Breakdown:")

    for component in explanation["component_analysis"].values():

        print("\n", component["name"])
        print("Score:", component["score"], "%")
        print(
            "Weighted Contribution:",
            component["weighted_contribution"]
        )
