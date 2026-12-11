import pytest

from src.protocol import (
    EVAL_PER_LABEL,
    SEEDS,
    TRAIN_COUNTS,
    VALIDATION_COUNTS,
    split_incidents,
)
from src.data.build_dataset import LABELS


def make_labels():
    labels = {}
    for label in LABELS:
        count = (
            2 * EVAL_PER_LABEL
            + TRAIN_COUNTS[label]
            + VALIDATION_COUNTS[label]
        )
        for index in range(count):
            labels[f"{label}_{index}"] = label
    return labels


def test_split_sizes_and_class_balance():
    labels = make_labels()
    test, preview, splits = split_incidents(labels)

    assert len(test) == 2 * EVAL_PER_LABEL
    assert len(preview) == 2 * EVAL_PER_LABEL
    assert len(set(test)) == len(test)
    assert len(set(preview)) == len(preview)

    for label in LABELS:
        assert sum(labels[item] == label for item in test) == EVAL_PER_LABEL
        assert sum(labels[item] == label for item in preview) == EVAL_PER_LABEL

    assert set(test).isdisjoint(preview)

    for seed in SEEDS:
        train = splits[seed]["train"]
        validation = splits[seed]["validation"]

        assert len(train) == sum(TRAIN_COUNTS.values())
        assert len(validation) == sum(VALIDATION_COUNTS.values())

        assert len(set(train)) == len(train)
        assert len(set(validation)) == len(validation)

        assert set(train).isdisjoint(validation)
        assert set(train).isdisjoint(test)
        assert set(train).isdisjoint(preview)
        assert set(validation).isdisjoint(test)
        assert set(validation).isdisjoint(preview)

        for label in LABELS:
            assert sum(labels[item] == label for item in train) == TRAIN_COUNTS[label]
            assert sum(labels[item] == label for item in validation) == VALIDATION_COUNTS[label]


def test_split_is_reproducible():
    labels = make_labels()

    first = split_incidents(labels)
    second = split_incidents(labels)

    assert first == second


def test_split_rejects_insufficient_dataset():
    labels = make_labels()
    labels.pop(next(iter(labels)))

    with pytest.raises(ValueError, match="HDFS needs at least"):
        split_incidents(labels)
