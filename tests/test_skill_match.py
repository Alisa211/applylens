import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.services.skill_extractor import extract_skills, compare_skills


@pytest.mark.parametrize("text,expected", [
    ("JavaScript MySQL", {"JavaScript", "MySQL"}),
    ("Java SQL", {"Java", "SQL"}),
    ("C++ C# .NET Node.js", {"C++", "C#", ".NET", "Node.js"}),
    ("ML machine\nlearning ML", {"Machine Learning"}),
    ("Ｐｙｔｈｏｎ Py\u200bthon", {"Python"}),
    ("fast api sklearn", {"FastAPI", "Scikit-learn"}),
    ("NoSQL vacation", set()),
])
def test_mentions(text, expected):
    assert extract_skills(text) == expected


def test_unscorable():
    assert compare_skills("Python", "Team player")["coverage_percent"] is None


def test_zero_overlap():
    assert compare_skills("Java", "Python")["coverage_percent"] == 0


def test_match_api(sample_pdf_bytes):
    with TestClient(app) as client:
        response = client.post(
            "/api/match_skills",
            files={"file": ("test.pdf", sample_pdf_bytes, "application/pdf")},
            data={"job_text": "Python SQL FastAPI Docker"},
        )
    assert response.status_code == 200
    assert response.json() == {
        "resume_skills": ["FastAPI", "Python", "SQL"],
        "job_skills": ["Docker", "FastAPI", "Python", "SQL"],
        "matched": ["FastAPI", "Python", "SQL"],
        "missing_from_resume": ["Docker"],
        "coverage_percent": 75.0,
    }


def test_blank_job(sample_pdf_bytes):
    with TestClient(app) as client:
        response = client.post(
            "/api/match_skills",
            files={"file": ("test.pdf", sample_pdf_bytes, "application/pdf")},
            data={"job_text": "   "},
        )
    assert response.status_code == 422
