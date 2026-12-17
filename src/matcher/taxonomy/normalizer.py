
import json
import re
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel


PROJECT_ROOT = Path(__file__).resolve().parents[3]
TAXONOMY_PATH = PROJECT_ROOT / "data" / "taxonomy.json"


class SkillExtraction(BaseModel):
    """Structured result returned by the skill extractor."""

    canonical_skills: list[str]
    matched_aliases: list[str]


@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, list[str]]:
    """Load the skill taxonomy from the JSON file."""

    if not TAXONOMY_PATH.exists():
        raise FileNotFoundError(
            f"Taxonomy file not found: {TAXONOMY_PATH}"
        )

    with open(TAXONOMY_PATH, "r", encoding="utf-8") as file:
        taxonomy = json.load(file)

    if not isinstance(taxonomy, dict):
        raise ValueError("Taxonomy must be a JSON object.")

    return taxonomy


def extract_skills(text: str) -> dict[str, list[str]]:
    """
    Extract skills from resume text.

    Returns unique sorted canonical skills and
    the original aliases found in the text.
    """

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string.")

    if not text.strip():
        return {
            "canonical_skills": [],
            "matched_aliases": []
        }

    taxonomy = load_taxonomy()

    canonical_skills = set()
    matched_aliases = []

    for canonical, aliases in taxonomy.items():
        for alias in aliases:
            escaped_alias = re.escape(alias)

            pattern = (
                r"(?<![A-Za-z0-9_+#.])"
                + escaped_alias
                + r"(?![A-Za-z0-9_+#.])"
            )

            matches = list(
                re.finditer(
                    pattern,
                    text,
                    flags=re.IGNORECASE
                )
            )

            # Avoid detecting "js" inside the phrase "node js"
            # as a separate JavaScript skill.
            if canonical == "javascript":
                matches = [
                    match for match in matches
                    if not re.search(
                        r"\bnode\s+$",
                        text[:match.start()],
                        flags=re.IGNORECASE
                    )
                ]

            for match in matches:
                canonical_skills.add(canonical)
                matched_aliases.append(match.group(0))

    result = SkillExtraction(
        canonical_skills=sorted(canonical_skills),
        matched_aliases=matched_aliases
    )

    return result.model_dump()
