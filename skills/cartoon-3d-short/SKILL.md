---
name: cartoon-3d-short
description: Cartoon 3D Short — adapted for this machine (2026-12-16) from the MIT cartoon-3d-short repo cloned at ~/workspace/tools/cartoon-3d-short. Make a real 40-70s vertical story short: flat 2D bean-head characters with ink outlines inside a colourful painted 3D world (three.js in Remotion), gliding camera, depth of field, clear expressive voice above music/SFX, word-timed reactions. Use for cartoon 3D short, 2D-in-3D story, history/science what-if explainer in this look, or when the user names this style. Story mode only — never mix with pure Montagem beat edits.
---

# Cartoon 3D Short — Muse edition

Source clone (read-only reference, do not run its scripts blind): `~/workspace/tools/cartoon-3d-short`
(230 files, 43M incl. .git; MIT, Copyright 2026 Mr omi; reference frames are style-study only).
Baseline that already governs story shorts here: `~/workspace/custom-skills/master-animated-shorts/SKILL.md`.
Where this file, the clone, and master disagree, **user locks below win, then master, then clone**.
This file is an original adaptation/summary — no clone code was copied into this skill folder
(see "Safety + skipped" at the end).

## User locks (override the clone)

- **Real means real.** Deliver a rendered moving MP4, or say plainly before sending that it is a
  preview/storyboard/stills. Never call a preview real. Confirm scope/format in one short line
  before generating; deliver finished pieces early, small faststart preview first; concrete
  progress counts; upload only on the user's yes.
- **Voice first, clear, human, emotional, well above music.** Final ≈ -14 to -15 LUFS, true peak
  ≤ -1.2 dBTP, music/SFX ducked under speech (master: music 15-19 LU under voice). This
  **overrides** the clone's "music +3 dB, voice unchanged" and "no captions" defaults.
  No flat robotic TTS; direct emotion per line (pauses, stress, reaction sounds).
