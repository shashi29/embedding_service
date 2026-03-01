import re
from app.core.model import model_manager


def clean_html(text: str) -> str:
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def score_single(job_description: str, resume_text: str) -> float:
    jd = clean_html(job_description)
    return float(model_manager.model.predict([[jd, resume_text]])[0])


def score_batch(job_description: str, resumes: list[str], batch_size: int = 32) -> list[float]:
    jd = clean_html(job_description)
    pairs = [[jd, r] for r in resumes]
    scores = model_manager.model.predict(pairs, batch_size=batch_size, show_progress_bar=False)
    return scores.tolist()
