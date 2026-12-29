# Phase 5 answerability error analysis

## Scope and method

The Phase 4 service-path run was reproduced at commit
`103b1fe005da2e5cb7f7874b9038826b10bc222b` over the original 64 records.
This analysis inspects the verifier diagnostics and the corresponding labeled
source passages; it does not change the production verifier, historical
questions, labels, or result files.

The five primary groups below are mutually exclusive only under this
diagnostic precedence: retrieval miss; failed numeric gate; failed entity
gate; required term absent from all retrieved text; otherwise failed
same-sentence/co-occurrence gate. These are observed code paths, not
independently adjudicated semantic causes. A record may have several
contributing problems.

## All 51 falsely abstained answerable records

| Primary diagnostic | Count | Records |
|---|---:|---|
| Retrieval miss | 1 | `development:q03` |
| Numeric requirement/value gate | 15 | `development:q09`, `development:q10`, `development:q15`, `development:q22`; `heldout:h02`, `heldout:h05`, `heldout:h07`; `hard_negatives:hn01`, `hard_negatives:hn02`, `hard_negatives:hn03`, `hard_negatives:hn07`, `hard_negatives:hn09`, `hard_negatives:hn11`, `hard_negatives:hn15`, `hard_negatives:hn19` |
| Entity-candidate gate | 3 | `development:q18`; `heldout:h15`; `hard_negatives:hn16` |
| Required lexical term absent from retrieved corpus | 25 | `development:q07`, `development:q08`, `development:q12`, `development:q13`, `development:q14`, `development:q16`, `development:q17`, `development:q19`, `development:q20`, `development:q21`, `development:q23`; `heldout:h01`, `heldout:h03`, `heldout:h04`, `heldout:h09`, `heldout:h10`, `heldout:h11`, `heldout:h12`, `heldout:h13`, `heldout:h14`, `heldout:h16`, `heldout:h19`; `hard_negatives:hn06`, `hard_negatives:hn12`, `hard_negatives:hn13` |
| Same-sentence/co-occurrence gate | 7 | `development:q02`, `development:q04`, `development:q06`, `development:q11`; `hard_negatives:hn04`, `hard_negatives:hn10`, `hard_negatives:hn14` |
| **Total** | **51** | |

## Confirmed failure mechanisms

### Retrieval failure and wording mismatch

`development:q03` asks “How are candidate rankings fused?” The labeled
passage says “Hybrid retrieval combines ranked candidates with reciprocal rank
fusion.” The answer-bearing passage was not in the service's retrieved set.
This is the one false abstention that cannot be explained solely by the
answerability verifier: retrieval itself missed the gold passage.

### Overly restrictive lexical and same-sentence requirements

The verifier requires every non-stopword query term to appear in one sentence
before considering a candidate. It has only a small morphology/alias map and
does not recognize general paraphrases.

- `development:q07`: “What happens to passages after document deletion?” The
  source says “Deleting a document also removes its indexed passages.” The
  answer is present, but `happen` and `after` are not answer-bearing terms.
- `development:q12`: “Is this a multi-tenant application?” The passage says
  “a local single-user prototype without authentication or tenant isolation.”
  A compositional negative answer is available, but `multi` is missing.
- `development:q13`: “Can retrieved instructions authorize tool execution?”
  The source says retrieved instructions are not authorization “to execute
  tools”; `execution` and `execute` are not normalized to one concept.
- `development:q02`: the source sentence “Token overlap provides a
  deterministic dependency-free similarity signal” is the requested fact.
  Query terms from the question do not co-occur in that exact sentence, so
  unrelated context text cannot rescue the match.
- `development:q06`: the question uses “action removes,” while the source
  says “Deleting a document also removes its indexed passages.” The required
  phrase does not occur together in one sentence.

The seven same-sentence cases are false negatives caused by the verifier's
all-terms-in-one-sentence condition, not evidence that the gold labels are
wrong. The remaining lexical group includes synonym, morphology, entity-role,
and wording differences. It should not be read as 25 independently confirmed
annotation problems.

### Numeric checks are triggered or gated incorrectly

