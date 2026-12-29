# Answerability and abstention

The service keeps retrieved evidence available even when it declines to give a
definitive response. Evidence state and answerability are deliberately separate:

- `state` retains the existing retrieval/evidence-assessment meaning.
- `evidence_available`, `retrieved_passage_ids`, `evidence_text`, citations, and
  the graph expose retrieval independently from the response decision.
- `answerability_assessment` is `supported`, `insufficient`, `contradictory`,
  or `unassessed`; `abstained` is the response decision.
- `answer_generation` identifies a supported extractive response or no response.
- `factual_verification` remains `not_performed`. Claims are never marked
  verified by the offline verifier.

The deterministic offline verifier checks query-specific lexical requirements,
whether required terms occur together in a sentence, requested numeric detail,
named-entity candidates for selected question shapes, and positive/negative
evidence for yes/no questions. It records matched passage IDs, missing facts,
and supporting sentence text. On unassessed evidence it uses this response:

> Potentially relevant evidence was retrieved, but there is insufficient verified support to provide a definitive answer.

This is a conservative heuristic, not natural-language entailment, calibrated
confidence, or proof of factual correctness. Lexical aliases and sentence
boundaries can cause false abstentions; topical overlap and simple negation
checks can still produce false support or miss more complex contradictions.
An extractive response therefore remains explicitly unverified. The policy does
not change retrieval algorithms, production routing, or the meaning of
`EvidenceState`.

## Evaluation

Use the existing application-path evaluator with a new output file:

```powershell
.\.venv\Scripts\python.exe -m evidencegraph.answerability_evaluation `
  --documents evaluation\heldout\documents `
  --questions evaluation\heldout\questions.jsonl `
  --output data\results\answerability-heldout-new.json
```

The report includes the abstention-positive confusion matrix, precision,
recall, F1, false-abstention and missed-abstention rates, evidence retrieval
coverage, and definitive-answer coverage. Existing datasets are small,
synthetic, and not independent test data for this heuristic. Results are
descriptive; they do not establish generalization or factual correctness.
Freeze the policy using separately authored development and validation data,
then evaluate once on a fresh, independently reviewed test set. Do not use
held-out questions or labels to tune thresholds or logic.
