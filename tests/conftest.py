import pytest
import pymupdf


@pytest.fixture
def sample_pdf_bytes() -> bytes:

    with pymupdf.open() as document:

        page = document.new_page()

        page.insert_text(
            (72, 72),
            "Python SQL FastAPI"
        )

        return document.tobytes()