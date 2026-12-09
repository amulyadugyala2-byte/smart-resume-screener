

from pathlib import Path
import pymupdf
from docx import Document


def extract_text_from_pdf(file_path):
    """Extract text from a PDF resume."""
    text = []

    try:
        pdf = pymupdf.open(file_path)

        for page in pdf:
            text.append(page.get_text())

        pdf.close()
        return "\n".join(text).strip()

    except Exception as e:
        raise RuntimeError(f"PDF extraction failed: {e}")


def extract_text_from_docx(file_path):
    """Extract text from a DOCX resume."""
    try:
        document = Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Also extract text from tables
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text)

        return "\n".join(paragraphs).strip()

    except Exception as e:
        raise RuntimeError(f"DOCX extraction failed: {e}")


def extract_resume_text(file_path):
    """Identify the file type and extract resume text."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(path)

    elif extension == ".docx":
        return extract_text_from_docx(path)

    else:
        raise ValueError(
            "Unsupported file format. Please upload PDF or DOCX."
        )
