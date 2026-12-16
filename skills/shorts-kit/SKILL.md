---
name: shorts-kit
description: "Narrated-shorts production discipline: story flows with beats/traps, fact ledger, rulebook with tagged rules, lint thresholds, storyboard approval, loudness+encode hand-off, never auto-posts. Adapted from howznguyen/shorts-kit (MIT, read via web listing 2026-12-16, not cloned/run). Use for story/explainer shorts structure and QA gates."
---

# shorts-kit — adapted

Learned: 9 pipeline skills (brief → facts → narration → style → scene → render → handoff),
20 storytelling flows each with beats and traps, a fact ledger (no script sentence before
its claim is verified; linter enforces), a channel rulebook where every rule is tagged
measured/default/craft/hard so you know what may bend, shared Remotion library (word-timed
captions, kinetic type, safe-zone overlay, music/SFX, camera moves, illustrated world),
CC0 generated SFX, TTS with word timestamps, lint against numeric thresholds, storyboard
with shot times approved before scenes are built, stills with safe-zone overlay, cover at
profile-grid size, loudness normalize, platform encode (yuv420p/BT.709/48kHz/faststart),
local dashboard. It never posts; user uploads themselves. Each video isolated so one
broken video cannot break another.

Unique speed upgrade for us: pre-decided flows + lint thresholds + storyboard gate remove
mid-render decisions — the script arrives already beat-mapped, errors fail in lint seconds
instead of after a render, and hand-off (cover/caption/loudness/encode) is one checklist.

Adaptation rules: hook frame 1, beat 5-10s, twist + cliffhanger/loop for our story reels,
voice above music / pure edit no voice, character locks verbatim, real ≠ preview,
no copyrighted downloads, free voice first (edge/local; ElevenLabs-type paid TTS gated on
explicit approval + secure key), voice cloning only with consent/rights, upload only on
user yes. Facts ledger applies to explainer claims, not fictional story beats.

Safety/blockers: MIT kit, CC0 SFX; map/satellite data has attribution terms — skip unless
needed. Requires Bun 1.3+ and ffmpeg; a network-request script (geo) was flagged by the
listing scanner. Read-only web review; no clone/install/curl-pipe installers run. Do not
run its install commands without explicit approval.
