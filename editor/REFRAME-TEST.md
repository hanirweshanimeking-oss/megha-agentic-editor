# Auto-reframe + colour test (2026-12-16)

Standalone test only — `megha_editor.py` / `agent_cli.py` not edited.
Script: `reframe_test.py` · Data: `exports/reframe-test.json` ·
Proof: `exports/reframe-test-sheet.jpg` (yellow = 9:16 crop, cyan = tracker,
green = Haar face; right panel of each pair = actual crop result).

## Licences
- OpenCV: Apache-2.0 (pip metadata `License: Apache 2.0`); the
  `opencv-python-headless` packaging is MIT (`cv2/LICENSE.txt` in the wheel).
- colour-science: BSD-3-Clause (`LICENSE` + `pyproject.toml` in the clone).

## Exact commands
```bash
cd ~/workspace/tools/megha-editor
python3 -m venv .venv-cv
.venv-cv/bin/python -m pip install opencv-python-headless pillow   # got 5.1.0.95 — see below
.venv-cv/bin/python -m pip install 'opencv-python-headless<5'      # pinned to 4.14.0.94
git clone --depth 1 https://github.com/colour-science/colour ~/workspace/tools/colour-science
.venv-cv/bin/python reframe_test.py
```
Installed: opencv-python-headless 4.14.0.94, numpy 2.5.5, pillow 13.0.0
(venv 261 MB). Colour clone: 17 MB, version 0.4.7 per pyproject.

## Findings
- **Pin OpenCV <5.** Latest 5.1.0.95 headless has no `CascadeClassifier`,
  no bundled Haar cascades, no CSRT/KCF/saliency. 4.14.0 restores Haar.
- **CSRT/KCF + saliency are contrib-only** — absent from
  `opencv-python-headless` (both 5.1 and 4.14). Used `TrackerMIL_create`
  (present) + hand-rolled motion/saliency centroid fallback. For CSRT,
  swap the wheel for `opencv-contrib-python-headless` (same licences).
- **DNN face (YuNet)**: `FaceDetectorYN_create` API present, but the model
  file is not bundled in the wheel; empty-model create errors. Needs a
  separate model download (not done).
- **colour-science not executed**: the clone tripped an execution-risk
  check, so its code was not imported/installed/run — licence and
  pyproject were read as plain text only. Also note 0.4.7 requires
  Python >=3.13 (this machine: 3.12.3, no python3.13 found), so use an
  older colour release (e.g. 0.4.6) or a 3.13 venv once approved.
  Core dependency is only numpy>=2.2 (already in .venv-cv).

## Test: gojo-raw-01.mp4 (1080x1500, 30fps, 34.2s, upright)
342 frames sampled (every 3rd), detect/track at 270x375, crop 810x1440
(exact 9:16), EMA-smoothed, scene-cut reset (31 cuts detected).
- Haar any cascade: **5.6%** of sampled frames (default 1.5%, alt2 2.9%,
  profile 1.5%) — anime face + big round sunglasses defeat Haar, as feared.
- Method mix: trackerMIL 293, motion 29, haar 19, saliency 1.
- TrackerMIL update reported ok 310/310 (100% — it rarely admits failure;
  proof sheet shows the box staying on the face at all 8 sampled times).
- Crop x ranged 0..270 (full pan range), y 0..60, mean |x step| 10.9px
  per 0.1s sample — usable but jittery; stronger smoothing/dead-zone advised.
- Runtime 178s for a 34.2s clip (~5.2x realtime, 1.5 CPU). Profile of
  30 sampled frames: decode+resize 2.8s, 3 Haar cascades 13.8s, MIL 3.6s.
  Haar dominates: run one cascade only on cuts / 1x per second, or use
  YuNet/anime-face DNN, and let tracker+motion carry between detections.

## Recommendation for Megha Editor integration
Optional `.venv-cv` (like rembg venv), `opencv-python-headless<5` or
contrib wheel for CSRT; seed from motion/saliency (Haar only as a bonus
signal on anime), re-seed on scene cuts, smooth crop path with a
dead-zone, emit crop keyframes into project JSON for ffmpeg `crop=`
with time-varying x/y. Colour: approve colour-science execution first,
then pin a Python-3.12-compatible release.
