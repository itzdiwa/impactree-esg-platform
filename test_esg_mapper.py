
from agents.esg_mapper import classify_esg_text, classify_document

# Test individual ESG classification
test_sentences = [
    "Our Scope 1 emissions decreased by 10%.",
    "Women employees represent 44% of our workforce.",
    "The board strengthened its corporate governance policies.",
    "The company opened a new office.",
]

print("\nINDIVIDUAL ESG CLASSIFICATION")
print("=" * 50)

for sentence in test_sentences:
    result = classify_esg_text(sentence)

    print(f"\nText: {sentence}")
    print(f"Category: {result['category']}")
    print(f"Keywords: {result['matched_keywords']}")
    print(f"Confidence: {result['confidence']}")

# Test classification using the extracted PDF document
print("\n\nDOCUMENT ESG CLASSIFICATION")
print("=" * 50)

with open("data/uploads/sample_esg_report.pdf", "rb") as file:
    import pymupdf

    with pymupdf.open(stream=file.read(), filetype="pdf") as document:
        document_text = "\n".join(
            page.get_text("text")
            for page in document
        )

result = classify_document(document_text)

print(f"\nTotal segments: {result['total_segments']}")
print("\nCategory counts:")

for category, count in result["category_counts"].items():
    print(f"{category}: {count}")

print("\nSample Environmental segments:")

for segment in result["classified_segments"]["Environmental"][:5]:
    print("-", segment["text"])
