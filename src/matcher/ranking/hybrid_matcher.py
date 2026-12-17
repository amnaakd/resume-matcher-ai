
import json
import math
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.matcher.taxonomy.normalizer import extract_skills


@lru_cache(maxsize=1)
def load_ranking_config():
    """Load and cache ranking configuration."""

    config_path = (
        Path(__file__).resolve().parents[3]
        / "config"
        / "ranking_config.json"
    )

    if not config_path.exists():
        raise FileNotFoundError(
            f"Ranking config not found: {config_path}"
        )

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    validate_ranking_config(config)

    return config


def validate_ranking_config(config):
    """Validate ranking weights and mandatory skill cap."""

    if not isinstance(config, dict):
        raise TypeError("Ranking config must be a dictionary.")

    if "weights" not in config:
        raise ValueError("Missing ranking weights.")

    if "mandatory_skill_cap" not in config:
        raise ValueError("Missing mandatory skill cap.")

    weights = config["weights"]

    required_weights = {
        "mandatory_skill_coverage",
        "preferred_skill_coverage",
        "text_similarity_cosine",
        "experience_alignment",
    }

    if not isinstance(weights, dict):
        raise TypeError("Ranking weights must be a dictionary.")

    if set(weights) != required_weights:
        raise ValueError("Invalid ranking weight keys.")

    for weight in weights.values():
        if (
            isinstance(weight, bool)
            or not isinstance(weight, (int, float))
            or not math.isfinite(weight)
            or weight < 0
        ):
            raise ValueError(
                "Ranking weights must be finite, non-negative numbers."
            )

    if not math.isclose(
        sum(weights.values()),
        1.0,
        rel_tol=0.0,
        abs_tol=1e-9,
    ):
        raise ValueError("Ranking weights must add up to 1.")

    cap = config["mandatory_skill_cap"]

    if not isinstance(cap, dict):
        raise TypeError(
            "Mandatory skill cap must be a dictionary."
        )

    if set(cap) != {"threshold", "maximum_score"}:
        raise ValueError("Invalid mandatory skill cap keys.")

    threshold = cap["threshold"]
    maximum_score = cap["maximum_score"]

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not math.isfinite(threshold)
        or not 0 <= threshold <= 1
    ):
        raise ValueError(
            "Mandatory skill threshold must be between 0 and 1."
        )

    if (
        isinstance(maximum_score, bool)
        or not isinstance(maximum_score, (int, float))
        or not math.isfinite(maximum_score)
        or not 0 <= maximum_score <= 100
    ):
        raise ValueError(
            "Maximum score must be between 0 and 100."
        )


def normalize_skill_list(skills):
    """Convert skill names and aliases into canonical skills."""

    normalized_skills = set()

    for skill in skills:
        if not isinstance(skill, str):
            raise TypeError("Skills must be strings.")

        extracted = extract_skills(skill)

        normalized_skills.update(
            extracted["canonical_skills"]
        )

    return normalized_skills


def calculate_skill_coverage(candidate_skills, job_skills):
    """Calculate skill coverage and identify missing skills."""

    candidate_skills = normalize_skill_list(candidate_skills)
    job_skills = normalize_skill_list(job_skills)

    if not job_skills:
        return 1.0, [], []

    matched_skills = sorted(candidate_skills & job_skills)
    missing_skills = sorted(job_skills - candidate_skills)

    coverage = len(matched_skills) / len(job_skills)

    return coverage, matched_skills, missing_skills


def calculate_experience_alignment(candidate_years, required_years):
    """Calculate experience alignment between 0 and 1."""

    for value in (candidate_years, required_years):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(
                "Experience values must be finite, non-negative numbers."
            )

    if required_years == 0:
        return 1.0

    alignment = candidate_years / required_years

    return min(max(alignment, 0.0), 1.0)


def create_tfidf_vectorizer(corpus):
    """Fit a TF-IDF vectorizer once using startup corpus."""

    vectorizer = TfidfVectorizer(
        sublinear_tf=True,
        ngram_range=(1, 2),
        stop_words="english",
    )

    vectorizer.fit(corpus)

    return vectorizer


def calculate_text_similarity(
    resume_text,
    job_description,
    vectorizer=None,
):
    """Calculate TF-IDF cosine similarity between two texts."""

    if not isinstance(resume_text, str):
        raise TypeError("Resume text must be a string.")

    if not isinstance(job_description, str):
        raise TypeError("Job description must be a string.")

    if not resume_text.strip() or not job_description.strip():
        return 0.0

    try:
        if vectorizer is None:
            vectorizer = TfidfVectorizer(
                sublinear_tf=True,
                ngram_range=(1, 2),
                stop_words="english",
            )

            tfidf_matrix = vectorizer.fit_transform(
                [resume_text, job_description]
            )
        else:
            tfidf_matrix = vectorizer.transform(
                [resume_text, job_description]
            )

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2],
        )[0][0]

        return float(min(max(similarity, 0.0), 1.0))

    except ValueError:
        return 0.0


def rank_candidate(
    resume_text,
    job_description,
    mandatory_skills,
    preferred_skills,
    candidate_years,
    required_years,
    vectorizer=None,
):
    """Calculate an explainable hybrid candidate ranking score."""

    if not isinstance(mandatory_skills, (list, tuple)):
        raise TypeError(
            "Mandatory skills must be a list or tuple."
        )

    if not isinstance(preferred_skills, (list, tuple)):
        raise TypeError(
            "Preferred skills must be a list or tuple."
        )

    if not isinstance(resume_text, str):
        raise TypeError("Resume text must be a string.")

    config = load_ranking_config()

    candidate_skills = extract_skills(
        resume_text
    )["canonical_skills"]

    mandatory_coverage, matched_skills, missing_skills = (
        calculate_skill_coverage(
            candidate_skills,
            mandatory_skills,
        )
    )

    preferred_coverage, _, _ = calculate_skill_coverage(
        candidate_skills,
        preferred_skills,
    )

    text_similarity = calculate_text_similarity(
        resume_text,
        job_description,
        vectorizer=vectorizer,
    )

    experience_alignment = calculate_experience_alignment(
        candidate_years,
        required_years,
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
        final_score = min(
            final_score,
            cap["maximum_score"],
        )

    component_scores = {
        "mandatory_skill_coverage": round(
            mandatory_coverage * 100, 2
        ),
        "preferred_skill_coverage": round(
            preferred_coverage * 100, 2
        ),
        "text_similarity_cosine": round(
            text_similarity * 100, 2
        ),
        "experience_alignment": round(
            experience_alignment * 100, 2
        ),
    }

    return {
        "final_score": round(final_score, 2),
        "matched_required_skills": matched_skills,
        "missing_required_skills": missing_skills,
        "component_scores": component_scores,
        "cap_applied": cap_applied,
    }
