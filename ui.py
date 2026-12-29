import ctypes
import os
import re
import sys
import time
from pathlib import Path


BOX_WIDTH = 60
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")

# Neon CRT palette (256-color ANSI)
CYAN = "38;5;51"
PINK = "38;5;201"
YELLOW = "38;5;226"
GREEN = "38;5;46"
RED = "38;5;196"
ORANGE = "38;5;208"
DIM = "38;5;242"
WHITE = "1;97"
MAGENTA_BOLD = "1;38;5;201"
CYAN_BOLD = "1;38;5;51"
GREEN_BOLD = "1;38;5;46"
YELLOW_BOLD = "1;38;5;226"

BANNER_ART = (
    ("  ███╗   ███╗███████╗██████╗ ██╗ █████╗ ", "  ┌────────────┐"),
    ("  ████╗ ████║██╔════╝██╔══██╗██║██╔══██╗", "  │ ► YT × IG  │"),
    ("  ██╔████╔██║█████╗  ██║  ██║██║███████║", "  │ ★ MAX  HQ  │"),
    ("  ██║╚██╔╝██║██╔══╝  ██║  ██║██║██╔══██║", "  └────────────┘"),
    ("  ██║ ╚═╝ ██║███████╗██████╔╝██║██║  ██║", "   ARCADE v2.0  "),
    ("  ╚═╝     ╚═╝╚══════╝╚═════╝ ╚═╝╚═╝  ╚═╝", "   MEDIA  DROP  "),
)

PLATFORM_CHOICES = {
    "1": "youtube",
    "y": "youtube",
    "yt": "youtube",
    "youtube": "youtube",
    "2": "instagram",
    "i": "instagram",
    "ig": "instagram",
    "instagram": "instagram",
}

YT_MODE_CHOICES = {
    "": "video",
    "1": "video",
    "v": "video",
    "video": "video",
    "mp4": "video",
    "2": "audio",
    "a": "audio",
    "audio": "audio",
    "mp3": "audio",
}

IG_MODE_CHOICES = {
    "": "media",
    "1": "media",
    "m": "media",
    "media": "media",
    "video": "media",
    "photo": "media",
    "carousel": "media",
    "2": "audio",
    "a": "audio",
    "audio": "audio",
    "mp3": "audio",
}


def configure_terminal() -> bool:
    """Enable UTF-8 streams and Windows ANSI virtual terminal processing."""
    for stream in (sys.stdout, sys.stderr):
        try:
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    if os.getenv("NO_COLOR") or not sys.stdout.isatty():
        return False

    if os.name == "nt":
        try:
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
        except Exception:
            return False

    return True


USE_COLOR = configure_terminal()


