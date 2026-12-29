# Maintainer source-rights confirmation checklist

This checklist is for maintainer confirmation, not a license grant or legal
clearance. Leave every item unchecked until the named maintainer has verified
the evidence and recorded a decision.

- [ ] **Repository code, tests, and docs:** confirm authorship, contributor
      authority, employer/third-party ownership constraints, and permission to
      redistribute each contribution.
- [ ] **Sample and evaluation documents/questions:** confirm who authored
      each corpus, whether source text was adapted, and that question,
      evidence-quote, and label redistribution is permitted. For the
      `answerability_v2` synthetic pilot, confirm maintainer ownership and
      intended terms; “synthetic” alone is not proof of rights.
- [ ] **Existing datasets/results:** verify provenance and redistribution
      rights separately for development, held-out, and hard-negative data.
      Preserve historical labels and outputs while recording any restrictions.
- [ ] **Dependencies:** generate an SBOM and license inventory for core,
      development, semantic, and UI profiles from the exact release artifacts;
      review transitive dependencies and notices.
- [ ] **Models and weights:** verify the exact model ID/revision, model-card
      license, upstream terms, and whether redistribution of weights or
      derived artifacts is allowed. A model license does not license this
      repository or its datasets.
- [ ] **Release contents:** identify any bundled third-party text, images,
      marks, notices, attribution requirements, and redistribution limits.
- [ ] **Maintainer approval:** record who approved the rights review, the
      evidence/URLs, date, and any unresolved ownership questions. Select or
      change a project license only after explicit maintainer approval.

Current status: project license and several source-ownership/redistribution
questions remain unresolved. Do not publish a package or claim rights
clearance based solely on this checklist.
