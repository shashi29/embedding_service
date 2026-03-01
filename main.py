import os
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security.api_key import APIKeyHeader
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.routers import rank
from app.core.model import model_manager
from app.core.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address)

# API Key setup
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading model...")
    model_manager.load()
    logger.info("Model ready.")
    yield
    logger.info("Shutting down...")
    model_manager.unload()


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
            logger.warning(f"Invalid API key attempt from {api_key[:4]}...")
            raise HTTPException(
                status_code=401,
                detail="Invalid API key"
            )
    return api_key


app = FastAPI(
    title="Resume Ranker API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda request, exc: JSONResponse(
    status_code=429,
    content={"detail": "Rate limit exceeded. Maximum requests per minute exceeded."}
))

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["X-API-Key", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {duration:.3f}s")
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled error: {exc}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(rank.router, prefix="/api/v1", tags=["ranking"])


@app.get("/health")
@limiter.limit("10/minute")
async def health(request: Request, api_key: str = Depends(verify_api_key)):
    return {"status": "ok", "model_loaded": model_manager.is_loaded}
