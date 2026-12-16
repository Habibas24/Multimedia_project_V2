
import re
import json
from pathlib import Path


# Load food aliases
ALIASES_PATH = Path(__file__).parent / "food_aliases.json"

with open(ALIASES_PATH, "r", encoding="utf-8") as file:
    FOOD_ALIASES = json.load(file)


NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "half": 0.5
}

UNITS = [
    "kilograms", "kilogram", "kg",
    "grams", "gram", "g",
    "tablespoons", "tablespoon", "tbsp",
    "teaspoons", "teaspoon", "tsp",
    "slices", "slice",
    "pieces", "piece",
    "cups", "cup",
    "bowls", "bowl",
    "servings", "serving",
    "eggs", "egg"
]


def normalize_numbers(text):
    """Convert English number words into digits."""

    for word, number in NUMBER_WORDS.items():
        text = re.sub(
            rf"\b{word}\b",
            str(number),
            text,
            flags=re.IGNORECASE
        )

    return text


def extract_food_items(transcript):
    """
    Extract food names, quantities and units.
    """

    text = transcript.lower()
    text = re.sub(r"[^\w\s.]", " ", text)
    text = normalize_numbers(text)

    food_patterns = []

    for canonical, aliases in FOOD_ALIASES.items():

        for name in [canonical] + aliases:
            food_patterns.append((name.lower(), canonical))

    # Match longer food names first
    food_patterns.sort(
        key=lambda item: len(item[0]),
        reverse=True
    )

    results = []
    occupied = []

    for alias, canonical in food_patterns:

        pattern = rf"\b{re.escape(alias)}\b"

        for match in re.finditer(pattern, text):

            start, end = match.span()

            # Skip overlapping matches
            if any(start < old_end and end > old_start
                   for old_start, old_end in occupied):
                continue

            # Check for quantity and unit before food name
            before = text[:start]

            quantity_match = re.search(
                r"(\d+(?:\.\d+)?)\s*"
                r"(kilograms?|kg|grams?|g|cups?|slices?|pieces?|"
                r"tablespoons?|tbsp|teaspoons?|tsp|bowls?|servings?|eggs?)?"
                r"\s*(?:of\s*)?$",
                before
            )

            if quantity_match:
                quantity = float(quantity_match.group(1))
                unit = quantity_match.group(2) or "serving"
            else:
                quantity = 1.0
                unit = "serving"

            results.append({
                "food": canonical,
                "quantity": quantity,
                "unit": unit
            })

            occupied.append((start, end))

    return results


if __name__ == "__main__":

    test_text = (
        "For breakfast, I ate two boiled eggs, "
        "one slice of toast and one banana. "
        "For lunch, I had 150 grams of grilled chicken."
    )

    extracted = extract_food_items(test_text)

    print("Extracted Food Items:")

    for item in extracted:
        print(item)
