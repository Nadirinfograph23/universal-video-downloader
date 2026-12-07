"""Authenticated, isolated API surface for DZ Agent integration."""
from __future__ import annotations

import hmac
import ipaddress
import os
import socket
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, HttpUrl

from app.downloader import manager
from app.downloader.ytdlp_wrapper import YtDlpSource

# This router is included by the parent /api router.
router = APIRouter(prefix="/dzagent", tags=["DZ Agent integration"])
_source = YtDlpSource()


class ExtractRequest(BaseModel):
    url: HttpUrl


class DownloadRequest(BaseModel):
    url: HttpUrl
    format_id: str | None = Field(default=None, max_length=128)
    title: str | None = Field(default=None, max_length=500)
    thumbnail: HttpUrl | None = None


def _download_root() -> Path:
    return Path(os.getenv("DZAGENT_DOWNLOAD_PATH", "/data/downloads")).resolve()


async def require_api_key(x_dzagent_key: str | None = Header(default=None, alias="X-DZAgent-Key")):
    expected = os.getenv("DZAGENT_API_KEY", "")
    if not expected:
        raise HTTPException(status_code=503, detail="DZ Agent API is not configured")
    if not x_dzagent_key or not hmac.compare_digest(x_dzagent_key, expected):
        raise HTTPException(status_code=401, detail="Invalid API key")


def _validate_public_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
        raise HTTPException(status_code=400, detail="Only public HTTP(S) URLs are allowed")
    host = parsed.hostname.rstrip(".").lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith((".localhost", ".local", ".internal")):
        raise HTTPException(status_code=400, detail="Local and private hosts are not allowed")
    try:
        addresses = {
            item[4][0]
            for item in socket.getaddrinfo(
                host,
                parsed.port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
        }
    except OSError:
        raise HTTPException(status_code=400, detail="URL host could not be resolved")
    if not addresses:
        raise HTTPException(status_code=400, detail="URL host could not be resolved")
    for address in addresses:
        if not ipaddress.ip_address(address.split("%", 1)[0]).is_global:
            raise HTTPException(status_code=400, detail="Local and private hosts are not allowed")
    return url


@router.post("/extract", dependencies=[Depends(require_api_key)])
async def extract_for_dzagent(req: ExtractRequest):
    url = _validate_public_url(str(req.url))
    try:
        result = await _source.extract(url)
        return {
            "success": True,
            "title": result.title,
            "thumbnail": result.thumbnail,
            "duration": result.duration,
            "formats": [f.__dict__ for f in result.formats],
        }
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.post("/download", dependencies=[Depends(require_api_key)])
async def create_dzagent_download(req: DownloadRequest):
    url = _validate_public_url(str(req.url))
    root = _download_root()
    try:
        root.mkdir(parents=True, exist_ok=True)
        if not root.is_dir():
            raise OSError("Download directory is not available")
        job_id = await manager.create_job(
            url=url,
            title=req.title,
            format_id=req.format_id,
            output_path=str(root),
            output_template=None,
            cookies=None,
            thumbnail=str(req.thumbnail) if req.thumbnail else None,
        )
        return {
            "success": True,
            "job_id": job_id,
            "status_url": f"/api/dzagent/downloads/{job_id}",
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Could not queue download: {exc}")


@router.get("/downloads/{job_id}", dependencies=[Depends(require_api_key)])
async def get_dzagent_download(job_id: str):
    jobs = await manager.list_jobs()
    job = next((item for item in jobs if item.get("id") == job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="Download job not found")
    result = {
        "success": job.get("status") == "completed",
        "job_id": job_id,
        "status": job.get("status"),
        "progress": job.get("progress") or 0,
        "title": job.get("title"),
        "error": job.get("error_message"),
    }
    if job.get("status") == "completed":
        result["file_url"] = f"/api/dzagent/downloads/{job_id}/file"
    return result


@router.get("/downloads/{job_id}/file", dependencies=[Depends(require_api_key)])
async def get_dzagent_download_file(job_id: str):
    jobs = await manager.list_jobs()
    job = next((item for item in jobs if item.get("id") == job_id), None)
    if not job:
        raise HTTPException(status_code=404, detail="Download job not found")
    if job.get("status") != "completed" or not job.get("filepath"):
        raise HTTPException(status_code=409, detail="Download is not completed")
    root = _download_root()
    file_path = Path(job["filepath"]).resolve()
    if root not in file_path.parents or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Downloaded file is unavailable")
    return FileResponse(file_path, filename=file_path.name, media_type="application/octet-stream")
