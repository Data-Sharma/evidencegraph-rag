# Proposed local alpha release notes

**Status: draft only. This is not a published release.**

EvidenceGraph RAG is an offline-first research prototype for inspecting
retrieval evidence. It offers BM25, deterministic token overlap, an isolated
opt-in semantic retrieval workflow, citations, and a persisted evidence graph.
The default API route remains lexical. Semantic embeddings are not generated
during API startup or ordinary retrieval.

## Important limitations

- The response generator quotes retrieved excerpts; it does not verify
  entailment or factual correctness.
- Nonempty retrieval is generally `unassessed`; current abstention behavior
  misses all seven labeled-unanswerable examples in the existing application
  evaluation sets.
- The evaluation sets are small and synthetic. They do not establish
  statistical significance or general model superiority.
- The API is unauthenticated and single-user. Do not expose it to untrusted
  networks.
- The optional Streamlit UI environment currently has a pip-audit finding for
  Pillow 13.0.0 (CVE-2026-137940); no fixed version is listed in the advisory.
- Dataset provenance, independent answer-correctness adjudication, licensing,
  and remote CI evidence remain release blockers.

## Local validation

The current validation evidence is maintained in
[`audit/PHASE3_RESEARCH_VALIDATION.md`](audit/PHASE3_RESEARCH_VALIDATION.md).
Maintainers must review the release checklist and approve licensing and
publication before these notes can describe an actual alpha release.
