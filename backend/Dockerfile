FROM python:3.10-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    APP_ENV=production \
    MODEL_PATH=/app/models/Auto_digit_encoder.h5 \
    SAMPLES_DIR=/app/data/samples \
    BENCHMARKS_DIR=/app/data/benchmarks \
    PORT=8000 \
    WEB_CONCURRENCY=1

WORKDIR /app/backend

RUN adduser --disabled-password --gecos "" appuser

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/backend/requirements.txt

COPY backend/app /app/backend/app
COPY models/Auto_digit_encoder.h5 /app/models/Auto_digit_encoder.h5
COPY data /app/data

RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=25s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"8000\")}/api/v1/health/live', timeout=3)"

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WEB_CONCURRENCY:-1}"]
