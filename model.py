import logging
import torch
from sentence_transformers import CrossEncoder
from app.core.config import settings

logger = logging.getLogger(__name__)


class ModelManager:
    def __init__(self):
        self._model: CrossEncoder | None = None

    def load(self):
        self._model = CrossEncoder(
            settings.MODEL_PATH,
            max_length=settings.MAX_LENGTH,
            device=settings.DEVICE,
            tokenizer_args={"fix_mistral_regex": True},
        )
        logger.info(f"Model loaded on {settings.DEVICE}")

    def unload(self):
        del self._model
        self._model = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def model(self) -> CrossEncoder:
        if self._model is None:
            raise RuntimeError("Model not loaded")
        return self._model


model_manager = ModelManager()
