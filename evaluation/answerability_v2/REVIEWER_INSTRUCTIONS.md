# Blind answerability review instructions

## What to review

This pilot is version `answerability_v2-pilot-1`. Each reviewer gets a
different copy of `reviewer_1.csv` or `reviewer_2.csv`. Do not share decisions
with another reviewer before both copies are complete. The files contain no
provisional labels, proposed answers, or model predictions.

Enter the same pseudonymous reviewer ID on every row and the actual review
date for each row.
For each question, independently fill the classification, expected answer,
evidence quotations, and rationale. Notes are optional. Keep the question ID,
dataset metadata, source IDs, hashes, question text, and source text unchanged.

Use one exact source quotation per line in `reviewer_evidence_quotes`. Do not
add quotation marks around it. For an unanswerable question with no supporting
quote, enter `NONE`. A contradictory decision requires at least two exact
quotes showing the conflict. Write an expected answer even when no answer is
supported; for example, state that the corpus does not support one.

## Five classifications

- **fully_supported** — the source supports every material component requested
  by the question, with no unresolved material conflict.
- **partially_supported** — at least one requested component is supported, but
  another required component is absent. State what is supported and what is
  missing.
- **contradictory** — relevant source statements disagree on a material fact.
  Quote both sides; do not silently choose one.
- **ambiguous** — the question or source admits materially different
  interpretations, so a single stable answerability decision is not justified.
- **unanswerable** — the available sources do not support the requested facts,
  and the issue is not better described as a conflict or ambiguity.

## Examples (invented for these instructions; not from the pilot)

1. Toy source: “The fictional Nova service stores alert rules in AmberDB.”
   Question: “Which database stores Nova alert rules?” Decision:
   `fully_supported`.
2. Toy source: “Nova stores alert rules in AmberDB. The backup interval is not
   specified.” Question: “Where are the rules stored, and how often are they
   backed up?” Decision: `partially_supported`; answer the first component and
   identify the missing interval.
3. Toy sources: “The fictional Quartz service retries twice.” and “The
   fictional Quartz service retries four times.” Question: “How many retries
   are specified?” Decision: `contradictory`; quote both statements.
4. Toy source: “A fictional blue service archives reports.” Question: “Does
   the blue service keep it?” Decision: `ambiguous` if the source/question
   does not establish what “it” refers to.
5. Toy source: “Nova stores alert rules in AmberDB.” Question: “Who approved
   Nova’s deployment?” Decision: `unanswerable`; enter `NONE` if there is no
   relevant supporting quotation.

## Evidence handling

- **Missing facts:** Do not infer a value from a similar feature or neighboring
  record. Use `unanswerable` when no requested component is supported.
- **Conflicting documents:** Record the conflict as `contradictory`, quote
  each side, and note whether the source provides a trustworthy date or
  authority distinction. Do not invent a precedence rule.
- **Ambiguity:** Use `ambiguous` for unclear referents, scope, units, or
  interpretation. Explain the competing readings.
- **Negation:** Preserve the whole clause needed to establish scope. Pay
  attention to “not”, “only”, “unless”, and what each modifier applies to.
- **Numbers and time:** Copy exact values, units, bounds, and time periods.
  Do not convert or infer a number unless the conversion is explicit and
  unambiguous; explain any arithmetic in the rationale.
- **Multiple parts or passages:** Check every requested component. Quote each
  supporting passage on its own line. A complete answer is `fully_supported`
  only when all material components are covered.

## Validation and adjudication

After completing a copy, run the validator without editing the submitted
file:

```powershell
python -m evidencegraph.answerability_review validate --reviewer-file evaluation/answerability_v2/review/reviewer_1.csv
```

Use the actual path and reviewer copy. The validator checks IDs, classifications,
required fields, provenance, dataset version, manifest and document hashes,
and exact evidence quotations. It never repairs or rewrites a submission.

Only after both independently completed files validate, prepare a separate
adjudication worksheet:

```powershell
python -m evidencegraph.answerability_review prepare-adjudication `
  --reviewer-a path/to/reviewer_1.csv `
  --reviewer-b path/to/reviewer_2.csv `
  --output path/to/adjudication_completed.csv
```

The merged worksheet preserves both original decisions and leaves adjudicator
fields blank. A named adjudicator records the final decision, expected answer,
evidence, corrections (write “None” when unchanged), date, and rationale.
Validate it against the original reviewer files with:

```powershell
python -m evidencegraph.answerability_review validate-adjudication `
  --file path/to/adjudication_completed.csv `
  --reviewer-a path/to/reviewer_1.csv `
  --reviewer-b path/to/reviewer_2.csv
```

The agreement command reports exact percentage agreement and Cohen’s kappa
only for two complete files with distinct declared reviewer IDs. These checks
cannot prove that reviewers were genuinely independent; the maintainer must
confirm that process. No agreement statistic exists until actual completed
reviews are supplied.

## Test integrity and a future final set

The current `test` examples are public in this repository. Independent
annotation can audit their labels, but do not score a model on them, tune a
threshold from them, or call them an untouched final test set.

For a genuinely controlled final test, have an independent maintainer create
new questions and original or rights-cleared sources after the method and
configuration are frozen. Store documents and labels in a private,
access-controlled location; record hashes, ownership, license, dataset
version, and reviewer provenance; and keep test annotations unavailable to
developers. Pre-register the single evaluation, run it once after freezing
the system, and do not feed test errors back into tuning. If the set is
exposed, treat it as development data and create another final set.
