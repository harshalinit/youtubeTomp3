from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import shutil
from urllib.parse import urlparse

import yt_dlp


ProgressCallback = Callable[[float, str], None]
DoneCallback = Callable[[str], None]
StatusCallback = Callable[[str], None]


@dataclass(frozen=True)
class DownloadResult:
    label: str
    destination: Path
    files: list[Path]


def normalize_url(url: str) -> str:
    cleaned = url.strip()
    if cleaned and not urlparse(cleaned).scheme:
        return f"https://{cleaned}"
    return cleaned


def snapshot_dir(folder: Path) -> set[Path]:
    if not folder.exists():
        return set()
    return {p.resolve() for p in folder.iterdir() if p.is_file()}


def find_new_files(folder: Path, before: set[Path]) -> list[Path]:
    if not folder.exists():
        return []
    return sorted(
        (p for p in folder.iterdir() if p.is_file() and p.resolve() not in before),
        key=lambda p: p.stat().st_mtime,
    )


def collect_existing_files(candidates: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    existing: list[Path] = []
    for path in candidates:
        resolved = path.resolve() if path.exists() else path
        if path.exists() and resolved not in seen:
            seen.add(resolved)
            existing.append(path)
    return existing


def build_mp3_postprocessors(quality: str) -> list[dict]:
    return [
        {
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": quality,
        },
        {"key": "FFmpegMetadata"},
        {"key": "EmbedThumbnail"},
    ]


def build_ytdlp_hooks(
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
) -> tuple[Callable[[dict], None], Callable[[dict], None], dict]:
    state: dict[str, list[Path]] = {"files": []}

    def progress_hook(data: dict) -> None:
        status = data.get("status")
        if status == "downloading" and on_progress is not None:
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            downloaded = data.get("downloaded_bytes") or 0
            fraction = (downloaded / total) if total > 0 else 0.0
            speed = data.get("_speed_str", "").strip()
            eta = data.get("_eta_str", "").strip()
            detail = f"{speed}  ETA {eta}" if speed and eta else speed
            on_progress(fraction, detail)
        elif status == "finished":
            filename = data.get("filename")
            if filename:
                state["files"].append(Path(filename))
            if on_done is not None:
                on_done("PROCESSING...")

    def postprocessor_hook(data: dict) -> None:
        if data.get("status") == "finished":
            filepath = data.get("info_dict", {}).get("filepath")
            if filepath:
                path = Path(filepath)
                if path.exists() and path not in state["files"]:
                    state["files"].append(path)

    return progress_hook, postprocessor_hook, state


def detect_js_runtimes() -> dict[str, dict[str, str]]:
    runtimes: dict[str, dict[str, str]] = {}
    for runtime in ("deno", "node", "bun"):
        executable = shutil.which(runtime)
        if executable:
            runtimes[runtime] = {"path": executable}
    return runtimes


def run_ytdlp(
    url: str,
    base_opts: dict,
    out_dir: Path,
    *,
    on_progress: ProgressCallback | None = None,
    on_done: DoneCallback | None = None,
    fallback_suffix: str | None = None,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    before = snapshot_dir(out_dir)

    progress_hook, postprocessor_hook, state = build_ytdlp_hooks(on_progress, on_done)
    js_runtimes = detect_js_runtimes()
    opts = {
        **base_opts,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "concurrent_fragment_downloads": 8,
        "retries": 5,
        "fragment_retries": 5,
        "progress_hooks": [progress_hook],
        "postprocessor_hooks": [postprocessor_hook],
    }
    if js_runtimes:
        opts["js_runtimes"] = js_runtimes

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        files = find_new_files(out_dir, before)
        if not files:
            files = collect_existing_files(state["files"])
        if not files and info and fallback_suffix:
            candidate = Path(ydl.prepare_filename(info)).with_suffix(fallback_suffix)
            if candidate.exists():
                files = [candidate]
        return files
