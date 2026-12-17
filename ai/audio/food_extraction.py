
import re
import json
from pathlib import Path


# Load food aliases
ALIASES_PATH = Path(__file__).parent / "food_aliases.json"

with open(ALIASES_PATH, "r", encoding="utf-8") as file:
    FOOD_ALIASES = json.load(file)


# English numbers
NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90
}

UNITS = {
    "kg": "kilograms",
    "kilogram": "kilograms",
    "kilograms": "kilograms",
    "g": "grams",
    "gram": "grams",
    "grams": "grams",
    "cup": "cups",
    "cups": "cups",
    "slice": "slices",
    "slices": "slices",
    "piece": "pieces",
    "pieces": "pieces",
    "bowl": "bowls",
    "bowls": "bowls",
    "serving": "servings",
    "servings": "servings",
    "tbsp": "tablespoons",
    "tablespoon": "tablespoons",
    "tablespoons": "tablespoons",
    "tsp": "teaspoons",
    "teaspoon": "teaspoons",
    "teaspoons": "teaspoons"
}


def parse_number_words(words):
    """Convert an English number phrase into a numeric value."""

    words = words.lower().replace("-", " ").split()

    if not words:
        return None

    if words[0] in ("a", "an"):
        words = words[1:]

    if not words:
        return 1.0

    if words[0] == "couple":
        return 2.0

    if words[0] == "half":
        return 0.5

    if words[-2:] == ["and", "a", "half"][-2:]:
        words = words[:-2]
        return (parse_number_words(words) or 0) + 0.5

    total = 0
    current = 0

    for word in words:
        if word == "and":
            continue

        if word.isdigit():
            current += int(word)

        elif word in NUMBER_WORDS:
            current += NUMBER_WORDS[word]

        elif word == "hundred":
            current = max(current, 1) * 100

        elif word == "thousand":
            total += max(current, 1) * 1000
            current = 0

        else:
            return None

    return float(total + current)


def normalize_numbers(text):
    """Convert English number phrases into digits."""

    number_tokens = (
        list(NUMBER_WORDS.keys())
        + ["hundred", "thousand", "and", "a", "an", "half",
           "couple"]
    )

    pattern = r"\b(?:" + "|".join(number_tokens) + r")\b"

    def replace(match):
        phrase = match.group(0)
        value = parse_number_words(phrase.split())
        return str(value) if value is not None else phrase

    # Convert number phrases, including hundred and thousand
    phrase_pattern = (
        r"\b(?:a |an )?"
        r"(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|"
        r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|"
        r"eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|"
        r"eighty|ninety|hundred|thousand|and|half|couple|\d+)"
        r"(?:[\s-]+(?:zero|one|two|three|four|five|six|seven|eight|"
        r"nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
        r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|"
        r"sixty|seventy|eighty|ninety|hundred|thousand|and|half|"
        r"\d+))*\b"
    )

    def convert(match):
        phrase = match.group(0)
        value = parse_number_words(phrase)
        return str(value) if value is not None else phrase

    return re.sub(phrase_pattern, convert, text, flags=re.IGNORECASE)


def extract_quantity(before):
    """Extract quantity and unit from the text before a food name."""

    unit_pattern = (
        r"kilograms?|kg|grams?|g|cups?|slices?|pieces?|"
        r"tablespoons?|tbsp|teaspoons?|tsp|bowls?|servings?"
    )

    quantity_pattern = (
        r"(?:\b(\d+(?:\.\d+)?)\s*"
        r"(" + unit_pattern + r")?\s*(?:of\s*)?)$"
    )

    match = re.search(quantity_pattern, before)

    if match:
        quantity = float(match.group(1))
        raw_unit = match.group(2)

        if raw_unit:
            unit = UNITS.get(raw_unit, raw_unit)
        else:
            unit = "servings"

        return quantity, unit

    # Handle a slice, a cup, a bowl, a piece, etc.
    simple_pattern = (
        r"\b(?:a|an)\s+(" + unit_pattern + r")\s*(?:of\s*)?$"
    )

    match = re.search(simple_pattern, before)

    if match:
        raw_unit = match.group(1)
        return 1.0, UNITS.get(raw_unit, raw_unit)

    return 1.0, "servings"


def extract_food_items(transcript):
    """Extract food names, quantities and units."""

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

            # Skip overlapping food matches
            if any(
                start < old_end and end > old_start
                for old_start, old_end in occupied
            ):
                continue

            before = text[:start]

            quantity, unit = extract_quantity(before)

            results.append({
                "food": canonical,
                "quantity": quantity,
                "unit": unit
            })

            occupied.append((start, end))

    # Return items in the same order as the original sentence
    results.sort(
        key=lambda item: next(
            (
                start for start, end in occupied
                if end > start
            ),
            0
        )
    )

    return results


if __name__ == "__main__":

    test_text = (
        "For breakfast, I ate two boiled eggs, "
        "one slice of toast and one banana. "
        "For lunch, I had one hundred fifty grams "
        "of grilled chicken."
    )

    extracted = extract_food_items(test_text)

    print("Extracted Food Items:")

    for item in extracted:
        print(item)
