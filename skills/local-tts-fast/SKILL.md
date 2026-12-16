---
name: local-tts-fast
description: "Fast free local voice pattern: Kokoro-82M default / Piper fallback, persistent warm TTS server, fragment streaming, per-language voices, pronunciation dictionary, tone tags. Adapted from rperez93/local-tts (MIT, read via GitHub 2026-12-16, not cloned/run). Use to cut voice wait in reel pipelines."
---

# local-tts-fast — adapted

Learned: tiny zero-runtime-dependency CLI shelling to a separately installed backend.
Kokoro-82M default (8 languages incl. Hindi, small, offline); Piper for languages Kokoro
lacks (~7x realtime CPU per upstream, ~60MB voice each). Key speed ideas: run Kokoro as a
PERSISTENT server — reloading the model per call dominates wait (~1s/sentence warm vs
several cold); synthesize/play fragments as they finish instead of waiting for the whole
script (upstream measured 9.6s vs 40.5s to first sound on a 19-span story); per-language
voice memory in one config; pronunciation dictionary/respellings for names; tone/emotion
tags per sentence; pacing/pause controls; check command verifies backend before work.

Unique speed upgrade for us: warm Kokoro/Piper server + per-scene fragment synthesis +
hash cache (see ai-shorts-studio) makes voice a few seconds inside the 60-120s reel path,
and word/fragment timings feed captions without a separate alignment pass where available.
Emotion comes from script punctuation, pauses and tone direction first — never ship flat
robotic voice and call it done; listen/verify before render.

Adaptation rules: free local voice FIRST; paid/cloud TTS gated on explicit approval +
secure credentials. Voice conversion/cloning (upstream optional RVC) only for voices we
have rights/consent for — never clone a real person/character voice without consent.
Story voice above music; pure edits no voice. Hook frame 1, beat 5-10s, character locks,
real ≠ preview, no copyrighted downloads, upload only on user yes.

Safety/blockers: MIT tool; model weights are separate downloads (Kokoro ONNX + voices,
Piper voices) — gated on approval, fetched once, offline after. Piper package licence
differs (GPL-3.0 noted upstream) — check before bundling/redistributing. Read-only web
review; no clone/install/model download run.
