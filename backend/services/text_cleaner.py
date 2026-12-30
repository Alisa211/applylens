import re
import unicodedata


def clean_resume_text(text: str) -> str:

    text = unicodedata.normalize("NFKC", text)

    text = text.casefold()

    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")

    text = re.sub(r"\s+", " ", text)

    text = text.strip()

    return text