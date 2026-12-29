from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from .models import AnswerabilityState, RetrievalResult
from .text import tokenize

_STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "been",
    "before",
    "between",
    "both",
    "but",
    "by",
    "can",
    "could",
    "did",
    "do",
    "does",
    "for",
    "from",
    "has",
    "have",
    "how",
    "in",
    "into",
    "is",
    "it",
    "may",
    "of",
    "on",
    "or",
    "the",
    "their",
    "this",
    "those",
    "through",
    "to",
    "was",
    "were",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "will",
    "with",
    "would",
}
_SLOT_WORDS = {
    "action",
    "amount",
    "component",
    "database",
    "engine",
    "exact",
    "field",
    "limit",
    "measurement",
    "model",
    "number",
    "objective",
    "percentage",
    "percent",
    "provider",
    "rate",
    "service",
    "system",
    "target",
    "threshold",
    "value",
    "vendor",
}
_NUMBER_WORDS = {
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
    "twenty",
    "thirty",
    "forty",
    "fifty",
    "sixty",
    "seventy",
    "eighty",
    "ninety",
    "hundred",
    "thousand",
    "first",
    "second",
    "third",
}
_NUMERIC_CUES = {
    "amount",
    "count",
    "deadline",
    "delay",
    "duration",
    "long",
    "many",
    "much",
    "number",
    "objective",
    "percentage",
    "percent",
    "rate",
    "target",
    "threshold",
    "time",
}
_NEGATIONS = {"cannot", "can't", "never", "no", "not", "without"}
_ENTITY_RE = re.compile(
    r"\b(?:[A-Z]{2,}[A-Za-z0-9._-]*|[A-Z][a-z]+(?:[A-Z][A-Za-z0-9]*)?(?:[-._][A-Za-z0-9]+)*)\b"
)
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?(?:%|ms|s|m|h|d)?\b", re.IGNORECASE)
_POLAR_QUESTION_RE = re.compile(
    r"^\s*(?:are|can|could|did|do|does|had|has|have|is|should|was|were|will|would)\b",
    re.IGNORECASE,
)


def _canonical_term(token: str) -> str:
    aliases = {
        "authorization": "authorize",
        "authorizes": "authorize",
        "authorized": "authorize",
        "encryption": "encrypt",
        "encrypted": "encrypt",
        "extraction": "extract",
        "fusion": "fuse",
        "proof": "prove",
        "relevance": "relevant",
        "verification": "verify",
        "verified": "verify",
    }
    if token in aliases:
        return aliases[token]
    if len(token) > 5 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 5 and token.endswith("ing"):
        stem = token[:-3]
        return stem[:-1] if len(stem) > 2 and stem[-1] == stem[-2] else stem
    if len(token) > 4 and token.endswith("ed"):
        return token[:-2]
    if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
        return token[:-1]
    return token


def _terms(text: str) -> set[str]:
    terms: set[str] = set()
    for token in tokenize(text):
        if token in _STOP_WORDS:
            continue
        for part in token.replace("_", "-").split("-"):
            if part:
                canonical = _canonical_term(part)
                if canonical not in _STOP_WORDS:
                    terms.add(canonical)
    return terms


def _question_clauses(question: str) -> list[str]:
    clauses = re.split(r"\s*,\s*and\s+|\s*;\s*", question.strip().rstrip("?"), flags=re.IGNORECASE)
    return [clause.strip() for clause in clauses if clause.strip()]


def _entity_type(terms: set[str]) -> str | None:
    if "vendor" in terms:
        return "vendor"
    if "provider" in terms:
        return "provider"
    if "model" in terms:
        return "model"
    if "database" in terms or "engine" in terms:
        return "database"
    if "component" in terms:
        return "component"
    return None


def _named_candidates(sentence: str, question_terms: set[str], entity_type: str) -> list[str]:
    cues = {
        "component": {"api", "component", "worker"},
        "database": {"database", "engine", "store", "use"},
        "model": {"embedding", "model", "revision"},
        "provider": {"host", "hosted", "provider", "provided", "provide", "supply"},
        "vendor": {"host", "hosted", "provider", "provided", "provide", "supply", "vendor"},
    }[entity_type]
    if not _terms(sentence).intersection(cues):
        return []
    candidates = []
    for candidate in _ENTITY_RE.findall(sentence):
        if candidate.casefold() in {"a", "an", "the", "this", "these", "those"}:
            continue
        if _terms(candidate) <= question_terms:
            continue
        candidates.append(candidate)
    return candidates


@dataclass(frozen=True)
class RequirementCheck:
    clause: str
    required_terms: tuple[str, ...]
    missing_terms: tuple[str, ...]
    numeric_required: bool
    numeric_found: bool
    entity_type: str | None
    entity_candidates: tuple[str, ...]
    matched_passage_ids: tuple[str, ...]
    missing_facts: tuple[str, ...]
    evidence_polarities: tuple[str, ...]
    supporting_sentences: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "clause": self.clause,
            "required_terms": list(self.required_terms),
            "missing_terms": list(self.missing_terms),
            "numeric_required": self.numeric_required,
            "numeric_found": self.numeric_found,
            "entity_type": self.entity_type,
            "entity_candidates": list(self.entity_candidates),
            "matched_passage_ids": list(self.matched_passage_ids),
            "missing_facts": list(self.missing_facts),
            "evidence_polarities": list(self.evidence_polarities),
            "supporting_sentences": list(self.supporting_sentences),
        }


