---
name: cut-the-curve
description: velocity seams/slow-motion transitions — adapted for this machine (anime reels editor)
---

# cut-the-curve — adapted for this machine

Source: claudeskills.info catalog → https://github.com/heygen-com/hyperframes/tree/HEAD/.agents/skills/cut-the-curve (catalog stars 104101)
Original preserved in SKILL.original.md. Safety scan flags: none (text only, no binaries downloaded).

## How to use here
- User: anime reel creator, 1080x1920 vertical, beat-measured cuts, smooth transitions, loudnorm -14 LUFS, frame-check every clip, no copied reference music/footage/watermark.
- Story reels: clear emotional voice above music. Pure edits: no voice, Montagem/Magenta style, transitions on beat.
- Paid/API-key parts in original (OpenAI/HeyGen/ElevenLabs/fal.ai/inference.sh etc.) are NOT authorized: do not ask for keys in chat, do not spend. Use free local routes first (Piper/Edge/Muse TTS, ffmpeg, synthesized SFX, local models already installed) and note API route as optional only if user approves.
- Verify output with ffprobe + volumedetect/loudnorm and frame contact sheet before sending. Never call preview real.

## Original skill outline
# Cut the Curve — the technique catalog
## Catalog
## Z direction is a sign
## Blur logic (all Z variants)
## 1. Zoom-Through (forward)
## 2. Inverse Zoom-Through (backward)
## 3. Cut the Curve (default scene boundary)
## 4. Waterfall Cut (word-by-word cut-the-curve)
## 5. Rack-Focus Blur-Cut (the visible cut)
## 6. Waterfall Entry (in-scene arrival — not a seam)
## 7. Nudge Curve (in-scene group slide — not a seam)
## Choosing a Variant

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
