from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


DEFAULT_DOWNLOAD_FOLDER = r"D:\Engineering\youtubeTomp3\downloads"
DEFAULT_MP3_QUALITY = "320"  # Highest constant MP3 bitrate (320 kbps CBR)


@dataclass(frozen=True)
class Settings:
    download_folder: Path
    mp3_quality: str = DEFAULT_MP3_QUALITY
    ig_cookies_file: str = ""
    ig_cookies_from_browser: str = ""
    ig_username: str = ""
    ig_session_file: str = ""

    @property
    def instagram_folder(self) -> Path:
        return self.download_folder / "instagram"


def load_settings(env_path: Path | None = None) -> Settings:
    target = env_path or Path(__file__).with_name(".env")
    load_dotenv(target)

    return Settings(
        download_folder=Path(os.getenv("DOWNLOAD_FOLDER", DEFAULT_DOWNLOAD_FOLDER)),
        mp3_quality=os.getenv("MP3_QUALITY", DEFAULT_MP3_QUALITY).strip() or DEFAULT_MP3_QUALITY,
        ig_cookies_file=os.getenv("IG_COOKIES_FILE", "").strip(),
        ig_cookies_from_browser=os.getenv("IG_COOKIES_FROM_BROWSER", "").strip(),
        ig_username=os.getenv("IG_USERNAME", "").strip(),
        ig_session_file=os.getenv("IG_SESSION_FILE", "").strip(),
    )