@dataclass(frozen=True)
class AnswerabilityAssessment:
    state: AnswerabilityState
    requirements: tuple[RequirementCheck, ...]
    supporting_passage_ids: tuple[str, ...]
    missing_facts: tuple[str, ...]
    answer_text: str | None
    reason: str

    def as_dict(self) -> dict[str, object]:
        return {
            "state": self.state.value,
            "requirements": [requirement.as_dict() for requirement in self.requirements],
            "supporting_passage_ids": list(self.supporting_passage_ids),
            "missing_facts": list(self.missing_facts),
            "reason": self.reason,
        }


class OfflineAnswerabilityVerifier:
    """Conservative lexical checks for evidence requirements; not an entailment model."""

    def assess(self, question: str, results: Sequence[RetrievalResult]) -> AnswerabilityAssessment:
        if not results:
            return AnswerabilityAssessment(
                AnswerabilityState.INSUFFICIENT,
                (),
                (),
                ("No evidence was retrieved.",),
                None,
                "No retrieved passages were available to assess.",
            )

        checks: list[RequirementCheck] = []
        all_supporting_ids: set[str] = set()
        all_sentences: list[str] = []
        clauses = _question_clauses(question)
        for clause in clauses:
            clause_terms = _terms(clause)
            required_terms = clause_terms - _STOP_WORDS - _SLOT_WORDS
            if not required_terms:
                continue
            numeric_required = bool(
                clause_terms.intersection(_NUMBER_WORDS | _NUMERIC_CUES)
                or _NUMBER_RE.search(clause)
            )
            entity_type = _entity_type(clause_terms)
            corpus_terms = set().union(*(_terms(result.passage.text) for result in results))
            missing_terms = required_terms - corpus_terms
            missing_facts = [
                f"Evidence does not contain required term '{term}'."
                for term in sorted(missing_terms)
            ]
            matched_passage_ids: set[str] = set()
            candidate_sentences: list[str] = []
            numeric_found = False
            entity_candidates: set[str] = set()
            polarities: set[str] = set()
            complete_sentences: list[str] = []

            for result in results:
                sentences = [
                    sentence.strip()
                    for sentence in _SENTENCE_RE.split(result.passage.text)
                    if sentence.strip()
                ]
                if not sentences:
                    sentences = [result.passage.text]
                for sentence in sentences:
                    sentence_terms = _terms(sentence)
                    if not required_terms <= sentence_terms:
                        continue
                    candidate_sentences.append(sentence)
                    has_number = bool(
                        _NUMBER_RE.search(sentence) or sentence_terms.intersection(_NUMBER_WORDS)
                    )
                    numeric_found = numeric_found or (numeric_required and has_number)
                    candidates = (
                        _named_candidates(sentence, clause_terms, entity_type)
                        if entity_type is not None
                        else []
                    )
                    entity_candidates.update(candidates)
                    if (not numeric_required or has_number) and (entity_type is None or candidates):
                        matched_passage_ids.add(result.passage.id)
                        complete_sentences.append(sentence)
                        polarities.add(
                            "negative" if sentence_terms.intersection(_NEGATIONS) else "positive"
                        )

            if required_terms and not candidate_sentences and not missing_terms:
                missing_facts.append(
                    "Required terms are not supported together in one evidence sentence."
                )
            if numeric_required and not numeric_found:
                missing_facts.append("A numerical value required by the question was not found.")
            if entity_type is not None and not entity_candidates:
                missing_facts.append(f"No named {entity_type} candidate was found in the evidence.")
            if not matched_passage_ids and candidate_sentences and not missing_facts:
                missing_facts.append(
                    "The evidence does not satisfy all answer-shape requirements together."
                )

            checks.append(
                RequirementCheck(
                    clause=clause,
                    required_terms=tuple(sorted(required_terms)),
                    missing_terms=tuple(sorted(missing_terms)),
                    numeric_required=numeric_required,
                    numeric_found=numeric_found,
                    entity_type=entity_type,
                    entity_candidates=tuple(sorted(entity_candidates)),
                    matched_passage_ids=tuple(sorted(matched_passage_ids)),
                    missing_facts=tuple(missing_facts),
                    evidence_polarities=tuple(sorted(polarities)),
                    supporting_sentences=tuple(dict.fromkeys(complete_sentences)),
                )
            )
            all_supporting_ids.update(matched_passage_ids)
            all_sentences.extend(complete_sentences)

        if not checks:
            return AnswerabilityAssessment(
                AnswerabilityState.UNASSESSED,
                (),
                (),
                ("No question-specific requirements could be extracted.",),
                None,
                "The question did not yield assessable evidence requirements.",
            )

        polar_question = bool(_POLAR_QUESTION_RE.match(question))
        contradictory = polar_question and any(
            {"negative", "positive"} <= set(check.evidence_polarities) for check in checks
        )
        missing_fact_tuple = tuple(
            dict.fromkeys(fact for check in checks for fact in check.missing_facts)
        )
        if contradictory:
            state = AnswerabilityState.CONTRADICTORY
            reason = "Retrieved evidence contains both positive and negative support for a yes/no question."
        elif missing_fact_tuple:
            state = AnswerabilityState.INSUFFICIENT
            reason = "At least one question-specific evidence requirement is missing."
        elif len(checks) != len(clauses):
            state = AnswerabilityState.UNASSESSED
            reason = "At least one question clause could not be assessed."
        else:
            state = AnswerabilityState.SUPPORTED
            reason = "Every extracted question-specific requirement has matching passage text."

        answer_text = (
            " ".join(dict.fromkeys(all_sentences))
            if state is AnswerabilityState.SUPPORTED
            else None
        )
        return AnswerabilityAssessment(
            state=state,
            requirements=tuple(checks),
            supporting_passage_ids=tuple(sorted(all_supporting_ids)),
            missing_facts=missing_fact_tuple,
            answer_text=answer_text,
            reason=reason,
        )
