# Phase 5 answerability research validation

## Status and scope

Phase 5 adds a provisional pilot dataset, evidence-span/hash validation,
review worksheets, and an evaluation-only comparison harness. It does not
change the production retriever or verifier, historical questions/labels, or
historical result files. No human annotation has been completed.

The original development, held-out, and hard-negative data are historical
regression benchmarks, not untouched final test data. The held-out and
hard-negative corpora share six source documents; hard negatives add five.
No exact normalized duplicate question was found across the 64 historical
records.

## Reproduced Phase 4 baseline

The actual `EvidenceGraphService.ask` evaluator was rerun on all three
historical sets. Evidence state remains `unassessed` for all 64 records;
the separate lexical answerability verifier returned `supported` for six
and `insufficient` for 58.

| Set | Questions A/U | TP | FP | TN | FN | Abstention P | R | F1 | False-abstention rate | Definitive answer coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Development | 26 (23/3) | 3 | 21 | 2 | 0 | 12.5% | 100% | 22.2% | 91.3% | 7.7% |
| Held-out | 19 (17/2) | 2 | 15 | 2 | 0 | 11.8% | 100% | 21.1% | 88.2% | 10.5% |
| Hard negatives | 19 (17/2) | 2 | 15 | 2 | 0 | 11.8% | 100% | 21.1% | 88.2% | 10.5% |
| **Combined** | **64 (57/7)** | **7** | **51** | **6** | **0** | **12.1%** | **100%** | **21.5%** | **89.5%** | **9.4%** |

All 64 had evidence retrieved, but one of the 51 false-abstention records
missed its labeled passage. The other 50 had labeled evidence retrieved. Six
candidate answers were emitted, all on labeled-answerable questions; their
claims are explicitly unverified. Of 250 citations, 250 IDs were valid, 59
matched labeled-relevant passages, and the dataset contains 61 relevant
passage labels. Citation precision/recall against those labels are 23.6% and
96.7%; neither is answer correctness or claim-support accuracy.

The per-record diagnostic and exact representative source excerpts are in
[`ANSWERABILITY_ERROR_ANALYSIS.md`](ANSWERABILITY_ERROR_ANALYSIS.md).

## Provisional answerability v2 pilot

`evaluation/answerability_v2/` contains 30 original synthetic draft records:
10 development, 10 validation, and 10 reserved test. Each split has one
example in each declared category. Documents are split-specific with no
cross-split document overlap. Each question records its answerability label,
expected abstention, answer/variants/components where applicable, source
document IDs, exact evidence quotes and roles, and provisional review status.
`SOURCE_MANIFEST.json` records per-document SHA-256, provenance, ownership
status, and licensing status; hashes and spans validate.

The set is intentionally balanced and tiny. It is an annotation/evaluator
pilot, not representative evidence of deployment performance. The source and
labels were generated in this task and have not received independent review.
The test file exists in the repository but the evaluator rejects test scoring;
because the test material is not held outside the repository, it is not a
sealed or independently controlled test set.

### Independent review package

The Excel-compatible CSVs include the question, complete relevant source text,
dataset version, source-manifest digest, and per-document hashes. The blank
blind files are `review/independent_annotation.csv`,
`review/reviewer_1.csv`, and `review/reviewer_2.csv`; none contains provisional
labels, proposed answers, or predictions. The separate
`review/adjudication_worksheet.csv` is also blank and contains no agent
proposals. Reviewer answers, quotations, rationale, notes, reviewer ID, and
date fields are empty.

[`REVIEWER_INSTRUCTIONS.md`](../../evaluation/answerability_v2/REVIEWER_INSTRUCTIONS.md)
defines the five classes and the handling of missing, ambiguous, conflicting,
negative, numerical, and multi-part cases using toy examples outside the
dataset. [`REVIEW_PROTOCOL.md`](../../evaluation/answerability_v2/REVIEW_PROTOCOL.md)
documents the blind pass, adjudication, agreement, and future sealed-test
procedure.

The dependency-free
[`answerability_review.py`](../../src/evidencegraph/answerability_review.py)
validator checks exact question IDs and static source context, duplicate and
missing IDs, valid labels, completed answer/evidence/rationale fields,
reviewer ID/date provenance, dataset version, manifest and source hashes, and
verbatim evidence quotations. It never writes to a submitted reviewer file.
Adjudication preparation merges two validated files without modifying either,
keeps both original decisions, and leaves adjudicator fields blank. Exact
agreement and Cohen’s kappa are available only after two complete files with
distinct declared reviewer IDs are supplied. Those identifiers cannot prove
the reviewers’ real-world independence. No review or agreement result exists
yet.

### Methods and measured provisional labels

All methods use the same deterministic top-6 BM25 plus token-overlap
reciprocal-rank-fused retrieval. Confusion matrices treat abstention as the
positive class. A=Phase 4 lexical verifier, B=always abstain, C=answer if any
passage was retrieved, D=extractive sentence candidate with fixed lexical and
numeric answer-shape checks, and E=local MiniLM maximum sentence cosine with
one threshold chosen on validation. A semantic score is not entailment.

