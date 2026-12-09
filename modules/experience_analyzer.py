
import re
from datetime import date
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12
}

DATE_PATTERN = re.compile(
    r"\b("
    + "|".join(sorted(MONTHS, key=len, reverse=True))
    + r")\.?\s+(\d{4})\b",
    re.IGNORECASE
)

DATE_RANGE_PATTERN = re.compile(
    r"(" + DATE_PATTERN.pattern + r")"
    r"\s*(?:-|–|—|to)\s*"
    r"("
    + DATE_PATTERN.pattern
    + r"|present|current|now)"
    ,
    re.IGNORECASE
)

EXPERIENCE_HEADINGS = {
    "work history",
    "work experience",
    "professional experience",
    "employment history",
    "employment experience"
}

STOP_HEADINGS = {
    "education",
    "certifications",
    "skills",
    "technical skills",
    "projects",
    "personal projects",
    "languages",
    "awards",
    "references"
}



def extract_experience_section(text):
    lines = text.splitlines()
    collecting = False
    section_lines = []

    for line in lines:
        # Normalize PDF whitespace, including non-breaking spaces.
        cleaned = " ".join(
            line.replace("\u00a0", " ").split()
        ).lower().strip(":")

        if cleaned in EXPERIENCE_HEADINGS:
            collecting = True
            continue

        if collecting and cleaned in STOP_HEADINGS:
            break

        if collecting and line.strip():
            section_lines.append(
                line.replace("\u00a0", " ").strip()
            )

    return "\n".join(section_lines)


def parse_date(value):
    """Convert a month-year date into a year-month number."""

    value = value.strip().lower()

    if value in {"present", "current", "now"}:
        today = date.today()
        return today.year * 12 + today.month

    match = DATE_PATTERN.search(value)

    if not match:
        return None

    month_name = match.group(1).lower()
    year = int(match.group(2))

    return year * 12 + MONTHS[month_name]


def extract_employment_periods(experience_text):
    """Extract employment periods from experience text."""

    periods = []

    for match in DATE_RANGE_PATTERN.finditer(experience_text):

        start = parse_date(match.group(1))
        end = parse_date(match.group(4))

        if start is None or end is None:
            continue

        if end < start:
            continue

        periods.append((start, end))

    return periods


def calculate_total_experience(periods):
    """Calculate non-overlapping experience in years."""

    if not periods:
        return 0.0

    periods = sorted(periods)

    merged = []
    current_start, current_end = periods[0]

    for start, end in periods[1:]:

        if start <= current_end:
            current_end = max(current_end, end)

        else:
            merged.append((current_start, current_end))
            current_start, current_end = start, end

    merged.append((current_start, current_end))

    total_months = sum(
        end - start
        for start, end in merged
    )

    return round(total_months / 12, 2)


def calculate_experience_relevance(
    experience_text,
    job_description
):
    """Estimate lexical relevance of employment history."""

    if not experience_text.strip() or not job_description.strip():
        return 0.0

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:
        matrix = vectorizer.fit_transform([
            experience_text,
            job_description
        ])

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(float(similarity * 100), 2)

    except ValueError:
        return 0.0


def analyze_experience(resume_text, job_description):
    """Run the complete experience analysis."""

    experience_text = extract_experience_section(
        resume_text
    )

    periods = extract_employment_periods(
        experience_text
    )

    total_years = calculate_total_experience(
        periods
    )

    relevance = calculate_experience_relevance(
        experience_text,
        job_description
    )

    return {
        "experience_text": experience_text,
        "employment_periods_found": len(periods),
        "employment_periods": periods,
        "total_experience_years": total_years,
        "experience_relevance": relevance,
        "evidence_available": bool(experience_text.strip())
    }
