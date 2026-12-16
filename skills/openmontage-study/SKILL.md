---
name: openmontage-study
description: "Study notes only on OpenMontageInc/OpenMontage (AGPL-3.0): agentic video production pipeline ideas, reimplemented originally. No AGPL code or text copied."
---

# OpenMontage — study only (AGPL-3.0)

Verified 2026-12-16: OpenMontageInc/OpenMontage, AGPL-3.0, 88,873 stars, 2,304 files. Because AGPL is copyleft with network-use obligations, NO code, prompts, or skill text from it is copied into this workspace, and it is not installed. Ideas below are factual/architectural observations, reimplemented in our own words/tools.

## Ideas worth adopting (original implementation)
- Pipeline stages with gates: research -> script -> assets -> edit -> render -> QA; a stage must pass checks before the next spends time/money. (Already in motion-video-production + taste gate.)
- Provider abstraction: one interface, many generation providers, free/local first, paid only with approval. (Local rule already.)
- Reference-reel breakdown -> new original video in that structure (style only, never copy footage/music/text). (Already rea-video + TASTE.md.)
- Cost/quality checkpoints before render; human approval gate before slow/paid steps.
- Asset provenance log per project: source, license, prompt, seed — keep with each reel batch.

## Not adopted
- Their code/skills/pipelines verbatim, paid provider integrations, avatar/faceswap skills (consent + paid rules), any AGPL-licensed component in distributed work. If user later wants real OpenMontage install, flag AGPL obligations first and get explicit yes.
