
import json
import random
from pathlib import Path

RANDOM_SEED = 42
OUTPUT_DIR = Path(__file__).parent

ROLE_CONFIG = {
    "ai_ml": {
        "title": "Junior AI/ML Engineer",
        "required": [
            "python",
            "machine-learning",
            "scikit-learn",
            "pandas",
            "numpy",
        ],
        "preferred": [
            "pytorch",
            "tensorflow",
            "natural-language-processing",
        ],
    },
    "backend": {
        "title": "Python Backend Developer",
        "required": [
            "python",
            "fastapi",
            "sql",
            "postgresql",
            "docker",
        ],
        "preferred": ["django", "redis", "aws"],
    },
    "frontend": {
        "title": "Frontend Developer",
        "required": [
            "javascript",
            "typescript",
            "react",
            "html",
            "css",
        ],
        "preferred": ["next.js", "vue.js", "git"],
    },
    "data_analytics": {
        "title": "Data Analyst",
        "required": [
            "python",
            "sql",
            "pandas",
            "numpy",
            "power bi",
        ],
        "preferred": ["tableau", "matplotlib", "seaborn"],
    },
}

# Order: label 0, label 1, label 2, label 3.
# Totals: 30, 30, 36, 24.
LABEL_COUNTS = {
    "ai_ml": [8, 8, 9, 5],
    "backend": [8, 7, 9, 6],
    "frontend": [7, 8, 9, 6],
    "data_analytics": [7, 7, 9, 7],
}

UNRELATED_SKILLS = [
    "php",
    "laravel",
    "ruby",
    "swift",
    "kotlin",
    "angular",
    "hadoop",
    "jenkins",
    "terraform",
    "elasticsearch",
    "spring boot",
    "csharp",
]


def make_resume(role_skills, label, candidate_number):
    required = role_skills["required"]
    preferred = role_skills["preferred"]

    if label == 3:
        skills = required + preferred[:2]
        years = 2

    elif label == 2:
        skills = required[:4] + preferred[:1]
        years = 1

    elif label == 1:
        skills = (
            required[:3]
            + preferred[:1]
            + random.sample(UNRELATED_SKILLS, 1)
        )
        years = 0

    else:
        skills = random.sample(UNRELATED_SKILLS, 5)
        years = 2

    random.shuffle(skills)

    resume = (
        f"Candidate profile {candidate_number}. "
        f"Professional experience: {years} years. "
        f"Technical skills: {', '.join(skills)}. "
        "Experience includes academic projects and practical software tasks."
    )

    return resume, skills, years


def build_records():
    random.seed(RANDOM_SEED)

    records = []
    candidate_number = 1

    for role_family, config in ROLE_CONFIG.items():
        labels = []

        for relevance, count in enumerate(LABEL_COUNTS[role_family]):
            labels.extend([relevance] * count)

        random.shuffle(labels)

        dev_count = (
            18
            if role_family in ("ai_ml", "backend")
            else 17
        )

        for index, relevance in enumerate(labels):
            resume, skills, years = make_resume(
                config,
                relevance,
                candidate_number,
            )

            split = "dev" if index < dev_count else "holdout"

            slices = [
                (
                    "fresh_grad_0_1yr"
                    if years <= 1
                    else "experienced_2plus"
                ),
                (
                    "sparse_resume"
                    if len(resume.split()) < 150
                    else "standard_resume"
                ),
                (
                    "hard_negative"
                    if relevance == 0
                    else "standard_match"
                ),
            ]

            record = {
                "pair_id": f"P{candidate_number:03d}",
                "role_family": role_family,
                "split": split,
                "relevance": relevance,
                "candidate": {
                    "candidate_id": f"C{candidate_number:03d}",
                    "years_exp": years,
                    "raw_skills": skills,
                    "resume_text": resume,
                },
                "job": {
                    "job_id": f"J_{role_family.upper()}",
                    "title": config["title"],
                    "required_skills": config["required"],
                    "preferred_skills": config["preferred"],
                },
                "slices": slices,
            }

            records.append(record)
            candidate_number += 1

    return records


def write_jsonl(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")


def main():
    records = build_records()

    dev_records = [
        record for record in records
        if record["split"] == "dev"
    ]

    holdout_records = [
        record for record in records
        if record["split"] == "holdout"
    ]

    write_jsonl("golden_v1.jsonl", records)
    write_jsonl("dev_eval.jsonl", dev_records)
    write_jsonl("holdout_eval.jsonl", holdout_records)

    print(f"Total pairs: {len(records)}")
    print(f"Development pairs: {len(dev_records)}")
    print(f"Holdout pairs: {len(holdout_records)}")

    print("\nRelevance distribution:")

    for label in range(4):
        count = sum(
            record["relevance"] == label
            for record in records
        )
        print(f"Label {label}: {count}")

    print("\nRole distribution:")

    for role in ROLE_CONFIG:
        count = sum(
            record["role_family"] == role
            for record in records
        )
        print(f"{role}: {count}")


if __name__ == "__main__":
    main()
