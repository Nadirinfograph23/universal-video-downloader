"""Dedicated DZ Agent-only app.

Deploy this entrypoint for public server-to-server integration. It intentionally
does not mount the legacy unauthenticated browser/local API or WebSocket routes.
"""
import logging
import shutil
from pathlib import Path

from fastapi import FastAPI

from app.api.routes.dzagent import router as dzagent_router
from app.core.config import settings
from app.downloader.manager import start_manager

logger = logging.getLogger(__name__)
app = FastAPI(title="Universal Video Downloader - DZ Agent API", version="0.1.0")
app.include_router(dzagent_router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.on_event("startup")
async def startup():
    ffmpeg = shutil.which("ffmpeg") or (settings.FFMPEG_PATH if settings.FFMPEG_PATH else None)
    if not ffmpeg and settings.FFMPEG_PATH:
        ffmpeg = str(Path(settings.FFMPEG_PATH).resolve()) if Path(settings.FFMPEG_PATH).exists() else None
    if not ffmpeg:
        logger.warning("FFmpeg not found; some separate audio/video formats may not merge.")
    await start_manager()
