---
name: master-animated-shorts
description: Master Animated Shorts — adapted for this machine (2026-12-16). Write, direct and BUILD vertical animated shorts (40-65s, up to 3min) in code: flat-paint characters with shaped heads/noodle limbs in lit 3D worlds (Remotion + three.js), or the same story/acting/light rules on our 2D canvas rigs (Roblox 2D, anime story reels). Use for animated short, explainer/what-if short, hook/beat sheet/shot list, or upgrading any code-drawn story reel. Original pack: SKILL.original.md + references/ (user-supplied, personal licence — never resell/share/publish the pack).
---

# Master Animated Shorts — Muse edition

Source: user's Drive pack "Upgrade Claude Animation" (guide PDF + zip, integrated 2026-12-16).
Full original rules: `SKILL.original.md` (715 lines). This file is the operating version:
original method + this user's locks. Where they conflict, user locks win.

## User locks (override the pack)

- **Real means real.** Deliver a rendered moving MP4, or say plainly before sending that it
  is a preview/storyboard. Never call a preview real.
- **Voice first, clear, human, emotional, well above music** (music/effects 15-19 LU under
  voice, final ≈ -14 LUFS, TP < -1 dBTP). No flat robotic TTS. Free local voice first
  (Piper / ZONOS3 Hindi skill); ElevenLabs adapter in references is PAID — only with user's
  explicit approval, key via Secure Vault/env, never in chat/files. No cloning a real
  person's voice without consent.
- **Hook in frame 1**, finished by 2-6s, <20 words, one strangely specific detail, no
  answer, no intro/"did you know". Dopamine beat every 5-10s. Turn at 50-70%. Hard stop,
  last line <15 words, final word ≤1.2s from end, no CTA end card. Loop/cliffhanger ending
  for series (Part 2), quotable closer for standalone.
- **Character consistency verbatim** across every clip (locked descriptions: Ike, Aryan,
  Veer/Adi, Roblox rig). One hero marker (hat/colour) fixed per story.
- **Modes never mix:** story-voice reels (this skill) ≠ pure Montagem beat edits
  (anime-edit-master). Captions: story mode = one word at a time, ~66px at 1920 tall,
  white, thick black stroke, centred ~60% down, swap on word onset, clear 0.35s after end.
  (Roblox 2D keeps its 1-3 word Lilita style.)
- **No copyrighted downloads** (music, reference footage, textures, fonts). User-supplied
  files, Instagram library, CC/licensed, or original synthesis only. Reference reels:
  study numbers/style only, never copy story/characters/frames.
- Confirm scope/format in one short line before generating; deliver finished pieces early,
  small faststart preview first; concrete progress counts; upload only on user's yes.

## The method (condensed from original)

**Core:** a strange object/rule looks stupid; something hidden makes it brilliant or
terrible; viewer stays to find out. Simple characters, expensive worlds, camera never stops.

**Story types** (beat tables + word counts in SKILL.original.md §3):
A Ridiculed Genius 60-65s · B Inside the System 45-60s ("you", present) ·
C Weird Recipe 35-40s · D Escalating Trickster 60-100s · E Build Chain
(`references/templates/build-chain-template.md`: simple act → "But" problem → "So you"
fix with one hard number → "That's the ___." → fixes feed each other → back to act).
Real-mechanism stories pass the topic check (§1: hidden mechanism, showable object,
looks wrong, one jargon-free sentence, verifiable — 4 of 6). What-if stories: frame as
imagined, keep real facts correct, honesty note lists inventions. Never present legend
as documented history.
Script voice: 11-17 words/sentence avg, none >26; turns start But/Then/So/Now/You see;
concrete numbers/materials; dry understatement; one nickname that returns. Never
"did you know / in this video / let's dive in / fascinating", no like/follow asks.

**Voice direction:** one narrator, 200-230 wpm, wide expressive pitch, almost no pauses
(short beat at turn + before closer). Direct every line's emotion (tags or per-line
splits). After generating: transcribe and match script word-for-word; trim silences by
audio level (alignment can sit 100-200ms late and clip consonants); re-transcribe after
every trim/speed change. Drive captions/camera/sound from final word timings. Keep clean
voice + stems so a phrase can be cut later without re-recording.

**Locked look:** flat-paint characters (head 35-46% of height, bean/square/egg never a
circle, #FCF9F4, lilac side shade away from key light; narrow body no neck; long thin
legs; curved noodle limbs; mitten hands; near-black #160C0E outline heavier at bottom;
paint at 2x) in real lit 3D sets. Face kit: tapered-brow + half-oval default eye, leaf
mouth; one strong face per phrase, changed on one frame on its word, held 8-30 frames,
head tilt; mouths move only on heard sounds. Full rules: `references/acting/ACTING.md`.

**Locked light** (`references/light-kit/LIGHT.md` + `lightkit.tsx`, read before any
Scene.tsx): plan light first — every shot one visible source (bulb/sign/window/fire/sun)
doing five jobs: glow, light character, rim, shadow, floor reflection. Whole character
takes light ink included; rim = crescent of light colour outside outline (~9px, thick
toward light, none under high sun); shadows violet never grey/black (fill blue-violet,
shadow ≈0.4 of lit, darkest 5% ≈30, saturation ≥20); bloom on unclipped frame before
tonemapping, faces just under glow threshold; real floor/metal reflections; characters
cast real shadows (invisible alphaTest twin) + violet contact pool #1A0E38; contact discs
under every grounded prop; DOF always on (aperture per camera key: dialogue 12-18,
medium 10-12, wide 8-10).

