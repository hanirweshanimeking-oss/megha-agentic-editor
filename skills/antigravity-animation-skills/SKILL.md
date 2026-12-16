---
name: antigravity-animation-skills
description: Antigravity Animation Skills — adapted for this machine (2026-12-16) from the MIT antigravity-animation-skills suite cloned at ~/workspace/tools/antigravity-animation-skills. A local 3D animation studio for vertical shorts (three.js in Remotion, no AI video generator): cartoon-3d-short in 5 looks (rail/bridge/palace painted-ink, court PBR, diorama paper-cutout, Minecraft voxel), word-synced green-screen/alpha captions, Minecraft what-if/ladder short scripts, and Minecraft story videos (Remotion voxel engine or in-game capture), driven by 9 specialist subagents with gates. Use for Antigravity animation, Minecraft shorts/story, green-screen captions, or multi-agent animation production. Also the reference for using Google Antigravity at Hack with Hyderabad 4.
---

# Antigravity Animation Skills — Muse edition

Source clone (read-only reference, do not run its scripts blind):
`~/workspace/tools/antigravity-animation-skills` (395 files, 26M incl. .git; MIT —
Enrai/Fahni/Mr omi portions). Baseline: `~/workspace/custom-skills/master-animated-shorts/`
and sibling `~/workspace/custom-skills/cartoon-3d-short/`.
Where this file, the clone, and master disagree, **user locks below win, then master, then clone**.
Original adaptation/summary — no clone code was copied into this skill folder (see Safety).

## User locks (override the suite)

- **Real means real.** Rendered moving MP4 or say plainly it is a preview/storyboard/script-only.
  Minecraft-shorts in the suite is script-only by design — label it that way, never as a video.
  Confirm scope/format in one short line; deliver early; progress counts; upload only on yes.
- **Voice first, clear, human, emotional, well above music** (≈ -14 LUFS, TP ≤ -1 dBTP, music
  ducked 15-19 LU under voice). Overrides the suite's "music +3 dB" and "one steady tone".
  **Free local voice first** (Piper/Kokoro/ZONOS3 Hindi/user recording). ElevenLabs in the
  suite is **paid and gated**: explicit approval + price shown first, key via Secure Vault/env
  only, never in chat/files/commits. No cloning a real voice without consent.
- **Hook in frame 1** (<20 words, specific detail, no intro), **beat every 5-10s**, turn at
  50-70%, hard stop/loop/cliffhanger ending, no CTA card. Suite formulas below already fit —
  keep them, tighten hooks to frame 1.
- **Character consistency verbatim** (Ike/Aryan/Veer-Adi/Roblox rig locks; Minecraft cast ids
  and skins fixed per story). Nobody frozen: idle motion on leads, extras, mobs.
- **Captions:** story mode word-by-word pop burned in (master style) by default; the suite's
  separate green-screen/alpha clip only when the user wants to finish in CapCut/AE.
  Pure Montagem edits stay in anime-edit-master; modes never mix.
- **No copyrighted downloads.** No Mojang textures/sounds in any repo or upload — Minecraft
  assets only extracted from the user's own Minecraft Java copy, kept local, never shared.
  Music/SFX: original synthesis, user-supplied, Instagram library, or CC with licence logged
  and download approved first. Reference videos: study formula/numbers only, never copy
  story/characters/shots, never publish reference material.
- **Language:** follow the user (simple short English; Hindi-mix when they use it). The suite's
  English+Indonesian dual-voice default becomes English (+ Hindi only if asked).

## What's in the suite (learned)

Four skills + one engine + 9 agents, all deterministic code-rendered (no AI video generator,
no stock footage):

