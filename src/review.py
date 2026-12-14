
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

from .metrics import BASELINE
from .protocol import SEEDS


ERROR_CATEGORIES = (
    "routine_event_misread",
    "anomaly_cue_missed",
    "missing_or_truncated_evidence",
    "irrelevant_retrieval",
    "unsupported_root_cause",
    "invalid_model_output",
    "ambiguous_ground_truth",
    "other",
)


def build_review(rows, sessions):
    for row in rows:
        if row["seed"] != SEEDS[0]:
            continue

        is_agent = row["method"] != BASELINE
        is_error = row["prediction"] != row["ground_truth"]

        if not is_agent and not is_error:
            continue

        yield {
            **row,
            "events": sessions[row["block_id"]]["events"],
            "review": {
                "hallucination": None,
                "source_support": None,
                "error_category": None,
                "notes": "",
            },
        }


def review_summary(rows):
    methods = defaultdict(list)

    for row in rows:
        findings = row["review"]
        wrong = row["prediction"] != row["ground_truth"]

        # Every incorrect prediction must have an error category.
        if wrong and findings["error_category"] not in ERROR_CATEGORIES:
            raise ValueError(
                f"Set a valid error_category for "
                f"{row['method']} {row['block_id']}."
            )

        methods[row["method"]].append(row)

    results = {}

    for method, reviews in methods.items():

        # Invalid outputs are excluded from hallucination calculations.
        valid_agent_outputs = [
            row for row in reviews
            if method != BASELINE and row["prediction"] != "Invalid"
        ]

        # Calculate hallucination rate only on manually reviewed outputs.
        hallucination_reviews = [
            row for row in valid_agent_outputs
            if type(row["review"]["hallucination"]) is bool
        ]

        # Responses that contain citations.
        citation_responses = [
            row for row in reviews
            if row.get("citation_ids")
        ]

        # Calculate source support only on manually reviewed citations.
        source_reviews = [
            row for row in citation_responses
            if type(row["review"]["source_support"]) is bool
        ]

        results[method] = {
            "n_reviewed": len(reviews),

            "n_valid_agent_outputs_available": len(valid_agent_outputs),

            "n_hallucination_reviewed": len(hallucination_reviews),

            "hallucination_rate_on_reviewed_responses": (
                fmean(
                    row["review"]["hallucination"]
                    for row in hallucination_reviews
                )
                if hallucination_reviews else None
            ),

            "n_responses_with_citations": len(citation_responses),

            "n_source_support_reviewed": len(source_reviews),

            "source_support_rate_on_reviewed_citations": (
                fmean(
                    row["review"]["source_support"]
                    for row in source_reviews
                )
                if source_reviews else None
            ),

            "error_categories": dict(
                Counter(
                    row["review"]["error_category"]
                    for row in reviews
                    if row["prediction"] != row["ground_truth"]
                )
            ),
        }

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Score human annotations without re-running the test set."
    )

    parser.add_argument("annotations", type=Path)
    parser.add_argument("--template", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)

    args = parser.parse_args()

    def read_review(path):
        with path.open(encoding="utf-8-sig") as stream:
            return [
                json.loads(line)
                for line in stream
                if line.strip()
            ]

    def original_fields(items):
        return sorted(
            (
                {
                    key: value
                    for key, value in row.items()
                    if key != "review"
                }
                for row in items
            ),
            key=lambda row: (row["method"], row["block_id"]),
        )

    try:
        rows = read_review(args.annotations)
        template_rows = read_review(args.template)

        if not rows or original_fields(rows) != original_fields(template_rows):
            raise ValueError(
                "The annotations must match the full original template "
                "except for review fields."
            )

        result = review_summary(rows)

    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

    # Exclusive creation prevents accidental overwriting.
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
