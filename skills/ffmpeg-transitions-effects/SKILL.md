---
name: ffmpeg-transitions-effects
description: 40+ FFmpeg xfade transitions, offset formulas, slideshow, audio crossfade sync, adapted for anime reels.
source: https://github.com/josiahsiegel/claude-plugin-marketplace/tree/HEAD/plugins/ffmpeg-effects/skills/ffmpeg-transitions-effects
repo: josiahsiegel/claude-plugin-marketplace
stars_catalog: 67
downloaded_via: claudeskills.info API 2026-12-15
---

# ffmpeg-transitions-effects — adapted for this machine

Source: josiahsiegel/claude-plugin-marketplace (67 stars in claudeskills.info catalog) — https://github.com/josiahsiegel/claude-plugin-marketplace/tree/HEAD/plugins/ffmpeg-effects/skills/ffmpeg-transitions-effects
Original preserved as SKILL.original.md. Read it in full before first use.

## Adaptation (anime reels / this VM)
Complete xfade transition system: 40+ types, offset formulas, slideshow creation, audio crossfade sync. Directly useful: transition centers on measured beat, offset = cumulative duration - transition duration. No flash/shake spam.
Local rules: 1080x1920 reels, beat-measured cuts (transition centers on beat), smooth transitions, emotional voice above music for story reels, loudnorm -14 LUFS, frame-check every clip, never copy reference footage/music/watermark.

## Safety notes
- Inspected 2026-12-15: text skill only, no binaries, no secrets. Paid/API-key parts are NOT authorized by download; ask user first, never keys in chat.
- ffmpeg 8.1.2 present; heavy deps (Manim, Remotion, HyperFrames packages) NOT installed without noting size/approval.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