- **Free local voice first** (Piper / Kokoro / ZONOS3 Hindi skill / user's own recording).
  The clone's bundled "Mark" voice preset is a cloned-voice asset of unknown consent for this
  user — do **not** default to it, and never clone a real person's voice without consent.
  Chatterbox/Kokoro/Piper model downloads and any paid voice (ElevenLabs etc.) are **gated**:
  explicit user approval first, keys via Secure Vault/env only, never in chat/files.
- **Hook in frame 1**, finished by 2-6s, <20 words, one strangely specific detail, no answer,
  no intro/"did you know". **Dopamine beat every 5-10s.** Turn at 50-70%. Hard stop on the last
  word; loop/cliffhanger ending for series (Part 2), quotable closer for standalone. No CTA card.
- **Character consistency verbatim** across every shot (locked descriptions: Ike, Aryan,
  Veer/Adi, Roblox rig; one hero marker — hat/colour/silhouette — fixed per story). Bean-head
  proportions may change only if the user approves a new design for that story.
- **Captions (story mode):** word-by-word pop, exciting, never boring — one word at a time
  (master style) unless the user asks for the separate green-screen/alpha caption clip.
  Pure Montagem edits stay in anime-edit-master; modes never mix.
- **No copyrighted downloads** — music, reference footage/frames, textures, fonts, models.
  User-supplied files, Instagram library, CC/licensed, or original synthesis only. Reference
  material: study numbers/style only; never copy story, characters, shots, or frames, and never
  publish/send reference frames.
- **Language:** follow the user (simple short English default; Hindi-mix/Telugu when they use it).
  Clone's "English only" does not apply.

## What this repo adds beyond master-animated-shorts

Master already has: hook/beat formula, story types A-E, voice direction, locked look/light/
motion, audit gate, 2D fallback. Do not re-derive those here. This clone's unique value:

1. **A proven, measured 2D-in-3D look** (20 reference shorts measured; one finished 67s example):
   ink-outlined painted 3D world + flat character cards that are lit by the scene (not emissive),
   carry their own plum ink, cast contact shadows, and sit on a no-ink layer so the world ink
   pass never outlines them. Day vs golden-hour light presets, fog = horizon colour, DOF
   strongest on close-ups and off on wides, bloom only on true emissives, film grain off.
2. **Beat formula variant for true-story explainers:** absurd-fact hook → setting (year/place/
   pride) → escalation in 3-4 growing beats → snap/break → deadpan "Luckily…/Unluckily…" →
   one mechanism explained by an everyday analogy → consequence/rule it created → callback twist.
   Jokes are researched real facts; facts + sources logged at the top of the script.
3. **Word-timed everything:** voice word timings drive camera kicks, face changes, reactions
   (land 0-3 frames before the word), SFX peaks on the contact frame, and caption swaps.
4. **Topic-adaptive procedural sound:** scan script + word timings, synthesize layered ambience
   and SFX cues per topic (weather, engines, metal stress, impacts, cartoon foley), duck under
   voice, master loudness, keep voice/music/SFX stems. (Clone also allows CC0 recordings —
   list source+licence first, download only on user OK.)
5. **Premade low-poly set library index (Polyfork):** an offline catalog of ~3,086 models in
   47 themed kits (towns, nature, railway, space, hospital, dungeon…) with a search/download
   helper and a loader that re-shades models to two-tone cartoon + ink. **Licence caveat:**
   the index is free to use; the models are licensed separately (personal/commercial use,
   free meshes CC BY 4.0 with credit; source/HD editions not redistributable). Treat every
   model download as a gated network fetch: check the kit licence, credit where required,
   never bulk-download a kit without approval.
6. **Readability traps worth keeping:** a one-rope swing reads as a hanging (two ropes + plank);
   props <2m from lens become cut-off blobs; edge-cut bushes read as green balls; flags/signs
   must be period-correct and readable (unlit sign faces); golden rim is inner-only, never an
   offset outer copy; rails at chest height cut through characters; flat holds read as freezes
   (every hold creeps/pushes in); cameras end up inside houses (sight-line culling + check rays).

## Pipeline (adapted, speed-first)

Target: **first playable draft in 60-120s of machine time** once script+voice exist; full
quality render after. Speed comes from templates + cache + parallelism, not from skipping QA.

1. **Intake (one line):** topic, real story vs fiction, language, voice source, look
   (painted-ink default), length. Pick one surprising story with a physical cause/effect and a
   simple everyday analogy. Log facts with sources; a claim with no source gets cut.
2. **Script:** ~3.0-3.7 words/s, 40-70s. Beat formula above (or master story types). Every
   sentence must be drawable; never narrate what the viewer already sees. Show script table
   (time/beat/line) before building if the user wants approval; otherwise proceed.
3. **Voice + word timings (parallel with step 4 prep):** free local voice first, emotion-directed;
   transcribe/align to get word start/end; hand-fix timings; trim silences by audio level;
   re-check after any trim/speed change. Keep clean voice + stems.
4. **Shot plan from a cached template bundle:** start from a previously built, dependency-pinned
   Remotion+three.js project copy (never install into a skill folder; installs need approval).
   Reuse the bundle/node_modules cache across shorts — a cold install + cold bundle is what
   kills the 60-120s target. Shots: id, frame range, light preset, camera keys, DOF per beat,
   foreground props, impact kicks, crossfades only at place/time changes. Camera: hard cuts on
   big jumps, smootherstep glides otherwise, every hold creeps, small rolls for drama, no
   handheld float, no static hold ≥4 frames.
5. **World + characters (parallel subagents where independent):** set density and lighting from
   the start, not as a late pass; hero prop built properly with a look sheet; characters from
   the locked design (bean head, stick/noodle limbs, face library, blinks, planted walk,
   contact shadow). Nobody frozen — idle life on leads and extras. Keep cast inside the Shorts
   safe zone (top 8%, right 16%, bottom 25%, left 4%).
6. **Sound (parallel with render prep):** lock picture timing first; procedural/original score +
   SFX cues in frames, peaks on contact frames, music resolves on the final frame, duck under
   voice, stems kept.
7. **Look check before full render:** stills per shot (start/middle/end) + contact sheet;
   check hook frame, payoff, safe zone, sight-lines, readability traps; fix the 3 worst,
   re-render only that range. Sound-off test: picture must show what the line says, on its word.
8. **Render:** draft at 1080x1920 30fps first (small faststart file to user); 2K
   (1440x2560) only for final if wanted — it is ~4x the pixels and breaks the speed target.
   GPU GL backend where available; keep Remotion temp/bundle cache on a large drive, not a
   small RAM tmpfs; mux the real mix (renderer writes a silent track). QA every frame for
   black/white/frozen/pop frames + loudness; probe specs; sample frames vs narration.
9. **Deliver:** MP4 path, shot count, mix specs, what was verified and what could not be
   (voice sound, motion feel). Upload only on user's yes.

### Speed rules (60-120s draft)

- Cached bundle: one pinned project template with dependencies already installed; copy it,
  swap story/cast/world data only. Never `npm install` per short.
- Parallel: voice ∥ set dressing ∥ sound cues; stills for all shots in one batch; render
  draft ranges in parallel where the GPU allows, one render command at a time per GPU.
- Draft-first: 1080x1920 (or 540x960 for a first look), no grain, DOF/bloom at draft quality,
  final polish only after the user likes the draft.
- Reuse: character rig, face library, light presets, SFX generators, caption style are shared
  assets — build once, cache, reuse verbatim for consistency.
- If a step needs a download/install/paid API, stop and ask — that is never on the speed path.

## Safety + skipped (scan 2026-12-16, nothing run)

- Licence: MIT (code/docs). Reference frames/sheets: style study only — never publish/send.
- Scripts scanned as text only; **none were run and nothing was installed.** Findings:
  network fetch of 3D models (Polyfork helper) and of voice model files (Kokoro/Chatterbox
  weights from GitHub/Hugging Face); subprocess calls to ffmpeg/python; temp-file deletion
  (`os.remove` on its own temp/cache files — no recursive/destructive deletes found);
  no API-key/credential harvesting found in this repo; no paid API in the default path
  (voice is local; model downloads are the gate). A bundled cloned-voice preset exists —
  treated as consent-unknown, not used by default (above).
- **Skipped / not copied into this skill:** the 22M references dump (38 frames, 20 contact
  sheets, 47 kit indexes + catalog), voice preset binaries, and all template/script code.
  Reason: huge, and copying untrusted executable code into the skill tree was withheld
  pending explicit user approval after an execution-risk flag on the clone. The clone stays
  at `~/workspace/tools/cartoon-3d-short` as the reference; before reusing any of its code,
  read that file first, get approval for installs/downloads, and copy into a project
  workspace — never into the skill folder, never onto PATH.
- Remotion licence: free for individuals/small teams under their terms; larger companies need
  a paid licence — check before commercial scale-up.

## Overlap map

- vs master-animated-shorts: same family (master is the broader, governing skill; this is the
  specific painted-ink 2D-in-3D look + Polyfork sets + procedural SFX + true-story formula).
- vs antigravity-animation-skills: that suite bundles a newer fork of this same skill plus
  captions/Minecraft/agents — prefer its templates/scaffolder if approved; use this clone for
  the Polyfork catalog and the measured style reports.
- vs anime-edit-master / Roblox 2D: different modes (pure beat edits; flat 2D canvas). Do not mix.
