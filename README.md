# Resume Matcher AI

An AI-powered resume matching system that generates synthetic candidate profiles, job descriptions, and application outcomes. This project is being developed as part of the Applied AI & Machine Learning Internship.

## Project Structure

- `src/matcher/` – Main application and data generation code.
- `data/synthetic/` – Generated candidate, job, and application data.
- `tests/` – Unit tests.
- `requirements.txt` – Project dependencies.
- `.env.example` – Example environment configuration.

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/amnaakd/resume-matcher-ai.git
cd resume-matcher-ai
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Generate synthetic data

```bash
python src/matcher/data_gen.py
```

Generated files will be saved in `data/synthetic/`.

## Run Tests

```bash
pytest -v
```

## Dataset

The synthetic dataset contains:

- 300 candidate profiles
- 60 job descriptions
- 1,200 application outcomes

Data generation uses a fixed random seed to ensure reproducibility.

## Technologies

- Python
- FastAPI
- Pydantic
- Scikit-learn
- Pytest