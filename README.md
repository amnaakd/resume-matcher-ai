# Resume Matcher AI

An explainable AI-powered resume matching API that evaluates candidate profiles against job requirements using skill matching, TF-IDF similarity, and experience signals.

Developed as part of the Applied AI & Machine Learning Internship.

## Features

- Hybrid candidate ranking using mandatory skills, preferred skills, TF-IDF similarity, and experience.
- Deterministic-only fallback mode for emergency operation.
- Explainable match results with missing-skill information.
- Skill normalization using a configurable taxonomy.
- Input validation and payload-size limits.
- PII redaction and prompt-injection safeguards.
- Fairness evaluation using the four-fifths rule.
- Automated evaluation and behavioral tests.

## Project Documentation

- [Model Card](MODEL_CARD.md): Intended use, evaluation, limitations, and fairness considerations.
- [Emergency Runbook](RUNBOOK.md): Fallback operation and rollback guidance.
- [Changelog](CHANGELOG.md): Version history.

## Requirements

- Python 3.12 or compatible Python version supported by the dependencies.
- pip

## Setup

Clone the repository:

```bash
git clone https://github.com/amnaakd/resume-matcher-ai.git
cd resume-matcher-ai
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the API

Start the FastAPI server:

```bash
uvicorn src.matcher.api.main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/healthz

## Operating Modes

The API supports two operating modes:

- `hybrid` (default): Uses the hybrid ranking approach.
- `deterministic_only`: Uses deterministic required-skill matching as a fallback.

Configure the mode through the `MATCHER_MODE` environment variable.

See [RUNBOOK.md](RUNBOOK.md) before performing an emergency mode switch or rollback.

## Run Tests

Run the complete test suite:

```bash
pytest -v
```

Run lint checks:

```bash
ruff check .
```

## Synthetic Dataset

The project uses synthetic data for development and evaluation. The original dataset-generation configuration includes:

- 300 candidate profiles
- 60 job descriptions
- 1,200 application outcomes

These are synthetic records, not real applicant data.

## Technologies

- Python
- FastAPI
- Pydantic
- Scikit-learn
- Pytest

## Limitations

This project is an internship prototype, not a validated production hiring system. Evaluation results are based on synthetic data and should not be interpreted as evidence of real-world hiring accuracy or fairness.

Review [MODEL_CARD.md](MODEL_CARD.md) for intended use, limitations, and evaluation details.

## Release

Current release: `v1.0.0` (release preparation in progress).

## Demo

[Watch the Resume Matcher AI v1.0.0 Demo](https://www.loom.com/share/cde19f26ca9d4d1b8e2d59b1850c89b9)