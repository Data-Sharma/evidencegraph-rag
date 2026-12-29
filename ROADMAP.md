# Roadmap

This is a research prototype roadmap, not a release commitment.

## Research gates

1. Establish an answer-correctness and abstention annotation protocol, recruit
   independent reviewers, and record source provenance and licensing.
2. Freeze development/validation/test splits with document-level and
   near-duplicate leakage checks before collecting final-test judgments.
3. Use development labels for error analysis and validation labels for
   selecting a conservative evidence threshold; keep the final test untouched.
4. Evaluate claim support, citations, partial answers, contradictions, and
   abstention on the actual service path. Report heuristic proxies separately
   from human-adjudicated outcomes.

## Engineering gates

- Improve coverage of `embedding_index.py` and
  `semantic_error_analysis.py` with behavior-focused tests.
- Run the configured CI matrix on supported Python versions and platforms.
- Configure private vulnerability reporting and complete dependency/history
  scans for the release commit.
- Obtain maintainer approval for repository ownership, dataset provenance,
  licensing, and any alpha publication.
- Keep deployments local-only until authentication, isolation, rate limits,
  and deployment hardening are designed and reviewed.
