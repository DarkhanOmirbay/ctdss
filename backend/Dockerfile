# Ward API. Build context is the repository root (the image also needs ../engine).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app/engine:/app/backend \
    WARD_DATA_DIR=/app/engine/data \
    WARD_OUTPUT_DIR=/tmp/ward-outputs \
    HF_HOME=/models \
    MPLCONFIGDIR=/tmp/matplotlib \
    FORWARDED_ALLOW_IPS=*

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg curl \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app/backend

# CPU-only PyTorch first (the default wheels bundle CUDA and are several GB)
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --index-url https://download.pytorch.org/whl/cpu torch
COPY backend/requirements.txt ./requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

COPY engine/ward /app/engine/ward
COPY engine/data /app/engine/data
COPY backend/alembic.ini ./alembic.ini
COPY backend/alembic ./alembic
COPY backend/app ./app

RUN useradd --create-home --uid 10001 ward \
 && mkdir -p /models /data/uploads \
 && chown -R ward:ward /models /data
USER ward

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=5s --start-period=60s --retries=10 \
  CMD curl -fsS http://127.0.0.1:8000/api/health || exit 1

# one worker: the cognitive engine keeps models and the knowledge graph in process
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers"]
