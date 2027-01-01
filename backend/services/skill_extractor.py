"""Rule-based mention detection. A mention is not proof of proficiency."""
import json
import re
from pathlib import Path

from backend.services.text_cleaner import clean_resume_text

VOCAB = Path(__file__).resolve().parents[2] / "data" / "skills.json"


def _patterns():
    skills = json.loads(VOCAB.read_text(encoding="utf-8"))
    for name, aliases in skills.items():
        terms = [re.escape(clean_resume_text(t)) for t in [name, *aliases]]
        # Escape punctuation in C++, C# and .NET. Block SQL inside MySQL.
        yield name, re.compile(r"(?<![\w.])(?:" + "|".join(terms) + r")(?!\w)")


PATTERNS = dict(_patterns())


def extract_skills(text: str) -> set[str]:
    normalized = clean_resume_text(text)
    return {name for name, pattern in PATTERNS.items() if pattern.search(normalized)}


def compare_skills(resume_text: str, job_text: str) -> dict:
    resume = extract_skills(resume_text)
    job = extract_skills(job_text)
    common = resume & job
    return {
        "resume_skills": sorted(resume),
        "job_skills": sorted(job),
        "matched": sorted(common),
        "missing_from_resume": sorted(job - resume),
        "coverage_percent": round(100 * len(common) / len(job), 1) if job else None,
    }
