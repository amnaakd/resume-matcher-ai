
import json
import random
from pathlib import Path
from datetime import date, timedelta


# Available cities for synthetic candidates
cities = [
    "Islamabad",
    "Rawalpindi",
    "Lahore",
    "Karachi",
    "Peshawar"
]


# Skills intentionally include inconsistent spellings
# for future skill-normalization tasks
skills = [
    "Python",
    "python ",
    "JavaScript",
    "React",
    "FastAPI",
    "SQL",
    "Machine Learning",
    "TensorFlow",
    "Docker",
    "Node.js",
    "NodeJS"
]


# Available job titles
job_titles = [
    "Python Developer",
    "Data Analyst",
    "Machine Learning Engineer",
    "Frontend Developer",
    "Backend Developer",
    "AI Engineer",
    "Full Stack Developer",
    "Data Scientist"
]


def random_date(rng):
    """
    Generate a reproducible date between
    January 1 and June 30, 2026.
    """

    start_date = date(2026, 1, 1)
    end_date = date(2026, 6, 30)

    total_days = (end_date - start_date).days

    random_days = rng.randint(0, total_days)

    return str(start_date + timedelta(days=random_days))


def generate_candidate(candidate_number, rng):
    """
    Generate one synthetic candidate profile.
    """

    number_of_skills = rng.randint(0, 5)

    selected_skills = rng.sample(
        skills,
        k=number_of_skills
    )

    experience = rng.randint(0, 8)

    candidate = {
        "candidate_id": f"C{candidate_number:03d}",
        "city": rng.choice(cities),
        "years_exp": experience,
        "raw_skills": selected_skills,
        "resume_text": (
            f"Software developer with {experience} years "
            f"of experience. Skills: {', '.join(selected_skills)}"
        )
    }

    return candidate


def generate_jobs(rng):
    """
    Generate 60 synthetic job descriptions.
    """

    jobs = []

    for i in range(1, 61):

        required_skills = rng.sample(
            skills,
            k=rng.randint(1, 4)
        )

        available_skills = [
            skill for skill in skills
            if skill not in required_skills
        ]

        preferred_skills = rng.sample(
            available_skills,
            k=rng.randint(0, 3)
        )

        job = {
            "job_id": f"J{i:03d}",
            "title": rng.choice(job_titles),
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": random_date(rng)
        }

        jobs.append(job)

    return jobs


def generate_outcomes(candidates, jobs, rng):
    """
    Generate 1,200 synthetic application outcomes.
    """

    outcomes = []

    for i in range(1200):

        candidate = rng.choice(candidates)
        job = rng.choice(jobs)

        outcome = {
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": random_date(rng),
            "shortlisted": rng.randint(0, 1)
        }

        outcomes.append(outcome)

    return outcomes


def generate_dataset(seed=42):
    """
    Generate the complete synthetic dataset.

    Using a local random generator with a fixed seed
    ensures reproducible results.
    """

    rng = random.Random(seed)

    candidates = []

    # Generate 300 candidates
    for i in range(1, 301):
        candidate = generate_candidate(i, rng)
        candidates.append(candidate)

    # Generate 60 jobs
    jobs = generate_jobs(rng)

    # Generate 1,200 application outcomes
    outcomes = generate_outcomes(
        candidates,
        jobs,
        rng
    )

    return {
        "candidates": candidates,
        "jobs": jobs,
        "outcomes": outcomes
    }


def save_dataset(dataset):
    """
    Save generated dataset into separate JSON files.
    """

    output_dir = Path("data/synthetic")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    for name, records in dataset.items():

        file_path = output_dir / f"{name}.json"

        with open(file_path, "w", encoding="utf-8") as file:

            json.dump(
                records,
                file,
                indent=4,
                ensure_ascii=False
            )

            file.write("\n")


if __name__ == "__main__":

    # Generate dataset using fixed seed
    dataset = generate_dataset(seed=42)

    # Save dataset as JSON files
    save_dataset(dataset)

    # Display dataset information
    print("Total candidates:", len(dataset["candidates"]))
    print("First candidate:", dataset["candidates"][0])
    print("Last candidate:", dataset["candidates"][-1])

    print("Total jobs:", len(dataset["jobs"]))
    print("First job:", dataset["jobs"][0])

    print("Total outcomes:", len(dataset["outcomes"]))
    print("First outcome:", dataset["outcomes"][0])
