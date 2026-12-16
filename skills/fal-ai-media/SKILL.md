---
name: fal-ai-media
description: Unified fal.ai media: text/image-to-video (Seedance/Kling/Veo3), image, TTS, video-to-audio via MCP. Adapted for this machine.
---

# fal-ai-media — adapted for this machine

Source: claudeskills.info catalog, affaan-m/ecc (322,928 catalog stars). Downloaded 2026-12-15.

## What it teaches
Unified fal.ai media: text/image-to-video (Seedance/Kling/Veo3), image, TTS, video-to-audio via MCP.

## How to use here
Confirm model/params/cost first; prompt with character lock + camera + duration/aspect 9:16; download result, ffprobe + frame-check, then edit locally with beat/transitions.

## This machine / user rules
- Output reels 1080x1920, 30fps unless asked; frame-check every clip (no rotated/wrong character).
- Beat-measured cuts: transition centers on measured beat/onset, report offset ms; smooth transitions, no flash/shake spam.
- Story reels: emotional voice clear above music, loudnorm -14 LUFS. Pure edits: no voice unless asked.
- Character locks verbatim (Ike/Aryan/Veer/Adi); new story in reference style, never copy footage/music/watermark/text.
- PAID/API FLAGGED: any fal.ai/HeyGen/Kling/Gemini/Volcengine/inference.sh/Replicate/ElevenLabs use costs money and needs user's explicit approval + secure credential flow. Never ask for keys in chat, never hardcode/print keys. Free local routes first (ffmpeg, Piper, synthesized music/SFX, Muse media tools).
- Safety: face/avatar/lip-sync only with consent of person depicted; no impersonation/deepfake of real people, no watermark removal from others' copyrighted reels to repost as own. Object removal only on user's own/original footage.
- Original skill preserved as SKILL.original.md; read it for provider details before any approved paid run, verify current model IDs/pricing (drift-prone).

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
