
from rag.embeddings import generate_embeddings


def main():
    sample_texts = [
        "Scope 1 emissions were 85 tCO2e in FY2025.",
        "Scope 2 emissions were 42 tCO2e in FY2025.",
        "The organization employed 250 people in FY2025.",
    ]

    embeddings = generate_embeddings(sample_texts)

    print("=" * 50)
    print("OLLAMA EMBEDDING TEST")
    print("=" * 50)

    print("Input texts:", len(sample_texts))
    print("Generated embeddings:", len(embeddings))

    for index, embedding in enumerate(embeddings):
        print(f"\nText {index + 1}")
        print("Embedding dimensions:", len(embedding))
        print("First five values:", embedding[:5])

    assert len(embeddings) == len(sample_texts)
    assert all(len(vector) > 0 for vector in embeddings)

    print("\nPASS: Local embedding generation works.")


if __name__ == "__main__":
    main()
