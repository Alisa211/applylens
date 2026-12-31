import pymupdf

from fastapi import APIRouter, UploadFile, HTTPException

from backend.services.resume_processor import process_resume
from backend.schemas.resume import ResumeResponse, ResumeStatistics


router = APIRouter()

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post(
    "/upload_resume",
    response_model=ResumeResponse
)
async def upload_resume(file: UploadFile):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are allowed"
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 5 MB"
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file header"
        )

    try:
        result = process_resume(contents)

    except pymupdf.FileDataError as error:
        raise HTTPException(
            status_code=422,
            detail="Unable to read the PDF document"
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail="PDF is protected or contains no extractable text"
        ) from error

    return ResumeResponse(
        filename=file.filename,
        content_type=file.content_type,
        size_bytes=len(contents),
        size_kb=round(len(contents) / 1024, 2),
        message="Resume processed successfully",
        resume_data=ResumeStatistics(
            total_pages=result["total_pages"],
            total_words=result["total_words"],
            total_characters=result["total_characters"]
        )
    )