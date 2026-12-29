# Changelog

Notable project changes are recorded here. This file does not imply a
published release.

## Unreleased

- Added application-path answerability and abstention reporting without
  treating passage relevance as factual correctness.
- Pinned the default semantic model revision and expanded embedding cache
  identity to include encoder configuration.
- Added Streamlit document management and explicit handling for API failures.
- Added question annotation guidance and schema validation.
- Declared the current FastAPI TestClient transport as a development
  dependency so a clean development install can run the API tests.
- Added local validation reports; no benchmark labels or historical result
  files were changed.

## 0.1.0

- Initial offline-first retrieval and evidence-graph prototype.
