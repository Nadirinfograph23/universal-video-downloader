# GitHub & SEO — Copy-Paste Ready

Use these when creating or editing your GitHub repository and for search visibility.

---

## How to update your repo on GitHub

### Option A: Run the script (recommended)

From the repo root, with a GitHub token that has `repo` scope:

```bash
# Create a classic Personal Access Token at: GitHub → Settings → Developer settings → Personal access tokens
# Scopes: repo

set GITHUB_TOKEN=your_token_here
# Optional if not using git remote origin:
# set GITHUB_REPO=your-username/universal-video-downloader

node scripts/set-github-about.mjs
```

The script sets the **description** and **topics** from this file in one go. Repo is detected from `git remote origin` unless you set `GITHUB_REPO`.

### Option B: Manual (web UI)

1. **Description & topics**  
   On your repo page → **About** (right sidebar) → click the **gear icon** → paste the description below → **Topics** → add the topics (one by one; use suggestions when they match). Save.

2. **Rename repo (optional)**  
   **Settings** → **General** → **Repository name** → e.g. `universal-video-downloader` → Rename. Old URLs redirect.

3. **Push latest code**  
   Commit and push your default branch (`main`) so the README and all changes are live. GitHub (and Google) use the default branch for the repo page and search.

---

## 1. Repository description (max 160 characters)

**Copy for GitHub repo "About" → Description:**

```
Universal video downloader from URL. YouTube, Vimeo, TikTok, 1000+ sites. Paste link → pick quality → save. FastAPI + React, self-hosted, no cloud.
```

*(Character count: 127)*

---

## 2. GitHub topics (25–30 tags)

Add these in GitHub: **About** → **Topics** → Add topics.

```
universal-video-downloader
video-downloader
youtube-downloader
yt-dlp
yt-dlp-web
fastapi
react
python
typescript
vite
self-hosted
open-source
download-videos
paste-url
quality-selector
download-queue
websocket
sqlite
rest-api
swagger
playlist-download
batch-download
vimeo-downloader
tiktok-downloader
instagram-downloader
ffmpeg
no-cloud
local-first
mit-license
developer-tools
```

---

## 3. Short tagline (for marketing / social)

**One line:**
```
Paste a video URL → pick quality → download. Universal support for YouTube, Vimeo, TikTok and 1000+ sites. Self-hosted, no cloud.
```

**Ultra-short (e.g. Twitter):**
```
Universal video downloader from URL. YouTube, Vimeo, TikTok, 1000+ sites. FastAPI + React. Self-hosted.
```

---

## 4. Suggested repository keywords (GitHub + Google)

Use in README, description, and docs for search:

- universal video downloader  
- video downloader from URL  
- youtube video downloader open source  
- yt-dlp web interface  
- download youtube videos self hosted  
- fastapi video downloader  
- react video downloader app  
- paste url download video  
- vimeo tiktok downloader  
- self-hosted video downloader  
- open source video downloader  
- download video by link  

---

## 5. Demo usage (text for README / docs)

See **README.md** → **Demo usage** section. Summary:

1. Paste a video URL (e.g. YouTube, Vimeo, TikTok).
2. Click **Extract** to fetch title, thumbnail, and format list.
3. Choose quality (or leave "Best").
4. Click **Download**; choose save folder if prompted.
5. Watch progress in the list; when status is "completed", use **Copy path** to open the file.

API: `POST /api/extract` with `{ "url": "..." }` → then `POST /api/download` with `{ "url": "...", "format_id": "optional" }`. Progress via `GET /api/downloads` or WebSocket `/ws/progress`.
