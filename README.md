# Universal Video Downloader

**Paste a video URL → pick quality → download.** Open-source universal video downloader powered by yt-dlp: YouTube, Vimeo, TikTok, and 1000+ sites. FastAPI + React, self-hosted, no cloud.

---

## Tagline

*Paste a video URL → pick quality → download. Universal support for YouTube, Vimeo, TikTok and 1000+ sites. Self-hosted, no cloud.*

---

## Description

Universal Video Downloader is a **local-first** web app: you run the backend and frontend on your PC or LAN. Paste any supported video URL, **Extract** to get title and format list, choose quality, then **Download**. Files are saved to a folder you choose (or system Downloads). No account, no cloud upload — everything runs on your machine. Built with **FastAPI** (Python) and **React** (TypeScript, Vite). Ideal for self-hosted video downloads, batch/playlist jobs, and developers who want a yt-dlp-based REST API with a ready-made UI.

---

## Key features

- **Paste URL → Extract → Choose format → Download** — Get video info (title, thumbnail, formats) without downloading; then pick quality and start the download.
- **Save location:** Default is system Downloads if it exists. If not set, the app asks **"Where do you want to save this video?"** once; that folder is used for all future downloads.
- **Queue and worker pool** — Configurable max concurrent downloads; jobs are queued and processed in order.
- **WebSocket live progress** — Percentage, speed, and ETA per job in the UI.
- **Pause, resume, cancel, retry** — Full control over queued and active downloads.
- **Playlist support** — Extract playlist metadata; add multiple jobs from a playlist.
- **SQLite persistence** — Job history and settings (download path, max concurrent, etc.) stored locally.
- **Settings** — Download folder, max concurrent, optional cookies file and proxy (for age-restricted or geo-blocked content).
- **API docs** — Swagger UI at `/docs` when the backend is running. No authentication (for trusted local/LAN use only).

---

## Supported platforms and services

**Single video and playlist URLs** from:

- **YouTube** (videos, playlists, Shorts)
- **Vimeo, TikTok, Twitter/X, Instagram, Facebook, Dailymotion**
- **1000+ other sites** supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)

Age-restricted or private content may require a **cookies file** (set `COOKIES_PATH` in `.env`). **FFmpeg** (on PATH or `FFMPEG_PATH`) is needed for merging video+audio when you choose formats that download separately.

---

## Quick start

1. **Backend**
   ```bash
   cd backend
   python -m venv venv
   pip install -r requirements.txt
   cp .env.example .env   # optional: edit .env
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
   **Windows (PowerShell)** — If script execution is disabled, run without activating venv:
   ```powershell
   .\venv\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Frontend**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. Open **http://localhost:5173**. API: **http://localhost:8000**. Swagger: **http://localhost:8000/docs**.

---

## Demo usage

How the app works end-to-end:

1. **Paste URL** — Enter a video link (e.g. `https://www.youtube.com/watch?v=...` or `https://vimeo.com/...`) in the **Video URL** field.
2. **Extract** — Click **Extract**. The app fetches title, thumbnail, and available formats (no download yet).
3. **Select format** — Choose quality from the dropdown (e.g. "Best" or a specific resolution). Optionally pick a different save folder when prompted.
4. **Download** — Click **Download**. The job is queued; progress (%, speed, ETA) appears in the download list.
5. **Completed** — When status is **completed**, use **Copy path** to open the file location. Failed jobs show a **Reason** (error message) for debugging.

**API flow (for scripts or integration):**

- `POST /api/extract` with `{ "url": "https://..." }` → returns title, thumbnail, `formats[]`, `playlist_entries[]`.
- `POST /api/download` with `{ "url": "...", "format_id": "optional", "download_path": "optional" }` → returns `job_id`.
- `GET /api/downloads` → list jobs with status and progress.
- WebSocket `ws://localhost:8000/ws/progress` → live progress events per job.

---

## Installation (detailed)

### Prerequisites

- **Python 3.11+**
- **Node 18+**
- **FFmpeg** (on PATH or set `FFMPEG_PATH` in `.env`)

### Environment variables

Copy `backend/.env.example` to `backend/.env` and adjust if needed.

