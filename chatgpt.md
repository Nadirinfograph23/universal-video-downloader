# ChatGPT change log — UVD / DZ Agent

## 2026-12-07 — Instagram cookies (isolated test change)

Target Railway project: `UVD DZ Test`  
Target service: `uvd-dzagent-test`  
Target environment: `test`  
Target domain: `uvd-dzagent-test-test.up.railway.app`  
Repository: `Nadirinfograph23/universal-video-downloader`  
Working branch: `feature/instagram-cookies-uvd-2026-12-07`

### Change scope
- Add optional `INSTAGRAM_COOKIES_BASE64` and `INSTAGRAM_COOKIES` environment settings.
- Use those cookies only when the requested URL belongs to `instagram.com`.
- Validate Netscape cookie rows and retain only Instagram-domain cookies.
- Materialize the cookie file in the temporary directory with owner-only permissions.
- Keep the existing `COOKIES_PATH` and per-request cookies behavior unchanged.
- DZ Agent integration endpoints automatically benefit for Instagram extraction/download without changing their request schema.
- No frontend, YouTube, Facebook, TikTok, Pinterest, database schema, or download-progress behavior is intentionally changed.

### Railway configuration
Set `INSTAGRAM_COOKIES_BASE64` in the **test service Variables** to a Base64-encoded Netscape-format Instagram cookie export. The alternative `INSTAGRAM_COOKIES` accepts raw multiline Netscape data. Never commit cookies or send them in chat. Cookies expire and may need re-exporting.

### Rollback
1. Remove `INSTAGRAM_COOKIES_BASE64` and `INSTAGRAM_COOKIES` from the test service Variables.
2. Revert the test service source to the previously deployed commit `b2141ec5ad24a96e74b7e92fd391f54f5b410e1d`.
3. Do not merge this branch into production unless separately approved.

### Verification still required
- Run backend tests.
- Deploy only to the Railway `test` environment.
- Add a valid Instagram cookie export in Railway Variables.
- Test the same Instagram Reel for metadata extraction and video/audio download.
- A successful service healthcheck alone does not prove Instagram authentication works.
