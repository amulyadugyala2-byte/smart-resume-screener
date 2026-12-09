
import plotly.express as px
from pathlib import Path
from modules.batch_screening import screen_multiple_resumes
import pandas as pd
import gradio as gr

from modules.resume_parser import extract_resume_text
from modules.preprocessing import normalize_text
from modules.skill_extractor import extract_skills
from modules.job_analyzer import analyze_job_description
from modules.matching_engine import calculate_skill_match
from modules.nlp_processor import calculate_text_similarity
from modules.experience_analyzer import analyze_experience
from modules.project_analyzer import analyze_projects
from modules.ranking_engine import calculate_final_score
from modules.explainability import generate_explanation


def analyze_candidate(resume_file, job_description):

    try:
        if resume_file is None:
            raise ValueError("Please upload a resume.")

        if not job_description or not job_description.strip():
            raise ValueError("Please enter a job description.")

        # 1. Extract resume text
        resume_text = extract_resume_text(resume_file)
        resume_text = normalize_text(resume_text)

        if not resume_text:
            raise ValueError("No readable text found in the resume.")

        # 2. Extract candidate skills
        candidate_skills = extract_skills(resume_text)

        # 3. Analyze job requirements
        required_skills = analyze_job_description(job_description)

        if not required_skills:
            raise ValueError(
                "No recognizable skills found in the job description."
            )

        # 4. Skill matching
        matching_result = calculate_skill_match(
            candidate_skills,
            required_skills
        )

        # 5. Text similarity
        text_similarity = calculate_text_similarity(
            resume_text,
            job_description
        )

        # 6. Experience analysis
        experience_result = analyze_experience(
            resume_text,
            job_description
        )

        experience_score = (
            experience_result["experience_relevance"]
            if experience_result["evidence_available"]
            else None
        )

        # 7. Project analysis
        project_result = analyze_projects(
            resume_text,
            job_description
        )

        project_score = (
            project_result["project_relevance"]
            if project_result["evidence_available"]
            else None
        )

        # 8. Evidence-aware ranking
        ranking_result = calculate_final_score(
            skill_score=matching_result["match_percentage"],
            text_score=text_similarity,
            experience_score=experience_score,
            project_score=project_score
        )

        # 9. Explainability
        explanation = generate_explanation(
            matching_result,
            ranking_result
        )

        # 10. Build report
        report = f"""
# Candidate Analysis Report

## Overall Ranking

# {ranking_result['final_score']}%

**Evidence coverage:** {ranking_result['evidence_coverage']}%

This is a preliminary, evidence-based matching score.
It is not an automatic hiring recommendation.

## Matching Results

- Skill match: {matching_result['match_percentage']}%
- TF-IDF similarity: {text_similarity}%

## Matched Skills
"""

        report += (
            "\n".join(
                f"- {skill}"
                for skill in matching_result["matched_skills"]
            )
            if matching_result["matched_skills"]
            else "No matched skills identified."
        )

        report += "\n\n## Missing Required Skills\n"

        report += (
            "\n".join(
                f"- {skill}"
                for skill in matching_result["missing_skills"]
            )
            if matching_result["missing_skills"]
            else "No missing skills identified."
        )

        report += "\n\n## Experience Analysis\n"

        report += (
            f"- Total detected experience: "
            f"{experience_result['total_experience_years']} years\n"
            f"- Employment periods found: "
            f"{experience_result['employment_periods_found']}\n"
            f"- Experience relevance: "
            f"{experience_score if experience_score is not None else 'Unavailable'}"
        )

        report += "\n\n## Project Analysis\n"

        if project_result["evidence_available"]:
            report += (
                f"- Projects detected: {project_result['project_count']}\n"
                f"- Project relevance: {project_score}%\n"
                f"- Projects: {', '.join(project_result['projects'])}"
            )
        else:
            report += (
                "No project section found. "
                "Project relevance is excluded from the score."
            )

        report += "\n\n## Score Contributions\n"

        for key, value in ranking_result[
            "normalized_contributions"
        ].items():

            report += (
                f"\n- {key.replace('_', ' ').title()}: "
                f"{value}% of final score"
            )

        if ranking_result["excluded_components"]:
            report += "\n\n## Unavailable Evidence\n"

            for component in ranking_result["excluded_components"]:
                report += (
                    f"\n- {component.replace('_', ' ').title()}"
                )

        report += "\n\n## Category-wise Skill Analysis\n"

        for category, details in matching_result[
            "category_results"
        ].items():

            report += (
                f"\n### {category}\n"
                f"- Match: {details['score']}%\n"
                f"- Matched: {', '.join(details['matched']) or 'None'}\n"
                f"- Missing: {', '.join(details['missing']) or 'None'}\n"
            )

        report += (
            "\n\n*Note: Missing resume evidence does not prove "
            "that a candidate lacks the corresponding capability.*"
        )

        # Structured results
        details = {
            "candidate_skills": candidate_skills,
            "job_requirements": required_skills,
            "matching_analysis": matching_result,
            "experience_analysis": experience_result,
            "project_analysis": project_result,
            "ranking_analysis": ranking_result,
            "explainability": explanation
        }

        return report, details

    except Exception as e:
        return f"### Analysis Error\n\n{str(e)}", {}


