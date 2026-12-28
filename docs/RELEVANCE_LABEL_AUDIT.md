# Relevance-Label and Failure-Classification Audit

## Audit status and protocol

This is a structured audit for human review, not independent human agreement.
No independent second reviewer was available, so this report does not claim
inter-rater agreement. The audit reviewed question meaning and passage content
before inspecting retrieval rankings. Rankings were then used only as a
separate comparison for the semantic failures.

The original questions, labels, retrieval algorithms, and historical result
files were not changed. The complete machine-readable audit is in
[`label_audit.json`](../evaluation/heldout_hard_negatives/label_audit.json).

## Scope

The audit covers all 38 questions:

- 19 questions in [`evaluation/heldout/questions.jsonl`](../evaluation/heldout/questions.jsonl)
- 19 questions in [`evaluation/heldout_hard_negatives/questions.jsonl`](../evaluation/heldout_hard_negatives/questions.jsonl)

The audit resolves all labeled passage IDs against the combined held-out
corpus. It records a decision, passage-level rationale, ambiguity flag,
missing-passage field, and recommended correction for every question.

## Passage-first findings

- All labeled passages were judged **clearly relevant**: each directly states
  the requested fact, threshold, responsibility, rule, or evidence component.
- The multi-passage questions (`h19` and `hn11`) require their labeled passages
  to cover the separate evidence components; neither label is merely topical.
- The four unanswerable labels (`h17`, `h18`, `hn17`, `hn18`) remain supported:
  the corpus does not state the requested vendor, percentage, guarantee, or
  cost reduction.
- No missing relevant passages were identified.
- No labeled question was found to be ambiguous enough to recommend relabeling.
- No false-negative unanswerable question was found to have an answer in the
  corpus.

These are the current reviewer's judgments, not independent agreement.

## Distractor review

The most plausible high-ranked semantic distractors were reviewed after the
passage-first decisions:

### `hn08`: oldest-pending-job alert

Gold passage `9105ac7959ecba90:0` states that the worker alert fires when the
oldest pending job is more than 20 minutes old. The deployment passage discusses
readiness, the operations passage discusses a different latency alert, and the
worker-failure passage discusses retries. They are operationally related but do
not answer this threshold question.

Observed ranking fact: semantic first-relevant rank was 2 and BM25 rank was 1.
The existing **broad topical similarity** classification is supported as a
reasonable hypothesis. The audit does not prove that this is the model's
internal cause and found no relevance-label problem.

### `hn13`: cache invalidation

Gold passage `e48a188d931aeaf0:0` states that a different passage hash or model
revision causes recomputation. The worker-failure passage discusses model
availability and the data-model passage discusses document versions and
derived embeddings. They are related to lifecycle and embeddings but do not
answer which cache identity changes trigger recomputation.

Observed ranking fact: semantic first-relevant rank was 3 and BM25 rank was 1.
The existing **broad topical similarity** classification is supported as a
reasonable hypothesis. The audit does not prove a model-level cause and found
no label correction.

## Observed facts versus hypotheses

Observed facts include passage text, label mappings, answerability values, and
the recorded first-relevant ranks from
[`semantic-error-analysis-hard-negatives.json`](../data/results/semantic-error-analysis-hard-negatives.json).

The following remain hypotheses rather than established causes:

- Semantic retrieval confuses adjacent operational, worker, lifecycle, and
  observability concepts in `hn08` and `hn13`.
- The broad-topical-similarity category explains the rank inversion.

The audit does not support hypotheses of missing context, lexical mismatch, or
relevance-label error for these two cases.

## Recommended correction status

No automatic corrections are recommended. The structured audit records empty
correction lists for every question because changing labels before a second
human review would compromise the benchmark's review process.

## Exactly one next stage

Have an independent reviewer audit the 38 question-level judgments and the
`hn08`/`hn13` classifications, then resolve only documented disagreements in a
new versioned label set.
