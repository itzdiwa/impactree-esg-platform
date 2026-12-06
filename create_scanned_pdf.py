
import pymupdf
from pathlib import Path

source_path = "data/uploads/sample_esg_report.pdf"
output_path = "data/uploads/scanned_esg_report.pdf"

source = pymupdf.open(source_path)
scanned_pdf = pymupdf.open()

for page in source:
    # Render the original page as an image
    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        alpha=False
    )

    # Create a new page with the same dimensions
    new_page = scanned_pdf.new_page(
        width=page.rect.width,
        height=page.rect.height
    )

    # Insert only the image, not the original text
    new_page.insert_image(
        new_page.rect,
        pixmap=pix
    )

scanned_pdf.save(output_path)

source.close()
scanned_pdf.close()

print("Scanned-style PDF created successfully!")
print("Output:", output_path)
