from fastapi.testclient import TestClient

from src.matcher.api.main import app


def test_health_check():
    with TestClient(app) as client:
        response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_version": "hybrid-v1.0"}


def test_match_candidate():
    payload = {
        "candidate_resume": (
            "Software developer skilled in Python, SQL, FastAPI and machine learning."
        ),
        "candidate_years_exp": 1.5,
        "job_title": "Junior AI Engineer",
        "required_skills": ["python", "fastapi", "sql", "docker"],
        "preferred_skills": ["pytest", "redis"],
    }

    with TestClient(app) as client:
        response = client.post("/api/v1/match", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert "score" in data
    assert "matched_required" in data
    assert "missing_required" in data
    assert data["model_version"] == "hybrid-v1.0"
    assert "latency_ms" in data
    assert "request_id" in data


def test_match_rejects_more_than_100_skills():
    payload = {
        "candidate_resume": "Python developer",
        "candidate_years_exp": 1.5,
        "job_title": "AI Engineer",
        "required_skills": ["python"] * 101,
        "preferred_skills": [],
    }

    with TestClient(app) as client:
        response = client.post("/api/v1/match", json=payload)

    assert response.status_code == 422


def test_match_rejects_oversized_resume():
    payload = {
        "candidate_resume": "A" * 51201,
        "candidate_years_exp": 1.5,
        "job_title": "AI Engineer",
        "required_skills": ["python"],
        "preferred_skills": [],
    }

    with TestClient(app) as client:
        response = client.post("/api/v1/match", json=payload)

    assert response.status_code == 422
