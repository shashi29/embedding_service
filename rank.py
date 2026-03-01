import logging
from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security.api_key import APIKeyHeader
from app.schemas import ScoreRequest, ScoreResponse, BatchScoreRequest, BatchScoreResponse, RankedResume
from app.services import ranker
from app.core.config import settings
from app.core.model import model_manager

logger = logging.getLogger(__name__)
router = APIRouter()

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str = Depends(api_key_header)):
    """Verify API key if required by settings"""
    if settings.REQUIRE_API_KEY:
        if not api_key:
            raise HTTPException(
                status_code=403,
                detail="API key missing. Provide via X-API-Key header."
            )
        if not settings.API_KEY:
            logger.warning("REQUIRE_API_KEY is True but no API_KEY is configured")
            raise HTTPException(
                status_code=500,
                detail="Server security not properly configured"
            )
        if api_key != settings.API_KEY:
            logger.warning(f"Invalid API key attempt")
            raise HTTPException(
                status_code=401,
                detail="Invalid API key"
            )
    return api_key


def check_model_loaded():
    if not model_manager.is_loaded:
        raise HTTPException(status_code=503, detail="Model not ready")


@router.post("/score", response_model=ScoreResponse, dependencies=[Depends(verify_api_key)])
async def score(request: ScoreRequest):
    check_model_loaded()
    try:
        s = ranker.score_single(request.job_description, request.resume_text)
        return ScoreResponse(score=s, score_percent=round(s * 100, 2))
    except Exception as e:
        logger.exception("Score failed")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/score/batch", response_model=BatchScoreResponse, dependencies=[Depends(verify_api_key)])
async def score_batch(request: BatchScoreRequest):
    check_model_loaded()
    try:
        scores = ranker.score_batch(request.job_description, request.resumes, request.batch_size)
        results = sorted(
            [RankedResume(index=i, score=s, score_percent=round(s * 100, 2)) for i, s in enumerate(scores)],
            key=lambda x: x.score,
            reverse=True,
        )
        return BatchScoreResponse(total=len(results), results=results)
    except Exception as e:
        logger.exception("Batch score failed")
        raise HTTPException(status_code=500, detail=str(e))
