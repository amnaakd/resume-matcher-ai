
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.matcher.ranking.hybrid_matcher import (
    create_tfidf_vectorizer,
    rank_candidate,
)

EVAL_DIR = PROJECT_ROOT / "eval"

PRECISION_THRESHOLD = 0.75
NDCG_THRESHOLD = 0.80

DEFAULT_DATASET = "v2/dev_eval_v2.jsonl"


def load_records(filename=DEFAULT_DATASET):
    """Load and validate evaluation records from JSONL."""

    path = EVAL_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {path}"
        )

    records = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            record = json.loads(line)

            required_fields = (
                "pair_id",
                "role_family",
                "relevance",
                "candidate",
                "job",
            )

            missing = [
                field
                for field in required_fields
                if field not in record
            ]

            if missing:
                raise ValueError(
                    f"Line {line_number} missing fields: {missing}"
                )

            relevance = record["relevance"]

            if (
                isinstance(relevance, bool)
                or not isinstance(relevance, int)
                or relevance not in range(4)
            ):
                raise ValueError(
                    f"Invalid relevance label on line {line_number}"
                )

            records.append(record)

    return records


def build_job_description(job):
    """Combine job title and skills into one description."""

    return " ".join(
        [
            job["title"],
            *job["required_skills"],
            *job["preferred_skills"],
        ]
    )


def build_vectorizer(records):
    """Fit one TF-IDF vectorizer for the evaluation corpus."""

    corpus = []

    for record in records:
        corpus.append(record["candidate"]["resume_text"])
        corpus.append(build_job_description(record["job"]))

    return create_tfidf_vectorizer(corpus)


def rank_records(records, vectorizer):
    """Calculate hybrid scores and rank candidates per job."""

    grouped = defaultdict(list)

    for record in records:
        candidate = record["candidate"]
        job = record["job"]

        result = rank_candidate(
            resume_text=candidate["resume_text"],
            job_description=build_job_description(job),
            mandatory_skills=job["required_skills"],
            preferred_skills=job["preferred_skills"],
            candidate_years=candidate["years_exp"],
            required_years=job.get("required_years", 0),
            vectorizer=vectorizer,
        )

        grouped[job["job_id"]].append(
            {
                "candidate_id": candidate["candidate_id"],
                "role_family": record["role_family"],
                "relevance": record["relevance"],
                "score": result["final_score"],
            }
        )

    for job_id in grouped:
        grouped[job_id].sort(
            key=lambda item: item["score"],
            reverse=True,
        )

    return grouped


def calculate_precision_at_5(ranked_records):
    """Calculate Precision@5 using relevance labels 2 and 3."""

    top_5 = ranked_records[:5]

    if len(top_5) < 5:
        raise ValueError(
            "At least five candidates are required per job."
        )

    relevant_count = sum(
        record["relevance"] >= 2
        for record in top_5
    )

    return relevant_count / 5


def calculate_ndcg_at_10(ranked_records):
    """Calculate graded NDCG@10 using exponential relevance gain."""

    top_10 = ranked_records[:10]

    def calculate_dcg(records):
        return sum(
            (2 ** record["relevance"] - 1)
            / math.log2(rank + 1)
            for rank, record in enumerate(records, start=1)
        )

    dcg = calculate_dcg(top_10)

    ideal_records = sorted(
        ranked_records,
        key=lambda record: record["relevance"],
        reverse=True,
    )[:10]

    idcg = calculate_dcg(ideal_records)

    if idcg == 0:
        return 0.0

    return dcg / idcg


def evaluate(records):
    """Evaluate performance by role family and overall."""

    if not records:
        raise ValueError("Evaluation dataset is empty.")

    vectorizer = build_vectorizer(records)
    grouped = rank_records(records, vectorizer)

    role_results = defaultdict(list)

    for job_records in grouped.values():
        role_family = job_records[0]["role_family"]

        metrics = {
            "precision@5": calculate_precision_at_5(
                job_records
            ),
            "ndcg@10": calculate_ndcg_at_10(
                job_records
            ),
        }

        role_results[role_family].append(metrics)

    results = {}

    for role_family, metrics_list in role_results.items():
        results[role_family] = {
            metric: sum(item[metric] for item in metrics_list)
            / len(metrics_list)
            for metric in ("precision@5", "ndcg@10")
        }

    all_metrics = [
        metric
        for metrics_list in role_results.values()
        for metric in metrics_list
    ]

    results["overall"] = {
        metric: sum(item[metric] for item in all_metrics)
        / len(all_metrics)
        for metric in ("precision@5", "ndcg@10")
    }

    return results


def main():
    records = load_records()

    print(f"Evaluation records: {len(records)}")
    print(f"Dataset: {DEFAULT_DATASET}")
    print()

    results = evaluate(records)

    print("Ranking Evaluation Results")
    print("=" * 55)

    for role_family, metrics in results.items():
        print(f"\n{role_family}")

        print(
            f"Precision@5: "
            f"{metrics['precision@5']:.4f}"
        )

        print(
            f"NDCG@10: "
            f"{metrics['ndcg@10']:.4f}"
        )

    overall = results["overall"]

    print("\nThreshold Assessment")
    print("=" * 55)

    precision_pass = (
        overall["precision@5"] >= PRECISION_THRESHOLD
    )

    ndcg_pass = (
        overall["ndcg@10"] >= NDCG_THRESHOLD
    )

    print(
        f"Precision@5 >= {PRECISION_THRESHOLD}: "
        f"{'PASS' if precision_pass else 'FAIL'}"
    )

    print(
        f"NDCG@10 >= {NDCG_THRESHOLD}: "
        f"{'PASS' if ndcg_pass else 'FAIL'}"
    )

    print(
        "\nOverall result: "
        f"{'PASS' if precision_pass and ndcg_pass else 'FAIL'}"
    )


if __name__ == "__main__":
    main()
