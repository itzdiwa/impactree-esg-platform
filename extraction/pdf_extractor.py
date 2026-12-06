
import pymupdf
import pytesseract

from PIL import Image
from pathlib import Path
from io import BytesIO


def extract_pdf(file_path: str) -> dict:
    """
    Extract text from text-based and scanned PDFs.

    Text-based pages use PyMuPDF.
    Scanned pages use Tesseract OCR.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"PDF not found: {file_path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError(
            "Unsupported file format. Expected PDF."
        )

    pages = []
    full_text = []

    try:
        with pymupdf.open(path) as document:

            if document.is_encrypted:
                raise ValueError(
                    "Encrypted PDF is not supported."
                )

            for page_number, page in enumerate(
                document, start=1
            ):

                # First attempt normal text extraction
                text = page.get_text("text").strip()

                extraction_method = "text_extraction"

                # If no embedded text exists, use OCR
                if not text:

                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(2, 2),
                        alpha=False
                    )

                    image_bytes = pix.tobytes("png")

                    image = Image.open(
                        BytesIO(image_bytes)
                    )

                    text = pytesseract.image_to_string(
                        image,
                        lang="eng"
                    ).strip()

                    extraction_method = "tesseract_ocr"

                pages.append({
                    "page_number": page_number,
                    "text": text,
                    "character_count": len(text),
                    "extraction_method": extraction_method
                })

                if text:
                    full_text.append(text)

        return {
            "filename": path.name,
            "file_type": "PDF",
            "total_pages": len(pages),
            "total_characters": sum(
                page["character_count"]
                for page in pages
            ),
            "full_text": "\n\n".join(full_text),
            "pages": pages,
            "status": "success"
        }

    except (FileNotFoundError, ValueError):
        raise

    except Exception as error:
        raise RuntimeError(
            f"PDF extraction failed: {error}"
        ) from error
