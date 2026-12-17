import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.matcher.taxonomy.normalizer import extract_skills


def load_ranking_config():
    config_path = (
        Path(__file__).resolve().parents[3]
        / "config"
        / "ranking_config.json"
    )

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    return config


def validate_ranking_config(config):
    weights = config["weights"]

    if not all(weight >= 0 for weight in weights.values()):
        raise ValueError("Ranking weights cannot be negative.")

    if not abs(sum(weights.values()) - 1.0) < 1e-9:
        raise ValueError("Ranking weights must add up to 1.")

    cap = config["mandatory_skill_cap"]

    if not 0 <= cap["threshold"] <= 1:
        raise ValueError("Mandatory skill threshold must be between 0 and 1.")

    if not 0 <= cap["maximum_score"] <= 100:
        raise ValueError("Maximum score must be between 0 and 100.")


def normalize_skill_list(skills):
    normalized_skills = set()

    for skill in skills:
        extracted = extract_skills(skill)
        canonical_skills = extracted["canonical_skills"]

        normalized_skills.update(canonical_skills)

    return normalized_skills


def calculate_skill_coverage(candidate_skills, job_skills):
    candidate_skills = normalize_skill_list(candidate_skills)
    job_skills = normalize_skill_list(job_skills)

    if not job_skills:
        return 1.0, [], []

    matched_skills = sorted(candidate_skills & job_skills)
    missing_skills = sorted(job_skills - candidate_skills)

    coverage = len(matched_skills) / len(job_skills)

    return coverage, matched_skills, missing_skills


def calculate_experience_alignment(candidate_years, required_years):
    if required_years <= 0:
        return 1.0

    alignment = candidate_years / required_years

    return min(max(alignment, 0.0), 1.0)


def calculate_text_similarity(resume_text, job_description):
    if not resume_text.strip() or not job_description.strip():
        return 0.0

    vectorizer = TfidfVectorizer(
        sublinear_tf=True,
        ngram_range=(1, 2),
        stop_words="english"
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(
            [resume_text, job_description]
        )

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2]
        )[0][0]

        return float(similarity)

    except ValueError:
        return 0.0


def rank_candidate(
    resume_text,
    job_description,
    mandatory_skills,
    preferred_skills,
    candidate_years,
    required_years
):
    config = load_ranking_config()
    validate_ranking_config(config)

    candidate_skills = extract_skills(resume_text)["canonical_skills"]

    mandatory_coverage, matched_skills, missing_skills = (
        calculate_skill_coverage(
            candidate_skills,
            mandatory_skills
        )
    )

    preferred_coverage, _, _ = calculate_skill_coverage(
        candidate_skills,
        preferred_skills
    )

    text_similarity = calculate_text_similarity(
        resume_text,
        job_description
    )

    experience_alignment = calculate_experience_alignment(
        candidate_years,
        required_years
    )

    weights = config["weights"]

    final_score = (
        weights["mandatory_skill_coverage"] * mandatory_coverage
        + weights["preferred_skill_coverage"] * preferred_coverage
        + weights["text_similarity_cosine"] * text_similarity
        + weights["experience_alignment"] * experience_alignment
    ) * 100

    cap = config["mandatory_skill_cap"]

    cap_applied = mandatory_coverage < cap["threshold"]

    if cap_applied:
        final_score = min(final_score, cap["maximum_score"])

    return {
        "final_score": round(final_score, 2),
        "matched_required_skills": matched_skills,
        "missing_required_skills": missing_skills,
        "component_scores": {
            "mandatory_skill_coverage": round(mandatory_coverage * 100, 2),
            "preferred_skill_coverage": round(preferred_coverage * 100, 2),
            "text_similarity_cosine": round(text_similarity * 100, 2),
            "experience_alignment": round(experience_alignment * 100, 2)
        },
        "cap_applied": cap_applied
    }
