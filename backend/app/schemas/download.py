from pydantic import BaseModel, HttpUrl
from typing import Optional, List


class DownloadRequest(BaseModel):
    url: HttpUrl
    format_id: Optional[str] = None
    output_path: Optional[str] = None
    output_template: Optional[str] = None
    download_path: Optional[str] = None  # User-chosen folder from "Choose folder to save"; persisted and used for this and future downloads


class DownloadResponse(BaseModel):
    job_id: str


class RemoveDownloadsRequest(BaseModel):
    job_ids: List[str] = []  # empty = remove all
