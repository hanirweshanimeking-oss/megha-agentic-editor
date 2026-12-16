---
name: see-video
description: See/watch a video properly — full details report + simple summary. Hook, scene-by-scene action, cuts/transitions audit, captions, music BPM/drop, colours, energy, ending/loop, score, what works/fails. Use when user sends a video/reel or asks what is in it, why it is good/bad, or before recreating a reference.
---
# See Video (Megha, 2026-12-16)
User rule: "learn to see the video" = frame-by-frame action + transition judgement at exact timestamps, e.g. "at 2.2s she lifted the sword from her chest and at that place this transition is nice because cut lands on the action + beat".

## Tool
`python3 ~/workspace/tools/megha-editor/see_video.py VIDEO.mp4 --out DIR [--no-asr] [--rea]`
Outputs REPORT.md + report.json + sheet.jpg (24 timestamped frames).
Measures: duration/res/fps, cuts+timing, cut→beat offset ms, motion/energy per sec, static spans, black ratio, palette/brightness/saturation, BPM/beats (librosa), loudness LUFS, bass ratio, drop time, OCR caption text+timing (RapidOCR in .venv-cv), transcript+words (faster-whisper tiny, .venv-edit), loop similarity, taste score.
Optional `--rea`: rea-video core decompose (slow ~2min, no VLM/OCR/ASR extras; rhythm/timeline evidence, ignore its AI/3D verdict on anime).

## Agent must then EYE-CHECK sheet.jpg and fill (never skip)
1. **Summary simple words**: what happens scene by scene, story/meaning.
2. **Character**: who, look, expression changes.
3. **Action timeline**: `at Xs he/she <body action>, expression <..>, camera <push/pan/static>` — hand lift, sword pull, head turn, smile, eye open.
4. **Transition audit per cut**: type (hard/flash/zoom-punch/whip/fade/black), timing vs beat (offset ms) AND vs action (cut on movement peak = nice; cut mid-static / black gap / repeat frame = bad, say why).
5. **Captions**: OCR text/timing + style from sheet (font size, position, pop/static, covering face?).
6. **Hook**: frame 1 action or static face? **Ending**: loop/cliffhanger/payoff?
7. **What works / what fails + score** honest. Technical score alone lies (flash/shake inflates motion; static close-ups can score high) — eye verdict wins. User rated Gojo v1 1%: static smiling close-ups, small captions, black frames, weak music energy despite measured cuts.

## Report format (simple, readable)
Summary → Hook → Scene/action timeline → Transitions nice/bad → Captions → Music (BPM/drop/loudness) → Colours/energy → Ending/loop → Score → Works/fails.

## Trained edit taste model (2026-12-16)
Real sklearn model: ~/workspace/your_files/ai-model-training/edit_taste_model.pkl
Train: .venv-beats/bin/python ~/workspace/your_files/ai-model-training/train_edit_model.py
Benchmark: held-out MAE 1.01, R2 0.477, good/bad acc 83.1% (510 windows, 10 own reels + degradations).
Model ranks Raiden V2 7.31 > Gojo v1 1.24 (baseline see_video wrongly 8.9 vs 9.2).
Use as second opinion; eye-check still wins. Raw clips score low absolute (no music/captions) - use relative ranking for best seconds.
Feedback loop: add user rating/views per reel to VIDEOS labels, retrain.
