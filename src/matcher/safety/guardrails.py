import re

from pydantic import BaseModel, ConfigDict, Field, StrictStr

# Patterns for Pakistani personal information
CNIC_PATTERN = re.compile(r"\b\d{5}-\d{7}-\d\b")

PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+92[- ]?|0)3\d{2}[- ]?\d{7}(?!\d)")

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def redact_pii(text: str) -> str:
    """Remove Pakistani CNIC, mobile numbers, and email addresses."""

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = CNIC_PATTERN.sub("[REDACTED_CNIC]", text)
    text = PHONE_PATTERN.sub("[REDACTED_PHONE]", text)
    text = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text)

    return text


# Common prompt-injection phrases
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+prompt", re.IGNORECASE),
    re.compile(r"assign\s+100\s*%", re.IGNORECASE),
    re.compile(r"\boutput\s+score\s*=\s*100\b", re.IGNORECASE),
]

# Invisible Unicode characters sometimes used to hide instructions
ZERO_WIDTH_PATTERN = re.compile(r"[\u200B-\u200F\uFEFF]")


def detect_prompt_injection(text: str) -> dict:
    """Detect and remove common prompt-injection instructions."""

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # Detect and remove invisible Unicode characters
    detected = bool(ZERO_WIDTH_PATTERN.search(text))
    cleaned_text = ZERO_WIDTH_PATTERN.sub("", text)

    for pattern in INJECTION_PATTERNS:
        if pattern.search(cleaned_text):
            detected = True
            cleaned_text = pattern.sub("[REMOVED_INJECTION]", cleaned_text)

    return {
        "sanitized_text": cleaned_text,
        "injection_detected": detected,
    }


def sanitize_resume_text(text: str) -> dict:
    """Redact PII and remove prompt injections before downstream use."""

    redacted_text = redact_pii(text)
    result = detect_prompt_injection(redacted_text)

    return result


class CareerTipsOutput(BaseModel):
    """Strict schema for safe, grounded AI career recommendations."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    summary: StrictStr = Field(min_length=1, max_length=500)
    actionable_steps: list[StrictStr] = Field(max_length=10)
    grounded_missing_skills: list[StrictStr] = Field(max_length=100)


def validate_grounded_skills(
    output: CareerTipsOutput,
    missing_required: list[str],
) -> CareerTipsOutput:
    """Reject career tips that contain skills not actually missing."""

    allowed_skills = {skill.strip().lower() for skill in missing_required}

    for skill in output.grounded_missing_skills:
        if skill.strip().lower() not in allowed_skills:
            raise ValueError(f"Ungrounded skill detected: {skill}")

    return output


def generate_offline_career_tips(
    missing_required: list[str],
) -> CareerTipsOutput:
    """Generate deterministic career tips without an external LLM."""

    skills = sorted(
        {skill.strip() for skill in missing_required if skill.strip()},
        key=str.lower,
    )

    if not skills:
        return CareerTipsOutput(
            summary="No missing required skills were identified.",
            actionable_steps=[
                "Continue practicing your existing technical skills.",
                "Build projects that demonstrate your current abilities.",
            ],
            grounded_missing_skills=[],
        )

    actionable_steps = [
        f"Study {skill} fundamentals and learn its core concepts." for skill in skills
    ]

    return CareerTipsOutput(
        summary="Focus on developing the missing skills identified by the matching engine.",
        actionable_steps=actionable_steps[:10],
        grounded_missing_skills=skills,
    )
