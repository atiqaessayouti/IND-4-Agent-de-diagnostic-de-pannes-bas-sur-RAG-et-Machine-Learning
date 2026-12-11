import pytest

from src.metrics import BASELINE
from src.protocol import SEEDS
from src.review import (
    ERROR_CATEGORIES,
    build_review,
    review_summary,
)


def make_row(method, prediction, ground_truth, citations=None, review=None):
    return {
        "seed": SEEDS[0],
        "method": method,
        "block_id": "blk_test_001",
        "prediction": prediction,
        "ground_truth": ground_truth,
        "citation_ids": citations or [],
        "review": review or {
            "hallucination": None,
            "source_support": None,
            "error_category": None,
            "notes": "",
        },
    }


def test_build_review_includes_agent_and_baseline_errors():
    rows = [
        make_row("llm_rag", "Normal", "Normal"),
        make_row(BASELINE, "Anomaly", "Normal"),
        make_row(BASELINE, "Normal", "Normal"),
    ]
    sessions = {"blk_test_001": {"events": ["event one"]}}

    result = list(build_review(rows, sessions))

    assert len(result) == 2
    assert result[0]["method"] == "llm_rag"
    assert result[1]["method"] == BASELINE
    assert result[0]["events"] == ["event one"]
    assert result[0]["review"]["hallucination"] is None


def test_build_review_ignores_other_seeds():
    row = make_row("llm_rag", "Normal", "Normal")
    row["seed"] = SEEDS[1]

    result = list(build_review([row], {"blk_test_001": {"events": []}}))

    assert result == []


def test_review_summary_calculates_rates():
    rows = [
        make_row(
            "llm_rag", "Normal", "Normal",
            citations=["HDFS-01"],
            review={
                "hallucination": False,
                "source_support": True,
                "error_category": None,
                "notes": "",
            },
        ),
        make_row(
            "llm_rag", "Anomaly", "Normal",
            citations=["HDFS-02"],
            review={
                "hallucination": True,
                "source_support": False,
                "error_category": "routine_event_misread",
                "notes": "",
            },
        ),
    ]

    result = review_summary(rows)["llm_rag"]

    assert result["n_reviewed"] == 2
    assert result["n_valid_agent_outputs_reviewed"] == 2
    assert result["n_responses_with_citations_reviewed"] == 2
    assert result["hallucination_rate_on_valid_responses"] == 0.5
    assert result["source_support_rate_on_responses_with_citations"] == 0.5
    assert result["error_categories"] == {"routine_event_misread": 1}


def test_review_summary_rejects_missing_hallucination_annotation():
    row = make_row("llm_rag", "Normal", "Normal")

    with pytest.raises(ValueError, match="hallucination"):
        review_summary([row])


def test_review_summary_rejects_missing_source_support():
    row = make_row(
        "llm_rag", "Normal", "Normal",
        citations=["HDFS-01"],
        review={
            "hallucination": False,
            "source_support": None,
            "error_category": None,
            "notes": "",
        },
    )

    with pytest.raises(ValueError, match="source_support"):
        review_summary([row])


def test_review_summary_rejects_invalid_error_category():
    row = make_row(
        "llm_rag", "Anomaly", "Normal",
        review={
            "hallucination": False,
            "source_support": None,
            "error_category": "unknown_category",
            "notes": "",
        },
    )

    with pytest.raises(ValueError, match="error_category"):
        review_summary([row])


def test_review_summary_excludes_invalid_outputs_from_hallucination_rate():
    rows = [
        make_row(
            "llm_rag", "Invalid", "Normal",
            review={
                "hallucination": None,
                "source_support": None,
                "error_category": "invalid_model_output",
                "notes": "",
            },
        ),
        make_row(
            "llm_rag", "Normal", "Normal",
            review={
                "hallucination": False,
                "source_support": None,
                "error_category": None,
                "notes": "",
            },
        ),
    ]

    result = review_summary(rows)["llm_rag"]

    assert result["n_reviewed"] == 2
    assert result["n_valid_agent_outputs_reviewed"] == 1
    assert result["hallucination_rate_on_valid_responses"] == 0.0


def test_error_categories_are_defined():
    assert "other" in ERROR_CATEGORIES
    assert "invalid_model_output" in ERROR_CATEGORIES
