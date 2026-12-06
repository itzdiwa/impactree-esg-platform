
import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Clean common formatting artifacts while preserving
    the original meaning and numeric values.

    This function performs conservative normalization.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text:
        return ""

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Remove zero-width characters
    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")

    # Normalize non-breaking spaces
    text = text.replace("\u00a0", " ")

    # Join line-wrapped words while preserving the hyphen
    text = re.sub(
        r"(?<=[A-Za-z])-\s*\n\s*(?=[A-Za-z])",
        "-",
        text
    )

    # Remove unnecessary spaces before punctuation
    text = re.sub(r"\s+([,.;:!?%])", r"\1", text)

    # Normalize repeated spaces without removing paragraph breaks
    text = re.sub(r"[ \t]+", " ", text)

    # Normalize excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def normalize_document_text(text: str) -> dict:
    """
    Return both original and normalized text
    for evidence traceability.
    """

    cleaned_text = normalize_text(text)

    return {
        "original_text": text,
        "normalized_text": cleaned_text,
        "original_characters": len(text),
        "normalized_characters": len(cleaned_text),
        "status": "success"
    }
