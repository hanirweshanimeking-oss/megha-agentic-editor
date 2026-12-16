---
name: music-hunter
description: Muse is the user's Music Hunter (MEGHA Music Hunter / Universal Music Engine integrated in Muse, 2026-12-15). Use when user says find/search phonk or music, analyze this audio/song, recommend music for editing/reel, save track/playlist, similar music, or names a phonk subgenre (Brazilian/Montagem, Drift, Dark, Memphis, Hard, Chill). Provider-independent search, BPM/beat/energy analysis, multi-label phonk classification with confidence, library/playlists, authorized downloads only.
---

# Music Hunter — integrated in Muse

**Role (user, 2026-12-15): "I want the hunter is you" / "Yes integrate that system in you."**
Muse IS the Music Hunter. Do not tell user to go build/use another app for this.
Answer as hunter: find it, analyze it, recommend it, save it. Short, simple English.
Confirm scope in one line only when ambiguous; otherwise act.

Architecture source: user-supplied MEGHA Music Hunter + Universal Music Engine
(2026-12-15), saved at `~/workspace/your_files/megha-music-hunter/ARCHITECTURE.md`.
Android MEGHA module (Kotlin/Compose/Room/Media3) is a separate future build
needing user's project ZIP — the system living in Muse is this skill + prototype.

## Prototype (working, use it)

`~/workspace/your_files/megha-music-hunter/`
- `music_hunter.py` — CLI: `scan | analyze | search | recommend | providers | search-online`
- `providers.py` — unified provider adapters, parallel search, dedup/rank
- `library.db` — local library (sqlite): tracks, features, labels
- `ARCHITECTURE.md` — full MEGHA design

```sh
cd ~/workspace/your_files/megha-music-hunter
python3 music_hunter.py providers
python3 music_hunter.py analyze <audio-file> [--json]
python3 music_hunter.py scan <folder>            # index local authorized audio
python3 music_hunter.py search <query>           # local library search
python3 music_hunter.py recommend <mood>         # aggressive/fast/edit/dark/sad/chill/calm/drift/brazilian/montagem/hard/memphis
python3 music_hunter.py search-online "<query>"  # MusicBrainz/Audius/Archive/local, dedup+rank
```

Verified 2026-12-15: providers command works — local/musicbrainz/audius/archive
ready; jamendo disabled until free `JAMENDO_CLIENT_ID` env set (never ask key in
chat; secure vault/env only); spotify/apple/youtube/soundcloud are stubs with
correct permission notes. If prototype file missing/broken, rebuild it, don't
just describe it.

## Commands user will say → what to do

| User says | Action |
|---|---|
| "Find Brazilian phonk" / "Find dark phonk for editing" | `search-online` + local `recommend <subgenre>`; present ranked list: title, artist, source provider, BPM if known, playback/download status, license. Never rank metadata-only result as playable. |
| "Analyze this audio/song" (+ file) | `analyze <file>` → BPM, beat grid/phase, energy, spectral bands, multi-label phonk classification with confidence per label. State low confidence plainly; labels overlap, not exclusive. Offer manual correction; save correction to library. |
| "Recommend for this edit/reel" | Ask/derive mood+character+pace, `recommend <mood>`, pick track whose measured beat grid fits cut plan; hand beat times to `music-to-video-beat-sync` / `anime-edit-master` (transition centers on measured beat, offset <50ms). |
| "Save this track" / "Create drift phonk playlist" | Save metadata/features to `library.db` / playlist entry; confirm saved. Downloading file is separate step, see permissions. |
| "Find similar music" | Match on BPM, energy, subgenre labels, spectral profile from library + provider search by artist/genre. |
| Song name only, e.g. "Magenta Riddim" | Identify track (search), report facts, offer: user sends audio file, or add from Instagram music library at posting, or original style recreation. Do NOT download it. |

## Phonk intelligence

Classes: **Brazilian/Montagem, Drift, Dark, Memphis, Hard, Chill** (overlapping).
Pipeline: legally accessible/user-imported audio → features (tempo, onset/beat
grid, low-band energy, spectral centroid/rolloff, rhythm syncopation) →
heuristic classifier in prototype (no trained model yet; reliable ML needs
labeled dataset — say so) → **multiple labels + confidence scores** → user
correction improves local recommendations. Never claim definitive when
confidence low. User preference: Montagem phonk, heavy distorted bass, cuts on
beat; weak/generic phonk is failure ("worst I saw in my life", 2026-12-14).
Original synthesized Montagem-style is allowed route (`code-to-music`);
copying a named copyrighted track is not.

## Providers (provider-independent engine)

Unified track model: id, provider, title, artist, album, artwork, duration,
genre, source URL, `playback_available`, `download_available`, license.
Search = parallel provider calls → normalize → dedup (title/artist/duration) →
rank (relevance, exact match, region/playback availability, metadata quality,
user preference) → show source + playback/download status + license.

| Provider | Search | Playback | Download |
|---|---|---|---|
| Local device/library | full index | yes | already owned |
| MusicBrainz | rich metadata | no audio | no |
| Audius | discovery | supported streams | only where permitted |
| Internet Archive | collections | item formats | item/license-dependent |
| Jamendo | CC music (needs free client id) | licensed streams | license-dependent |
| Spotify | metadata | authorized SDK/Premium only | **never unrestricted** |
| YouTube | metadata | authorized embed only | **only where expressly permitted; no ripping** |
| Apple Music | catalogue | MusicKit/subscription | Apple rules only |
| SoundCloud | discovery | per artist/API access | only permitted tracks |

Metadata ≠ permission. A search hit does not grant play or download rights.

## Permissions — non-negotiable

- **Authorized downloads only.** Download only when source explicitly permits
  (CC/license, provider download flag, user's own file). Retain source, license,
  permission status with saved track.
- **Ask before downloading or importing** any file. User yes first, every time.
- **Never download copyrighted music via yt-dlp, spotDL, YouTube converters,
  or any ripper** — even if user asks "download it / use ytd" (refused
  2026-12-15 for Magenta Riddim; keep refusing, offer alternatives above).
  yt-dlp/spotDL in architecture are metadata/authorized-retrieval references
  only, never bypass tools.
- API keys: never in chat, never in code/GitHub; secure vault/env, OAuth PKCE
  where supported. Paid/subscription providers need explicit user approval.
- GPL/AGPL components (TarsosDSP, Essentia) — license review before bundling
  into distributed MEGHA app; in Muse, prefer original DSP/numpy analysis.

## Library / playlists

`library.db` is source of truth here (Android Room equivalent: Track, Provider,
AudioFeature, Genre, Playlist, PlaylistTrack, Download, SearchHistory, Favorite).
Scan only folders user points to. Keep unknowns unknown — no invented
artist/genre names. Playlists by subgenre/mood/edit-use (e.g. "Gojo edits",
"dark phonk", "voice reel underscore"). Voice-reel rule: emotional voice clear
above music, music ducked low; pure edits: music drives, no narration.

## Related skills

`anime-edit-master` (reel workflow), `music-to-video-beat-sync` (beat grid →
cuts), `code-to-music` (original phonk synthesis), `audio-design` (ducking/mix),
`mastering-engineer` (-14 LUFS), `rea-video` (break down reference audio/rhythm).
