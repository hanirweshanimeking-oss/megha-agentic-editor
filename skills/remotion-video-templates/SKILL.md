---
name: remotion-video-templates
description: "Props-driven Remotion template pack pattern: typed/Zod-validated props, duration derived from data, deterministic seeded randomness, CaptionedShort karaoke captions. Adapted from AleBrito124356/remotion-video-templates (MIT, read via GitHub 2026-12-16, not cloned/run). Use to make reel variants from JSON data fast without new code per video."
---

# remotion-video-templates — adapted

Learned: six templates (logo intro, lower thirds, kinetic text, two chart types,
1080x1920 CaptionedShort, promo) as pure functions of typed props. Schema-validated props
give a Studio form + fast typo failure. Duration is computed from the data (caption timings,
line count) by one timeline function shared between metadata and component, so declared
length can never drift from drawn content. Frames render in parallel/out of order, so
randomness must be seeded per element and time must come only from the frame counter.
CaptionedShort consumes word-timing JSON {word,startMs,endMs}, single-word or grouped karaoke.

Unique speed upgrade for us: turn our recurring reel shapes (hook card, kinetic lyric line,
lower-third name reveal, captioned story short, end CTA) into ONE props-driven composition
each. A new episode = new JSON (character lock string, lines, timings, colours), rendered
in the warm project — no component writing in the 60-120s path.

Adaptation rules: hook frame 1 (CaptionedShort first word/hook visible immediately),
beat every 5-10s, story voice above music / pure edit no voice, character locks verbatim,
real ≠ preview (stills/half-scale labelled), no copyrighted downloads (user-supplied or
original audio only), free voice first (Piper/Kokoro/edge-tts), paid APIs gated on explicit
approval, upload only on user yes. Verify stills at hook/beats/end + loudness before delivery.

Safety: MIT per README badge/license line. Read-only web review; no clone, install, or code
copied. CI workflow in upstream renders on push — do NOT adopt push-to-render without user
approval (that uploads code). Remotion's own licence still applies separately.
