---
name: social-reels
description: Short-form Reels/Shorts/TikTok hooks, scripting, viral structure — adapted for this machine (anime reels, ffmpeg)
---

# social-reels — adapted for this machine

Source: https://github.com/coreyhaines31/marketingskills/tree/HEAD/skills/social (catalog stars 66332, via claudeskills.info)
Original preserved as SKILL.original.md in this folder. Safety scan flags in original text: ['curl '] — treat any API-key/paid steps as NOT authorized; never ask user for keys in chat.

## How to use here
- User makes anime reels 1080x1920, Gojo/Ayanokoji edits, Montagem/Magenta music, Hindi voice reels. Story voice must be clear above music; pure edits no voice.
- Apply this skill's workflow (Short-form Reels/Shorts/TikTok hooks, scripting, viral structure) using local tools first: ffmpeg/ffprobe, Python, Piper/Muse TTS, separated clip library ~/workspace/your_files/reels-separated/.
- Beat work: measure beat grid, cuts/transitions centered on beats, report offset ms. Transitions varied smooth, no flash spam.
- Verify every output: ffprobe duration/resolution, volumedetect/loudnorm -14 LUFS, frame-check contact sheet.
- Do not copy reference footage/music/watermark; style only. Do not download copyrighted songs; user-supplied audio ok.
- Paid/API services in original: note only, do not use without explicit user approval + secure credential flow.

## Original workflow summary
Read SKILL.original.md in full before first use and follow its steps where they don't conflict with above.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
