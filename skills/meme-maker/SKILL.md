---
name: meme-maker
description: Meme templates/text overlays for reels — adapted for this machine
---

# meme-maker — adapted for this machine

Source: claudeskills.info catalog → https://github.com/openclaw/openclaw/tree/HEAD/skills/meme-maker (catalog stars 396185)
Original preserved in SKILL.original.md. Safety: text only, no binaries; scripts not downloaded/run.

## How to use here
- Meme text/hooks on 1080x1920 anime reels, original text, no copyrighted template images bundled.
- Beat-measured cuts, smooth transitions, loudnorm -14, frame-check before sending.
- Paid/hosted parts not authorized; local Pillow/ffmpeg text rendering first.

Read SKILL.original.md before first use.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
