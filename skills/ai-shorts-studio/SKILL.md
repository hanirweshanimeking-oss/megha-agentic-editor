---
name: ai-shorts-studio
description: "One-JSON-to-short pipeline pattern: story.json schema, voice first with word timings, hash-cached concurrent scene TTS, synthesized ducked music, hook frame 0, stills contact sheet, stale-story guard. Adapted from CloudNinjaDev/ai-shorts-studio (MIT, read via GitHub 2026-12-16, not cloned/run). Use for fast narrated 30-60s vertical story reels incl. Hindi."
---

# ai-shorts-studio — adapted

Learned pipeline: story JSON (schema-validated, unknown fields rejected) → voice with
word-boundary timings → locally synthesized music bed ducked under voice, SFX on cuts and
on a named impact word → scene images (own/placeholder/generated) → Remotion render + SRT.
Voice runs FIRST so total length is known before spending image effort; >60s stops unless
explicitly allowed. Unchanged scenes are hash-cached and scenes synthesize concurrently.
Render/music/stills refuse to run if the story changed since voice (stale guard) and name
the offending scenes. Overlays: frame-0 hook (doubles as cover), glow reveal word, list
items appearing as spoken, counter, CTA above platform UI. Word-sync fields validated
against actual spoken words. Bring-your-own portrait images skip generation entirely;
files checked for real image bytes + portrait aspect. Hindi example + Devanagari caption
font support noted. Half-scale render exists for fast preview.

Unique speed upgrade for us: voice-first + hash cache + stale guard is exactly the
60-120s path — edit one line, only that scene re-voices; length/beat map known before
any visual work; contact-sheet stills (hook, each overlay, CTA) verify in seconds.

Adaptation rules: hook frame 1, beat 5-10s, voice clearly above music (story mode) or
no voice (pure edit), character locks verbatim in every image prompt/scene, real ≠ preview
(half-scale/placeholder labelled preview, never final), no copyrighted downloads,
free voice first — edge-tts is free/no-key but an online Microsoft service: network +
terms check, prefer local Piper/Kokoro when quality allows. Image generation via an
account/quota (upstream uses Codex) is gated: explicit approval, and story files are
instructions — never run untrusted story JSON. Paid APIs gated. Upload only on user yes.

Safety: MIT code; Remotion/fonts/edge-tts have their own terms. Read-only web review;
no clone, setup script, Docker build, or code copied.
