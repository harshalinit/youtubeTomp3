from config import Settings
from downloader import (
    DoneCallback,
    DownloadResult,
    ProgressCallback,
    build_mp3_postprocessors,
    run_ytdlp,
)


def download_mp3(
    url: str,
    settings: Settings,
    *,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    out_dir = settings.download_folder
    opts = {
        "format": "bestaudio/best",
        "outtmpl": str(out_dir / "%(title)s.%(ext)s"),
        "restrictfilenames": True,
        "windowsfilenames": True,
        "noplaylist": True,
        "writethumbnail": True,
        "postprocessors": build_mp3_postprocessors(settings.mp3_quality),
    }
    files = run_ytdlp(
        url,
        opts,
        out_dir,
        on_progress=on_progress,
        on_done=on_done,
        fallback_suffix=".mp3",
    )
    return DownloadResult(
        label=f"YOUTUBE MP3 ({settings.mp3_quality}k)",
        destination=out_dir,
        files=files,
    )


def download_video(
    url: str,
    settings: Settings,
    *,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> DownloadResult:
    out_dir = settings.download_folder
    opts = {
        "format": "bestvideo*+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": str(out_dir / "%(title)s.%(ext)s"),
        "restrictfilenames": True,
        "windowsfilenames": True,
        "noplaylist": True,
        "writethumbnail": False,
    }
    files = run_ytdlp(
        url,
        opts,
        out_dir,
        on_progress=on_progress,
        on_done=on_done,
        fallback_suffix=".mp4",
    )
    return DownloadResult(
        label="YOUTUBE MAX VIDEO",
        destination=out_dir,
        files=files,
    )
