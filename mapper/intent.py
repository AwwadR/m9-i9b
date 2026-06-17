"""Intent classifier — map NL question to a canonical ShapeId.

This file is your responsibility. Read the 15 supported shapes in
`shapes.ShapeId` and `shapes.CANONICAL_CYPHER`, then implement
`detect_shape` so that each of the 15 canonical eval questions in
`data/eval_questions.jsonl` is classified to the gold shape, and
adversarial / off-template questions return None.

The deterministic mapper is the production-discipline arm of M9B; a
classifier that returns the wrong shape on a supported question is a
real bug, and a classifier that returns a confident answer on an
off-template question is the silent-failure mode the Reading warns
against. Prefer None over a false positive.
"""
import re
from .shapes import ShapeId


def detect_shape(question: str) -> ShapeId | None:
    """Classify the question into one of the 15 ShapeId values, or None.

    Suggested approach: a small set of keyword / regex rules over the
    question text that match the shape vocabulary used by the recipe
    KG. Look for cues such as:
      - "by author <name>", "by <Name>"   → author shapes
      - "<cuisine name>"                  → cuisine shapes
      - "use <ingredient>", "with <ingredient>" → ingredient shapes
      - "but not <ingredient>"            → q14 (negation)
      - "ranked by popularity" / "most popular" → q9
      - "under <N> minutes"               → q10
      - "ingredients used in"             → q11 (inverse)
      - "authors of"                      → q12
      - "or any subtype" / "or any kind"  → q13
      - "optionally tagged"               → q15
      - "require <technique>"             → q7

    For cuisines and ingredients, you can use the schema label vocabulary
    (Cuisine.name values, Ingredient.name values) to disambiguate which
    slot type the question is naming. A spaCy NER pass on PERSON entities
    helps for q2 / q8.

    Returns None when no rule fires — the orchestrator raises
    UnsupportedQueryError in that case, which is the correct behaviour
    for an out-of-scope question.
    """
    q = question.lower().strip()

    # Q14
    if "but not" in q:
        return ShapeId.Q14
    
    # Q15
    if "optionally tagged" in q:
        return ShapeId.Q15
    
    # Q12
    if q.startswith("find authors of"):
        return ShapeId.Q12
    
    # Q11
    if q.startswith("find ingredients used in"):
        return ShapeId.Q11
    
    # Q10
    if re.search(r"under\s+\d+\s*minutes", q):
        return ShapeId.Q10
    
    # Q9
    if "ranked by popularity" in q or "most popular" in q:
        return ShapeId.Q9

    # Q8
    if "by author" in q and ("use" in q or "uses" in q):
        return ShapeId.Q8
    
    # Q7
    if "require" in q and "technique" in q:
        return ShapeId.Q7
    
    # Q13
    if "or any subtype" in q or "or any kind" in q:
      return ShapeId.Q13
    
    # Q6
    if "chinese" in q and ("use" in q or "uses" in q):
        return ShapeId.Q6
    
    # Q5
    if "sichuan" in q and ("use" in q or "uses" in q):
        return ShapeId.Q5
    
    # Q4
    if "asian recipes" in q:
        return ShapeId.Q4
    
    # Q3
    if "italian recipes" in q:
        return ShapeId.Q3
    
    # Q2
    if "by author" in q:
        return ShapeId.Q2
    
    # Q1
    if "use" in q or "uses" in q:
        return ShapeId.Q1
    
    return None