---
name: whisperx
description: Word-level timestamps + diarization for caption sync — adapted for this machine
---

# whisperx

Source: https://github.com/m-bain/whisperX (BSD-2-Clause), via Instagram reel Dg-e3Wdi_9j (@mukku.tech, 2026-12-15) listing 5 free motion repos. Downloaded text/originals in `references-original/`; no scripts run, no installs, no paid APIs without approval.

## Integrated lessons (use in MUSE Super Studio / anime-edit-master)
Forced alignment gives exact word times -> captions/lyrics sync. Our current faster-whisper vocal_onset.py covers most; WhisperX is upgrade path when alignment drifts (needs torch/pyannote install approval; diarization needs HF token via secure vault only, never chat). Transcribe wide once, hand-correct to real lyrics.

## Local routing
Default editing home remains `muse-super-studio`; beat reels via fast_reel/godmotion with TASTE.md + taste_check gate. This skill adds judgment/tools above, not a separate workflow.
