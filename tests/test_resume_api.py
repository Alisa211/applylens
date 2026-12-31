import pytest

from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture
def client():

    with TestClient(app) as test_client:
        yield test_client


UPLOAD_URL = "/api/upload_resume"


def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_valid_pdf_upload(client, sample_pdf_bytes):

    response = client.post(
        UPLOAD_URL,
        files={
            "file": (
                "resume.pdf",
                sample_pdf_bytes,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "resume.pdf"
    assert data["size_bytes"] == len(sample_pdf_bytes)
    assert data["resume_data"]["total_pages"] == 1
    assert data["resume_data"]["total_words"] == 3
    assert data["resume_data"]["total_characters"] == 18


def test_private_text_not_exposed(client, sample_pdf_bytes):

    response = client.post(
        UPLOAD_URL,
        files={
            "file": (
                "resume.pdf",
                sample_pdf_bytes,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data["resume_data"]) == {
        "total_pages",
        "total_words",
        "total_characters"
    }

    assert "raw_text" not in data
    assert "cleaned_text" not in data
    assert "Python SQL FastAPI" not in response.text


def test_invalid_file_type(client):

    response = client.post(
        UPLOAD_URL,
        files={
            "file": (
                "resume.txt",
                b"Python SQL",
                "text/plain"
            )
        }
    )

    assert response.status_code == 415


def test_empty_file(client):

    response = client.post(
        UPLOAD_URL,
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_invalid_pdf_header(client):

    response = client.post(
        UPLOAD_URL,
        files={
            "file": (
                "fake.pdf",
                b"Not a PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_missing_file(client):

    response = client.post(UPLOAD_URL)

    assert response.status_code == 422


def test_oversized_file(client):

    oversized_file = b"%PDF-" + b"x" * (5 * 1024 * 1024)

    response = client.post(
        UPLOAD_URL,
        files={
            "file": (
                "large.pdf",
                oversized_file,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413