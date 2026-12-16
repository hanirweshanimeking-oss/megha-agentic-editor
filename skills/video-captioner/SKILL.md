---
name: video-captioner
description: captions/subtitles burn-in — adapted for this machine (anime reels editor)
---

# video-captioner — adapted for this machine

Source: claudeskills.info catalog → https://github.com/hkuds/cli-anything/tree/HEAD/skills/cli-anything-videocaptioner (catalog stars 73545)
Original preserved in SKILL.original.md. Safety scan flags: ['api[_-]?key'] (text only).

## How to use here
- 1080x1920 vertical anime reels, beat-measured cuts, smooth transitions, loudnorm -14, frame-check, no copied reference music/footage.
- Paid/API parts NOT authorized; free local first (ffmpeg/Piper/synthesized), API only if user approves, never keys in chat.
- Verify ffprobe/loudnorm/contact sheet before sending.

## Original outline
# cli-anything-videocaptioner
## Installation
## Usage
### Basic Commands
# Show help
# Start interactive REPL mode
# Transcribe a video (free, no setup)
# Translate subtitles (free Bing translator)
# Full pipeline: transcribe → translate → burn subtitles
# Review subtitle/script consistency before a final hard-burn
# Render a one-frame subtitle preview for review
# JSON output (for agent consumption)

Read SKILL.original.md before first use.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
