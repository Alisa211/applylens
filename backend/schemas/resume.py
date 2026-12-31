from pydantic import BaseModel

class ResumeStatistics(BaseModel):

    total_pages: int
    total_words: int
    total_characters: int

class ResumeResponse(BaseModel):

    filename: str | None
    content_type: str
    size_bytes: int
    size_kb: float
    message: str
    resume_data: ResumeStatistics