def colorize(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


def visible_len(text: str) -> int:
    return len(ANSI_RE.sub("", text))


def wrap_text(text: str, max_width: int) -> list[str]:
    words = text.replace("\n", " ").split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [""]


def box_top(color: str = CYAN) -> str:
    return colorize(color, f"╔{'═' * BOX_WIDTH}╗")


def box_mid(color: str = CYAN) -> str:
    return colorize(color, f"╠{'═' * BOX_WIDTH}╣")


def box_bot(color: str = CYAN) -> str:
    return colorize(color, f"╚{'═' * BOX_WIDTH}╝")


def box_line(content: str = "", color: str = CYAN, center: bool = False) -> str:
    pad = max(0, BOX_WIDTH - visible_len(content))
    if center:
        left = pad // 2
        inner = f"{' ' * left}{content}{' ' * (pad - left)}"
    else:
        inner = f"{content}{' ' * pad}"
    return f"{colorize(color, '║')}{inner}{colorize(color, '║')}"


def pixel_bar(fraction: float, width: int = 22) -> str:
    clamped = max(0.0, min(1.0, fraction))
    filled_count = int(round(clamped * width))
    filled = colorize(GREEN_BOLD, "█" * filled_count)
    empty = colorize(DIM, "░" * (width - filled_count))
    return f"[{filled}{empty}]"


def clear_screen() -> None:
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def render_banner() -> None:
    print(box_top(PINK))
    for left, right in BANNER_ART:
        print(box_line(f"{colorize(CYAN_BOLD, left)}{colorize(YELLOW, right)}", color=PINK))
    print(box_mid(PINK))
    tagline = (
        f"{colorize(YELLOW_BOLD, '★')} "
        f"{colorize(WHITE, 'INSERT LINK')} "
        f"{colorize(DIM, '•')} "
        f"{colorize(CYAN, '320k MP3')} "
        f"{colorize(DIM, '•')} "
        f"{colorize(PINK, 'REELS / PHOTOS / CAROUSELS')} "
        f"{colorize(YELLOW_BOLD, '★')}"
    )
    print(box_line(tagline, color=PINK, center=True))
    print(box_bot(PINK))


def render_boot_checks(checks: list[tuple[str, bool, str]]) -> None:
    print()
    for label, ok, status in checks:
        badge = colorize(GREEN_BOLD, "[ OK ]") if ok else colorize(YELLOW_BOLD, "[WARN]")
        info = colorize(GREEN if ok else YELLOW, status)
        print(f"  {badge} {colorize(DIM, label.ljust(28))} {info}")
        if USE_COLOR:
            time.sleep(0.08)


def animate_boot_bar(width: int = 28) -> None:
    if USE_COLOR:
        print()
        for step in range(width + 1):
            filled = colorize(CYAN_BOLD, "█" * step)
            empty = colorize(DIM, "░" * (width - step))
            pct = int(step / width * 100)
            sys.stdout.write(f"\r  {colorize(YELLOW, 'BOOT')} [{filled}{empty}] {colorize(WHITE, f'{pct:3d}%')}")
            sys.stdout.flush()
            time.sleep(0.012)
        print()
    print()


def prompt_input(label: str) -> str:
    return input(f"  {colorize(YELLOW_BOLD, label)} {colorize(PINK, '▸')} ").strip()


def print_status(message: str, marker: str = "◆", color: str = PINK) -> None:
    print(f"  {colorize(color, marker)} {colorize(WHITE, message)}")


def render_progress(label: str, fraction: float, detail: str = "", width: int = 22) -> None:
    pct = f"{max(0.0, min(1.0, fraction)) * 100:5.1f}%" if fraction > 0 else "  ---%"
    bar = pixel_bar(fraction, width)
    clear_eol = "\033[K" if USE_COLOR else ""
    sys.stdout.write(f"\r  {colorize(CYAN, label)} {bar} {colorize(WHITE, pct)} {colorize(DIM, detail)}{clear_eol}")
    sys.stdout.flush()


def finish_progress(detail: str = "DONE", width: int = 22) -> None:
    bar = pixel_bar(1.0, width)
    clear_eol = "\033[K" if USE_COLOR else ""
    sys.stdout.write(f"\r  {colorize(GREEN_BOLD, 'DONE')} {bar} {colorize(GREEN_BOLD, '100.0%')} {colorize(DIM, detail)}{clear_eol}\n")
    sys.stdout.flush()


def _render_menu(title: str, border: str, title_color: str, items: list[tuple[str, str, str, str]]) -> None:
    print(box_top(border))
    print(box_line(colorize(title_color, title), color=border, center=True))
    print(box_mid(border))
    for key, key_color, name, desc in items:
        desc_part = f"  {colorize(DIM, desc)}" if desc else ""
        print(box_line(f"  {colorize(key_color, key)}  {colorize(WHITE, name)}{desc_part}", color=border))
    print(box_bot(border))
    print()


def _ask_mode(
    title: str,
    border: str,
    title_color: str,
    items: list[tuple[str, str, str, str]],
    choices: dict[str, str],
    invalid_colors: tuple[str, str],
) -> str | None:
    print()
    _render_menu(title, border, title_color, items)
    while True:
        choice = prompt_input("SELECT MODE [1/2/B]").lower()
        if choice in choices:
            return choices[choice]
        if choice in ("b", "back"):
            return None
        print(
            f"  {colorize(ORANGE, 'INVALID INPUT!')} Pick "
            f"{colorize(invalid_colors[0], '1')}, {colorize(invalid_colors[1], '2')}, or {colorize(RED, 'B')}."
        )


def ask_platform() -> str | None:
    _render_menu(
        "SELECT PLATFORM",
        CYAN,
        CYAN_BOLD,
        [
            ("[1]", YELLOW_BOLD, "YOUTUBE  ", "· MAX VIDEO / MP3 (320k)"),
            ("[2]", PINK, "INSTAGRAM", "· REEL / PHOTO / CAROUSEL"),
            ("[Q]", RED, "EXIT", ""),
        ],
    )
    while True:
        choice = prompt_input("PLAYER CHOICE [1/2/Q]").lower()
        if choice in PLATFORM_CHOICES:
            return PLATFORM_CHOICES[choice]
        if choice in ("q", "quit", "exit"):
            return None
        print(f"  {colorize(ORANGE, 'INVALID INPUT!')} Pick {colorize(YELLOW_BOLD, '1')}, {colorize(PINK, '2')}, or {colorize(RED, 'Q')}.")


def ask_youtube_mode() -> str | None:
    return _ask_mode(
        "YOUTUBE MODE",
        CYAN,
        CYAN_BOLD,
        [
            ("[1]", YELLOW_BOLD, "MAX VIDEO ", "· BEST VIDEO + AUDIO MP4 (default)"),
            ("[2]", CYAN, "AUDIO ONLY", "· 320k MP3 WITH THUMBNAIL"),
            ("[B]", RED, "BACK", ""),
        ],
        YT_MODE_CHOICES,
        (YELLOW_BOLD, CYAN),
    )


def ask_instagram_mode() -> str | None:
    return _ask_mode(
        "INSTAGRAM MODE",
        PINK,
        MAGENTA_BOLD,
        [
            ("[1]", YELLOW_BOLD, "MAX MEDIA ", "· VIDEO / PHOTO / CAROUSEL (default)"),
            ("[2]", CYAN, "AUDIO ONLY", "· 320k MP3 FROM REEL / VIDEO"),
            ("[B]", RED, "BACK", ""),
        ],
        IG_MODE_CHOICES,
        (YELLOW_BOLD, CYAN),
    )


def ask_continue() -> bool:
    return prompt_input("CONTINUE? [Y/n]").lower() not in ("n", "no", "q", "quit", "exit")


def render_stage_clear(title: str, destination: Path, files: list[Path], elapsed: float) -> None:
    print()
    print(box_top(GREEN))
    print(box_line(colorize(GREEN_BOLD, f"★  STAGE CLEAR — {title}  ★"), color=GREEN, center=True))
    print(box_mid(GREEN))
    print(box_line(f"  {colorize(DIM, 'TIME  :')} {colorize(WHITE, f'{elapsed:.1f}s')}", color=GREEN))
    print(box_line(f"  {colorize(DIM, 'ITEMS :')} {colorize(YELLOW_BOLD, str(len(files)))} file(s)", color=GREEN))

    dest_text = str(destination)
    if len(dest_text) > BOX_WIDTH - 12:
        dest_text = "…" + dest_text[-(BOX_WIDTH - 13):]
    print(box_line(f"  {colorize(DIM, 'SAVED :')} {colorize(CYAN, dest_text)}", color=GREEN))

    if files:
        print(box_mid(GREEN))
        for path in files[:6]:
            name = path.name
            if len(name) > BOX_WIDTH - 6:
                name = name[:BOX_WIDTH - 9] + "..."
            print(box_line(f"  {colorize(GREEN, '◆')} {colorize(WHITE, name)}", color=GREEN))
        if len(files) > 6:
            print(box_line(colorize(DIM, f"  … and {len(files) - 6} more file(s)"), color=GREEN))

    print(box_bot(GREEN))
    print()


def render_game_over(message: str, hint: str | None = None) -> None:
    print()
    print(box_top(RED))
    print(box_line(colorize(RED, "✖  MISSION FAILED  ✖"), color=RED, center=True))
    print(box_mid(RED))
    for line in wrap_text(message, BOX_WIDTH - 4):
        print(box_line(f"  {colorize(WHITE, line)}", color=RED))
    if hint:
        print(box_mid(RED))
        for line in wrap_text(hint, BOX_WIDTH - 4):
            print(box_line(f"  {colorize(YELLOW, line)}", color=RED))
    print(box_bot(RED))
    print()


def print_goodbye(message: str) -> None:
    print(f"\n  {colorize(CYAN_BOLD, 'THANKS FOR PLAYING!')} {colorize(DIM, message)}\n")
