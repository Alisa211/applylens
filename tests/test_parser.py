from backend.services.resume_parser import extract_resume_text


def test_pdf_fixture_returns_bytes(sample_pdf_bytes):

    assert isinstance(sample_pdf_bytes, bytes)


def test_pdf_header(sample_pdf_bytes):

    assert sample_pdf_bytes.startswith(b"%PDF-")


def test_parser_returns_dictionary(sample_pdf_bytes):

    result = extract_resume_text(sample_pdf_bytes)

    assert isinstance(result, dict)


def test_page_count(sample_pdf_bytes):

    result = extract_resume_text(sample_pdf_bytes)

    assert result["total_pages"] == 1


def test_word_count(sample_pdf_bytes):

    result = extract_resume_text(sample_pdf_bytes)

    assert result["total_words"] == 3


def test_character_count(sample_pdf_bytes):

    result = extract_resume_text(sample_pdf_bytes)

    assert result["total_characters"] == 18


def test_extracted_text(sample_pdf_bytes):

    result = extract_resume_text(sample_pdf_bytes)

    assert result["text"].strip() == "Python SQL FastAPI"