from pathlib import Path
import re
from urllib.parse import urlparse

import instaloader

from config import Settings
from downloader import (
    DoneCallback,
    DownloadResult,
    ProgressCallback,
    StatusCallback,
    build_mp3_postprocessors,
    find_new_files,
    run_ytdlp,
    snapshot_dir,
)


IG_SHORTCODE_RE = re.compile(r"/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)")
IG_VIDEO_PATH_RE = re.compile(r"/(?:reel|reels|tv)/")
AUTH_ERROR_KEYWORDS = ("login", "401", "403", "redirect", "rate", "private", "checkpoint")


def extract_shortcode(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if host and "instagram.com" not in host and "instagr.am" not in host:
        raise ValueError("URL does not look like an Instagram link.")

    match = IG_SHORTCODE_RE.search(parsed.path)
    if not match:
        raise ValueError(
            "Could not find a post/reel shortcode. Supported URLs: /p/..., /reel/..., /reels/..., /tv/..."
        )
    return match.group(1)


def is_video_path(url: str) -> bool:
    return bool(IG_VIDEO_PATH_RE.search(urlparse(url).path))


def is_auth_error(message: str) -> bool:
    lower = message.lower()
    return any(keyword in lower for keyword in AUTH_ERROR_KEYWORDS)


def _apply_cookies(opts: dict, settings: Settings) -> None:
    if settings.ig_cookies_file and Path(settings.ig_cookies_file).is_file():
        opts["cookiefile"] = settings.ig_cookies_file
    elif settings.ig_cookies_from_browser:
        opts["cookiesfrombrowser"] = (settings.ig_cookies_from_browser,)


def create_loader(settings: Settings) -> instaloader.Instaloader:
    loader = instaloader.Instaloader(
        quiet=True,
        dirname_pattern="{target}",
        filename_pattern="{shortcode}",
        download_pictures=True,
        download_videos=True,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False,
        post_metadata_txt_pattern="",
    )
    if settings.ig_username and settings.ig_session_file and Path(settings.ig_session_file).is_file():
        loader.load_session_from_file(settings.ig_username, settings.ig_session_file)
    return loader


def _download_video_ytdlp(
    url: str,
    out_dir: Path,
    settings: Settings,
    *,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> list[Path]:
    opts = {
        "format": "bestvideo*+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": str(out_dir / "%(title).80s_%(id)s.%(ext)s"),
        "restrictfilenames": True,
        "windowsfilenames": True,
        "noplaylist": True,
        "writethumbnail": False,
    }
    _apply_cookies(opts, settings)
    return run_ytdlp(url, opts, out_dir, on_progress=on_progress, on_done=on_done)


def _download_carousel(
    loader: instaloader.Instaloader,
    post: instaloader.Post,
    shortcode: str,
    base_dir: Path,
    *,
    on_status: StatusCallback | None = None,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    carousel_dir = base_dir / shortcode
    carousel_dir.mkdir(parents=True, exist_ok=True)
    before = snapshot_dir(carousel_dir)

    nodes = list(post.get_sidecar_nodes())
    total = len(nodes)
    if on_status:
        on_status(f"CAROUSEL DETECTED ({total} slides) → MAX RESOLUTION")

    for idx, node in enumerate(nodes, start=1):
        media_url = node.video_url or node.display_url
        kind = "VIDEO" if node.video_url else "PHOTO"
        if on_progress:
            on_progress(idx / total if total else 1.0, f"SLIDE {idx}/{total} [{kind}]")
        loader.download_pic(
            filename=str(carousel_dir / shortcode),
            url=media_url,
            mtime=post.date_local,
            filename_suffix=str(idx),
        )

    if on_done:
        on_done(f"{total} SLIDE(S) SAVED")

    files = find_new_files(carousel_dir, before) or sorted(p for p in carousel_dir.iterdir() if p.is_file())
    return DownloadResult(label="INSTAGRAM CAROUSEL", destination=carousel_dir, files=files)


def _download_single_video(
    url: str,
    loader: instaloader.Instaloader,
    post: instaloader.Post,
    shortcode: str,
    base_dir: Path,
    settings: Settings,
    *,
    on_status: StatusCallback | None = None,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    if on_status:
        on_status("VIDEO / REEL DETECTED → BEST VIDEO + AUDIO")

    try:
        files = _download_video_ytdlp(
            url, base_dir, settings, on_progress=on_progress, on_done=on_done
        )
        if files:
            return DownloadResult(label="INSTAGRAM REEL / VIDEO", destination=base_dir, files=files)
    except Exception:
        if on_status:
            on_status("yt-dlp failed; falling back to instaloader...")

    before = snapshot_dir(base_dir)
    if on_progress:
        on_progress(0.5, "FETCHING MP4...")
    loader.download_pic(
        filename=str(base_dir / shortcode),
        url=post.video_url,
        mtime=post.date_local,
    )
    if on_done:
        on_done("MP4 SAVED")

    files = find_new_files(base_dir, before) or sorted(base_dir.glob(f"{shortcode}.*"))
    return DownloadResult(label="INSTAGRAM REEL / VIDEO", destination=base_dir, files=files)


def _download_single_photo(
    loader: instaloader.Instaloader,
    post: instaloader.Post,
    shortcode: str,
    base_dir: Path,
    *,
    on_status: StatusCallback | None = None,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    if on_status:
        on_status("PHOTO DETECTED → MAX RESOLUTION")

    before = snapshot_dir(base_dir)
    if on_progress:
        on_progress(0.5, "FETCHING IMAGE...")
    loader.download_pic(
        filename=str(base_dir / shortcode),
        url=post.url,
        mtime=post.date_local,
    )
    if on_done:
        on_done("IMAGE SAVED")

    files = find_new_files(base_dir, before) or sorted(base_dir.glob(f"{shortcode}.*"))
    return DownloadResult(label="INSTAGRAM PHOTO", destination=base_dir, files=files)


def download_mp3(
    url: str,
    settings: Settings,
    *,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    out_dir = settings.instagram_folder
    opts = {
        "format": "bestaudio/best",
        "outtmpl": str(out_dir / "%(title).80s_%(id)s.%(ext)s"),
        "restrictfilenames": True,
        "windowsfilenames": True,
        "noplaylist": True,
        "writethumbnail": True,
        "postprocessors": build_mp3_postprocessors(settings.mp3_quality),
    }
    _apply_cookies(opts, settings)

    files = run_ytdlp(
        url,
        opts,
        out_dir,
        on_progress=on_progress,
        on_done=on_done,
        fallback_suffix=".mp3",
    )
    return DownloadResult(
        label=f"INSTAGRAM MP3 ({settings.mp3_quality}k)",
        destination=out_dir,
        files=files,
    )


def download_media(
    url: str,
    settings: Settings,
    *,
    on_status: StatusCallback | None = None,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    shortcode = extract_shortcode(url)
    base_dir = settings.instagram_folder
    base_dir.mkdir(parents=True, exist_ok=True)
    loader = create_loader(settings)

    try:
        post = instaloader.Post.from_shortcode(loader.context, shortcode)
    except Exception as exc:
        if is_video_path(url):
            if on_status:
                on_status("Trying yt-dlp directly for Reel/Video...")
            files = _download_video_ytdlp(
                url, base_dir, settings, on_progress=on_progress, on_done=on_done
            )
            return DownloadResult(label="INSTAGRAM REEL / VIDEO", destination=base_dir, files=files)
        raise RuntimeError(f"Could not fetch Instagram post '{shortcode}': {exc}") from exc

    if post.typename == "GraphSidecar":
        return _download_carousel(
            loader, post, shortcode, base_dir,
            on_status=on_status, on_progress=on_progress, on_done=on_done,
        )
    if post.is_video:
        return _download_single_video(
            url, loader, post, shortcode, base_dir, settings,
            on_status=on_status, on_progress=on_progress, on_done=on_done,
        )
    return _download_single_photo(
        loader, post, shortcode, base_dir,
        on_status=on_status, on_progress=on_progress, on_done=on_done,
    )
