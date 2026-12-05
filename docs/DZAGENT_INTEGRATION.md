# DZ Agent integration (test branch)

This branch adds a separate authenticated API surface. Existing local UI and /api/* routes are not changed.

All endpoints require the X-DZAgent-Key header:
- POST /api/dzagent/extract — JSON {"url":"https://public-video-url"}; returns title, thumbnail, duration and formats.
- POST /api/dzagent/download — JSON {"url":"...","format_id":"optional","title":"optional","thumbnail":"optional"}; returns a job ID.
- GET /api/dzagent/downloads/{job_id} — returns status and progress.
- GET /api/dzagent/downloads/{job_id}/file — streams the completed file.

Required server-side variables:
- DZAGENT_API_KEY: long random secret, shared only by DZ Agent server-side proxy and this service.
- DZAGENT_DOWNLOAD_PATH: persistent mounted volume path, e.g. /data/downloads.

Never expose the API key in frontend code. DZ Agent must call this API through a server-side proxy. A persistent volume is required or files may disappear on restart.

Security notes:
- The new endpoints fail closed if the API key is missing or incorrect.
- URL validation allows HTTP(S), rejects credentials, localhost/private hostnames and DNS answers that are not globally routable.
- DNS validation is an initial SSRF safeguard, not a complete egress firewall. Enforce outbound restrictions at hosting level.
- Existing local endpoints remain unauthenticated for backward compatibility and are intended only for trusted local/LAN use. Do not expose them publicly until separately secured.
- Do not use this service to access private/login-gated content or bypass platform access controls. Datacenter IP restrictions may still prevent extraction.
- FFmpeg may be required to merge separate audio/video streams.
- Test extraction, auth rejection, file delivery and volume persistence before connecting DZTube. This branch does not deploy or connect to production.
