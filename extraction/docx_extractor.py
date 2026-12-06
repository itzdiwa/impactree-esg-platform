
from docx import Document
from pathlib import Path


def extract_docx(file_path: str) -> dict:
    """
    Extract paragraphs and tables from a DOCX document.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"DOCX not found: {file_path}")

    if path.suffix.lower() != ".docx":
        raise ValueError("Unsupported file format. Expected DOCX.")

    try:
        document = Document(path)

        paragraphs = []
        tables = []
        full_text = []

        # Extract paragraphs
        for index, paragraph in enumerate(document.paragraphs, start=1):

            text = paragraph.text.strip()

            if text:
                paragraphs.append({
                    "paragraph_number": index,
                    "text": text,
                    "style": paragraph.style.name
                })

                full_text.append(text)

        # Extract tables
        for table_index, table in enumerate(document.tables, start=1):

            table_data = []

            for row in table.rows:
                row_data = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                table_data.append(row_data)

                full_text.append(" | ".join(row_data))

            tables.append({
                "table_number": table_index,
                "rows": table_data,
                "row_count": len(table.rows)
            })

        return {
            "filename": path.name,
            "file_type": "DOCX",
            "total_paragraphs": len(paragraphs),
            "total_tables": len(tables),
            "total_characters": sum(
                len(text) for text in full_text
            ),
            "full_text": "\n\n".join(full_text),
            "paragraphs": paragraphs,
            "tables": tables,
            "status": "success"
        }

    except Exception as error:
        raise RuntimeError(
            f"DOCX extraction failed: {error}"
        ) from error
