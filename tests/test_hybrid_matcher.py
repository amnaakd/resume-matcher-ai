
from src.matcher.ranking.hybrid_matcher import rank_candidate


def mock_extract_skills(text):
    text = text.lower()

    skill_aliases = {
        "python": ["python"],
        "sql": ["sql"],
        "fastapi": ["fastapi"],
    }

    canonical_skills = []

    for canonical, aliases in skill_aliases.items():
        if any(alias in text for alias in aliases):
            canonical_skills.append(canonical)

    return {"canonical_skills": canonical_skills}


def test_mandatory_skill_cap(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills
    )

    result = rank_candidate(
        resume_text="Python developer",
        job_description="Python, SQL and FastAPI developer",
        mandatory_skills=["python", "sql", "fastapi"],
        preferred_skills=[],
        candidate_years=2,
        required_years=3
    )

    assert result["cap_applied"] is True
    assert result["final_score"] <= 55.0


def test_component_scores_within_bounds(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills
    )

    result = rank_candidate(
        resume_text="Python and SQL developer",
        job_description="Python, SQL and FastAPI developer",
        mandatory_skills=["python", "sql", "fastapi"],
        preferred_skills=["python"],
        candidate_years=2,
        required_years=3
    )

    for score in result["component_scores"].values():
        assert 0.0 <= score <= 100.0


def test_matched_and_missing_required_skills(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills
    )

    result = rank_candidate(
        resume_text="Python and SQL developer",
        job_description="Python, SQL and FastAPI developer",
        mandatory_skills=["python", "sql", "fastapi"],
        preferred_skills=[],
        candidate_years=2,
        required_years=3
    )

    assert result["matched_required_skills"] == ["python", "sql"]
    assert result["missing_required_skills"] == ["fastapi"]
