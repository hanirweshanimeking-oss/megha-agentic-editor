---
name: rea-video
description: Reverse-engineer a reference video shot by shot before recreating its style — shots, cuts, transitions, beat grid, audio, text — then rebuild original edit matching measured timing, not guessed timing.
---

# rea-video (this machine)

Source repo user sent: https://github.com/JuneYaooo/rea-video (Apache-2.0, Python >=3.10, ffmpeg).
User approved install 2026-12-15 ("Yes, install rea-video").

## Installed (verified 2026-12-15)
- Clone: `~/workspace/custom-skills/rea-video-work/rea-video/` (commit d209d14)
- Venv: `~/workspace/custom-skills/rea-video-work/.venv/` (354 MB, Python 3.12.3)
- Package: rea-video 0.1.0; deps numpy, opencv-python-headless, Pillow, PyYAML,
  videomd 1.2.0, onnxruntime. ffmpeg 8.1.2 system.
- CLI: `~/workspace/custom-skills/rea-video-work/.venv/bin/rea-video --help` works.
- NOT installed: optional extras ocr / asr (rapidocr, sherpa-onnx). No VLM key configured.
- Model downloads avoided in core run: stems separation would download ~67+149 MB
  on first use, ASR ~160 MB, speakers ~35 MB. A small face model (228 KB cache)
  auto-downloaded during first decompose.
- Do NOT run the repo's install script; venv pip install of the clone is the route used.

## Usage (core, no model downloads / no keys)
```bash
~/workspace/custom-skills/rea-video-work/.venv/bin/rea-video --lang en decompose <video.mp4> \
  -o <out-dir> --no-vlm --no-ocr --no-asr --no-speakers --no-stems --no-moments --lang en
```
Outputs in <out-dir>: `VIDEO.md`, `report.html`, `report.md`, `breakdown.json`,
`storyboard.jpg`, `audio.png`, `video/{timeline,rhythm,sound,look,remake}.md`, `shots/`.
Runtime: ~127 s for a 19.77 s 1080x1920 reel on this machine.
Without VLM, live/AI/3D labels are pixel-statistics only, low confidence (anime edits
get mislabeled AI/3D) — trust frames/timeline/rhythm, not the verdict. For visual
review: `rea-video review <out-dir>` then `apply-review` (agent fills answers).

## Verified test 2026-12-15
Input `~/workspace/your_files/like-this-reel/nice-edit-final.mp4` (19.77 s, 1080x1920, 30 fps)
→ `~/workspace/your_files/like-this-reel/rea-breakdown-nice-edit-real/`
22 shots detected, audio 101.3 BPM, confidence 0.555, report.html + VIDEO.md produced.
Note: 22 detected shots vs 11 intended clips — transitions/internal motion split shots;
use rhythm.md cut times as evidence, cross-check with manual beat analysis.

## When to use
User sends reference reel / says create just like this / beat does not match / wants transitions learned.
Never copy reference footage, music, watermark, exact text. Learn structure only.

## Workflow
1. Run core decompose (above) on reference video file. If only an Instagram link,
   get style via Instagram lookup first; rea-video needs a local file.
2. Read VIDEO.md, then video/rhythm.md + video/timeline.md + video/sound.md.
3. Beat grid: cross-check BPM/onsets manually (spectral-flux, numpy). Record BPM,
   beat period, first downbeat offset, syncopation (e.g. Magenta dembow ~0.09 + n*1.176 s).
4. Compare every cut/transition CENTER against nearest beat; report offset in ms.
   Cut on beat = transition midpoint on beat, not transition start.
5. Note per shot: character/subject, framing, camera move, speed ramp, grade, text timing.
6. Rebuild original clips on measured grid, verify with same analysis, report offsets.

## Reel rules learned
- One character, real moving clips, frame-check every clip (no rotated/wrong character).
- Transitions varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, center on beat.
- No flash/shake spam. Voice clear above music for story reels; pure edits no voice.

## Local integration (2026-12-15)
- Part of unified workflow: see `~/workspace/custom-skills/INDEX.md` and `~/workspace/custom-skills/anime-edit-master/SKILL.md`.
- Reel defaults: 1080x1920, 30fps, loudnorm -14 LUFS, frame-check every clip (no rotated/wrong character), one character focus for pure edits, hook in first frame/2s, cliffhanger/loop ending.
- Beat: measure grid (rea-video / music-to-video-beat-sync), transition CENTER on beat, verify offset <50ms; never guess BPM. Magenta Riddim ~102 BPM, dembow syncopation.
- Transitions: smooth varied (zoom/whip/blur/slide/circle/morph), 0.3-0.42s, no flash/shake spam.
- Voice: story reels clear emotional voice above music; pure edits no narration. Never ship flat/robotic TTS without flagging.
- Safety: paid/API parts need explicit user approval + secure credentials, never keys in chat; never copy reference footage/music/watermark/text; user-supplied audio only for copyrighted tracks.
- Verify finished file with ffprobe + volumedetect + frame sheet before sending; rea-verify rhythm when beat/transitions matter.
