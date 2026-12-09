
def generate_explanation(matching_result, ranking_result):

    component_names = {
        "skill_match": "Required Skill Match",
        "text_similarity": "Resume Text Similarity",
        "experience_relevance": "Experience Relevance",
        "project_relevance": "Project Relevance"
    }

    component_analysis = {}

    for key, score in ranking_result["component_scores"].items():

        component_analysis[key] = {
            "name": component_names[key],
            "score": score,
            "weighted_contribution":
                ranking_result["weighted_contributions"][key],
            "normalized_contribution":
                ranking_result["normalized_contributions"][key]
        }

    return {
        "final_score": ranking_result["final_score"],
        "evidence_coverage": ranking_result["evidence_coverage"],
        "excluded_components": ranking_result["excluded_components"],
        "matched_skills": matching_result["matched_skills"],
        "missing_skills": matching_result["missing_skills"],
        "component_analysis": component_analysis
    }


def display_explanation(explanation):

    print("\n========== CANDIDATE EXPLANATION ==========")

    print("Final Score:", explanation["final_score"], "%")

    print(
        "Evidence Coverage:",
        explanation["evidence_coverage"], "%"
    )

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
            "Original Weighted Contribution:",
            component["weighted_contribution"]
        )
        print(
            "Normalized Contribution:",
            component["normalized_contribution"]
        )

    print("\nExcluded Components:")
    for component in explanation["excluded_components"]:
        print(" -", component)
