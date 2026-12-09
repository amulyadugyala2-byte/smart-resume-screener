
import gradio as gr

from modules.resume_parser import extract_resume_text
from modules.preprocessing import normalize_text
from modules.skill_extractor import extract_skills
from modules.job_analyzer import analyze_job_description
from modules.matching_engine import calculate_skill_match
from modules.nlp_processor import calculate_text_similarity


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
        required_skills = analyze_job_description(
            job_description
        )

        if not required_skills:
            raise ValueError(
                "No recognizable skills found in the job description. "
                "Please provide more specific requirements."
            )

        # 4. Calculate skill match
        matching_result = calculate_skill_match(
            candidate_skills,
            required_skills
        )

        # 5. Calculate text similarity
        text_similarity = calculate_text_similarity(
            resume_text,
            job_description
        )

        # 6. Generate report
        report = f"""
# Candidate Analysis Report

## Preliminary Matching Results

**Skill Match:** {matching_result['match_percentage']}%

**TF-IDF Text Similarity:** {text_similarity}%

## Matched Skills

"""

        if matching_result["matched_skills"]:
            report += "\n".join(
                f"- {skill}"
                for skill in matching_result["matched_skills"]
            )
        else:
            report += "No matching skills identified."

        report += "\n\n## Missing Required Skills\n\n"

        if matching_result["missing_skills"]:
            report += "\n".join(
                f"- {skill}"
                for skill in matching_result["missing_skills"]
            )
        else:
            report += "No missing skills identified."

        report += "\n\n## Category-wise Analysis\n"

        for category, details in matching_result[
            "category_results"
        ].items():

            report += (
                f"\n### {category}\n"
                f"- Match: {details['score']}%\n"
                f"- Matched: {', '.join(details['matched']) or 'None'}\n"
                f"- Missing: {', '.join(details['missing']) or 'None'}\n"
            )

        # Structured output for further analysis
        details = {
            "skill_match_percentage":
                matching_result["match_percentage"],

            "tfidf_similarity_percentage":
                text_similarity,

            "matched_skills":
                matching_result["matched_skills"],

            "missing_skills":
                matching_result["missing_skills"],

            "candidate_skills":
                candidate_skills,

            "job_requirements":
                required_skills,

            "category_analysis":
                matching_result["category_results"],

            "assessment_status":
                "Preliminary assessment",

            "limitations": [
                "TF-IDF measures lexical similarity, not deep semantic understanding.",
                "Experience relevance has not yet been implemented.",
                "Project relevance has not yet been implemented.",
                "Missing resume keywords do not prove missing capabilities."
            ]
        }

        return report, details

    except Exception as e:
        return f"### Analysis Error\n\n{str(e)}", {}


# Gradio interface
with gr.Blocks(
    theme=gr.themes.Soft(),
    title="Smart Resume Screener"
) as demo:

    gr.Markdown(
        """
        # Smart Resume Screener

        ### AI-powered Resume Analysis and Explainable Matching

        Upload a resume and enter a job description
        to analyze candidate-job compatibility.
        """
    )

    with gr.Row():

        with gr.Column():

            resume_file = gr.File(
                label="Upload Resume",
                file_types=[".pdf", ".docx"],
                type="filepath"
            )

            job_description = gr.Textbox(
                label="Job Description",
                placeholder="Paste the complete job description here...",
                lines=12
            )

            analyze_button = gr.Button(
                "Analyze Resume",
                variant="primary"
            )

        with gr.Column():

            report_output = gr.Markdown(
                label="Analysis Report"
            )

            details_output = gr.JSON(
                label="Detailed Analysis Data"
            )

    analyze_button.click(
        fn=analyze_candidate,
        inputs=[
            resume_file,
            job_description
        ],
        outputs=[
            report_output,
            details_output
        ]
    )

    gr.Markdown(
        """
        ---
        **Note:** This application provides preliminary decision-support
        information. It should not be used as an automatic hiring decision.
        """
    )


if __name__ == "__main__":
    demo.launch()
