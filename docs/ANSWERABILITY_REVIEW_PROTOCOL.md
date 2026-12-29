# Answerability review protocol

This package prepares review records; it does not claim that a reviewer has
completed them. No independent reviewer decision is prefilled.

## Record provenance first

For each question, preserve:

- the exact corpus and question-file SHA-256 values;
- question ID, original answerability label, and labeled passage IDs;
- source document names and passage IDs with the exact source text;
- the question author/source and date, plus whether it was authored
  independently of system output;
- the annotator's evidence-based rationale and any ambiguity;
- a separate reviewer record with reviewer identity or controlled alias,
  timestamp, decision (`agree`, `disagree`, or `uncertain`), and rationale.

Record machine-generated retrieval rankings, verifier results, and metrics in
separate fields. Reviewers must first judge the question against the corpus
without seeing those outputs. Preserve the original labels and every
disagreement; do not silently replace records with an adjudicated value.

## Decision criteria

- **Answerable:** at least one cited passage contains enough information to
  answer all required parts. Multi-passage answers must cite each required
  passage.
- **Unanswerable:** the full corpus was checked and no passage contains the
  requested fact. A topically related passage is not sufficient.
- **Uncertain:** wording, scope, units, temporal context, contradiction, or
  corpus completeness prevents a confident decision.
- **Passage relevance:** judge whether the passage supplies an answer component,
  not whether it resembles the query or appears near a retrieved result.

## Dataset split and leakage

Keep development, validation, and final test files, source manifests, and
review decisions separate. The policy owner may inspect development data;
validation is used only for a predeclared selection procedure; the fresh test
set is opened once after the policy and metrics are frozen. Do not use prior
held-out/hard-negative labels or failure categories as verifier rules. Log
policy changes and their development-only rationale before validation.

Until independent annotations and a fresh test split exist, evaluation on the
repository's current synthetic fixtures is exploratory only. Report complete
confusion matrices and coverage tradeoffs, but make no claim of generalization,
statistical significance, or factual correctness.
