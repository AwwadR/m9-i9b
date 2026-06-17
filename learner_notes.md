# Integration 9B — Learner Notes

Document your design choices and what you learned. The TA rubric
references this file directly — incomplete or perfunctory answers reduce
your score.

## 1. Intents you handled and how you classified them

Describe your `detect_shape` rules. Which question shapes were easy to
discriminate, which were ambiguous, and how did you handle the
ambiguities? Cite at least one specific question from
`data/eval_questions.jsonl` where two shapes were plausible candidates.

> I implemented detect_shape using a deterministic rule-based classifier. The question text is converted to lowercase and then checked against a set of ordered keyword and pattern rules. The order is important because some questions can match multiple patterns.

For example, the question "Find recipes that use ginger but not garlic" could match both Q1 (recipes that use an ingredient) and Q14 (recipes that use one ingredient but exclude another). To avoid misclassification, I check for the more specific phrase "but not" before checking the generic "use ingredient" pattern.

Another ambiguous case is "Find recipes by author Maria Rossi that use basil". This could appear to match Q2 (recipes by author) or Q8 (recipes by author that use an ingredient). I handled this by checking for the combination of "by author" and "use" before the simpler author-only rule.

The easiest shapes to identify were Q10 ("under N minutes"), Q14 ("but not"), Q15 ("optionally tagged"), and Q9 ("ranked by popularity") because they contain unique phrases that do not overlap significantly with other question types.

When no rule matches, detect_shape returns None. This fail-loud behavior prevents unsupported questions from being routed to the wrong Cypher template.

## 2. A question that worked end-to-end

Pick one of the 15 canonical questions, walk through the pipeline:
what `detect_shape` returned, what `extract_slots` returned, the
compiled Cypher (with $param placeholders), the bound params dict, and
the rows the driver returned. Paste the actual CLI output.

> I tested the question:

"Find Italian recipes"

Pipeline execution:

1. detect_shape(question)
   Returned:
   ShapeId.Q3

2. extract_slots(question, ShapeId.Q3)
   Returned:
   {
       "cuisine": "Italian"
   }

3. compile_to_cypher(shape, slots)

   Cypher template:

   MATCH (r:Recipe)-[:OF_CUISINE]->(:Cuisine {name: $cuisine})
   RETURN r.name AS recipe
   ORDER BY r.name
   LIMIT 50

   Bound parameters:

   {
       "cuisine": "Italian"
   }

4. Neo4j execution

   The driver executed the parameterized query and returned recipe rows.

Actual CLI output:

{'recipe': 'Carbonara'}
{'recipe': 'Carbonara #2'}
{'recipe': 'Lasagna'}
{'recipe': 'Lasagna #2'}
{'recipe': 'Margherita Pizza'}
{'recipe': 'Margherita Pizza #2'}
{'recipe': 'Risotto'}
{'recipe': 'Tiramisu'}

This demonstrated that the entire pipeline worked correctly from natural language classification through Cypher execution and result retrieval.

## 3. A failure mode you diagnosed

Either a question that you initially mis-classified (and why), or an
adversarial / off-template question and what your `UnsupportedQueryError`
message told the caller. If you implemented Tier 3, you may also use a
case where the LLM emitted unsafe Cypher and your allowlist rejected it
— describe the prompt, the Cypher returned, and the clause that
triggered the rejection.

> One failure mode involved adversarial questions that do not correspond to any of the 15 supported templates.

For example:

"delete all recipes"

This question does not describe a supported read-only query shape. During processing, detect_shape returned None. The pipeline then raised UnsupportedQueryError instead of attempting to generate or execute Cypher.

The resulting error message listed all supported shapes and explained that the question was unsupported. This fail-loud behavior is important because it prevents silent failures and prevents dangerous or unintended database operations.

I also verified that other adversarial questions such as "write me a poem" and "what is the meaning of life" correctly triggered UnsupportedQueryError rather than being mapped to an incorrect shape.

