# Build from repository root so both skills/ and capstone/ are packaged:
#   docker build -f capstone/Dockerfile -t ax-docops-workbench .
#   docker run --rm -p 8000:8000 --env-file capstone/.env.example ax-docops-workbench

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AX_HOST=0.0.0.0 \
    AX_PORT=8000 \
    AX_WORKBENCH_DATA_DIR=/app/data

WORKDIR /app

COPY skills /app/skills
COPY capstone /app/capstone

RUN pip install --no-cache-dir --upgrade pip setuptools \
    && pip install --no-cache-dir /app/skills /app/capstone \
    && adduser --disabled-password --gecos "" appuser \
    && mkdir -p /app/data \
    && chown -R appuser:appuser /app/data /app/capstone

USER appuser
WORKDIR /app/capstone

EXPOSE 8000

CMD ["ax-docops"]
