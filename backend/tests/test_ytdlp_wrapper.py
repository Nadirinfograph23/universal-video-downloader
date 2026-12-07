"""BE-U1: yt-dlp wrapper extract (mocked). BE-U2: extract playlist (mocked)."""
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.downloader.sources import ExtractResult, FormatInfo
from app.downloader.ytdlp_wrapper import YtDlpSource


@pytest.mark.asyncio
async def test_ytdlp_extract_returns_title_formats_thumbnail_duration():
    fake_info = {
        "title": "Test Video",
        "thumbnail": "https://example.com/thumb.jpg",
        "duration": 120.0,
        "formats": [
            {"format_id": "22", "ext": "mp4", "height": 720, "filesize": 10_000_000, "vcodec": "avc", "acodec": "mp4a"},
        ],
        "entries": None,
    }

    def fake_extract(url, download=False):
        return fake_info

    with patch("yt_dlp.YoutubeDL") as mock_ydl:
        mock_ydl.return_value.__enter__.return_value.extract_info = fake_extract
        source = YtDlpSource()
        result = await source.extract("https://www.youtube.com/watch?v=abc")
    assert isinstance(result, ExtractResult)
    assert result.title == "Test Video"
    assert result.thumbnail == "https://example.com/thumb.jpg"
    assert result.duration == 120.0
    assert len(result.formats) >= 1
    assert result.formats[0].format_id == "22"


@pytest.mark.asyncio
async def test_ytdlp_extract_playlist_returns_entries():
    fake_info = {
        "title": "Playlist",
        "_type": "playlist",
        "thumbnail": None,
        "duration": None,
        "formats": [],
        "entries": [
            {"id": "e1", "title": "Entry 1", "url": "https://youtube.com/watch?v=e1"},
            {"id": "e2", "title": "Entry 2", "url": "https://youtube.com/watch?v=e2"},
        ],
    }

    def fake_extract(url, download=False):
        return fake_info

    with patch("yt_dlp.YoutubeDL") as mock_ydl:
        mock_ydl.return_value.__enter__.return_value.extract_info = fake_extract
        source = YtDlpSource()
        result = await source.extract("https://www.youtube.com/playlist?list=abc")
    assert len(result.playlist_entries) == 2
    assert result.playlist_entries[0].get("id") == "e1"
    assert result.playlist_entries[0].get("title") == "Entry 1"
    assert result.playlist_entries[1].get("url") == "https://youtube.com/watch?v=e2"


def test_instagram_secret_cookies_are_used_only_for_instagram(monkeypatch):
    import base64
    import stat
    from pathlib import Path

    import app.downloader.ytdlp_wrapper as wrapper
    from app.core.config import settings

    cookie_row = ".instagram.com\tTRUE\t/\tTRUE\t1893456000\tsessionid\ttest-session-value"
    monkeypatch.setattr(settings, "INSTAGRAM_COOKIES_BASE64", base64.b64encode(cookie_row.encode()).decode())
    monkeypatch.setattr(settings, "INSTAGRAM_COOKIES", None)
    monkeypatch.setattr(settings, "COOKIES_PATH", None)
    monkeypatch.setattr(wrapper, "_instagram_cookie_cache", None)

    source = YtDlpSource()
    instagram_opts = source._base_opts("https://www.instagram.com/reel/example/")
    cookie_path = Path(instagram_opts["cookiefile"])
    try:
        assert cookie_path.read_text(encoding="utf-8").strip() == cookie_row
        assert stat.S_IMODE(cookie_path.stat().st_mode) == 0o600
        assert "cookiefile" not in source._base_opts("https://www.youtube.com/watch?v=example")
    finally:
        cookie_path.unlink(missing_ok=True)
        monkeypatch.setattr(wrapper, "_instagram_cookie_cache", None)


def test_instagram_secret_rejects_non_netscape_data(monkeypatch):
    import app.downloader.ytdlp_wrapper as wrapper
    from app.core.config import settings

    monkeypatch.setattr(settings, "INSTAGRAM_COOKIES_BASE64", None)
    monkeypatch.setattr(settings, "INSTAGRAM_COOKIES", "not-a-cookie-file")
    monkeypatch.setattr(settings, "COOKIES_PATH", None)
    monkeypatch.setattr(wrapper, "_instagram_cookie_cache", None)

    with pytest.raises(ValueError, match="Netscape"):
        YtDlpSource()._base_opts("https://www.instagram.com/reel/example/")
