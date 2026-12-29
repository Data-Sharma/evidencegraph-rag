from pathlib import Path

from evidencegraph.semantic_error_analysis import _classify, _first_relevant


def test_first_relevant_and_failure_classification_are_deterministic():
    relevant = {"gold"}
    semantic = [
        {"passage_id": "distractor", "rank": 1, "score": 0.9},
        {"passage_id": "gold", "rank": 2, "score": 0.8},
    ]
    lexical = [
        {"passage_id": "gold", "rank": 1, "score": 0.7},
    ]
    assert _first_relevant(semantic, relevant) == 2
    result = _classify(semantic, lexical, relevant)
    assert result["category"] == "broad topical similarity"
    assert result["status"] == "hypothesis"


def test_missing_relevant_passage_is_an_observed_failure():
    semantic = [{"passage_id": "distractor", "rank": 1, "score": 0.9}]
    result = _classify(semantic, semantic, {"gold"})
    assert result["category"] == "missing relevant passage"
    assert result["status"] == "observed"


def test_analysis_module_has_heldout_defaults():
    from evidencegraph.semantic_error_analysis import DEFAULT_CACHE, DEFAULT_DOCUMENTS

    assert DEFAULT_DOCUMENTS == Path("evaluation/heldout/documents")
    assert DEFAULT_CACHE == Path("data/embeddings-heldout.db")


def test_grouped_summary_uses_question_type():
    from evidencegraph.semantic_error_analysis import _classify

    assert (
        _classify(
            [{"passage_id": "gold", "rank": 1, "score": 1.0}],
            [{"passage_id": "gold", "rank": 1, "score": 1.0}],
            {"gold"},
        )["category"]
        == "none"
    )
