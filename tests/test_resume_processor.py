from backend.services.resume_processor import process_resume

def test_processor_returns_dictionary(sample_pdf_bytes):
    result = process_resume(sample_pdf_bytes)
    assert isinstance(result, dict)

def test_processor_preserves_raw_text(sample_pdf_bytes):
    result = process_resume(sample_pdf_bytes)
    assert result["raw_text"].strip() == "Python SQL FastAPI"

def test_processor_preserves_cleaned_text(sample_pdf_bytes):
    result = process_resume(sample_pdf_bytes)
    assert result["cleaned_text"].strip() == "python sql fastapi"

def test_processor_preserves_metadata(sample_pdf_bytes):

    result = process_resume(sample_pdf_bytes)

    assert result["total_pages"] == 1
    assert result["total_words"] == 3
    assert result["total_characters"] == 18


def test_processor_output_contract(sample_pdf_bytes):

    result = process_resume(sample_pdf_bytes)

    expected_keys = {
        "total_pages",
        "total_words",
        "total_characters",
        "raw_text",
        "cleaned_text"
    }

    assert expected_keys.issubset(result.keys()) 