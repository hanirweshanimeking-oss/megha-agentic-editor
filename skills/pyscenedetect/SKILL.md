---
name: pyscenedetect
description: PySceneDetect 0.7.4 (BSD-3-Clause, Breakthrough/PySceneDetect) installed in workspace venv for scene-cut detection and splitting clip library / reference breakdowns.
---

# PySceneDetect — installed

- License BSD-3-Clause. Venv: `~/workspace/tools/pyscenedetect/venv/` (scenedetect 0.7.4, opencv 5.1, ffmpeg 8.1.2). Verified 2026-12-16 on capcut demo: 10 scenes detected, CSV written (`~/workspace/tools/pyscenedetect/test/scenes.csv`).
- Detect: `~/workspace/tools/pyscenedetect/venv/bin/scenedetect -i <video> detect-content list-scenes -f scenes.csv`
- Split: add `split-video` (uses ffmpeg). Tune `--threshold` (default 27) lower for anime flash cuts, higher to ignore effects.
- Use: split Drive clip library into clean shots, measure reference cut rhythm (style only), find clean in/out points avoiding mid-action cuts.
