FROM runpod/pytorch:2.3.0-py3.11-cuda12.1.1-devel-ubuntu22.04

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
ENV MODEL_PATH=/workspace/output/mxbai-resume-ranker/checkpoint-21594
ENV DEVICE=cuda

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--loop", "uvloop"]
