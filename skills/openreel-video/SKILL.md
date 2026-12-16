---
name: openreel-video
description: OpenReel Video (Augani/openreel-video, MIT) - free browser-based CapCut alternative; when/how to use it alongside the ffmpeg anime-edit-master pipeline.
---

# OpenReel Video

Source: https://github.com/Augani/openreel-video (MIT, ~6.8K stars
Dec 2026). Live editor: openreel.video. Local clone:
~/workspace/tools/openreel-video (see integration status there).

## What it is
Client-side browser NLE (React/TypeScript, WebGPU + WebCodecs):
multi-track timeline, transitions, keyframes (20+ easings), 30+
text animations, word-by-word/karaoke subtitles, noise reduction,
audio ducking, color wheels/HSL/curves/LUTs, chroma key, speed
0.25-4x, export MP4/WebM up to 4K, no watermark, footage never
uploaded. Chrome/Edge 94+, Firefox 130+, Safari 16.4+.

## Role in our workflow
- Manual visual timeline checks / hand-tweaking a reel when
  ffmpeg iteration is slow to eyeball.
- Karaoke subtitle + text-animation reference for preset design.
- NOT a replacement for anime-edit-master beat-sync automation,
  taste gate, or batch rendering (no headless/batch API verified).
- Never upload user clips to third-party hosted instances without
  explicit approval; prefer local clone / local build.
