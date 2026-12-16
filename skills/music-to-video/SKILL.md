---
name: music-to-video
description: music/lyric video beat-synced — adapted for this machine (anime reels editor)
---

# music-to-video — adapted for this machine

Source: claudeskills.info catalog → https://github.com/calesthio/openmontage/tree/HEAD/.agents/skills/music-to-video (catalog stars 87654)
Original preserved in SKILL.original.md. Safety scan flags: ['\\.env'] (text only).

## How to use here
- 1080x1920 vertical anime reels, beat-measured cuts, smooth transitions, loudnorm -14, frame-check, no copied reference music/footage.
- Paid/API parts NOT authorized; free local first (ffmpeg/Piper/synthesized), API only if user approves, never keys in chat.
- Verify ffprobe/loudnorm/contact sheet before sending.

## Original outline
# music-to-video — one music-grounded, beat-synced video workflow
## Two ideas that shape everything
## Step 0: Setup, BGM, and inputs
# only if the user gave you images/videos:
## Step 1: Analyze the music
## Step 2: Frame skeleton (structure only)
## Step 3: Fill the plan (user-gated)
## Step 4: Build frames from the plan
## Step 5: Assemble
## Step 6: Verify and render
## Resume table
## Quick Reference

Read SKILL.original.md before first use.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
