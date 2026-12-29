<div align="center">

<img src="assets/cat.png" alt="Goofy blep cat welcoming you twin" width="260" />

# MEDIA DROP (youtubeTomp3)

**yo twin, stop using sketchy "FREE MP3 DOWNLOADER 2026 NO VIRUS" sites brah.**  
**paste link, get max quality stuff, zero pop-up ads larping as download buttons.**

</div>

---

## What this goofy ahh box actually gives you

It pulls up looking like a whole retro arcade cabinet in your terminal (yes it's larping as an 8-bit game, let it cook) and grabs **highest quality only**:

- **YouTube**
  - **Max Video** — crisp `.mp4` video + audio, no blurry 2009 potato ahh quality
  - **Audio Only** — clean `320 kbps` `.mp3` with the title & thumbnail baked right in
- **Instagram**
  - **Max Media** — Reels/videos (best quality `.mp4`), full-res photos, and **whole carousels** (every single slide saved neatly in its own folder)
  - **Audio Only** — clean `320 kbps` `.mp3` yoinked straight from a Reel or video

Everything drops straight into your `downloads` folder (`downloads\instagram\` for IG stuff).

---

## How to run it (normal-human edition, no nerd lore)

### One-time setup (do this once and lock in)
1. Make sure **Python** (3.14+) and **ffmpeg** are on your PC.
   - Windows shortcut for ffmpeg (paste in PowerShell, ez):
     ```powershell
     winget install Gyan.FFmpeg
     ```
2. Open a terminal inside this folder and install the stuff:
   ```powershell
   uv sync
   ```
   *(If Windows acts weird and says `uv` doesn't exist, run `.venv\Scripts\uv.exe sync` instead brah.)*

### Every time you wanna yoink something
Run this:
```powershell
.venv\Scripts\python.exe main.py
```

Then just click through the goofy ahh arcade menus:
1. Pick **`1`** for **YouTube** or **`2`** for **Instagram**.
2. Pick **Video / Media** or **Audio Only** (slamming Enter picks the top option).
3. **Paste the link** and hit Enter.
4. Watch the little green bar crawl to `100%` (give it a sec twin).
5. Open **`downloads/`** and collect your loot.
6. Hit **`Y`** to run it back or **`N`** to let the cat nap.

---

## When Instagram starts hating 😾

Sometimes Instagram acts like a bouncer and blocks anonymous downloads. If it hits you with a login/rate-limit error, make a file named `.env` in this folder and drop one of these in:

```env
# Borrow cookies from your browser (chrome, edge, or firefox) so IG chills out
IG_COOKIES_FROM_BROWSER=chrome

# Wanna save your files somewhere else? Change this path twin
DOWNLOAD_FOLDER=D:\wherever\you\want
```

---

<div align="center">

<sub>No fake "YOUR PC IS INFECTED" pop-ups. Just vibes, max quality, and 320 kbps MP3s. 👅</sub>

</div>
