# Model Card — Resume Matching API

## 1. Model Overview

- **Model name:** Resume Matching API
- **Version:** hybrid-v1.0
- **Task:** Candidate-to-job matching and skill-gap analysis
- **Status:** Experimental project; not validated for production hiring decisions.
- **System type:** Human-in-the-loop decision-support tool.

**This system is a human-in-the-loop decision-support tool. It must NEVER automatically reject candidates or make final hiring decisions without human recruiter review.**

## 2. Intended Use

The system is designed to:
- Compare resume content with job requirements.
- Estimate required and preferred skill coverage.
- Provide an explainable matching score.
- Identify matched and missing required skills.
- Help recruiters and candidates understand potential skill gaps.

A recruiter must independently review the resume and other relevant evidence before making any employment decision.

## 3. Out-of-Scope Uses

The system must not be used to:
- Automatically reject, hire, or shortlist candidates without human review.
- Make final employment decisions.
- Infer protected characteristics or use demographic proxies.
- Treat a matching score as proof of a candidate's ability or qualifications.
- Replace interviews, portfolio reviews, references, or human judgment.
- Claim reliable performance on languages and resume formats not adequately evaluated.

## 4. Architecture

The hybrid ranking pipeline combines:

| Component | Weight |
|---|---:|
| Mandatory skill coverage | 55% |
| Preferred skill coverage | 20% |
| TF-IDF text similarity | 15% |
| Experience alignment | 10% |

Additional behavior:
- A score cap of 55 applies when mandatory skill coverage is below 50%.
- A skill taxonomy normalizer maps recognized skill aliases.
- PII redaction and prompt-injection detection are applied before ranking.
- FastAPI exposes the matching endpoint.
- The `deterministic_only` mode provides required-skill coverage without TF-IDF.

The deterministic fallback score is based only on required-skill coverage. It is not equivalent to the hybrid score.

## 5. Data Provenance

- **Training data:** No conventional supervised model training was performed.
- **TF-IDF corpus:** Synthetic candidate and job records.
- **Evaluation data:** 100% synthetic records generated using predefined skill and relevance patterns.
- **Real applicant data:** No real applicant resumes were used in this project benchmark.
- **Human ground truth:** The benchmark labels were generated from predefined rules, not independently established by human reviewers.

The synthetic benchmark is useful for regression testing but does not establish real-world hiring accuracy.

## 6. Offline Evaluation

The V2 development evaluation contains 70 synthetic resume-job pairs.

| Metric | Observed result |
|---|---:|
| Precision@5 | 1.000 |
| NDCG@10 | 1.000 |
| Synthetic fairness impact ratio | 0.938 |

The ranking metrics are from the synthetic development set. The fairness result comes from a separate synthetic cohort test.

**Important limitations:**
- These results are not independent human evaluation.
- Perfect synthetic ranking scores may reflect overlap between the generated labels and the ranking features.
- The fairness ratio is not a real-world demographic fairness audit.
- No claim of production accuracy or legal compliance is made.

## 7. Known Limitations and Failure Slices

| Area | Known limitation |
|---|---|
| Fresh graduates | Limited experience may affect experience alignment. |
| Sparse resumes | Missing detail can reduce matching quality. |
| Niche or unlisted skills | Skills absent from the taxonomy may not be recognized. |
| Roman Urdu and mixed-script resumes | The taxonomy is primarily English-oriented. |
| Skill authenticity | The system cannot verify whether claimed skills are genuine. |
| Emoji-only resumes | May receive a non-zero score due to other scoring components. |
| Adversarial content | Regex-based checks cannot detect every possible injection or hidden document payload. |

Human review remains necessary, especially for these cases.

## 8. Monitoring and Proposed Drift Thresholds

The following are proposed operational thresholds, not currently implemented automated alerts.

| Signal | Proposed trigger | Recommended response |
|---|---|---|
| Unknown skill rate | Above 15% for two consecutive daily windows | Review taxonomy coverage and sample affected resumes. |
| Score distribution PSI | Above 0.20 against a frozen reference baseline | Investigate changes in input or score distributions. |
| P95 API latency | Above 200 ms for five consecutive minutes | Investigate latency and consider deterministic fallback. |

The application currently returns per-request latency. A production telemetry pipeline, PSI calculation, unknown-skill monitoring, and automated alerting have not yet been implemented.

## 9. Fairness and Human Oversight

A synthetic fairness test checks selection-rate ratios using the four-fifths rule. The observed impact ratio was 0.938 in the synthetic cohort.

This does not establish fairness across real demographic groups. Real deployment would require:
- Appropriate legal and privacy review.
- Representative, lawfully collected evaluation data.
- Ongoing subgroup performance and fairness audits.
- Human review of adverse or uncertain outcomes.

Employment-related AI may be subject to high-risk requirements in some jurisdictions. No regulatory compliance claim is made by this project.

## 10. Versioning and Rollback

- Current model version: `hybrid-v1.0`
- Default mode: `hybrid`
- Fallback mode: `deterministic_only`
- Rollback instructions: See [RUNBOOK.md](RUNBOOK.md).

The fallback preserves basic required-skill matching but does not preserve the full hybrid ranking behavior.
