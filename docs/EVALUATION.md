# Evaluation

## Baseline corpus

The deterministic fixture corpus is in
[`evaluation/fixtures/documents`](../evaluation/fixtures/documents). It contains eight
longer Markdown documents covering retrieval, storage, operations, security,
chunking, ingestion, evaluation, and provider boundaries. The production
900-word/120-word-overlap chunker produces 40 passages. The corpus includes
topic-specific passages plus repeated neutral background passages that act as
hard vocabulary distractors. The questions and labels are separate in
[`questions.jsonl`](../evaluation/fixtures/questions.jsonl), so expected answers
are not inserted into indexed document text or metadata.

The dataset contains 26 questions: 23 answerable questions, including paraphrases,
two-document questions, and distractor-heavy wording, and three explicitly
unanswerable questions. Each answerable record lists expected supporting passage
IDs and a `relevance_reasons` explanation. The evaluator derives IDs using the
same UTF-8 content hash and chunk-position scheme as `Store.add_document`; labels
are rejected if they do not resolve to the fixture corpus.

Run the baseline from the project root:

```powershell
.\.venv\Scripts\python.exe -m evidencegraph.evaluation
.\.venv\Scripts\python.exe -m evidencegraph.evaluation --output data\results\retrieval-baseline-expanded.json
```

Learned semantic evaluation is explicitly opt-in and requires the optional
Sentence Transformers dependency. It compares semantic retrieval with the
same corpus, questions, labels, and metrics, and writes a separate result:

```powershell
.\.venv\Scripts\python.exe -m evidencegraph.evaluation `
  --semantic --cache data\embeddings.db
```

The semantic result is written to
`data/results/retrieval-baseline-semantic.json` by default. It records the
model configuration, cache hits and misses, and semantic evaluation time.
If the optional dependency is unavailable, the command fails with a setup
error rather than substituting the deterministic token-overlap method.

The runner evaluates the existing implementations independently:

- `bm25`: `Retriever.search(..., methods=["bm25"])`
- `token_overlap`: `Retriever.search(..., methods=["dense"])`; this is not a
  learned embedding retriever.
- `hybrid`: the default BM25 plus token-overlap reciprocal-rank fusion.

All methods use the same 40 passages, questions, and `k` values (`1`, `3`, and
`5`). The evaluation path requests a full corpus ranking and applies an explicit
secondary sort of passage ID when scores tie. This does not change production
retrieval behavior; it makes evaluation ordering reproducible.

## Metrics

For each answerable question with relevant passage set `R`:

- `Recall@k = |top_k ∩ R| / |R|`
- `Precision@k = |top_k ∩ R| / k`
- `MRR` is the mean of `1 / rank` for the first relevant retrieved passage in the
  full evaluated ranking; questions with no relevant result contribute zero.

The retrieval-metric runner always returns ranked results and does not define an
abstention metric; its `abstention.status = "not_implemented"` field remains
specific to that retrieval report. Unanswerable records are retained for the
separate service-path answerability evaluation below.

## Limitations and safeguards

This remains a small, hand-labeled corpus. Although it now has 40 passages and
hard distractors, it cannot establish general retrieval quality, learned semantic
performance, or superiority of any method. Several passages are deliberately
neutral context, and the gold labels identify passages containing the answer,
not every passage with incidental vocabulary overlap. The labels and rationale
were checked against the fixture text and are not used by retrieval or query
planning. No evaluation question is inserted into the corpus, and no retrieval
thresholds are tuned against these results.

Results are not committed as claims. Run the command locally and preserve the
machine-readable output with its corpus and code revision when comparing future
retrievers.

## Application answerability and abstention

The separate
[`evidencegraph.answerability_evaluation`](../src/evidencegraph/answerability_evaluation.py)
runner exercises `EvidenceGraphService.ask()` on the existing questions and
computes an abstention-positive confusion matrix. It does not change the
retrieval metrics, labels, or production route. Run it independently for any
existing corpus; for example:

```powershell
.\.venv\Scripts\python.exe -m evidencegraph.answerability_evaluation `
  --documents evaluation\fixtures\documents `
  --questions evaluation\fixtures\questions.jsonl `
  --output data\results\answerability-development.json
```

By policy, `conflicting`, `insufficient`, and `unavailable` are abstentions.
`partial`, `sufficient`, and `unassessed` are non-abstaining responses.
`unassessed` means the application can return excerpts but has no entailment
verification; it is not evidence that the answer is correct. Citation
precision/recall are proxies against passage relevance labels, and citation
validity only checks IDs against the corpus. Selective risk, factual correctness,
unsupported-answer rate, and claim-level support remain unavailable because
the datasets have no independent claim-correctness annotations.

The evaluator records dataset hashes, runtime metadata, Git HEAD, and whether
the working tree was clean. It refuses to overwrite an existing output. The
current default model revision for new embedding runs is pinned in the encoder
configuration; historical benchmark JSON files with a null revision remain
unspecified and are not retroactively attributed to that pin.

New question files should follow the JSONL record schema in
[`evaluation/question.schema.json`](../evaluation/question.schema.json) and
the independent-review protocol in
[`ANNOTATION_GUIDE.md`](ANNOTATION_GUIDE.md). The schema validates record
shape; the evaluator additionally validates passage references and exact
rationale-to-label correspondence.

## Held-out evaluation

The independent held-out corpus is in
[`evaluation/heldout/documents`](../evaluation/heldout/documents), with labels
in [`evaluation/heldout/questions.jsonl`](../evaluation/heldout/questions.jsonl).
It contains six technical documents and 19 separately authored questions: 17
answerable and two unanswerable. The documents include lexical distractors
around deployment, security, operations, retrieval, data modeling, and testing.
Labels are passage-level, concise, and manually reviewable; they are not used by
retrieval or routing.

Run it with the same four-method command after explicitly authorizing and
installing the real semantic dependency:

```powershell
.\.venv\Scripts\python.exe -m evidencegraph.evaluation `
  --documents evaluation\heldout\documents `
  --questions evaluation\heldout\questions.jsonl `
  --semantic --cache data\embeddings-heldout.db `
  --output data\results\retrieval-heldout-semantic.json
```

The command reports per-method latency, semantic model metadata, cache counts,
and the same Recall@1/@3/@5, Precision@1/@3/@5, and MRR metrics. This is a
small human-reviewed benchmark, not a significance test. Its topics, labels,
and distractors may not represent production traffic, and no conclusion about
general superiority should be drawn from one held-out run.
