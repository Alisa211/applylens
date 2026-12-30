import pytest
from backend.services.text_cleaner import clean_resume_text

@pytest.mark.parametrize(
    "raw_text, expected",
    [
        ("PYTHON", "python"),

        ("   Python   ", "python"),

        ("Data     Science", "data science"),

        ("Machine\nLearning", "machine learning"),

        ("Artificial\tIntelligence", "artificial intelligence"),

        ("Ｐｙｔｈｏｎ", "python"),

        ("Py\u200bthon", "python"),

        ("\ufeffPython", "python"),

        ("C++ C# .NET", "c++ c# .net"),

        ("Node.js CI/CD", "node.js ci/cd"),

        ("Python 3.11", "python 3.11"),

        ("", ""),

        ("   ", ""),

        ("Straße", "strasse"),

        ("AI\r\nML", "ai ml")
    ]
)

def test_clean_resume_text(raw_text, expected):
    result = clean_resume_text(raw_text)
    assert result == expected

def test_idempotency():
    raw_text = "   PYTHON\n SQL   FastAPI   "
    first_clean = clean_resume_text(raw_text)
    secont_clean = clean_resume_text(raw_text)
    assert first_clean == secont_clean

def test_output_type():
    result = clean_resume_text("Python")
    assert isinstance(result, str)

def test_orignal_text_preserved():
    raw_text = "   PYTHON   "
    clean_resume_text(raw_text)
    assert raw_text == "   PYTHON   "

    