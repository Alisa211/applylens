import pymupdf, pytest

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


def make_pdf(*pages, locked=False):

    with pymupdf.open() as doc:

        for text in pages:

            page = doc.new_page()

            if text:
                page.insert_text((72, 72), text)

        if locked:
            return doc.tobytes(
                encryption=pymupdf.PDF_ENCRYPT_AES_256,
                owner_pw="test-owner",
                user_pw="test-reader",
            )

        return doc.tobytes()

def upload_pdf(client, content):

    return client.post(
        UPLOAD_URL,
        files={
            "file": (
                "sample.pdf",
                content,
                "application/pdf"
            )
        }
    )

def test_blank_pdf(client):

    response = upload_pdf(
        client,
        make_pdf("")
    )

    assert response.status_code == 422

def test_locked_pdf(client):
    response = upload_pdf(
        client,
        make_pdf("Python", locked=True)
    )

    assert response.status_code == 422

def test_two_pages(client):

    response = upload_pdf(
        client,
        make_pdf("Python SQL", "FastAPI")
    )

    assert response.status_code == 200

    stats = response.json()["resume_data"]

    assert stats["total_pages"] == 2

    assert stats["total_words"] == 3

def test_corrupted_pdf(client):
    response = upload_pdf(
        client,
        b"%PDF-1.7\ninvalid"
    )

    assert response.status_code == 422

def test_one_byte_over_limit(client):

    content = b"%PDF-" + b"x" * (
        5 * 1024 * 1024 - 4
    )

    assert len(content) == 5 * 1024 * 1024 + 1

    response = upload_pdf(client, content)

    assert response.status_code == 413

def test_exact_limit(
    client,
    sample_pdf_bytes,
    monkeypatch
):

    monkeypatch.setattr(
        "backend.api.resume.MAX_FILE_SIZE",
        len(sample_pdf_bytes)
    )

    response = upload_pdf(
        client,
        sample_pdf_bytes
    )

    assert response.status_code == 200