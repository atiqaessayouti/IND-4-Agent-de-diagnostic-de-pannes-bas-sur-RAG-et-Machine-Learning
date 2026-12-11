import json

import pytest

from src.agent import parse_response
from src.data.build_dataset import LABELS


def valid_response():
    return {
        "label": next(iter(LABELS)),
        "explanation": "The logs show normal HDFS operations.",
        "log_event_ids": [1, 2],
        "citation_ids": ["HDFS-01"],
    }


def test_parse_valid_response():
    raw = json.dumps(valid_response())

    result = parse_response(raw)

    assert result == valid_response()


@pytest.mark.parametrize("raw", [
    "",
    "not a json",
    "{invalid json}",
])
def test_parse_rejects_invalid_json(raw):
    assert parse_response(raw) is None


def test_parse_rejects_missing_key():
    response = valid_response()
    del response["citation_ids"]

    assert parse_response(json.dumps(response)) is None


def test_parse_rejects_extra_key():
    response = valid_response()
    response["extra"] = "unexpected"

    assert parse_response(json.dumps(response)) is None


def test_parse_rejects_invalid_label():
    response = valid_response()
    response["label"] = "Unknown"

    assert parse_response(json.dumps(response)) is None


@pytest.mark.parametrize("explanation", ["", "   ", None])
def test_parse_rejects_empty_or_invalid_explanation(explanation):
    response = valid_response()
    response["explanation"] = explanation

    assert parse_response(json.dumps(response)) is None


def test_parse_rejects_boolean_as_event_id():
    response = valid_response()
    response["log_event_ids"] = [True]

    assert parse_response(json.dumps(response)) is None


def test_parse_rejects_non_integer_event_id():
    response = valid_response()
    response["log_event_ids"] = ["1"]

    assert parse_response(json.dumps(response)) is None


def test_parse_rejects_non_string_citation_id():
    response = valid_response()
    response["citation_ids"] = [123]

    assert parse_response(json.dumps(response)) is None


def test_parse_accepts_empty_evidence_lists():
    response = valid_response()
    response["log_event_ids"] = []
    response["citation_ids"] = []

    assert parse_response(json.dumps(response)) == response
