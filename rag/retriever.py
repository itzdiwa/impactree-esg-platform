import hashlib
from pathlib import Path

from extraction.document_processor import process_document
from rag.chunking import chunk_text
from rag.vector_store import index_chunks, search_chunks


# Separate collection for source-aware evidence.
COLLECTION_NAME = "esg_documents_lineage"


def build_source_segments(document: dict) -> list[dict]:
    """
    Convert extracted document structures into source-aware segments.

    PDF:
        One segment per page.

    DOCX:
        One segment per paragraph and one per table data row.
        Each table row includes its header as context.

    EXCEL:
        One segment per data row.
        Each data row includes its worksheet header.
    """

    extraction_data = document.get("extraction_data", {})
    file_type = document.get("file_type", "").upper()

    segments = []

    # -----------------------------------------------------
    # PDF: One source segment per page
    # -----------------------------------------------------

    if file_type == "PDF":

        for page in extraction_data.get("pages", []):

            text = page.get("text", "").strip()

            if not text:
                continue

            page_number = page.get("page_number")

            segments.append({
                "text": f"Page: {page_number}\n{text}",
                "metadata": {
                    "page_number": page_number,
                    "extraction_method": page.get(
                        "extraction_method", "unknown"
                    ),
                    "source_location": f"Page {page_number}",
                },
            })

    # -----------------------------------------------------
    # DOCX: Paragraphs and individual table rows
    # -----------------------------------------------------

    elif file_type == "DOCX":

        # Paragraph-level segments.
        for paragraph in extraction_data.get("paragraphs", []):

            text = paragraph.get("text", "").strip()

            if not text:
                continue

            paragraph_number = paragraph.get("paragraph_number")

            segments.append({
                "text": (
                    f"Paragraph {paragraph_number}: {text}"
                ),
                "metadata": {
                    "paragraph_number": paragraph_number,
                    "source_location": (
                        f"Paragraph {paragraph_number}"
                    ),
                },
            })

        # Table rows become independent segments.
        for table in extraction_data.get("tables", []):

            table_number = table.get("table_number")
            rows = table.get("rows", [])

            if not rows:
                continue

            # First row is used as the header.
            header_text = " | ".join(
                str(value).strip() for value in rows[0]
            )

            # Remaining rows become individual evidence segments.
            for row_number, row in enumerate(rows[1:], start=2):

                row_text = " | ".join(
                    str(value).strip() for value in row
                )

                if not row_text.strip():
                    continue

                segment_text = (
                    f"Table: {table_number}\n"
                    f"Header: {header_text}\n"
                    f"Row {row_number}: {row_text}"
                )

                segments.append({
                    "text": segment_text,
                    "metadata": {
                        "table_number": table_number,
                        "row_number": row_number,
                        "source_location": (
                            f"Table {table_number}, Row {row_number}"
                        ),
                    },
                })

    # -----------------------------------------------------
    # EXCEL: Individual worksheet data rows
    # -----------------------------------------------------

    elif file_type == "EXCEL":

        for sheet in extraction_data.get("sheets", []):

            sheet_name = sheet.get(
                "sheet_name", "Unknown sheet"
            )

            rows = sheet.get("rows", [])

            if not rows:
                continue

            # First non-empty row is used as the header.
            header_row = rows[0]

            header_values = header_row.get("values", [])

            header_text = " | ".join(
                str(value).strip() for value in header_values
            )

            header_row_number = header_row.get("row_number")

            # Every remaining row becomes an independent chunk.
            for row in rows[1:]:

                row_number = row.get("row_number")
                values = row.get("values", [])

                row_text = " | ".join(
                    str(value).strip() for value in values
                )

                if not row_text.strip():
                    continue

                # IMPORTANT:
                # Keep the FY header in a Row-labelled line.
                # This maintains compatibility with qa_engine.py.
                segment_text = (
                    f"Sheet: {sheet_name} | "
                    f"Row {header_row_number}: {header_text}\n"
                    f"Sheet: {sheet_name} | "
                    f"Row {row_number}: {row_text}"
                )

                segments.append({
                    "text": segment_text,
                    "metadata": {
                        "sheet_name": sheet_name,
                        "row_number": row_number,
                        "source_location": (
                            f"Sheet {sheet_name}, Row {row_number}"
                        ),
                    },
                })

    return segments


def attach_chunk_location(chunk: dict) -> dict:
    """
    Preserve exact source-location metadata on every chunk.
    """

    metadata = chunk["metadata"]

    # Excel and DOCX table rows.
    if metadata.get("row_number") is not None:

        row_number = metadata["row_number"]

        if metadata.get("table_number") is not None:

            metadata["source_location"] = (
                f'Table {metadata["table_number"]}, '
                f'Row {row_number}'
            )

        elif metadata.get("sheet_name") is not None:

            metadata["source_location"] = (
                f'Sheet {metadata["sheet_name"]}, '
                f'Row {row_number}'
            )

    # PDF page reference.
    elif metadata.get("page_number") is not None:

        metadata["source_location"] = (
            f'Page {metadata["page_number"]}'
        )

    # DOCX paragraph reference.
    elif metadata.get("paragraph_number") is not None:

        metadata["source_location"] = (
            f'Paragraph {metadata["paragraph_number"]}'
        )

    return chunk


def index_document(
    file_path: str,
    collection_name: str = COLLECTION_NAME,
) -> dict:
    """
    Extract, create source-aware chunks, embed and index one document.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    # Generate a stable identity from the actual document content.
    file_hash = hashlib.sha256(path.read_bytes()).hexdigest()

    # 1. Extract the document.
    document = process_document(str(path))

    if document.get("status") != "success":
        return {
            "status": "extraction_failed",
            "filename": path.name,
            "indexed_count": 0,
        }

    # 2. Create source-aware segments.
    segments = build_source_segments(document)

    if not segments:
        return {
            "status": "no_text",
            "filename": path.name,
            "indexed_count": 0,
        }

    # 3. Create chunks while preserving source metadata.
    chunks = []

    for segment in segments:

        metadata = {
            "filename": path.name,
            "file_type": document.get(
                "file_type", path.suffix.upper()
            ),
            "source_path": str(path),
            **segment["metadata"],
        }

        segment_chunks = chunk_text(
            segment["text"],
            metadata=metadata,
            chunk_size=900,
            overlap=150,
        )

        for chunk in segment_chunks:

            # Unique IDs across the entire document.
            chunk["chunk_id"] = f"chunk_{len(chunks)}"

            attach_chunk_location(chunk)

            chunks.append(chunk)

    if not chunks:
        return {
            "status": "no_chunks",
            "filename": path.name,
            "indexed_count": 0,
        }

    # 4. Index chunks in ChromaDB.
    result = index_chunks(
        chunks,
        document_id=file_hash,
        collection_name=collection_name,
    )

    result["filename"] = path.name
    result["total_chunks"] = len(chunks)
    result["collection_name"] = collection_name

    return result


def retrieve_evidence(
    question: str,
    top_k: int = 5,
    collection_name: str = COLLECTION_NAME,
) -> list[dict]:
    """
    Retrieve relevant evidence chunks with source locations.
    """

    return search_chunks(
        query=question,
        top_k=top_k,
        collection_name=collection_name,
    )
