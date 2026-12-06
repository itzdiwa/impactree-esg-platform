
from pathlib import Path

from extraction.pdf_extractor import extract_pdf
from extraction.docx_extractor import extract_docx
from extraction.excel_extractor import extract_excel
from extraction.text_normalizer import normalize_document_text


def process_document(file_path: str) -> dict:
    """
    Automatically identify the document type,
    extract content and normalize extracted text.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    extension = path.suffix.lower()

    extractors = {
        ".pdf": extract_pdf,
        ".docx": extract_docx,
        ".xlsx": extract_excel,
        ".xlsm": extract_excel
    }

    if extension not in extractors:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    result = extractors[extension](str(path))

    original_text = result["full_text"]

    normalization = normalize_document_text(
        original_text
    )

    return {
        "filename": result["filename"],
        "file_type": result["file_type"],
        "total_characters": len(original_text),
        "original_text": original_text,
        "normalized_text": normalization["normalized_text"],
        "normalization_metadata": {
            "original_characters": normalization[
                "original_characters"
            ],
            "normalized_characters": normalization[
                "normalized_characters"
            ],
            "status": normalization["status"]
        },
        "extraction_data": result,
        "status": result["status"]
    }
