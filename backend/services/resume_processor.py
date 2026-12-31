from backend.services.resume_parser import extract_resume_text
from backend.services.text_cleaner import clean_resume_text


def process_resume(contents: bytes) -> dict:

    parsed_resume = extract_resume_text(contents)

    raw_text = parsed_resume["text"]

    cleaned_text = clean_resume_text(raw_text)

    return {
        "total_pages": parsed_resume["total_pages"],
        "total_characters": parsed_resume["total_characters"],
        "total_words": parsed_resume["total_words"],
        "raw_text": raw_text,
        "cleaned_text": cleaned_text
    }