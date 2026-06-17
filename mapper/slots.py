"""Slot extraction — fill the named slots a shape's Cypher template needs.

Each shape in `shapes.CANONICAL_CYPHER` carries `$param` placeholders.
Your `extract_slots(question, shape)` returns a dict whose keys are the
parameter names the template expects, e.g.:

  ShapeId.Q1 → {"ingredient": "ginger"}
  ShapeId.Q5 → {"cuisine": "Sichuan", "ingredient": "ginger"}
  ShapeId.Q9 → {"cuisine": "Italian"}
  ShapeId.Q10 → {"max_minutes": 30}
  ShapeId.Q14 → {"ingredient": "ginger", "exclude_ingredient": "garlic"}

See `data/eval_questions.jsonl` for the gold (question_text, shape, slots)
triples used by the autograder.
"""
import re
from .shapes import ShapeId

CUISINES = [
    "Italian",
    "Asian",
    "Chinese",
    "Sichuan",
]

INGREDIENTS = [
    "ginger",
    "garlic",
    "basil",
    "peppercorn",
]

TECHNIQUES = [
    "wok",
]


def find_cuisine(question: str):
    q = question.lower()

    for cuisine in CUISINES:
        if cuisine.lower() in q:
            return cuisine

    return None


def find_ingredient(question: str):
    q = question.lower()

    for ingredient in INGREDIENTS:
        if ingredient.lower() in q:
            return ingredient

    return None


def find_technique(question: str):
    q = question.lower()

    for technique in TECHNIQUES:
        if technique.lower() in q:
            return technique

    return None


def find_author(question: str):
    m = re.search(
        r"by author\s+(.+?)(?:\s+that\s+use|\s*$)",
        question,
        re.IGNORECASE,
    )

    if m:
        return m.group(1).strip()

    return None


def extract_slots(question: str, shape: ShapeId) -> dict:
    """Extract slot values for the given shape from the question text.

    Suggested approach:
      - spaCy NER for PERSON entities (q2, q8 author slot).
      - A short hand-authored vocabulary list of the cuisines and
        ingredients in the recipe KG — string-match the question against
        it case-insensitively. The lists are small (16 cuisines, 40
        ingredients) so a literal-match approach is fine.
      - For q10: a regex like `under (\\d+)\\s*minutes` to pull the
        integer threshold.
      - For q14: split the question on "but not" / "without" to get the
        positive and negative ingredient slots.

    Return a dict whose keys EXACTLY match the `$param` names in
    shapes.CANONICAL_CYPHER[shape]. Returning a slot dict missing a
    required parameter will surface as a Neo4j ParameterMissing error
    at query time — that is fail-loud and desired.

    Values must be the canonical form the KG uses (e.g., 'Italian' not
    'italian'; 'ginger' not 'Ginger'). Match against the schema vocabulary
    rather than echoing the surface form of the question.
    """
    if shape == ShapeId.Q1:
        return {
            "ingredient": find_ingredient(question)
        }

    if shape == ShapeId.Q2:
        return {
            "author": find_author(question)
        }

    if shape == ShapeId.Q3:
        return {
            "cuisine": find_cuisine(question)
        }

    if shape == ShapeId.Q4:
        return {
            "cuisine": find_cuisine(question)
        }

    if shape == ShapeId.Q5:
        return {
            "cuisine": find_cuisine(question),
            "ingredient": find_ingredient(question),
        }

    if shape == ShapeId.Q6:
        return {
            "cuisine": find_cuisine(question),
            "ingredient": find_ingredient(question),
        }

    if shape == ShapeId.Q7:
        return {
            "technique": find_technique(question)
        }

    if shape == ShapeId.Q8:
        return {
            "author": find_author(question),
            "ingredient": find_ingredient(question),
        }

    if shape == ShapeId.Q9:
        return {
            "cuisine": find_cuisine(question)
        }

    if shape == ShapeId.Q10:
        m = re.search(
            r"under\s+(\d+)\s*minutes",
            question,
            re.IGNORECASE,
        )

        return {
            "max_minutes": int(m.group(1))
        }

    if shape == ShapeId.Q11:
        return {
            "cuisine": find_cuisine(question)
        }

    if shape == ShapeId.Q12:
        return {
            "cuisine": find_cuisine(question)
        }

    if shape == ShapeId.Q13:
        return {
            "ingredient": find_ingredient(question)
        }

    if shape == ShapeId.Q14:
        found = []

        for ingredient in INGREDIENTS:
            if ingredient.lower() in question.lower():
                found.append(ingredient)

        return {
            "ingredient": found[0],
            "exclude_ingredient": found[1],
        }

    if shape == ShapeId.Q15:
        return {
            "technique": find_technique(question)
        }

    return {}