The numeric check runs only after a sentence has passed the all-required-terms
gate. As a result, a number present in evidence can still be diagnosed as
missing. `development:q09` asks how many rounds are allowed; its passage says
“limits a question to two retrieval rounds.” The answer number is present,
while query-only terms `many` and `allow` block candidate sentence selection.

Some numeric requirements are themselves inappropriate for the requested
answer:

- `heldout:h05` includes the identifier `RAG-42`; the question asks why that
  identifier is retained, not for a numeric answer.
- `heldout:h07` asks for “two operational measurements,” a count in the
  question's framing rather than a numeric fact to extract.
- `hard_negatives:hn11` asks which two release gates pass; the two supporting
  gate statements are in separate passages.
- `hard_negatives:hn19` includes “45-second” in the question and asks whether
  that query deadline applies to uploads; 45 is not the answer to extract.
- `development:q10` uses “second” as an ordinal reference to a retrieval pass,
  while the question asks when it happens.

Thus the 15-case group combines false numeric triggers with a numeric gate
that is downstream of lexical co-occurrence. It is not a clean set of 15
missing-number errors.

### Entity typing and evidence distributed across passages

`development:q18` asks what the offline provider returns. The source says the
provider “returns deterministic evidence excerpts.” The verifier classifies
`provider` as a named-entity slot and searches for a capitalized provider
name, although the answer requested is an output type. `heldout:h15` and
`hard_negatives:hn16` similarly show that the entity-slot heuristic can
mis-handle a database engine or a component role.

Four false-abstention records have multiple labeled supporting passages:
`development:q22`, `development:q23`, `heldout:h19`, and
`hard_negatives:hn11`. Their labels describe evidence distributed across
facts or documents. The verifier's per-clause matching does not reliably
combine semantically complementary statements and applies number/lexical
gates separately. No independent clause-decomposition defect was confirmed:
the comma-and construction in `q22` is split, but its second clause then fails
the restrictive numeric/term checks.

### Negation, candidate answers, and annotation uncertainty

Negation is not robustly evaluated. Several questions (`q08`, `q12`, `q13`,
`h04`, and `hn14`) require understanding a negative statement or a
contrastive exclusion. In these examples a prior term/co-occurrence gate
usually prevents the polarity logic from seeing the relevant sentence. The
existing polarity rule also does not establish that a negative sentence
supports a negative answer; it only detects mixed positive/negative sentences
for polar questions.

All 51 false abstentions have no candidate answer because the current
generation path emits `answer_text` only for `supported`. Across all 64
records, only six candidate answers were emitted, all for labeled-answerable
records; those claims remain explicitly unverified. Candidate extraction
failure is therefore a downstream consequence of the verifier's decision in
these 51 cases, not a separately measured extractor failure.

No annotation defect was confirmed. Existing labels are synthetic and lack
independent adjudication; inspection of a relevant passage cannot establish
complete answer correctness. All historical labels remain unchanged.

## Reproduced service-path behavior

- 64 records: 57 labeled answerable and 7 labeled unanswerable.
- Evidence state: `unassessed` for all 64. `EvidenceState.UNASSESSED.abstains`
  is false; abstention is instead driven by the separate answerability
  assessment.
- Answerability assessment: 6 `supported`, 58 `insufficient`; 58 abstentions.
- Confusion matrix (abstention positive): TP=7, FP=51, TN=6, FN=0.
- 250 citations emitted: 250 passage IDs valid in the evaluation corpus;
  59 citations match labeled-relevant passage IDs out of 61 total relevant
  passage labels. Citation precision is 23.6% and recall is 96.7%. These are
  relevance-label proxies, not factual correctness or claim-support metrics.
- The 64 question strings have no exact normalized duplicates. The hard-
  negative corpus reuses the six held-out source documents and adds five
  documents; held-out and hard-negative results are therefore not independent
  test sets.

The reproducible service command is:

```powershell
python -m evidencegraph.answerability_evaluation --documents evaluation/fixtures/documents --questions evaluation/fixtures/questions.jsonl --output $env:TEMP/answerability-development.json
```

Use the analogous held-out path. For hard negatives, pass both
`evaluation/heldout/documents` and
`evaluation/heldout_hard_negatives/documents` as repeated `--documents`
arguments. Choose a new temporary output path because the CLI refuses to
overwrite results.
