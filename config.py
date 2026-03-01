from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    MODEL_PATH: str = "/workspace/output/mxbai-resume-ranker/checkpoint-21594"
    MAX_LENGTH: int = 4096
    DEVICE: str = "cuda"
    DEFAULT_BATCH_SIZE: int = 32
    MAX_RESUMES_PER_REQUEST: int = 1000
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    API_KEY: str = ""
    REQUIRE_API_KEY: bool = True
    RATE_LIMIT: str = "100/minute"

    class Config:
        env_file = ".env"


settings = Settings()