def run_batch_screening(files, job_description):

    if not files:
        raise gr.Error("Please upload at least one resume.")

    if not job_description or not job_description.strip():
        raise gr.Error("Please enter a job description.")

    # Gradio filepath mode returns file paths as strings.
    resume_paths = [str(file) for file in files]

    results = screen_multiple_resumes(
        resume_paths,
        job_description
    )

    columns = [
        "Rank",
        "Candidate",
        "Final Score (%)",
        "Evidence Coverage (%)",
        "Skill Match (%)",
        "Text Similarity (%)",
        "Experience (Years)",
        "Project Relevance (%)"
    ]

    rows = []

    for candidate in results["ranked_candidates"]:
        rows.append({
            "Rank": candidate["rank"],
            "Candidate": candidate["candidate_name"],
            "Final Score (%)": candidate["final_score"],
            "Evidence Coverage (%)": candidate["evidence_coverage"],
            "Skill Match (%)": candidate["skill_match"],
            "Text Similarity (%)": candidate["text_similarity"],
            "Experience (Years)": candidate["experience_years"],
            "Project Relevance (%)": candidate["project_relevance"]
        })

    dataframe = pd.DataFrame(rows, columns=columns)

    # Candidate ranking chart
    score_chart = px.bar(
        dataframe,
        x="Candidate",
        y="Final Score (%)",
        title="Candidate Ranking",
        text="Final Score (%)",
        color="Final Score (%)",
        color_continuous_scale="Viridis"
    )

    score_chart.update_layout(
        yaxis_title="Final Score (%)",
        xaxis_title="Candidate",
        yaxis_range=[0, 100]
    )

    # Evidence coverage chart
    coverage_chart = px.bar(
        dataframe,
        x="Candidate",
        y="Evidence Coverage (%)",
        title="Evidence Coverage by Candidate",
        text="Evidence Coverage (%)",
        color="Evidence Coverage (%)",
        color_continuous_scale="Blues"
    )

    coverage_chart.update_layout(
        yaxis_title="Evidence Coverage (%)",
        xaxis_title="Candidate",
        yaxis_range=[0, 100]
    )

    summary = (
        "## Screening Summary\n\n"
        f"- Total resumes: {results['total_resumes']}\n"
        f"- Successfully screened: {results['successful_screenings']}\n"
        f"- Failed: {results['failed_screenings']}\n\n"
        "Rankings are preliminary decision-support scores, "
        "not hiring recommendations."
    )

    if results["failed_candidates"]:
        summary += "\n\n### Failed Resumes\n"

        for item in results["failed_candidates"]:
            summary += (
                f"\n- **{item['resume_file']}**: {item['error']}"
            )

    # Export ranked results.
    export_path = Path("outputs")
    export_path.mkdir(exist_ok=True)

    csv_file = export_path / "batch_screening_results.csv"
    dataframe.to_csv(csv_file, index=False)

    return (summary, dataframe, results, str(csv_file),score_chart, coverage_chart)



