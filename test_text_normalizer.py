
from extraction.text_normalizer import (
    normalize_text,
    normalize_document_text
)


sample_text = """
Apex Cloud Solutions

Revenue   increased to $48.2M .

The company achieved 24 % growth.

The sustainability-
report includes ESG disclosures.

Scope 1 emissions were recorded.
"""

result = normalize_document_text(sample_text)

print("\n========== TEXT NORMALIZATION ==========")

print("\nOriginal Text:")
print(result["original_text"])

print("\nNormalized Text:")
print(result["normalized_text"])

print("\nOriginal Characters:",
      result["original_characters"])

print("Normalized Characters:",
      result["normalized_characters"])

print("Status:", result["status"])

print("\n========== TEST COMPLETED ==========")
