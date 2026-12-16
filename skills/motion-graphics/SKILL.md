---
name: motion-graphics
description: kinetic typography/motion graphics — adapted for this machine (anime reels editor)
---

# motion-graphics — adapted for this machine

Source: claudeskills.info catalog → https://github.com/calesthio/openmontage/tree/HEAD/.agents/skills/motion-graphics (catalog stars 87654)
Original preserved in SKILL.original.md. Safety scan flags: ['api[_-]?key'] (text only).

## How to use here
- 1080x1920 vertical anime reels, beat-measured cuts, smooth transitions, loudnorm -14, frame-check, no copied reference music/footage.
- Paid/API parts NOT authorized; free local first (ffmpeg/Piper/synthesized), API only if user approves, never keys in chat.
- Verify ffprobe/loudnorm/contact sheet before sending.

## Original outline
# motion-graphics — dispatch entry
## Categories — split by the search decision
## Prerequisites
## Flow
### Step 0 — Initialize
### Step 1 — Plan (subagent: Director Part 1)
### Step 2 — Source ◇ (Bash: media-use, conditional)
# illustrative — see phases/source/guide.md
### Step 3 — Design (subagent: Director Part 2)
### Step 4 — Build (subagent: Builder, reuse-first)
### Step 5 — Render (Bash)
# transparent overlay variant: --format webm  (or mov)

Read SKILL.original.md before first use.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
