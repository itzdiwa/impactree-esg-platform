
import re

# ESG categories and their associated keywords.
ESG_CATEGORIES = {
    "Environmental": [
        "emissions",
        "carbon",
        "co2",
        "greenhouse gas",
        "electricity",
        "energy consumption",
        "renewable energy",
        "water consumption",
        "water usage",
        "waste",
        "recycling",
        "biodiversity",
        "pollution",
        "scope 1",
        "scope 2",
        "scope 3",
    ],
    "Social": [
        "employee",
        "employees",
        "workforce",
        "gender",
        "women",
        "diversity",
        "inclusion",
        "health and safety",
        "training",
        "human rights",
        "community",
        "customer satisfaction",
        "employee engagement",
    ],
    "Governance": [
        "board",
        "directors",
        "ethics",
        "anti-corruption",
        "compliance",
        "data privacy",
        "cybersecurity",
        "risk management",
        "transparency",
        "audit",
        "corporate governance",
        "whistleblower",
    ],
}


def classify_esg_text(text: str) -> dict:
    """
    Classify a text segment into Environmental, Social,
    or Governance using keyword matching.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        return {
            "category": "Unclassified",
            "matched_keywords": [],
            "confidence": 0.0,
        }

    normalized_text = text.lower()
    matched_categories = {}

    for category, keywords in ESG_CATEGORIES.items():
        matches = [
            keyword
            for keyword in keywords
            if re.search(
                r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
                normalized_text,
            )
        ]

        if matches:
            matched_categories[category] = matches

    if not matched_categories:
        return {
            "category": "Unclassified",
            "matched_keywords": [],
            "confidence": 0.0,
        }

    # Select the category with the highest number of matches.
    best_category = max(
        matched_categories,
        key=lambda category: len(matched_categories[category]),
    )

    matched_keywords = matched_categories[best_category]

    # This is a heuristic score, not a calibrated probability.
    confidence = min(len(matched_keywords) / 3, 1.0)

    return {
        "category": best_category,
        "matched_keywords": matched_keywords,
        "confidence": round(confidence, 2),
    }


def classify_document(text: str) -> dict:
    """
    Classify a complete document into ESG categories
    and return the matching text segments.
    """

    if not isinstance(text, str):
        raise TypeError("Document text must be a string.")

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    results = {
        "Environmental": [],
        "Social": [],
        "Governance": [],
        "Unclassified": [],
    }

    for line_number, line in enumerate(lines, start=1):
        classification = classify_esg_text(line)

        results[classification["category"]].append({
            "line_number": line_number,
            "text": line,
            "matched_keywords": classification["matched_keywords"],
            "confidence": classification["confidence"],
        })

    category_counts = {
        category: len(segments)
        for category, segments in results.items()
    }

    return {
        "total_segments": len(lines),
        "category_counts": category_counts,
        "classified_segments": results,
        "status": "success",
    }
