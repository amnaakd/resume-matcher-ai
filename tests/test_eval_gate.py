from scripts.evaluate_golden import (
    NDCG_THRESHOLD,
    PRECISION_THRESHOLD,
    evaluate,
    load_records,
)


def test_hybrid_ranking_meets_precision_threshold():
    records = load_records("v2/dev_eval_v2.jsonl")
    metrics = evaluate(records)

    assert (
        metrics["overall"]["precision@5"]
        >= PRECISION_THRESHOLD
    )


def test_hybrid_ranking_meets_ndcg_threshold():
    records = load_records("v2/dev_eval_v2.jsonl")
    metrics = evaluate(records)

    assert (
        metrics["overall"]["ndcg@10"]
        >= NDCG_THRESHOLD
    )