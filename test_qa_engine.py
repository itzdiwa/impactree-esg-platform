
from rag.qa_engine import answer_question


def main():

    questions = [
        "What was the electricity consumption in FY2025?",
        "How many women employees were there in FY2025?",
        "What were the Scope 1 and Scope 2 emissions in FY2025?",
        "What was the company's water consumption in FY2025?",
    ]

    print("=" * 65)
    print("ESG RAG QUESTION-ANSWERING TEST")
    print("=" * 65)

    for question in questions:

        print("\n" + "=" * 65)
        print("QUESTION:", question)

        result = answer_question(
            question,
            top_k=3,
        )

        print("\nANSWER:")
        print(result["answer"])

        print("\nSOURCES:")
        for source in result["sources"]:
            print("-", source)

        print("\nSTATUS:", result["status"])
        print(f"ANSWER METHOD: {result.get('answer_method')}")

        print("\nRETRIEVED EVIDENCE:")
        for item in result["retrieved_evidence"]:
            print(
                f"- {item['metadata'].get('filename')}"
                f" | Distance: {item['distance']:.4f}"
            )

    print("\n" + "=" * 65)
    print("RAG QUESTION-ANSWERING TEST COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
