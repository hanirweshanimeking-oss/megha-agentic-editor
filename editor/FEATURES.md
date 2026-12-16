# Megha Editor feature checklist (2026-12-16, tested)
PASS = working export/unit test in tests_features.py (0 failures)
- [x] Keyframes scale/x/y/opacity/rotation — PASS (mega export, frame sheet)
- [x] Velocity curves (bullet/hero/ramps/custom points) — PASS (duration integral 2.25s)
- [x] Masks circle/rect/linear/split + feather/invert — PASS (circle visible in sheet)
- [x] Overlay/PIP track + fade/opacity/chroma overlay — PASS
- [x] Stickers text (bounce, colour) + image — PASS
- [x] Text animation pop/fade/slide-up/bounce/shake/typewriter/karaoke — PASS
- [x] Chroma key clip + overlay — PASS (green->navy, red box kept)
- [x] Audio ducking (sidechain) / fade in-out / EQ bass-mid-treble — PASS (in mega export)
- [x] Reverse — PASS
- [x] Freeze frame — PASS (duration +0.4s)
- [x] Crop / rotate / canvas ratios 9:16,1:1,4:5,16:9 — PASS
- [x] Adjustment layers (time-ranged grade/filter) — PASS
- [x] LUT browser (4 generated .cube) + named filter browser (20) — PASS
- [x] Transition browser (31 xfade + lakhs engine separate) — PASS
- [x] Undo/redo UI + Ctrl+Z/Y — implemented (UI, not export-tested)
- [x] Drag trim (yellow edges) — implemented (UI)
- [x] Template Gallery one-click: 303 recreated presets, search/categories/thumbnails — PASS (apply+export)
- [x] Import template: video -> rea-video breakdown -> written notes -> recreated preset -> gallery one-click — PASS (rea_used=true, imported apply export)
- [x] SRT/VTT caption import — PASS
- [~] Auto captions — PARTIAL: no local ASR installed, honest OFF + install note; SRT works
- [x] AI background removal FAST — ISNet-Anime scaled-model presets preview384/fast512(default)/balanced640/quality1024 + parallel key masks + mask cache; 2s Gojo clip: fast 17.7s, cached repeat 2.8s, balanced 25.5s, quality 80.9s (was 196.9s); fast mask IoU 0.97 vs 1024
- [x] FAST preview: cached 270px proxies (stream-copy if already small) + canvas composite (hook/captions/stickers/grade, slide/fade transition approx) + range-served media + cached waveform/beats/thumbnails/contact-sheet
- [x] FAST export modes preview(540 ultrafast crf23, no loudnorm)/fast(540 ultrafast crf21 + loudnorm)/master(1080 ultrafast crf19 + loudnorm, bigger file), progress % (UI bar + CLI + async API), single-graph one-encode for simple reels, parallel(3)+unchanged-clip cache for complex, stream-copy untouched clip, bilinear scale <=540, input-seek decode
- [~] Hardware encode: nvenc/vaapi/qsv test-encoded, none usable in this VM (no GPU) — CPU libx264; auto-used if present later
- [~] Preview canvas approximates transitions/effects; export is exact. Chunk-parallel long-reel render measured slower (CPU quota) and disabled
- [~] CapCut proprietary template files/links cannot import directly (by design/legal) — import template video instead
Test files: exports/feature-mega.mp4, feature-template-oneclick.mp4, feature-imported-apply.mp4, feature-mega-sheet.jpg, feature-test-results.json

Speed: `python3 bench_fast.py` (15/20/30s Gojo reels e2e) -> exports/bench-fast-results.json. 1-min target: see bench results.
- [x] Video background (UI): BG Remove green -> Video Background section (path+blur+darken, Set button) -> export composites cutout over blurred/darkened video (chromakey+despill). Tested via Playwright real UI clicks 2026-12-16: Gojo 2s over Your Name comet clip, export 14.94s, total UI flow 225.6s (BG remove 196.9s CPU). Flaw: character mask drops during source shot transition ~0.5-0.9s, framed shot face slightly grey.
Bench 2026-12-16 (warm caches, no competing BG job): Gojo 4.32s 540 before 9.81s -> after fast 4.80s. E2E clips+song->reel+sheet: 15.5s reel fast540 15.04s; 20.2s reel preview540 18.28s / fast540 19.57s; 30.3s reel fast540 31.27s. All <=60s. 20.2s master1080 ultrafast 49.17s (under BG-removal CPU contention; veryfast was 70.77s) - fits 60s, bigger file. Cold caches / competing CPU jobs (bg-remove) can push 30s+ reels over 60s (measured 68.35s during bg job).
- [x] PRO tools 2026-12-16 (edit_tools.py + agent_cli `pro`): auto-captions faster-whisper MIT tiny word-timestamps (Hindi detected, tiny accuracy weak - base optional), beats-pro librosa ISC (Magenta 136 BPM vs energy 101.5), reframe OpenCV Apache-2.0 face/motion centre-x track (anime face hit 10%, motion fallback works), silence ranges ffmpeg (auto-editor Unlicense cloned). Demo exports/pro-demo + your_files/pro-editor-demo 4.43s export 7.84s.
