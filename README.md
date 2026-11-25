# 🎵 PhoenixMusic Bot

A clean, fast **Telegram Group Voice Chat Music & Video Streaming Bot** powered by **Pyrogram**, **PyTgCalls**, **Aoi Music API**, and **MongoDB**.

## 🚀 One-Click Deploy on Aoi Hosting

[![Deploy on Aoi Hosting](https://host-repository.vercel.app/deploy-button.svg)](https://host-repository.vercel.app/deploy?template=https://github.com/TEAMAOI/AoiTgMuiscBot.git)

> **Note:** After pushing this repo to GitHub, replace `OWNER/REPO` in the button URL above with your actual GitHub `username/repo`.

## 🎧 Aoi Music API Integration

PhoenixMusic uses the **Aoi Hosting Music API** (`https://host-repository.vercel.app`) inside `PhoenixMusic/platforms/Youtube.py` as its primary streaming and download engine (with automatic `yt-dlp` fallback if no API key is set).

### Endpoints

| Endpoint | Media | Free Quota | Extra Usage | Response |
| :--- | :--- | :--- | :--- | :--- |
| `GET /api/audio/{video_id}` | MP3 Audio | **250 / day** | `0.001 Coins` / req | JSON `{ "ok": true, "url": "..." }` (or `302` with `?redirect=1`) |
| `GET /api/video/{video_id}` | MP4 Video | **50 / day** | `0.001 Coins` / req | JSON `{ "ok": true, "url": "..." }` (or `302` with `?redirect=1`) |

### Authentication & Configuration

Pass your API key via the `MEDIA_API_KEY` environment variable (the bot sends it in the `X-API-Key` header; the API also supports `?key=` and `Authorization: Bearer`):

```env
MEDIA_API_URL=https://host-repository.vercel.app
MEDIA_API_KEY=aoi_music_your_api_key_here
```

### Status Codes

- `200` / `302` — Stream URL JSON or direct redirect (`?redirect=1`)
- `401` — Missing or invalid API key
- `402` — Balance below `0.001 Coins`
- `429` — Daily free limit reached (when *Use Coins* is OFF)
- `502` / `503` — Temporary backend error (auto-refunded)

## ✨ Features

- **Voice & Video Streaming**: Play audio (`/play`) and video (`/vplay`) directly in Telegram group & channel voice chats from YouTube, Spotify, Apple Music, SoundCloud, JioSaavn, Resso, Radio streams, and Telegram media files.
- **Admin Playback Controls**: `/pause`, `/resume`, `/skip`, `/stop`, `/seek`, `/loop`, `/shuffle`, `/vcmute`, `/voteskip`, `/auth`, and `/queue`.
- **Playlists, Lyrics & Charts**: Personal playlists (`/playlist`), live synced VC lyrics (`/lyrics`), per-chat top tracks (`/hot`), live radio (`/radio`), and inline search.
- **Multi-Assistant & Sudo Management**: Supports comma-separated `STRING_SESSIONS`, multi-language UI (`/lang`), global ban/block, private mode, maintenance mode, and clean auto-leave.

## 📁 Project Structure

```text
PhoenixMusic/
├── core/        # Bot client, PyTgCalls manager (AoiCall), userbot, MongoDB, Media API
├── platforms/   # YouTube (Aoi Music API + yt-dlp fallback), Spotify, Apple, SoundCloud, JioSaavn, Resso, Telegram
├── plugins/     # Music commands (play, admins, bot, misc, sudo, tools)
└── utils/       # Database helpers, decorators, inline keyboards, thumbnails, stream utils
config/          # Environment-based configuration (config.py)
strings/         # Multi-language strings & command definitions
```

## 🛠️ Manual Setup

1. **Install dependencies** (requires Python 3.11+ and `ffmpeg`):
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure environment variables**:
   Copy `.env.example` to `.env` and fill in `API_ID`, `API_HASH`, `BOT_TOKEN`, `STRING_SESSIONS`, `MONGO_DB_URI`, `OWNER_ID`, `LOGGER_ID`, and `MEDIA_API_KEY`.
3. **Start the bot**:
   ```bash
   python3 -m PhoenixMusic
   ```
