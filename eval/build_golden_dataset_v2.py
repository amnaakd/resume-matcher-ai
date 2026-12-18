
import hashlib
import json
import random
from pathlib import Path

RANDOM_SEED = 42
OUTPUT_DIR = Path(__file__).parent / "v2"

ROLE_CONFIG = {
    "ai_ml": {
        "title": "Junior AI/ML Engineer",
        "required": [
            "python", "machine-learning", "scikit-learn",
            "pandas", "numpy",
        ],
        "preferred": [
            "pytorch", "tensorflow",
            "natural-language-processing",
        ],
        "adjacent": ["keras", "deep-learning", "opencv"],
        "required_years": 1,
    },
    "backend": {
        "title": "Python Backend Developer",
        "required": [
            "python", "fastapi", "sql",
            "postgresql", "docker",
        ],
        "preferred": ["django", "redis", "aws"],
        "adjacent": ["flask", "mysql", "mongodb"],
        "required_years": 1,
    },
    "frontend": {
        "title": "Frontend Developer",
        "required": [
            "javascript", "typescript", "react",
            "html", "css",
        ],
        "preferred": ["next.js", "vue.js", "git"],
        "adjacent": ["angular", "nodejs", "express.js"],
        "required_years": 1,
    },
    "data_analytics": {
        "title": "Data Analyst",
        "required": [
            "python", "sql", "pandas",
            "numpy", "power bi",
        ],
        "preferred": ["tableau", "matplotlib", "seaborn"],
        "adjacent": ["r", "apache spark", "mysql"],
        "required_years": 1,
    },
}

LABEL_COUNTS = {
    "ai_ml": [8, 8, 9, 5],
    "backend": [8, 7, 9, 6],
    "frontend": [7, 8, 9, 6],
    "data_analytics": [7, 7, 9, 7],
}

UNRELATED_SKILLS = [
    "php", "laravel", "ruby", "swift",
    "kotlin", "angular", "hadoop",
    "jenkins", "terraform", "elasticsearch",
    "spring boot", "csharp",
]

PROJECTS = {
    "ai_ml": [
        "Built a classification project and documented model evaluation.",
        "Prepared datasets and compared machine learning experiments.",
        "Developed a small prediction prototype for an academic project.",
    ],
    "backend": [
        "Developed REST endpoints and documented API responses.",
        "Built a database-backed application with input validation.",
        "Implemented authentication and tested backend routes.",
    ],
    "frontend": [
        "Developed responsive application screens and reusable components.",
        "Improved page layouts and tested browser compatibility.",
        "Built interactive forms and connected frontend API requests.",
    ],
    "data_analytics": [
        "Cleaned datasets and prepared reports for analysis.",
        "Created visual summaries and investigated data quality.",
        "Built a dashboard to communicate business trends.",
    ],
}

STANDARD_DETAILS = [
    "Collaborated with team members to understand project requirements and define implementation tasks.",
    "Reviewed technical documentation and selected suitable approaches for solving development problems.",
    "Participated in debugging, testing, and improving application functionality.",
    "Maintained project documentation and communicated progress during regular team discussions.",
    "Used version control practices to organize changes and maintain project history.",
    "Investigated errors, evaluated possible solutions, and documented important technical decisions.",
    "Worked with structured tasks and delivered features according to agreed project requirements.",
    "Reviewed implementation results and identified opportunities for improving reliability and maintainability.",
    "Coordinated with other contributors to integrate components and resolve compatibility issues.",
    "Prepared project summaries describing responsibilities, implementation choices, and completed work.",
    "Applied feedback from reviews to improve code quality and development practices.",
    "Demonstrated practical problem-solving through academic and software development assignments.",
]


