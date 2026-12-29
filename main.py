import shutil
import time

import instaloader
import yt_dlp

from config import Settings, load_settings
from downloader import DownloadResult, normalize_url
from service import instagram_service, youtube_service
import ui


IG_AUTH_HINT = (
    "Instagram blocked anonymous access. You can optionally set "
    "IG_COOKIES_FROM_BROWSER=chrome (or edge/firefox) or IG_USERNAME + IG_SESSION_FILE in .env."
)


def build_boot_checks(settings: Settings) -> list[tuple[str, bool, str]]:
    has_ffmpeg = shutil.which("ffmpeg") is not None
    return [
        ("AUDIO CORE  [yt-dlp]", True, f"v{yt_dlp.version.__version__}"),
        ("IG SCRAPER  [instaloader]", True, f"v{instaloader.__version__}"),
        ("FFMPEG      [codec engine]", has_ffmpeg, "READY" if has_ffmpeg else "NOT FOUND"),
        ("QUALITY     [lock mode]", True, f"MAX ({settings.mp3_quality}k / BEST)"),
    ]


def execute_download(
    platform: str,
    mode: str,
    url: str,
    settings: Settings,
) -> DownloadResult:
    on_progress = lambda fraction, detail: ui.render_progress("LOAD", fraction, detail)
    on_done = ui.finish_progress
    on_status = ui.print_status

    print()
    if platform == "youtube":
        if mode == "video":
            ui.print_status("YOUTUBE VIDEO EXTRACT (bestvideo + bestaudio → MP4)", "►", ui.CYAN_BOLD)
            return youtube_service.download_video(url, settings, on_progress=on_progress, on_done=on_done)
        ui.print_status(f"YOUTUBE AUDIO EXTRACT (bestaudio → {settings.mp3_quality}k MP3)", "►", ui.CYAN_BOLD)
        return youtube_service.download_mp3(url, settings, on_progress=on_progress, on_done=on_done)

    if mode == "audio":
        ui.print_status(f"INSTAGRAM AUDIO EXTRACT (bestaudio → {settings.mp3_quality}k MP3)", "►", ui.PINK)
        return instagram_service.download_mp3(url, settings, on_progress=on_progress, on_done=on_done)

    ui.print_status("SCANNING INSTAGRAM POST...", "►", ui.PINK)
    return instagram_service.download_media(
        url,
        settings,
        on_status=on_status,
        on_progress=on_progress,
        on_done=on_done,
    )


def run() -> None:
    settings = load_settings()

    ui.clear_screen()
    ui.render_banner()
    ui.render_boot_checks(build_boot_checks(settings))
    ui.animate_boot_bar()

    while True:
        platform = ui.ask_platform()
        if platform is None:
            ui.print_goodbye("POWERING DOWN...")
            break

        mode = ui.ask_youtube_mode() if platform == "youtube" else ui.ask_instagram_mode()
        if mode is None:
            print()
            continue

        print()
        raw_url = ui.prompt_input("INSERT URL")
        if not raw_url:
            ui.render_game_over("URL cannot be empty.")
            continue

        url = normalize_url(raw_url)
        start = time.perf_counter()
        try:
            result = execute_download(platform, mode, url, settings)
            elapsed = time.perf_counter() - start
            ui.render_stage_clear(result.label, result.destination, result.files, elapsed)
        except Exception as exc:
            error_text = str(exc)
            hint = IG_AUTH_HINT if platform == "instagram" and instagram_service.is_auth_error(error_text) else None
            ui.render_game_over(error_text, hint=hint)

        if not ui.ask_continue():
            ui.print_goodbye("HIGH SCORE SAVED.")
            break
        print()


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print(f"\n\n  {ui.colorize(ui.YELLOW_BOLD, 'GAME PAUSED — EXITING.')}\n")
