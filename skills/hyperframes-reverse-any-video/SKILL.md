---
name: hyperframes-reverse-any-video
description: Reverse any video: shots/transitions/pacing remake — adapted for this machine
---

# hyperframes-reverse-any-video — adapted

Source: https://github.com/heygen-com/hyperframes/tree/HEAD/skills/reverse-any-video (catalog stars 104101, via claudeskills.info; catalog general-video/embedded-captions/animation paths were stale 404, substituted live equivalents)
Original: SKILL.original.md. Safety flags: none. Paid/API steps not authorized.

## Use here
Anime reels 1080x1920, ffmpeg first, beat-measured cuts, smooth transitions, loudnorm -14, frame-check. Style only from references, no copied footage/music/watermark. Read SKILL.original.md fully before first use.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
