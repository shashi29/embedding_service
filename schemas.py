from pydantic import BaseModel, Field, field_validator
from typing import List
from app.core.config import settings


class ScoreRequest(BaseModel):
    job_description: str = Field(..., min_length=10)
    resume_text: str = Field(..., min_length=10)


class ScoreResponse(BaseModel):
    score: float
    score_percent: float


class BatchScoreRequest(BaseModel):
    job_description: str = Field(..., min_length=10)
    resumes: List[str] = Field(..., min_length=1)
    batch_size: int = Field(default=32, ge=1, le=128)

    @field_validator("resumes")
    @classmethod
    def limit_resumes(cls, v):
        if len(v) > settings.MAX_RESUMES_PER_REQUEST:
            raise ValueError(f"Max {settings.MAX_RESUMES_PER_REQUEST} resumes per request")
        return v


class RankedResume(BaseModel):
    index: int
    score: float
    score_percent: float


class BatchScoreResponse(BaseModel):
    total: int
    results: List[RankedResume]
