import pytest

from src.experiment import validate_predictions
from src.metrics import BASELINE, NO_RETRIEVAL, RAG
from src.protocol import SEEDS


METHODS = (BASELINE, RAG, NO_RETRIEVAL)
EVALUATION = [f"blk_{i}" for i in range(100)]


def make_rows(methods):
    return [
        {
            "method": method,
            "seed": seed,
            "block_id": block_id,
        }
        for method in methods
        for seed in SEEDS
        for block_id in EVALUATION
    ]


def test_accepts_complete_full_experiment():
    rows = make_rows(METHODS)

    assert len(rows) == 900
    validate_predictions(rows, METHODS, SEEDS, EVALUATION)


def test_rejects_missing_prediction():
    rows = make_rows(METHODS)
    rows.pop()

    with pytest.raises(ValueError, match="predictions missing"):
        validate_predictions(rows, METHODS, SEEDS, EVALUATION)


def test_rejects_duplicate_prediction():
    rows = make_rows(METHODS)
    rows.append(rows[0].copy())

    with pytest.raises(ValueError, match="Duplicate prediction"):
        validate_predictions(rows, METHODS, SEEDS, EVALUATION)


def test_rejects_unexpected_method():
    rows = make_rows(METHODS)
    rows[0]["method"] = "unknown_method"

    with pytest.raises(ValueError, match="Unexpected prediction"):
        validate_predictions(rows, METHODS, SEEDS, EVALUATION)


def test_accepts_complete_baseline_only_preview():
    methods = (BASELINE,)
    rows = make_rows(methods)

    assert len(rows) == 300
    validate_predictions(rows, methods, SEEDS, EVALUATION)
