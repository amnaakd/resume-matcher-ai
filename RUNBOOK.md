# Emergency Runbook — Resume Matching API

## 1. Purpose

This runbook explains how to switch the Resume Matching API from hybrid ranking to deterministic required-skill matching during an emergency.

**Rollback objective:** 30 seconds where the deployment environment supports an immediate process restart. Actual recovery time depends on the hosting platform.

## 2. Available Operating Modes

| Mode | Behavior |
|---|---|
| `hybrid` | Mandatory skills, preferred skills, TF-IDF similarity, and experience alignment. |
| `deterministic_only` | Required-skill coverage without TF-IDF. |

Fallback scores are not equivalent to hybrid scores.

## 3. Emergency Rollback

### Step 1 — Switch mode

Set the environment variable:

```bash
export MATCHER_MODE=deterministic_only
```

### Step 2 — Restart the API

```bash
uvicorn src.matcher.api.main:app --host 0.0.0.0 --port 8000
```

For an existing deployment, update the environment variable in the hosting platform and restart or redeploy the service.

**Important:** The application reads this setting when the process starts. An existing process must be restarted.

### Step 3 — Verify health

```bash
curl http://localhost:8000/healthz
```

Expected response:

```json
{
  "status": "ok",
  "model_version": "hybrid-v1.0",
  "matcher_mode": "deterministic_only"
}
```

### Step 4 — Verify matching

```bash
curl -X POST http://localhost:8000/api/v1/match \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_resume": "Python developer with Python experience",
    "job_title": "Python Developer",
    "required_skills": ["Python", "Docker"],
    "preferred_skills": [],
    "candidate_years_exp": 1
  }'
```

Confirm that:
- The request succeeds.
- `matcher_mode` is `deterministic_only`.
- Matched and missing required skills are returned.

## 4. Restore Hybrid Mode

When the issue is resolved:

```bash
export MATCHER_MODE=hybrid
```

Restart or redeploy the API, then verify:

```bash
curl http://localhost:8000/healthz
pytest -q tests/test_api.py
```

Confirm that the health response reports `matcher_mode` as `hybrid`.

## 5. Version Rollback

If the current application release is faulty:

1. Identify the last known-good release or commit.
2. Deploy that verified version using the hosting platform's release rollback process.
3. Restart the API.
4. Check `/healthz`.
5. Run API smoke tests.

Review recent commits with:

```bash
git log --oneline -n 10
```

Do not deploy an unverified commit or perform a production rollback directly from an unreviewed working branch.

## 6. Escalation Conditions

Escalate to the engineering owner if:

- The fallback mode fails to start.
- Health checks fail.
- Matching responses are missing or inconsistent.
- Sensitive information appears in logs.
- API latency exceeds the agreed operational threshold.
- Unexpected score or fairness changes are observed.

Preserve diagnostic logs securely and avoid exposing candidate personal information.

## 7. Recovery Limitations

- Environment changes require a process restart.
- The 30-second rollback is an objective, not a guaranteed recovery time.
- No automatic rollback controller is currently implemented.
- Production monitoring and automated drift alerts are not yet implemented.
- Deterministic fallback uses required-skill coverage only; it does not reproduce hybrid ranking behavior.

## 8. Human Oversight

The Resume Matching API is a **human-in-the-loop decision-support tool**.

**NEVER automatically reject candidates or make final hiring decisions using its scores.** A human recruiter must independently review candidates and make employment decisions.