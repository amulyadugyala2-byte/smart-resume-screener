
from pathlib import Path

from modules.resume_parser import extract_resume_text
from modules.skill_extractor import extract_skills
from modules.job_analyzer import analyze_job_description
from modules.matching_engine import calculate_skill_match
from modules.nlp_processor import calculate_text_similarity
from modules.experience_analyzer import analyze_experience
from modules.project_analyzer import analyze_projects
from modules.ranking_engine import calculate_final_score


def screen_multiple_resumes(resume_paths, job_description):
    """
    Screen multiple resumes against one job description.

    Returns:
        A dictionary containing ranked candidates,
        failed candidates, and job requirements.
    """

    if not resume_paths:
        raise ValueError("Please upload at least one resume.")

    if not job_description or not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    # Analyze the job description only once.
    required_skills = analyze_job_description(job_description)

    if not required_skills:
        raise ValueError(
            "No recognizable skills found in the job description."
        )

    candidate_results = []
    failed_candidates = []

    for resume_path in resume_paths:

        file_path = Path(resume_path)
        candidate_name = file_path.stem

        try:
            # 1. Extract resume text
            resume_text = extract_resume_text(str(file_path))

            if not resume_text.strip():
                raise ValueError("No readable text found in resume.")

            # 2. Extract candidate skills
            candidate_skills = extract_skills(resume_text)

            # 3. Calculate skill match
            skill_result = calculate_skill_match(
                candidate_skills,
                required_skills
            )

            skill_score = skill_result["match_percentage"]

            # 4. Calculate TF-IDF similarity
            text_score = calculate_text_similarity(
                resume_text,
                job_description
            )

            # 5. Analyze experience
            experience_result = analyze_experience(
                resume_text,
                job_description
            )

            experience_score = (
                experience_result["experience_relevance"]
                if experience_result["evidence_available"]
                else None
            )

            # 6. Analyze projects
            project_result = analyze_projects(
                resume_text,
                job_description
            )

            project_score = (
                project_result["project_relevance"]
                if project_result["evidence_available"]
                else None
            )

            # 7. Calculate evidence-aware ranking
            ranking_result = calculate_final_score(
                skill_score=skill_score,
                text_score=text_score,
                experience_score=experience_score,
                project_score=project_score
            )

            candidate_results.append({
                "candidate_name": candidate_name,
                "resume_file": file_path.name,
                "final_score": ranking_result["final_score"],
                "evidence_coverage": ranking_result["evidence_coverage"],
                "skill_match": skill_score,
                "text_similarity": text_score,
                "experience_relevance": experience_score,
                "project_relevance": project_score,
                "experience_years": (
                    experience_result["total_experience_years"]
                ),
                "matched_skills": skill_result["matched_skills"],
                "missing_skills": skill_result["missing_skills"],
                "candidate_skills": candidate_skills,
                "category_results": skill_result["category_results"],
                "experience_details": experience_result,
                "project_details": project_result,
                "excluded_components": ranking_result[
                    "excluded_components"
                ]
            })

        except Exception as error:
            failed_candidates.append({
                "candidate_name": candidate_name,
                "resume_file": file_path.name,
                "error": str(error)
            })

    # Highest score first.
    candidate_results.sort(
        key=lambda candidate: candidate["final_score"],
        reverse=True
    )

    # Assign ranks after sorting.
    for rank, candidate in enumerate(candidate_results, start=1):
        candidate["rank"] = rank

    return {
        "total_resumes": len(resume_paths),
        "successful_screenings": len(candidate_results),
        "failed_screenings": len(failed_candidates),
        "required_skills": required_skills,
        "ranked_candidates": candidate_results,
        "failed_candidates": failed_candidates
    }
