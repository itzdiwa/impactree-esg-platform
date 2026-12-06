
import re

patterns = {
    "Scope 1 Emissions": r"scope\s*1\s*(?:ghg\s*)?emissions",
    "Scope 2 Emissions": r"scope\s*2\s*(?:ghg\s*)?emissions",
    "Scope 3 Emissions": r"scope\s*3\s*(?:ghg\s*)?emissions",
}

test_lines = [
    "Scope 1 Emissions (tCO2e)",
    "Scope 2 Emissions (tCO2e)",
    "Scope 3 Emissions (tCO2e)",
    "Scope 1 & 2 GHG Emissions (tCO2e)",
]

for line in test_lines:
    print(f"\nText: {line}")

    for metric, pattern in patterns.items():
        if re.search(pattern, line, re.IGNORECASE):
            print("Matched:", metric)
