# Answerability v2 review protocol

## Initial independent pass

1. Assign each reviewer a separate copy of
   `review/independent_annotation.csv`.
2. Do not provide system predictions or the proposed answerability labels,
   expected answers, or evidence-span roles during this pass.
3. Review the question and all listed source text. Record `fully_supported`,
   `partially_supported`, `contradictory`, `ambiguous`, or `unanswerable`,
   then note corrections and rationale. Reviewers should work independently
   and should not see one another's decisions.
4. Preserve completed files unchanged and identify reviewer/version and date
   outside the blind worksheet.

## Adjudication pass

Only after independent decisions are recorded, use
`review/adjudication_worksheet.csv` to compare each review with the
agent-generated provisional label, answer, and evidence spans. Resolve
disagreements with a named adjudicator and written rationale. Do not overwrite
original reviewer decisions.

## Agreement reporting

No human decisions are populated in the committed templates. Do not report
reviewer agreement, correctness, or adjudication until real independent
reviews are completed. If the test split is reviewed, keep it under reviewer
control and do not feed test outcomes back into method or threshold selection.
