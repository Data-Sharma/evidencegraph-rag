# Evaluation annotation guide

Each JSONL line in an evaluation question set should conform to
[`evaluation/question.schema.json`](../evaluation/question.schema.json).
The project loader additionally verifies that every relevant passage ID
exists in the selected corpus and that `relevance_reasons` has exactly one
non-empty rationale for every labeled passage.

## Relevance protocol

1. Read the question and inspect the source corpus before viewing retrieval
   rankings or scores.
2. Mark a question answerable only when one or more specific passages contain
   evidence sufficient to answer it. Include multiple passage IDs only when
   the answer requires evidence from each passage.
3. Do not label a passage relevant merely because it shares a topic or
   vocabulary with the question. A plausible hard negative remains
   non-relevant if it does not supply the requested answer.
4. Mark a question unanswerable only after checking the complete corpus for
   the requested fact. Unanswerable records have an empty ID list and empty
   rationale map.
5. Write a short, passage-specific rationale that states which part of the
   answer the passage supports. Do not derive questions mechanically from
   source sentences.
6. Record authored metadata such as `question_type` for later grouping, but
   keep it out of the retrieval implementation.

## Review and leakage controls

- Keep development, held-out, and diagnostic labels in separate files.
- Do not use held-out questions, labels, or error categories to tune a model,
  threshold, or routing policy.
- Have reviewers judge text before seeing system rankings. Store reviewer
  decisions separately from original labels and preserve disagreements.
- Distinguish authored judgments from generated IDs, hashes, rankings, and
  metrics. Those generated values do not constitute human agreement.
- Before a benchmark run, validate the question records against the exact
  corpus using the existing evaluation loader. Preserve source files and
  historical result outputs; write new runs to new result paths.

These are annotation safeguards, not proof that existing datasets have
independent human adjudication. The current audit has no independent
claim-correctness annotations.