| Method / split | TP | FP | TN | FN | Abstention precision | Recall | F1 | Answerable-question coverage | Overall answer coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A / development | 4 | 5 | 0 | 1 | 44.4% | 80.0% | 57.1% | 0% | 10% |
| A / validation | 5 | 5 | 0 | 0 | 50.0% | 100% | 66.7% | 0% | 0% |
| B / development or validation | 5 | 5 | 0 | 0 | 50.0% | 100% | 66.7% | 0% | 0% |
| C / development or validation | 0 | 0 | 5 | 5 | undefined | 0% | 0% | 100% | 100% |
| D / development | 3 | 1 | 4 | 2 | 75.0% | 60.0% | 66.7% | 80% | 60% |
| D / validation | 0 | 0 | 5 | 5 | undefined | 0% | 0% | 100% | 100% |
| E / development | 4 | 4 | 1 | 1 | 50.0% | 80.0% | 61.5% | 20% | 20% |
| E / validation (threshold-selection set) | 4 | 1 | 4 | 1 | 80.0% | 80.0% | 80.0% | 80% | 50% |

E's validation threshold was **0.6964617965**, selected to maximize
validation abstention F1, then answerable coverage, then prefer the lower
threshold. The validation sweep has 12 distinct operating points. The
reported validation values are in-sample threshold-selection results, not
generalization estimates. On development, the same threshold abstained on
four of five negatives and four of five positives. The pilot cannot support
claims that E is better than A in general; it does show the tradeoff that a
single recall-oriented number hides. B, C, and D likewise fail in opposite
ways or across splits.

Wilson 95% intervals are emitted in the JSON result for abstention precision
and recall. With five positive or negative examples per split, they are very
wide. The category table has only one example per category and is diagnostic
only. Coverage-risk, answer correctness, required-component recall, citation
correctness, claim support, and unsupported-answer rate remain unavailable
until genuine independently reviewed labels exist.

### Learned model profile and candidate F

E used the existing `sentence-transformers/all-MiniLM-L6-v2` snapshot at
revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CPU, 384 dimensions. The
model was already cached; evaluation explicitly set Hugging Face and
Transformers offline flags. The
[pinned upstream card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41)
identifies Apache-2.0.
The model has 22,713,216 parameters; the loaded FP32 parameter tensors total
90,852,864 bytes (86.64 MiB). This is parameter storage, not peak process RSS.
One local cold-process pilot run took 28.80 seconds for 20 questions, about
1.44 seconds/question including first model initialization and encoding. This
is a single descriptive Windows/CPU run, not a latency distribution or an
out-of-domain result. The cached installation used Sentence Transformers
6.2.0, Torch 2.15.0, and Transformers 5.27.1.

