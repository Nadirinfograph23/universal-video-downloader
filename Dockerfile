# Dedicated Railway runtime for the authenticated DZ Agent API.
# Build context: repository root. Mount a Railway Volume at /data.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    BIND=0.0.0.0 \
    FFMPEG_PATH=/usr/bin/ffmpeg \
    DZAGENT_DOWNLOAD_PATH=/data/downloads \
    DB_PATH=/data/downloader.db

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./
RUN mkdir -p /data/downloads \
    && ffmpeg -version \
    && ffprobe -version

EXPOSE 8000
CMD ["sh", "-c", "uvicorn dzagent_main:app --host 0.0.0.0 --port ${PORT:-8000}"]
