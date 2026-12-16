---
name: video-editing
description: AI-assisted video editing workflows for cutting, structuring, and augmenting real footage. Covers the full pipeline from raw capture through FFmpeg, Remotion, ElevenLabs, fal.ai, and final polish in Descript or CapCut. Use when the user wants to edit video, cut footage, create vlogs, or build video 
source: https://github.com/affaan-m/ecc/tree/HEAD/skills/video-editing
repo: affaan-m/ecc
stars_catalog: 322,928
downloaded_via: claudeskills.info API 2026-12-15
---

# video-editing — adapted for this machine

Source: affaan-m/ecc (322,928 stars in claudeskills.info catalog) — https://github.com/affaan-m/ecc/tree/HEAD/skills/video-editing
Original preserved as SKILL.original.md. Read it in full before first use.

## Adaptation (anime reels / this VM)
Pipeline discipline for anime reels: structure first (hook→beats→cliffhanger), ffmpeg for cuts/grade, Remotion/HyperFrames only for overlays/captions, voice clear above music, loudnorm -14 LUFS, frame-check before delivery. Skip ElevenLabs/fal.ai paid layers unless user approves; Piper/Muse TTS locally. Never flash/shake spam; one character focus for AMV edits.

## Safety notes
- Inspected 2026-12-15: text skill only, no binaries, no secrets. Paid/API-key parts (ElevenLabs, fal.ai, video-use key) are NOT authorized by download; ask user first.
- ffmpeg 8.1.2 and node v24 present; librosa NOT installed; Remotion/HyperFrames packages NOT installed.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
