import json
import math
from pathlib import Path
from collections import defaultdict
from src.matcher.ranking.hybrid_matcher import rank_candidate

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "synthetic"


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_dataset():
    candidates = load_json("candidates.json")
    jobs = load_json("jobs.json")
    outcomes = load_json("outcomes.json")

    return candidates, jobs, outcomes

def deduplicate_outcomes(outcomes):
    latest_records = {}

    for outcome in outcomes:
        key = (outcome["candidate_id"], outcome["job_id"])

        if key not in latest_records:
            latest_records[key] = outcome

        elif outcome["applied_at"] > latest_records[key]["applied_at"]:
            latest_records[key] = outcome

    return list(latest_records.values())

def build_lookup_tables(candidates, jobs):
    candidate_lookup = {
        candidate["candidate_id"]: candidate
        for candidate in candidates
    }

    job_lookup = {
        job["job_id"]: job
        for job in jobs
    }

    return candidate_lookup, job_lookup

def group_outcomes_by_job(outcomes):
    grouped_outcomes = defaultdict(list)

    for outcome in outcomes:
        job_id = outcome["job_id"]
        grouped_outcomes[job_id].append(outcome)

    return grouped_outcomes

def calculate_baseline_score(candidate, job):
    candidate_skills = {
        skill.strip().lower().replace(" ", "-")
        for skill in candidate["raw_skills"]
    }

    required_skills = {
        skill.strip().lower().replace(" ", "-")
        for skill in job["required_skills"]
    }

    if not required_skills:
        return 1.0

    matched_skills = candidate_skills & required_skills

    return len(matched_skills) / len(required_skills)

def calculate_hybrid_score(candidate, job):
    job_description = " ".join(
        [
            job["title"],
            *job["required_skills"],
            *job["preferred_skills"]
        ]
    )

    result = rank_candidate(
        resume_text=candidate["resume_text"],
        job_description=job_description,
        mandatory_skills=job["required_skills"],
        preferred_skills=job["preferred_skills"],
        candidate_years=candidate["years_exp"],
        required_years=0
    )

    return result["final_score"]


def calculate_precision_at_5(ranked_records):
    top_5 = ranked_records[:5]

    relevant_count = sum(
        record["relevant"] for record in top_5
    )

    return relevant_count / 5


def calculate_ndcg_at_10(ranked_records):
    top_10 = ranked_records[:10]

    dcg = sum(
        record["relevant"] / math.log2(rank + 1)
        for rank, record in enumerate(top_10, start=1)
    )

    ideal_relevance = sorted(
        [record["relevant"] for record in ranked_records],
        reverse=True
    )[:10]

    idcg = sum(
        relevance / math.log2(rank + 1)
        for rank, relevance in enumerate(ideal_relevance, start=1)
    )

    if idcg == 0:
        return 0.0

    return dcg / idcg


def rank_candidates_for_job(records, candidate_lookup, job):
    ranked_records = []

    for outcome in records:
        candidate_id = outcome["candidate_id"]
        candidate = candidate_lookup[candidate_id]

        baseline_score = calculate_baseline_score(candidate, job)
        hybrid_score = calculate_hybrid_score(candidate, job)

        ranked_records.append({
            "candidate_id": candidate_id,
            "relevant": int(outcome["shortlisted"]),
            "baseline_score": baseline_score,
            "hybrid_score": hybrid_score
        })

    return ranked_records


def sort_rankings(ranked_records, score_key):
    return sorted(
        ranked_records,
        key=lambda record: (
            -record[score_key],
            record["candidate_id"]
        )
    )


def evaluate_job(records, candidate_lookup, job):
    ranked_records = rank_candidates_for_job(
        records,
        candidate_lookup,
        job
    )

    baseline_ranked = sort_rankings(
        ranked_records,
        "baseline_score"
    )

    hybrid_ranked = sort_rankings(
        ranked_records,
        "hybrid_score"
    )

    return {
        "baseline_precision@5": calculate_precision_at_5(baseline_ranked),
        "baseline_ndcg@10": calculate_ndcg_at_10(baseline_ranked),
        "hybrid_precision@5": calculate_precision_at_5(hybrid_ranked),
        "hybrid_ndcg@10": calculate_ndcg_at_10(hybrid_ranked)
    }


def evaluate_all_jobs(grouped_outcomes, candidate_lookup, job_lookup):
    all_results = []

    for job_id, records in grouped_outcomes.items():
        job = job_lookup[job_id]

        job_results = evaluate_job(
            records,
            candidate_lookup,
            job
        )

        all_results.append(job_results)

    return all_results


def calculate_average_metrics(all_results):
    metric_names = [
        "baseline_precision@5",
        "baseline_ndcg@10",
        "hybrid_precision@5",
        "hybrid_ndcg@10"
    ]

    averages = {}

    for metric in metric_names:
        averages[metric] = sum(
            result[metric] for result in all_results
        ) / len(all_results)

    return averages


if __name__ == "__main__":
    candidates, jobs, outcomes = load_dataset()

    clean_outcomes = deduplicate_outcomes(outcomes)
    candidate_lookup, job_lookup = build_lookup_tables(candidates, jobs)
    grouped_outcomes = group_outcomes_by_job(clean_outcomes)
    all_results = evaluate_all_jobs(
        grouped_outcomes,
        candidate_lookup,
        job_lookup
    )

    averages = calculate_average_metrics(all_results)

    print("\n===== RANKING EVALUATION =====")
    print("Jobs evaluated:", len(all_results))

    print("\nMetric                 Baseline       Hybrid")
    print("-" * 48)

    print(
        f"Precision@5           "
        f"{averages['baseline_precision@5']:.4f}         "
        f"{averages['hybrid_precision@5']:.4f}"
    )

    print(
        f"NDCG@10                "
        f"{averages['baseline_ndcg@10']:.4f}         "
        f"{averages['hybrid_ndcg@10']:.4f}"
    )

    print("Jobs with outcomes:", len(grouped_outcomes))
    print(
        "Minimum candidates per job:",
        min(len(records) for records in grouped_outcomes.values())
    )

    print("Candidate lookup:", len(candidate_lookup))
    print("Job lookup:", len(job_lookup))

    print("Candidates:", len(candidates))
    print("Jobs:", len(jobs))
    print("Original outcomes:", len(outcomes))
    print("After deduplication:", len(clean_outcomes))