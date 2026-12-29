# Answerability v2 review protocol

## Blind pass

1. Assign `reviewer_1.csv` and `reviewer_2.csv` to two distinct reviewers.
   Record one pseudonymous reviewer ID throughout each file and the actual
   review date for every row.
2. Do not share decisions or show provisional labels, proposed answers, or
   model predictions before both copies are complete.
3. Each reviewer independently fills the classification, expected answer,
   exact source quotations, rationale, and optional notes. Keep dataset
   metadata and source fields unchanged.
4. Run `python -m evidencegraph.answerability_review validate --reviewer-file
   <path>` on each submission. The validator reports problems and never
   modifies the submitted file.

The five labels and the handling rules for missing facts, contradictions,
ambiguity, negation, numeric requirements, and multi-part questions are in
[`REVIEWER_INSTRUCTIONS.md`](REVIEWER_INSTRUCTIONS.md).

## Adjudication

Only after both independent files validate, use
`python -m evidencegraph.answerability_review prepare-adjudication` with both
input paths and a new output path. The utility refuses to overwrite output,
preserves each reviewer’s original responses in separate columns, and leaves
adjudicator fields blank. A named adjudicator records the final decision,
answer, evidence, corrections, date, and rationale. Validate the completed
worksheet against both unchanged originals with `validate-adjudication`.

Percentage agreement and Cohen’s kappa are computed only from two completed
files with distinct declared reviewer IDs. The tool cannot independently
prove reviewer identity or process independence. No human-review results are
present in the committed templates.

## Test integrity

The current public `test` split is not a sealed benchmark. Its annotation may
be reviewed for label quality, but it must not be used to score models, tune
thresholds, or claim final-test performance. Create a fresh independently
controlled final set only after the method/configuration is frozen; keep its
sources and labels access-controlled, record provenance and hashes, and run a
single pre-registered evaluation. If exposed, reclassify it as development
data and create another final set. See
[`REVIEWER_INSTRUCTIONS.md`](REVIEWER_INSTRUCTIONS.md) for the full protocol.