**Locked motion** (`references/acting/LOOK_MOTION.md`, `lookmotion.ts`): hold-accent-drift-
hold. Dead still between actions (breathing ≤1px + blinks; camera carries energy, never
jiggle). Action = slow wind-up 6-12f at 1/4-1/6 speed → fast move 3-7f → hold. No
overshoot/wobble (critically damped). Face reacts first, body ~12f later, never resizes.
Walks: legs 15-20°, feet planted, head bob <0.03 head heights; runs step/4f. Lean into
work 20-60° and hold, hands stay on prop. Check stillness with
`references/acting/track_head.py` (<0.016 head-diameters/frame between accents).

**Sets/physics:** real references per shot before modelling (2-4, logged URLs + details
in brief); many-part geometry, photo/procedural texture + bump, no primitive stand-ins,
no empty sets; five dressing layers, scatter 2-5k in a wide, moving air; nature kit
(`references/nature/NATURE.md`: sky gradient, grass, trees by environment); every prop
held at computed mitten or resting with contact shadow, nothing floats or passes
through; effects finish their arc, damage stays. Explanations inside the world
(cutaway/x-ray/in-world signs), never infographic overlays. Every spoken claim visible
when said.

**Camera:** always moving, new visual idea every 2-4s; open wide, swoop ~0.5s, slow push,
punch-in on shock; replace cuts with fly-through / foreground wipe / shape-match /
ghost dissolve / screen dive / follow; low wide lens 64-72° vFOV, camera 0.5-1.3m;
moves tied to spoken words not fixed times; hold proof until word ends +0.3s.

**Audit gate (before every render):** `references/audit/` — picture-based depth audit
every frame (`tools/audit.mjs`), overlay flags (`audit_overlay.py`, red=buried,
cyan=touching), fix in pose/path/prop/camera, re-audit to 0 flags; plus
`overlap_check.ts` (feet/floor) and `cam_check.ts` (camera never enters set). Numeric
check alone passed a film with 38 clips — picture audit is the check that counts.
Still-review every shot (start/middle/end) after each fix round; log in brief.

## Building on this machine

- Stack verified 2026-12-16: Node v24.22.1, npm 10.9.4, ffmpeg 8.1.2, Python 3.12.3.
  Example deps (`references/source/package.json`): Remotion 4.0.541, @remotion/three,
  @react-three/fiber 9.3, three 0.180, React 19. **Remotion licence:** free for
  individuals/small teams under their terms; companies above their threshold need a
  paid licence — check before commercial scale-up. `npm install` in a COPY of
  `references/source/` (never in the skill folder), only with user approval for installs.
- Start a film: copy `references/source/` (worked 14s example "The Lighthouse in
  Pyjamas") → replace story/cast/cues/world per its README; or `references/camo-tree/`
  for DOF/POV/nature/effects patterns. Choreograph in code: `cues.ts` (word anchors,
  cuts, camera keys, palettes), `cast.ts` (positions/faces), `story.tsx` (props in
  hands). Everything a function of t; no carried state, no Math.random.
- Brief first: copy `references/templates/PRODUCTION_TEMPLATE_v4.md` → PRODUCTION_BRIEF.md,
  fill before building, tick through still rounds, ship with notes. Sets from
  `references/templates/realistic-environments-template.md`.
- Render: background, versioned `<Title>_<voice>_v<N>.mp4`, h264 crf17, AAC 256k,
  `--gl=angle`; probe specs, measure loudness (ebur128), sample frames vs narration.
  Small faststart preview to user first; masters kept, earlier versions untouched.
- 2D fallback (no Remotion install / faster): same story/acting/light/motion/caption
  rules on our HTML-canvas rig (Roblox 2D method) — flat sets get one visible light
  source, rim crescent, violet shadows, contact pools, DOF faked by foreground blur.
  Say which engine was used; never label 2D canvas as 3D/Remotion.
- Safety: pack scripts scanned 2026-12-16 — only network code is the optional ElevenLabs
  adapter (`references/camo-tree/tools/gen_take|list_history|fetch_history.mjs`, reads
  key from project .env, paid). Python tools shell out to ffmpeg only; audit cleans its
  own tmp dir. No credential harvesting, no destructive commands. Still: read any script
  before running it; installs/paid APIs need user approval.

## Identity (brand.json)

Defaults set from user context in `brand.json` beside this file: channel
@dragon.studios.india, no fixed host (cast per story; locked characters per project),
voice free-local first, 1080x1920 30fps, projects under ~/workspace/your_files/.
Edit brand.json to change; never store keys in it.

## Deliver + checklist

Deliver: topic check, 3 hooks + pick, 3 titles, script table (time/beat/line), directed
voice text, character cards, world bible + set/effect sheets, shot list (time, narration,
visible light, camera start→end, transition, expression, gag/sign, caption risk, sound),
sound cues tied to words, honesty note, filled production brief. Final checklist:
SKILL.original.md §13 — report pass/fail per item, fix failures before finishing, state
plainly what couldn't be verified (voice sound, motion feel).
