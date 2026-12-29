# Answerability v2 annotation guide

## Unit of annotation

Annotate one question against only its listed source documents. Use the
requested answer as the unit: a relevant passage is not sufficient if a
required answer component is missing.

## Labels

- `fully_supported`: every required answer component is supported by cited
  evidence, with no unresolved conflict or material ambiguity.
- `partially_supported`: some requested components have evidence, but at least
  one material component is missing. Expected policy: abstain from a
  definitive complete answer; a future product may separately present the
  supported partial evidence.
- `contradictory`: listed sources provide incompatible evidence for the same
  requested fact, without an established authority or temporal resolution.
- `ambiguous`: the question has multiple materially different interpretations
  that the listed evidence cannot disambiguate.
- `unanswerable`: the listed evidence does not establish the requested fact.

Do not treat lexical overlap, a matching number, or a plausible inference as
support. Preserve negation, units, temporal scope, entity identity, and
qualifiers. For multi-part questions, enumerate each required component.

## Evidence spans

Every quote must match its source document exactly. Use `support` for text
that entails a required component, `contradiction` for text that conflicts
with it, and `context` for relevant but non-answering material. A contextual
span is not a supporting label. Record the smallest sufficient complete
sentence or adjacent sentences.

## Provisional authorship

Current labels and answers are AI-generated drafts. They are not independent
annotations. Reviewers should first use `review/independent_annotation.csv`,
which omits proposed labels and answers, and record their own decision before
seeing the adjudication worksheet.
