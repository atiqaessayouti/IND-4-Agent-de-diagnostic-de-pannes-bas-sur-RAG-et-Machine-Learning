import json

from src.agent import diagnose
from src.data.build_dataset import LABELS


class MockEngine:
    def __init__(self, response):
        self.response = response
        self.received_evidence = None
        self.received_seed = None

    def generate(self, evidence, seed):
        self.received_evidence = evidence
        self.received_seed = seed
        return {
            "response": json.dumps(self.response),
            "done_reason": "stop",
            "prompt_eval_count": 100,
            "eval_count": 50,
        }


class MockRetriever:
    def __init__(self, documents):
        self.documents = documents
        self.received_session = None

    def search(self, session):
        self.received_session = session
        return self.documents


def valid_response():
    return {
        "label": next(iter(LABELS)),
        "explanation": "The supplied events are consistent with normal operations.",
        "log_event_ids": [1, 3],
        "citation_ids": ["HDFS-01"],
    }


def test_diagnose_without_retriever():
    engine = MockEngine(valid_response())
    session = {
        "events": [
            "Block allocated",
            "[events omitted]",
            "Block received",
        ]
    }

    result = diagnose(engine, session, seed=42)

    assert result["prediction"] == next(iter(LABELS))
    assert result["log_event_ids"] == [1, 3]
    assert result["citation_ids"] == ["HDFS-01"]
    assert result["invalid_citation_ids"] == ["HDFS-01"]
    assert result["invalid_log_event_ids"] == []
    assert result["retrieved_documents"] == []
    assert engine.received_seed == 42

    assert engine.received_evidence["logs_truncated"] is True
    assert engine.received_evidence["log_events"] == [
        {"id": 1, "message": "Block allocated"},
        {"id": 3, "message": "Block received"},
    ]


def test_diagnose_with_retriever():
    document = {
        "id": "HDFS-01",
        "title": "HDFS block lifecycle",
        "text": "Description of normal block operations.",
    }
    engine = MockEngine(valid_response())
    retriever = MockRetriever([document])
    session = {"events": ["Block allocated", "Block received", "Block replicated"]}

    result = diagnose(engine, session, seed=123, retriever=retriever)

    assert retriever.received_session == session
    assert result["retrieved_documents"] == [document]
    assert result["invalid_citation_ids"] == []
    assert result["invalid_log_event_ids"] == []
    assert engine.received_seed == 123
    assert engine.received_evidence["technical_documents"] == [document]


def test_diagnose_detects_unknown_event_and_citation_ids():
    response = valid_response()
    response["log_event_ids"] = [1, 99]
    response["citation_ids"] = ["UNKNOWN-DOC"]

    engine = MockEngine(response)
    session = {"events": ["Block allocated"]}

    result = diagnose(engine, session, seed=42)

    assert result["invalid_log_event_ids"] == [99]
    assert result["invalid_citation_ids"] == ["UNKNOWN-DOC"]


def test_diagnose_handles_invalid_model_response():
    engine = MockEngine({
        "label": "Unknown",
        "explanation": "Invalid label",
        "log_event_ids": [],
        "citation_ids": [],
    })
    session = {"events": ["Block allocated"]}

    result = diagnose(engine, session, seed=42)

    assert result["prediction"] == "Invalid"
    assert result["explanation"] is None
    assert result["log_event_ids"] == []
    assert result["citation_ids"] == []


def test_diagnose_returns_usage_metadata():
    engine = MockEngine(valid_response())
    session = {"events": ["Block allocated"]}

    result = diagnose(engine, session, seed=2026)

    assert result["finish_reason"] == "stop"
    assert result["prompt_tokens"] == 100
    assert result["output_tokens"] == 50
    assert result["direct_api_cost_usd"] == 0.0
    assert result["latency_ms"] >= 0
