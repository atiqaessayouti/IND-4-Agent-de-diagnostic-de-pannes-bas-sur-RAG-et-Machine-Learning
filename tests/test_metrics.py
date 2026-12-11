import pytest

from src.metrics import measure, paired_delta, summarize
from src.protocol import SEEDS


def make_row(method, seed, block_id, truth, prediction):
    return {
        "method": method,
        "seed": seed,
        "block_id": block_id,
        "ground_truth": truth,
        "prediction": prediction,
        "latency_ms": 10.0,
        "event_count": 2,
        "invalid_citation_ids": [],
        "invalid_log_event_ids": [],
        "citation_ids": ["HDFS-01"] if method == "llm_rag" else [],
        "direct_api_cost_usd": 0.0,
        "prompt_tokens": 100 if method != "tfidf_logistic" else None,
        "output_tokens": 50 if method != "tfidf_logistic" else None,
    }


def build_comparison_rows():
    rows = []
    incidents = [
        ("normal-1", "Normal"),
        ("normal-2", "Normal"),
        ("anomaly-1", "Anomaly"),
        ("anomaly-2", "Anomaly"),
    ]

    for seed in SEEDS:
        for block_id, truth in incidents:
            for method in ("tfidf_logistic", "llm_rag", "llm_no_retrieval"):
                prediction = truth

                if method == "tfidf_logistic" and block_id == "anomaly-2":
                    prediction = "Normal"
                elif method == "llm_no_retrieval" and block_id == "normal-2":
                    prediction = "Anomaly"

                rows.append(make_row(method, seed, block_id, truth, prediction))

    return rows


def test_measure_calculates_classification_metrics():
    rows = [
        make_row("llm_rag", 42, "n1", "Normal", "Normal"),
        make_row("llm_rag", 42, "n2", "Normal", "Anomaly"),
        make_row("llm_rag", 42, "a1", "Anomaly", "Anomaly"),
        make_row("llm_rag", 42, "a2", "Anomaly", "Invalid"),
    ]
    for row, latency in zip(rows, [10, 20, 30, 40]):
        row["latency_ms"] = latency

    scores, matrix = measure(rows)

    assert scores["accuracy"] == 0.5
    assert scores["anomaly_precision"] == 0.5
    assert scores["anomaly_recall"] == 0.5
    assert scores["anomaly_f1"] == 0.5
    assert scores["normal_recall"] == 0.5
    assert scores["invalid_output_rate"] == 0.25
    assert scores["latency_ms_p50"] == 25.0
    assert scores["latency_ms_p95"] == pytest.approx(38.5)

    assert matrix["row_labels_true"] == ["Normal", "Anomaly"]
    assert matrix["column_labels_predicted"] == ["Normal", "Anomaly", "Invalid"]
    assert matrix["counts"] == [[1, 1, 0], [0, 1, 1]]


def test_paired_delta_calculates_accuracy_difference():
    rows = build_comparison_rows()

    result = paired_delta(rows, "llm_rag", "tfidf_logistic")

    assert result["left"] == "llm_rag"
    assert result["right"] == "tfidf_logistic"
    assert result["accuracy_delta"] == pytest.approx(0.25)

    lower, upper = result["incident_bootstrap_95_ci"]
    assert lower <= upper
    assert lower <= 0.25 <= upper


def test_summarize_groups_seeds_and_compares_methods():
    rows = build_comparison_rows()

    result = summarize(rows)

    assert set(result["methods"]) == {
        "tfidf_logistic",
        "llm_rag",
        "llm_no_retrieval",
    }

    assert result["incident_counts"] == {"Normal": 2, "Anomaly": 2}
    assert result["empty_sessions"] == 0

    rag = result["methods"]["llm_rag"]
    assert set(rag["per_seed"]) == {str(seed) for seed in SEEDS}
    assert rag["across_seeds"]["accuracy"]["mean"] == pytest.approx(1.0)
    assert rag["across_seeds"]["accuracy"]["sample_sd"] == pytest.approx(0.0)

    assert len(result["paired_accuracy_deltas"]) == 2
    assert result["paired_accuracy_deltas"][0]["accuracy_delta"] == pytest.approx(0.25)
    assert result["paired_accuracy_deltas"][1]["accuracy_delta"] == pytest.approx(0.25)