def make_profile(config, label, number, rng):
    required = config["required"]
    preferred = config["preferred"]
    adjacent = config["adjacent"]

    if label == 3:
        skills = required + preferred[:2]
        rationale = (
            "Strong match: demonstrates all mandatory skills, "
            "relevant project evidence, and preferred technologies."
        )
    elif label == 2:
        skills = required[:4] + preferred[:1]
        rationale = (
            "Good match: demonstrates most mandatory requirements "
            "and relevant practical evidence, with one mandatory "
            "skill gap."
        )
    elif label == 1:
        skills = required[:2] + adjacent[:2]
        rationale = (
            "Adjacent match: has some relevant foundational skills "
            "and related technologies, but misses several mandatory "
            "requirements and needs substantial development."
        )
    else:
        skills = rng.sample(UNRELATED_SKILLS, 4)
        rationale = (
            "Poor match: does not demonstrate the core mandatory "
            "requirements. Unrelated technical keywords do not "
            "establish suitability."
        )

    if label in (2, 3) and number % 3 == 0:
        skills.append(rng.choice(adjacent))

    rng.shuffle(skills)

    years_options = {
        0: [0, 1, 2],
        1: [0, 1, 2],
        2: [0, 1, 2, 3],
        3: [1, 2, 3, 4],
    }

    years = rng.choice(years_options[label])

    role = next(
        role_name
        for role_name, item in ROLE_CONFIG.items()
        if item is config
    )

    project = rng.choice(PROJECTS[role])

    formats = [
        (
            f"Professional Summary: Early-career developer "
            f"with {years} years of experience.\n"
            f"Technical Skills: {', '.join(skills)}.\n"
            f"Project Experience: {project}"
        ),
        (
            f"Profile: Software professional with {years} years "
            f"of experience.\n"
            f"Core Competencies: {', '.join(skills)}.\n"
            f"Selected Work: {project}"
        ),
        (
            f"Candidate {number}\n"
            f"Experience: {years} years.\n"
            f"Skills: {', '.join(skills)}.\n"
            f"Project: {project}"
        ),
    ]

    resume = rng.choice(formats)

    if number % 4 == 0:
        resume += (
            "\nAdditional Details: Participated in team reviews, "
            "maintained project documentation, and completed "
            "technical assignments."
        )

    if number % 5 == 0:
        resume += (
            "\nEducation: Completed relevant coursework and "
            "practical learning activities."
        )

    # One-third of resumes receive additional professional details.
    if number % 3 == 0:
        resume += "\nAdditional Professional Experience:\n"
        resume += "\n".join(STANDARD_DETAILS)

    return resume, skills, years, rationale


def build_records():
    rng = random.Random(RANDOM_SEED)

    records = []
    candidate_number = 1

    for role_family, config in ROLE_CONFIG.items():
        labels = []

        for relevance, count in enumerate(
            LABEL_COUNTS[role_family]
        ):
            labels.extend([relevance] * count)

        rng.shuffle(labels)

        dev_count = (
            18
            if role_family in ("ai_ml", "backend")
            else 17
        )

        for index, relevance in enumerate(labels):
            resume, skills, years, rationale = make_profile(
                config,
                relevance,
                candidate_number,
                rng,
            )

            split = (
                "dev" if index < dev_count else "holdout"
            )

            word_count = len(resume.split())

            slices = [
                (
                    "fresh_grad_0_1yr"
                    if years <= 1
                    else "experienced_2plus"
                ),
                (
                    "sparse_resume"
                    if word_count < 150
                    else "standard_resume"
                ),
                (
                    "hard_negative"
                    if relevance == 0
                    else "standard_match"
                ),
            ]

            records.append({
                "pair_id": f"P{candidate_number:03d}",
                "role_family": role_family,
                "split": split,
                "relevance": relevance,
                "label_rationale": rationale,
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
                    "required_years": config["required_years"],
                },
                "slices": slices,
            })

            candidate_number += 1

    return records


def write_jsonl(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    return path


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    records = build_records()

    dev_records = [
        record for record in records
        if record["split"] == "dev"
    ]

    holdout_records = [
        record for record in records
        if record["split"] == "holdout"
    ]

    files = [
        write_jsonl("golden_v2.jsonl", records),
        write_jsonl("dev_eval_v2.jsonl", dev_records),
        write_jsonl("holdout_eval_v2.jsonl", holdout_records),
    ]

    manifest = {
        path.name: sha256_file(path)
        for path in files
    }

    manifest_path = OUTPUT_DIR / "manifest_v2.json"

    with manifest_path.open("w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=2)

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

    print("\nFiles and checksums saved in:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