1. **cartoon-3d-short (newer fork):** 55-70s 2D-characters-in-3D-world shorts in five looks —
   `rail` (newest painted-ink base), `bridge`, `palace` (indoor/night), `court` (PBR, no world
   ink, HDRI light), `diorama` (paper-cutout toy house) — plus Minecraft voxel mode. Adds over
   the standalone clone: one-command project scaffolder with exact pinned dependencies,
   modular bible/references (read only the file for the task), expression/acting/camera/mob
   presets, a gold/anti lessons loop (ship → 7-day performance → ≤3 lesson lines), thumbnail
   storyboard gate before 3D, director plan validation, script gates + frame/FX/QA checks,
   draft-range re-renders, and a review rubric with an 8.5-per-category bar.
   Story formulas: Bridge beat formula; **Formula B "Weird Choice That Was Right"** (mocked
   protagonist, loses first, nature proves them right, end mid-impact, never name the science
   term); **Formula C "How You Invented X" evolution ladder** (primitive act → But/So rungs →
   twist rung → "Congratulations, you have built a ___", loops to the title).
   Facts discipline: every claim needs a source row before voice is made.
2. **captions:** word-synced captions as a separate pure-green MP4 + optional ProRes alpha,
   2-3 words, uppercase, pop-in, yellow key words, locked phrases never split, Shorts
   safe-zone measured and warned (never deliver with a warning), 10s test before full render.
   Useful for CapCut finishing; our burned-in pop captions remain the default.
3. **minecraft-shorts (script-only):** 30-60s scripts, two formulas — "What happens if…?"
   rule-collision test (remove the one condition a mechanic relies on; test in-game before
   finalising; fallback lines if the game disagrees) and Formula C ladder in Minecraft.
   Novelty check before committing; picture lands on the word; overlays numbers/icons only.
4. **minecraft-story:** 2:15 "In this world / In this town" story videos, gate-driven
   (formula → concepts → originality check → cast → storyboard → production waves → VO lock →
   render → package). **Path R (default):** 100% local Remotion+three.js voxel engine, no game
   needed. Path P1: in-game capture (local Fabric server + RCON + Carpet/Scarpet + BBS +
   ReplayMod) — heavy, only if the user explicitly wants real game footage. Originality gate:
   no shared 6-grams, low 4-gram overlap, different premise/twist vs references.
5. **engines/minecraft:** standalone voxel renderer — blocks, mobs with 70+ acting moves,
   fluids, weather, particles, staging gate that checks camera-in-block/floating feet/safe
   zone numerically before any still. Ships **without** Mojang textures by design.
6. **agents/ (9 specialists):** formula-analyst, script-writer, originality-checker,
   storyboard-director, set-builder, visual-director, camera-director, continuity-checker
   (read-only), packager-qa. Ownership discipline: one owner per file/layer, read-only
   contracts after each gate, cross-owner changes via REQUESTS files, ownership audit
   before/after parallel waves. This is the suite's most transferable idea.

## Pipeline (adapted, speed-first)

Target: **first playable draft in 60-120s of machine time** once script+voice exist.

1. **Intake (one line):** which skill/look, real story vs fiction, language, voice source,
   length. For Minecraft: script-only, Path R render, or (rarely) in-game capture.
2. **Script + sources gate:** formula B/C/Bridge/Minecraft as fits; sources logged; originality
   check vs any reference; thumbnail storyboard (one row per phrase, silhouette must read at
   200px) approved before world-building. This gate is what makes the rest fast.
3. **Voice lock early (parallel):** free local voice, word timings from real alignment,
   hand-fixed. Everything downstream keys off word frames — never typed frame numbers.
4. **Scaffold from cached bundle:** copy a pinned, already-installed template project
   (rail/diorama/court or the Minecraft engine); swap story/cast/world data only.
   Dependency pins matter: a nested duplicate postprocessing copy silently kills ink/lens/
   grade; newer postprocessing renders black. Verify the dependency tree before rendering.
   Installs/downloads need user approval; never install into a skill folder.
5. **Parallel waves with ownership:** world/sets ∥ characters/acting ∥ camera ∥ sound cues,
   each owning named files, contracts read-only after gates, continuity check read-only.
   In Muse this maps to parallel subagents with self-contained briefs; in Antigravity it
   maps to its native subagents. One GPU: render only changed ranges, one render at a time.
6. **Gates before render:** script/frame/FX/QA checks, staging gate for Minecraft, contact
   sheet + sound-off review (picture shows the line, on its word; subject whole and centred;
   nothing covering face/key prop). Fix the 3 worst; re-render only that range.