# Gradio interface
with gr.Blocks(
    title="Smart Resume Screener"
) as demo:

    gr.Markdown(
        """
        # Smart Resume Screener

        ### AI-Powered Resume Analysis and Explainable Ranking

        An intelligent decision-support system for
        analyzing resumes against job requirements.
        """
    )

    with gr.Tabs():

        # ==========================================
        # TAB 1: SINGLE RESUME SCREENING
        # ==========================================

        with gr.Tab("Single Resume Screening"):

            gr.Markdown("## Analyze an Individual Candidate")

            with gr.Row():

                with gr.Column():

                    resume_file = gr.File(
                        label="Upload Resume",
                        file_types=[".pdf", ".docx"],
                        type="filepath"
                    )

                    job_description = gr.Textbox(
                        label="Job Description",
                        placeholder="Paste the complete job description...",
                        lines=12
                    )

                    analyze_button = gr.Button(
                        "Analyze Resume",
                        variant="primary"
                    )

                with gr.Column():

                    report_output = gr.Markdown(
                        label="Candidate Analysis"
                    )

                    with gr.Accordion(
                        "Detailed Analysis Data",
                        open=False
                    ):
                        details_output = gr.JSON()

            analyze_button.click(
                fn=analyze_candidate,
                inputs=[resume_file, job_description],
                outputs=[report_output, details_output]
            )

        # ==========================================
        # TAB 2: MULTI-RESUME SCREENING
        # ==========================================

        with gr.Tab("Multi-Resume Screening"):

            gr.Markdown(
                """
                ## Compare Multiple Candidates

                Upload multiple resumes and screen them
                against the same job description.
                """
            )

            batch_job_description = gr.Textbox(
                label="Job Description",
                placeholder="Enter the job description...",
                lines=10
            )

            batch_resume_files = gr.File(
                label="Upload Multiple Resumes",
                file_types=[".pdf", ".docx"],
                file_count="multiple",
                type="filepath"
            )

            batch_button = gr.Button(
                "Screen All Candidates",
                variant="primary"
            )

            batch_summary = gr.Markdown(
                label="Screening Summary"
            )

            gr.Markdown("### Candidate Ranking")

            candidate_table = gr.Dataframe(
                headers=[
                    "Rank",
                    "Candidate",
                    "Final Score (%)",
                    "Evidence Coverage (%)",
                    "Skill Match (%)",
                    "Text Similarity (%)",
                    "Experience (Years)",
                    "Project Relevance (%)"
                ],
                interactive=False,
                wrap=True
            )

            with gr.Row():
                ranking_chart = gr.Plot(
                    label="Candidate Ranking"
                )

                evidence_chart = gr.Plot(
                    label="Evidence Coverage"
                )

            with gr.Accordion(
                "Detailed Candidate Results",
                open=False
            ):
                batch_details = gr.JSON()

            batch_csv = gr.File(
                label="Download Candidate Ranking CSV"
            )

            batch_button.click(
                fn=run_batch_screening,
                inputs=[
                    batch_resume_files,
                    batch_job_description
                ],
                outputs=[
                    batch_summary,
                    candidate_table,
                    batch_details,
                    batch_csv,
                    ranking_chart,
                    evidence_chart
                ]
            )

    gr.Markdown(
        """
        ---
        **Disclaimer:** This application provides preliminary
        decision-support information. It does not make
        automated hiring decisions.
        """
    )


if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft())
