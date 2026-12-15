import json
from pathlib import Path
from src.matcher.data_gen import generate_dataset


def test_generate_dataset_is_deterministic():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)

    assert run1 == run2


def test_dataset_counts():
    dataset = generate_dataset(seed=42)

    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["outcomes"]) == 1200


def test_job_skills_do_not_overlap():
    dataset = generate_dataset(seed=42)

    for job in dataset["jobs"]:
        required = set(job["required_skills"])
        preferred = set(job["preferred_skills"])

        assert required.isdisjoint(preferred)


def test_outcome_fields_are_valid():
    dataset = generate_dataset(seed=42)

    candidate_ids = {
        candidate["candidate_id"]
        for candidate in dataset["candidates"]
    }

    job_ids = {
        job["job_id"]
        for job in dataset["jobs"]
    }

    for outcome in dataset["outcomes"]:
        assert outcome["candidate_id"] in candidate_ids
        assert outcome["job_id"] in job_ids
        assert outcome["shortlisted"] in (0, 1)
        assert "2026-01-01" <= outcome["applied_at"] <= "2026-06-30"
