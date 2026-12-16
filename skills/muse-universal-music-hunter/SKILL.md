---
name: muse-universal-music-hunter
description: Advanced YouTube + multi-platform music discovery, identification, genre/phonk classification, authorized-only download manager, SQLite library/playlists, REST API and CLI (PROJECT MUSE UNIVERSAL MUSIC HUNTER, built 2026-12-15). Use when user says find/search music or phonk, find this song on YouTube, instrumental anime music, copyright-safe music, show/organize downloaded music, similar tracks, create a mood/villain playlist, analyze/identify a track. Downloads ONLY when legally downloadable with user permission — never bypass YouTube Premium, DRM, or copyright.
---

# Muse Universal Music Hunter

Working project (not architecture-only): this directory. Python 3.11+,
stdlib core + numpy (analysis) + ffmpeg/ffprobe; yt-dlp optional, only for
permitted Creative-Commons retrieval.

```sh
cd ~/workspace/custom-skills/muse-universal-music-hunter
python3 -m muse_music_hunter providers
python3 -m muse_music_hunter search "aggressive phonk" [--safe] [--provider audius]
python3 -m muse_music_hunter youtube "brazilian phonk" [--page-token X]
python3 -m muse_music_hunter identify <audio-file | youtube-url>
python3 -m muse_music_hunter command "Find copyright-safe music for my videos"
python3 -m muse_music_hunter download --query "<q>" --index N --yes-permission
python3 -m muse_music_hunter library [query] [--genre X] [--favorites]
python3 -m muse_music_hunter playlist mood "dark villain"
python3 -m muse_music_hunter organize [--move] | duplicates | similar <id>
python3 -m muse_music_hunter serve --port 8765   # REST API for Muse
python3 -m unittest discover -s tests            # 14 tests
```

## Providers

| Provider | Search | Download |
|---|---|---|
| YouTube Data API v3 (`YOUTUBE_API_KEY` env, free) | title/artist/thumb/duration/description, pagination, Music category | **only** `creativeCommon`-license videos, permission-confirmed, via yt-dlp |
| YouTube oEmbed (no key) | identify one URL | never |
| Audius | discovery | only artist-enabled (`is_downloadable`) |
| Internet Archive | collections | only items with a license URL |
| Jamendo (`JAMENDO_CLIENT_ID` env, free) | CC music | only `audiodownload_allowed` |
| MusicBrainz | metadata | never (metadata only) |

Without keys, YouTube/Jamendo report disabled and search falls back to
Audius/Archive/MusicBrainz — verified live 2026-12-15. Keys only in env /
secure vault, never chat/code/config.

## Permission gate (enforced in `download.py`, not just docs)

Download requires ALL of: provider marked downloadable + clear license
record + user permission confirmation (`--yes-permission`). Standard-license
YouTube, Premium, DRM, private/age-restricted: refused always. No
converters/rippers/spotDL. Copyrighted request (e.g. Magenta Riddim,
Kalyani, Montagem tracks): identify + facts, offer user-sent file /
Instagram music library / original style recreation / copyright-safe
alternative (`search --safe`). Ask user before every download/import.

## Classification & analysis

Multi-label with confidence + evidence: Brazilian/Drift/Aggressive/
Atmospheric/Memphis Phonk, Funk, EDM, Anime OST, Cinematic, Instrumental.
Metadata keywords + audio features (BPM comb-autocorrelation — verified
160/110/140 on reference tracks — energy, bass ratio, centroid, onset
density). Low confidence stays low; unknowns stay unknown.

## Library

SQLite (`MUSE_MUSIC/library.db`, override `MUSE_MUSIC_LIBRARY`): tracks,
playlists, favorites, download history (with license), search history.
Genre folders `Phonk/{Brazilian,Drift,Aggressive,Atmospheric,Memphis}`,
`Anime/ EDM/ Instrumental/ Cinematic/ Favorites/ Playlists/`. Duplicate
detection (file hash + title/artist), organize copy/move, similar tracks.

## REST API

`GET /health /providers /search?q=&safe=1 /library /playlists`,
`POST /classify /command`. Optional bearer `MUSE_MUSIC_API_TOKEN`.
Downloads deliberately not exposed over REST.

Related: `music-hunter` (MEGHA prototype/role), `anime-edit-master`,
`music-to-video-beat-sync`, `code-to-music` (original phonk).
