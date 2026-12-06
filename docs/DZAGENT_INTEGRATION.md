# DZ Agent integration (isolated test branch)

This branch adds a dedicated server-to-server API entrypoint. The original local UI/API entrypoint (`main.py`), its routes, and WebSocket behavior are left unchanged. Do not merge or connect this service to production until the deployment and real-download checks below pass.

## Railway deployment configuration

The repository-root `Dockerfile` is the intended runtime definition for this integration branch.

- **Source repository:** `Nadirinfograph23/universal-video-downloader`
- **Branch:** `railway-ffmpeg-runtime`
- **Root Directory / build context:** repository root (leave blank or `/`, not `/backend`)
- **Dockerfile path:** `/Dockerfile`
- **Start command:** leave unset; the Dockerfile starts `uvicorn dzagent_main:app`
- **Persistent volume:** mount at `/data`
- **Required service variables:**
  - `DZAGENT_API_KEY`: long random secret shared only with the DZ Agent server-side proxy.
  - `DZAGENT_DOWNLOAD_PATH=/data/downloads`
  - `DB_PATH=/data/downloader.db`
  - `FFMPEG_PATH=/usr/bin/ffmpeg` (already set by the Dockerfile)

The Dockerfile installs FFmpeg and FFprobe and verifies both during image build. It installs Python dependencies from `backend/requirements.txt`, copies the backend into `/app`, and launches the isolated app on Railway's dynamic `PORT`.

Do not set the Railway root directory to `/backend` while using this root Dockerfile: that would make the build context inconsistent. If a different build method is chosen, update and verify the deployment instructions first.

## Endpoints

All `/api/dzagent/*` endpoints require the `X-DZAgent-Key` header.

- `POST /api/dzagent/extract` — JSON `{"url":"https://public-video-url"}`; returns title, thumbnail, duration and formats.
- `POST /api/dzagent/download` — JSON `{"url":"...","format_id":"optional","title":"optional","thumbnail":"optional"}`; returns a job ID.
- `GET /api/dzagent/downloads/{job_id}` — returns status and progress.
- `GET /api/dzagent/downloads/{job_id}/file` — streams the completed file.
- `GET /health` — basic health check, no secret required.

## Storage requirements

Mount a persistent volume at `/data`. The service writes download files to `/data/downloads` and the SQLite database to `/data/downloader.db`. Without the volume, files and job history can disappear on restart or redeploy. The volume must be writable by the container process.

## Required validation before DZ Agent integration

1. Image build succeeds, including the FFmpeg and FFprobe checks.
2. `GET /health` returns `{"status":"ok"}`.
3. An authenticated endpoint rejects a missing or invalid key and accepts the correct server-side key.
4. Extraction works for each target platform independently.
5. A real download job reaches `completed`; its file endpoint returns a non-empty file.
6. Use `ffprobe` to confirm expected audio/video streams, including a case requiring separate-stream merging.
7. Restart/redeploy and confirm job history and downloaded files remain available through the mounted volume.
8. Only then connect the server-side DZ Agent proxy and test its user-facing flow.

## Security and limitations

- The new endpoints fail closed if the API key is missing or incorrect.
- Never expose `DZAGENT_API_KEY` in frontend/browser code; DZ Agent must call this API through a server-side proxy.
- URL validation allows HTTP(S), rejects credentials, localhost/private hostnames and DNS answers that are not globally routable. This is an initial SSRF safeguard, not a complete egress firewall; hosting-level outbound restrictions are still recommended.
- Do not use this service to access private/login-gated content or bypass platform access controls. Datacenter IP restrictions may still prevent extraction.
- FFmpeg is installed in the image to support merging separate audio/video streams.
- YouTube is intentionally not wired into this new route yet; keep the existing YouTube path unchanged until separately validated.
- This branch is isolated and must not deploy to the production Cloudflare Worker or change the DZ Agent production domain.
