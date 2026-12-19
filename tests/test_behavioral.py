from src.matcher.ranking.hybrid_matcher import rank_candidate


def mock_extract_skills(text):
    text = text.lower()
    skills = ["python", "sql", "fastapi"]

    return {"canonical_skills": [skill for skill in skills if skill in text]}


def test_removing_required_skill_lowers_score(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills,
    )

    full_result = rank_candidate(
        resume_text="Python SQL developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    reduced_result = rank_candidate(
        resume_text="Python developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    assert reduced_result["final_score"] < full_result["final_score"]


def test_adding_required_skill_does_not_lower_score(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills,
    )

    base_result = rank_candidate(
        resume_text="Python developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    improved_result = rank_candidate(
        resume_text="Python SQL developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    assert improved_result["final_score"] >= base_result["final_score"]


def test_harmless_whitespace_does_not_change_score(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills,
    )

    normal_result = rank_candidate(
        resume_text="Python SQL developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    whitespace_result = rank_candidate(
        resume_text="  Python   SQL   developer  ",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    assert whitespace_result["final_score"] == normal_result["final_score"]


def test_candidate_name_and_city_do_not_change_score(monkeypatch):
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.extract_skills",
        mock_extract_skills,
    )
    monkeypatch.setattr(
        "src.matcher.ranking.hybrid_matcher.calculate_text_similarity",
        lambda *args, **kwargs: 0.5,
    )

    base_result = rank_candidate(
        resume_text="Python SQL developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    extra_details_result = rank_candidate(
        resume_text="Name: Sara. City: Islamabad. Python SQL developer",
        job_description="Python SQL developer",
        mandatory_skills=["python", "sql"],
        preferred_skills=[],
        candidate_years=2,
        required_years=0,
    )

    assert extra_details_result["final_score"] == base_result["final_score"]


def test_demographic_proxy_swap_keeps_same_score():
    job = "Python SQL developer"

    common = {
        "job_description": job,
        "mandatory_skills": ["python", "sql"],
        "preferred_skills": [],
        "candidate_years": 2,
        "required_years": 2,
    }

    lahore_result = rank_candidate(
        resume_text="Name: Ahmed. City: Lahore. Python SQL developer",
        **common,
    )

    quetta_result = rank_candidate(
        resume_text="Name: Sara. City: Quetta. Python SQL developer",
        **common,
    )

    assert lahore_result["final_score"] == quetta_result["final_score"]
