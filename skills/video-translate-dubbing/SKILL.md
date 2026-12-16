---
name: video-translate-dubbing
description: translate/dub videos — adapted for this machine (anime reels editor)
---

# video-translate-dubbing — adapted for this machine

Source: claudeskills.info catalog → https://github.com/calesthio/openmontage/tree/HEAD/.agents/skills/video-translate (catalog stars 87654)
Original preserved in SKILL.original.md. Safety scan flags: ['api[_-]?key', '\\.env'] (text only, no binaries downloaded).

## How to use here
- User: anime reel creator, 1080x1920 vertical, beat-measured cuts, smooth transitions, loudnorm -14 LUFS, frame-check every clip, no copied reference music/footage/watermark.
- Story reels: clear emotional voice above music. Pure edits: no voice, Montagem/Magenta style, transitions on beat.
- Paid/API-key parts in original (OpenAI/HeyGen/ElevenLabs/fal.ai/inference.sh etc.) are NOT authorized: do not ask for keys in chat, do not spend. Use free local routes first (Piper/Edge/Muse TTS, ffmpeg, synthesized SFX, local models already installed) and note API route as optional only if user approves.
- Verify output with ffprobe + volumedetect/loudnorm and frame contact sheet before sending. Never call preview real.

## Original skill outline
# Video Translation (HeyGen)
## Authentication
## Default Workflow
## Creating a Translation Job
### Request Fields
### curl
### TypeScript
### Python
## Supported Languages
## Translation Options
### Basic Translation (with lip-sync)
### Audio-Only Translation (faster, no lip-sync)

## Full original
Read SKILL.original.md in this folder before first use, follow its workflow where it does not conflict with above.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
