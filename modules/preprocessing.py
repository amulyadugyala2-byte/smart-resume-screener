
import re
import unicodedata


def normalize_text(text):
    """Normalize extracted resume text."""
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Remove common bullet symbols
    text = re.sub(r"[•●▪◦]", " ", text)

    # Normalize line breaks
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove excessive spaces while preserving line breaks
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_text(text):
    """Create a normalized lowercase version for NLP."""
    text = normalize_text(text)

    # Convert to lowercase
    text = text.lower()

    # Remove special characters but preserve useful punctuation
    text = re.sub(r"[^a-z0-9@.+#/\-\s]", " ", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def tokenize_text(text):
    """Extract word and technical-skill tokens."""
    text = clean_text(text)

    return re.findall(
        r"[a-zA-Z0-9]+(?:[.+#/-][a-zA-Z0-9]+)*",
        text
    )