7. **Render:** draft 1080x1920 first, small faststart file to user; 2K/60fps final only if
   wanted (breaks the speed target). Use the suite's guarded final-render path, never a plain
   renderer call for finals (silent loss of post effects). Keep bundle temp on a large drive.
   Probe specs, loudness, frozen/black/pop frame QA.
8. **Deliver + learn:** MP4 + stems + captions (burned-in or green/alpha as chosen) + publish
   notes; log ≤3 lessons from what worked/failed; upload only on user's yes.

### Speed rules (60-120s draft)

- Cached pinned bundle per look (rail, diorama, Minecraft engine) — copy, don't reinstall.
- Parallel waves (above) + batch stills; draft resolution/quality first, polish after approval.
- Presets (expressions/acting/camera) and shared rigs reused verbatim — consistency and speed.
- Lessons-summary first: the suite's silent-failure list (dependency duplication, temp-disk
  blowup, first-frame glitch, z-fighting, camera-in-building) is read before step 1, every time.
- Any download/install/paid API/RCON server step stops for approval — never on the speed path.

## Hack with Hyderabad 4 — why this suite matters there

The user plans to build in **Google Antigravity** at their first hackathon (Hack with
Hyderabad 4) and already has an autonomous-agent pack for it. This suite is a ready-made
Antigravity plugin: skills + 9 subagents load as one unit, slash triggers per skill, and its
gate/ownership/wave pattern is exactly the "agent checks itself, switches roles" behaviour
they want to demo. Practical hackathon use:

- **Demo asset:** a 60s cartoon-3d-short or Minecraft story rendered locally, deterministically,
  with no AI-video credits — strong "agents built this" story, works offline once deps cached.
- **Reusable pattern for whatever problem is set:** intake gate → formula/plan → parallel
  specialist subagents with file ownership → numeric gates → review pass → package. Lift the
  pattern, not just the animation.
- **Prep before the event:** install/cache dependencies and render one test short at home
  (venue Wi-Fi + cold installs are the risk); keep a pre-rendered backup video; know the
  pinned-version traps. Do not rely on ElevenLabs/RCON/Mojang assets at the venue.
- Nothing here needs the user's accounts or keys to demo; keep it that way.

## Safety + skipped (scan 2026-12-16, nothing run)

- Licence: MIT throughout; Minecraft is a Mojang trademark, suite ships no Mojang assets.
- Scripts scanned as text only; **none run, nothing installed.** Findings: one paid-API voice
  helper reading an ElevenLabs key from env/project .env and calling that API (gated above);
  Minecraft Path P1 uses RCON to a **local** server with a local config file (credentials for
  the user's own server — never commit/share; Path R avoids it entirely); subprocess calls to
  ffmpeg/node/python for render/QA; file deletions limited to own temp/compiled/test outputs
  (no recursive destructive commands found); network references are docs/licence links plus
  the ElevenLabs endpoint; a novelty-check suggestion uses yt-dlp search — treat as gated,
  metadata-only, never download copyrighted video. No credential harvesting found.
- **Skipped / not copied into this skill:** all template/engine/agent code, demo GIFs (8.3M),
  presets JSON, and the bundled cartoon-3d-short fork. Reason: size, and copying untrusted
  executable code into the skill tree was withheld pending explicit user approval after an
  execution-risk flag on the clone. Clone stays at
  `~/workspace/tools/antigravity-animation-skills` as reference; before reusing code, read
  that file first, get approval for installs/downloads/paid APIs, copy into a project
  workspace (or the user's Antigravity plugin folder at their direction) — never PATH.
- Remotion licence: free for individuals/small teams; larger companies need a paid licence.

## Overlap map

- vs master-animated-shorts: master governs story/voice/look locks; this suite adds the
  multi-look templates, Minecraft modes, green-screen captions, agent-wave production system.
- vs cartoon-3d-short (standalone): same core skill, this fork is newer/broader; standalone
  clone uniquely has the Polyfork catalog + measured style reports.
- vs Roblox skills: Minecraft voxel ≠ Roblox; do not promise a real Roblox render from this.
  Formula C / what-if structures do transfer to Roblox 2D story scripts.
