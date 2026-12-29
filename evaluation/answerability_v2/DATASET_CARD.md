# Answerability v2 pilot dataset card

## Status

This is a 30-example, agent-authored pilot with provisional labels. It is
designed to exercise annotation and evaluation mechanics, not to establish
general answerability performance. No independent review or adjudication has
occurred. The `test` split is included for later controlled review and has not
been scored or used for method selection.
Its reviewer-file version is `answerability_v2-pilot-1`, recorded in
`SOURCE_MANIFEST.json`.

## Composition

There are 10 examples in each of `development`, `validation`, and `test`.
Each split has direct, numerical/temporal, paraphrased, multi-passage,
partially answerable, unanswerable, contradictory, ambiguous, negation, and
misleading-overlap cases. A record's `expected_abstention` is true unless the
full requested answer is provisionally supported by the supplied evidence.

Documents are split-specific synthetic scenarios. They were drafted for this
pilot, not copied from external corpora. This is provenance information, not a
rights assignment: project authorship, ownership, and redistribution terms
remain for maintainer confirmation. See `SOURCE_MANIFEST.json`.
Source hashes normalize CRLF and CR line endings to LF before hashing so the
same text has the same integrity value on Windows and Unix checkouts.

## Intended use

- Validate schema, source-span integrity, split isolation, and review workflow.
- Compare diagnostic answerability methods on development and validation only.
- Measure abstention decisions against provisional labels with explicit
  uncertainty and no claims of independent correctness.
- Keep the test split unscored until annotations and a method are reviewed and
  configuration is frozen.

## Out of scope

- Generalization claims, real-world answer-quality claims, or model selection
  from this 30-example pilot.
- Treating passage similarity or retrieval as entailment.
- Treating answerability labels as answer-correctness or claim-support labels.
- Claiming independent human agreement.

## Leakage and limitations

The split-specific documents do not overlap. The repository evaluator refuses
to load the test split. Development/validation examples and their documents
are nevertheless visible in this repository; this pilot is not a sealed,
independently controlled final test. An evaluator can overfit this tiny,
synthetic sample, category counts are artificial, and ambiguous/contradictory
judgments may require adjudication. Provisional metrics are diagnostic only.

## Reproducibility

Run the pilot validator and development/validation comparison with:

```powershell
python -m evidencegraph.answerability_v2_evaluation --validate-only
python -m evidencegraph.answerability_v2_evaluation --split development --split validation --output data/results/answerability-v2.json
```

The comparison command never loads `test/questions.jsonl`. Learned semantic
scoring is opt-in and requires the existing `semantic` extra and pinned model
revision. It must run offline from a pre-populated model cache; no model is
downloaded by this evaluator.
