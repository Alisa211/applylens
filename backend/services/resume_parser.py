import pymupdf


def extract_resume_text(contents: bytes) -> dict:

    with pymupdf.open(
        stream=contents,
        filetype="pdf"
    ) as document:

        if document.needs_pass:
            raise ValueError("Password-protected PDF")

        pages = []

        for page in document:
            text = page.get_text("text", sort=True)
            pages.append(text)

        full_text = "\n".join(pages).strip()

        if not full_text:
            raise ValueError(
                "No extractable text found. OCR may be required."
            )

        return {
            "total_pages": len(document),
            "total_characters": len(full_text),
            "total_words": len(full_text.split()),
            "text": full_text
        }