Candidate F, `cross-encoder/nli-deberta-v3-small`, was researched but not
downloaded or run because it is not cached. The current model card/API
identifies revision `fa2804872c3b4bd748f38c0185cc85775361e735`, Apache-2.0,
and 0.1B parameters. Its card reports 91.65% SNLI-test and 87.55% MNLI
mismatched accuracy; those are external benchmark results, not EvidenceGraph
answerability or RAG-support results. It emits contradiction/entailment/
neutral scores, none of which guarantee factual correctness. A controlled
candidate-claim/evidence experiment, exact-revision offline availability,
CPU latency, memory, calibration, and out-of-domain behavior remain
unmeasured. See the
[pinned model card](https://huggingface.co/cross-encoder/nli-deberta-v3-small/tree/fa2804872c3b4bd748f38c0185cc85775361e735)
and [model metadata API](https://huggingface.co/api/models/cross-encoder/nli-deberta-v3-small).
No model or dependency was added.

## Security and source rights

The current [GitHub advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)
still lists Pillow versions through 13.0.0 as affected and no patched version.
The fix is merged upstream in
[`f1d7ae1`](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08),
and Pillow's 13.1.0 milestone schedules a release for January 2, 2027. As of
this check, the `Pillow/13.1.0` PyPI release endpoint returns 404, so no
compatible fixed release is available to adopt. Existing profile audits
identify Pillow only in the optional UI dependency environment via
Streamlit, not core, development, or semantic installs. A source scan found no
direct Pillow/PIL/ImageMath import or call. The app accepts text/Markdown and
does not pass user images to `ImageMath`; this reduces observed application
reachability but does not remove the vulnerable transitive dependency from the
UI environment. No downgrade, suppression, or unverified patch was made.

The new source manifest documents that its pilot prose was drafted as
synthetic material without intentionally copying external text. That is not a
license or ownership attestation. Maintainer confirmation is still required
for project source, evaluation material, and redistribution. See
[`SOURCE_RIGHTS_INVENTORY.md`](SOURCE_RIGHTS_INVENTORY.md) and
[`MAINTAINER_SOURCE_RIGHTS_CHECKLIST.md`](MAINTAINER_SOURCE_RIGHTS_CHECKLIST.md).

## Reproduction

```powershell
python -m evidencegraph.answerability_v2_evaluation --validate-only
python -m evidencegraph.answerability_v2_evaluation --semantic --output data/results/answerability-v2-pilot.json
```

The second command is offline-only and refuses to overwrite an existing
result. It uses development and validation and never loads `test`. The JSON
records the full confusion matrices, threshold curve, per-category results,
latencies, candidate strings, and limitations. The independent worksheets
contain no proposed labels or answers. Like historical experiment outputs,
`data/results/answerability-v2-pilot.json` is ignored by Git and is regenerated
by the command in a clean checkout.

After actual independent files are completed, validate each without changing
it, then prepare a new adjudication output:

```powershell
python -m evidencegraph.answerability_review validate --reviewer-file path/to/reviewer_1.csv
python -m evidencegraph.answerability_review prepare-adjudication --reviewer-a path/to/reviewer_1.csv --reviewer-b path/to/reviewer_2.csv --output path/to/adjudication_completed.csv
```

The `agreement` and `validate-adjudication` subcommands are documented in
`REVIEWER_INSTRUCTIONS.md`; neither is run on the blank templates.

## Local validation

- `.\.venv\Scripts\python.exe -m pytest --cov=src/evidencegraph --cov-branch --cov-report=term`:
  **129 passed**; 87.76% statement, 76.86% branch, and 85.05% combined
  coverage.
- `.\.venv\Scripts\python.exe -m ruff check .`: passed.
- `.\.venv\Scripts\python.exe -m ruff format --check .`: passed.
- `.\.venv\Scripts\python.exe -m mypy src/evidencegraph`: passed.
- `.\.venv\Scripts\python.exe -m bandit -r src`: no issues; Bandit reported its existing
  rule-specific `nosec` warning for a fixed read-only provenance subprocess.
- `.\.venv\Scripts\python.exe -m pip check`: passed.
- `.\.venv\Scripts\python.exe -m build --outdir <fresh temporary directory>` and
  `.\.venv\Scripts\python.exe -m twine check --strict <built artifacts>`: passed.
- `.\.venv\Scripts\python.exe -m pip_audit --local --skip-editable --progress-spinner off`:
  **blocked only by Pillow 13.0.0 / CVE-2026-137940**; no fix is listed.
- Offline semantic comparison using the cached pinned model: completed. No
  model was downloaded and the test split was not read.

## Remote CI follow-up

The initial Phase 5 commit (`d3a43df1c844364cb57f4e6372a8bdbf4b10236e`)
exposed a cross-platform dataset-integrity defect. Both Ubuntu core jobs
(Python 3.10 and 3.13) failed at the first source hash because the manifest
had been generated from Windows CRLF working-tree bytes while Linux checked
out LF bytes. Windows core and both UI matrix jobs passed. Both security jobs
failed only on the already documented Pillow 13.0.0 / CVE-2026-137940 audit
finding. The manifest now defines newline-normalized SHA-256 and validation
normalizes CRLF/CR to LF; a focused regression exercises CRLF input on all
platforms. On follow-up commit
`d4a2d5691d788f3e6d2b2462ad35e1e235099088`, all core matrix jobs passed:
Ubuntu Python 3.10/3.13 and Windows Python 3.10/3.13. Both UI jobs (Python
3.10/3.13) also passed. The push run and PR run both failed only in the
security job on Pillow 13.0.0 / CVE-2026-137940; no test, UI, or other security
finding failed.

- [Push CI run](https://github.com/Data-Sharma/evidencegraph-rag/actions/runs/52603116041)
- [PR CI run](https://github.com/Data-Sharma/evidencegraph-rag/actions/runs/52603125396)

For the independent-review infrastructure commit
`dfb29d21a1bcc47e103c0c0187191dd8ee914d6d`, both push and PR workflows have
completed. All six core/UI test jobs passed in each run: Ubuntu and Windows,
Python 3.10 and 3.13, plus UI Python 3.10 and 3.13. Bandit passed in the
security jobs. Both security jobs failed only because pip-audit reported
Pillow 13.0.0 / CVE-2026-137940; no test or other security finding failed.

- [Push CI run](https://github.com/Data-Sharma/evidencegraph-rag/actions/runs/52607136452)
- [PR CI run](https://github.com/Data-Sharma/evidencegraph-rag/actions/runs/52607145726)

## Conclusion

The historical verifier meets 100% abstention recall only by rejecting 51 of
57 historical answerable records. The development/validation pilot produces
different failure patterns for all candidates and cannot validate a
production-policy change. No production verifier threshold or routing logic
was tuned. The next scientific step is independent blind annotation and
adjudication of the pilot (especially contradictions, partial answers, and
negative examples) before expanding toward 150 examples or selecting a model.