| Variable         | Description |
|------------------|-------------|
| `PORT`           | Backend port (default 8000). |
| `BIND`           | Bind address (default 0.0.0.0). |
| `DOWNLOAD_PATH`  | Optional. If set and the folder exists, used as default save folder. Otherwise app uses system Downloads or asks at first download. |
| `DB_PATH`        | SQLite database path (default `./storage/downloader.db`). |
| `MAX_CONCURRENT` | Max concurrent downloads (default 2). |
| `QUEUE_MAX_SIZE` | Max queue size (default 100). |
| `FFMPEG_PATH`    | Optional path to FFmpeg binary. |
| `PROXY`          | Optional proxy URL. |
| `COOKIES_PATH`   | Optional path to cookies file for age-restricted/private content. |

---

## Project structure

```
universal-video-downloader/
├── backend/
│   ├── main.py                 # FastAPI app; routes, WebSocket, CORS
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── core/               # config, logging
│       ├── database/           # SQLite session, repositories (downloads, settings)
│       ├── schemas/            # Pydantic request/response (extract, download, settings)
│       ├── downloader/         # ytdlp_wrapper, queue, manager (workers)
│       └── api/
│           ├── routes/         # extract, download, downloads list, pause/resume/cancel/retry, settings
│           └── websocket/      # /ws/progress
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Main UI: URL input, Extract, format picker, download list
│   │   ├── store/              # Zustand: downloads, progress, debug log
│   │   ├── services/           # API client (axios)
│   │   └── components/         # ChooseFolderModal, etc.
│   ├── package.json
│   └── vite.config.ts
├── README.md
├── CONTRIBUTING.md
└── GITHUB_SETUP.md             # Repo description, topics, tagline, keywords (copy-paste)
```

| Path | Purpose |
|------|---------|
| `backend/main.py` | FastAPI app entry; mounts routes, WebSocket, CORS. |
| `backend/app/core/config.py` | Env (PORT, DOWNLOAD_PATH, DB_PATH, etc.); effective download path. |
| `backend/app/database/` | SQLite connection; `downloads` and `settings` tables. |
| `backend/app/downloader/ytdlp_wrapper.py` | yt-dlp: extract metadata, run download with progress hook. |
| `backend/app/downloader/manager.py` | Queue + workers; pause/resume/cancel/retry. |
| `backend/app/api/routes/` | REST: extract, download, downloads list, settings. |
| `backend/app/api/websocket/` | WebSocket `/ws/progress` for live progress. |
| `frontend/src/store/` | Zustand: download list, progress; API actions. |
| `frontend/src/services/` | Axios API client. |
| `frontend/src/components/` | Choose folder modal, etc. |

---

## Key concepts

- **Extract** — Get video info (title, formats) without downloading.
- **Format** — Quality option (e.g. 1080p, best).
- **Job** — One download task (queued → downloading → completed/failed).
- **Queue** — List of jobs waiting or running.
- **WebSocket** — Live updates (progress %, speed, ETA).
- **yt-dlp** — Engine that fetches video from 1000+ sites.
- **Effective download path** — Where files are saved (system Downloads or user-chosen folder).

---

## Running tests

- **Backend:** From repo root with backend venv activated: `pytest backend/tests -v`
- **Frontend:** In `frontend`: `npm run test`
- **E2E:** In `frontend`: `npm run e2e` (Playwright)

---

## API docs

When the backend is running: **http://localhost:8000/docs** (Swagger/OpenAPI).

---

## Windows

- Use **PowerShell** for commands.
- Activate venv: `.\venv\Scripts\Activate.ps1` from `backend`. Or run without activating: `.\venv\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000`
- FFmpeg: `winget install FFmpeg` or set `FFMPEG_PATH` in `.env`.

---

## yt-dlp updates

yt-dlp is updated frequently for site support. Upgrade: `pip install -U yt-dlp`. Pin a version in `requirements.txt` if you prefer stability.

---

## Contributing

See **[CONTRIBUTING.md](CONTRIBUTING.md)** for setup, lint, tests, and PR workflow. New contributors: start with the README and project structure, then run the app and explore **http://localhost:8000/docs**.

---

## License

MIT
