from fastapi import APIRouter, UploadFile, HTTPException


router = APIRouter()

MAX_FILE_SIZE = 5 * 1024 * 1024

@router.post("/upload_resume")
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

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
        "size_kb": round(len(contents) / 1024, 2),
        "message": "Resume uploaded successfully"
    }

