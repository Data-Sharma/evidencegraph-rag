# Source and rights inventory

**Status: incomplete; not a legal clearance or a license grant.** The
repository has no `LICENSE`, `COPYING`, `NOTICE`, `AUTHORS`, or copyright
manifest. Do not infer permission to redistribute from files being present in
Git. This inventory records what is and is not documented in the repository;
maintainer and contributor confirmation remains required.

| Material | Repository evidence | Rights status and next action |
|---|---|---|
| Application source, tests, and documentation | Tracked in this repository; no project license or contributor rights manifest was found. | Ownership, contribution authority, and redistribution terms are unverified. Obtain maintainer/contributor confirmation before selecting a license. |
| `examples/sample_documents/` | Includes a technical operations sample with repeated synthetic-looking context; no source URL, author, or license metadata accompanies it. | Treat provenance as unknown until the author confirms authorship or records the source and compatible terms. |
| `evaluation/fixtures/`, `evaluation/heldout/`, and `evaluation/heldout_hard_negatives/` | Existing docs describe these as small synthetic corpora and separately authored questions; question records contain relevance rationales but no document-source manifests. | Synthetic description is not proof of authorship or rights. Record who authored each document/question set, whether external material was used, and the applicable terms. Existing labels and results are not altered by this inventory. |
| `evaluation/answerability_v2/` | A new 30-record agent-generated pilot uses split-specific synthetic documents, exact evidence quotes, SHA-256 hashes, and per-document provenance entries in `SOURCE_MANIFEST.json`. | No external source was intentionally used when drafting these documents. This is not a rights grant: maintainer confirmation of authorship/ownership and a licensing decision remain required; all annotations are provisional and unreviewed. |
| Research references in `docs/RESEARCH.md` | Bibliographic URLs point to papers and a paper PDF; the repository does not include those works as source text. | Citations are references, not a rights review. Verify citation accuracy and any quotation or figure use separately. |
| Runtime and optional dependencies | Declared as package ranges in `pyproject.toml`; a complete versioned transitive license inventory is not checked in. | Generate and review an SBOM/license report for the exact release artifacts. Package metadata alone does not establish project-wide compatibility. |
| Optional Sentence Transformers model | The configured model ID and revision are recorded by the embedding configuration; model weights are not part of the tracked source corpus. The pinned `sentence-transformers/all-MiniLM-L6-v2` model card identifies Apache-2.0. | Keep the exact revision and upstream terms with any deployment artifact; maintainer review is still required before redistribution or commercial use. The model-card license does not license project source or datasets. |

## Required follow-up

1. Obtain written authorship/source attestations for project and evaluation
   materials, recording URLs and license terms for any adapted text.
2. Record dataset and model provenance in machine-readable manifests; keep
   generated passage IDs and hashes distinct from human judgments.
3. Generate an SBOM and dependency-license inventory from the exact wheel and
   optional deployment profiles.
4. Ask the maintainer to select and authorize a project license only after the
   rights review is complete.

Use the [maintainer source-rights confirmation checklist](MAINTAINER_SOURCE_RIGHTS_CHECKLIST.md)
to record the evidence and approvals for each item.

No independent answer-correctness or relevance-label reviewer is recorded by
this inventory. The current datasets and generated evaluation metrics do not
constitute independent review.
