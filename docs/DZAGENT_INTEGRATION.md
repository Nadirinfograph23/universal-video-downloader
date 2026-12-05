# DZ Agent integration (test branch)

This branch adds a dedicated server-to-server API entrypoint. The original local UI/API entrypoint (main.py), its routes, and WebSocket behavior are left unchanged.

## Dedicated deployment

Deploy from the backend directory with:

    uvicorn dzagent_main:app --host 0.0.0.0 --port $PORT

This entrypoint exposes only /health and the authenticated /api/dzagent/* routes. It does not mount the legacy unauthenticated local/browser API or WebSocket routes.

## Endpoints

All /api/dzagent/* endpoints require the X-DZAgent-Key header.

- POST /api/dzagent/extract — JSON {"url":"https://public-video-url"}; returns title, thumbnail, duration and formats.
- POST /api/dzagent/download — JSON {"url":"...","format_id":"optional","title":"optional","thumbnail":"optional"}; returns a job ID.
- GET /api/dzagent/downloads/{job_id} — returns status and progress.
- GET /api/dzagent/downloads/{job_id}/file — streams the completed file.
- GET /health — basic health check, no secret required.

## Required server-side variables

- DZAGENT_API_KEY: long random secret, shared only by DZ Agent server-side proxy and this service.
- DZAGENT_DOWNLOAD_PATH: persistent mounted volume path, e.g. /data/downloads.
- DB_PATH: persistent database file, e.g. /data/downloader.db.

Mount a persistent volume at /data and set both DZAGENT_DOWNLOAD_PATH and DB_PATH as shown. Without persistent storage, download files and job history can disappear on restart/redeploy.

Never expose the API key in frontend code. DZ Agent must call this API through a server-side proxy.

## Security and limitations

- The new endpoints fail closed if the API key is missing or incorrect.
- URL validation allows HTTP(S), rejects credentials, localhost/private hostnames and DNS answers that are not globally routable.
- DNS validation is an initial SSRF safeguard, not a complete egress firewall. Enforce outbound restrictions at hosting level.
- Do not use this service to access private/login-gated content or bypass platform access controls. Datacenter IP restrictions may still prevent extraction.
- FFmpeg may be required to merge separate audio/video streams.
- Test auth rejection, extraction, file delivery and volume persistence before connecting DZTube. This branch does not deploy or connect to production.
