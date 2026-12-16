---
name: claude-animated-shorts
description: Claude Animated Shorts — adapted for Megha / this machine (2026-12-16). Fast 55-70s vertical cartoon story shorts, 2D bean-head characters in a colourful painted 3D world (three.js in Remotion, ink outlines, lens blur, gliding camera, synthesized march/SFX), proven template = The Bridge That Fell for a Song. Use for animated/history/science/what-if story short in that bridge/cartoon-3D style, or upgrading a code-drawn story reel. SPEED mode default: template reuse + cached bundle + parallel voice/build, 60-120s creation target. Upstream MIT (mromidev/claude-animated-shorts e3b817b); original in SKILL.original.md. Sibling skills: master-animated-shorts (broader acting/light/audit), claude-shorts-skills (multi-look + Minecraft + captions).
---

# Claude Animated Shorts — Megha edition

Upstream: `mromidev/claude-animated-shorts` @ `e3b817b` (2026-11-01), MIT
(`LICENSE`, © 2026 Mr omi). Full original: `SKILL.original.md`;
`README.upstream.md`; measured research `references/STYLE_BIBLE.md` +
`references/reports/{CONTEXT,characters,depth,grade,lighting,motion,outlines,textures}.md`;
proven code `templates/bridge/` + `templates/audio/` + `templates/scripts/`.
Skipped from clone (still at `~/workspace/tools/claude-animated-shorts/`):
`references/frames/` (38 jpgs, 2.2M) and `references/sheets/` (20 contact
sheets, 16M) — third-party reference-channel frames, style-study only,
never upload/publish/send or copy scripts/characters/shots from them.

## User locks (override upstream where they conflict)

Upstream said: no captions, English only, one steady tone, music +3dB /
SFX -6dB, 2K export, "Opus max verifies". **None of that is our default.**

- **Megha, action-first.** Confirm scope/format in one short line, then build.
  Concrete progress (counts/%), deliver finished piece early, small faststart
  preview first. Upload only on the user's yes, per reel.
- **Real ≠ preview.** Deliver a rendered moving MP4, or say plainly *before*
  sending that it is a preview/storyboard/stills. Never call a preview real,
  never label 2D canvas as 3D/Remotion.
- **Voice clear, human, emotional, well above music.** Music/SFX bed
  15-19 LU under voice, final ≈ -14 LUFS, TP < -1 dBTP. No flat robotic TTS,
  no "one steady tone" — direct emotion per line, natural pauses at turn/closer.
  **Free local voice first: Piper `hi_IN-pratham`** for Hindi (and local Piper
  voices for English). **ZONOS3 crashes with Illegal instruction on this
  machine — do not use/retry it as a default.** Paid voice (ElevenLabs etc.)
  only with explicit user approval for that spend; key via Secure Vault/env,
  never in chat/files; no cloning a real person's voice without consent.
- **Hook in frame 1**, voice starts frame 1-4, hook finished by 2-6s, <20
  words, paradox/absurd fact stated as fact, no intro/logo/"did you know".
  **Dopamine beat every 5-10s**, turn/pivot at 50-70% ("You see," + everyday
  analogy), ironic payoff, hard stop on last word (final word ≤1.2s from end),
  no CTA end card. Series = loop/cliffhanger (Part 2); standalone = quotable closer.
- **Captions (story mode):** word-by-word pop, exciting, never boring —
  white bold, thick black stroke, centred ~60% down, swap on word onset,
  key word coloured. (Upstream no-caption rule is dropped; omit only if user asks.)
- **Language:** user's choice — simple English / Hindi / Hinglish. Never force English-only.
- **Character consistency verbatim** in every clip/shot. Locked examples:
  Ike Dragon (messy dark hair, sleek black high-collared jacket over dark shirt,
  left eye flares golden, shadow dragon of black smoke/dark purple energy);
  Aryan (18, messy black hair, black sunglasses, maroon check shirt over white
  tee, dark jeans, confident backbencher); Veer/Adi + glowing golden kite.
  New story = one hero marker (hat/colour/scar) fixed in a character card, reused exactly.
- **Modes never mix:** story-voice shorts (this skill) ≠ pure Montagem beat
  edits (anime-edit-master). No trending song needed here; dialogue first,
  low original underscore underneath.
- **No copyrighted downloads** — music, reference footage/frames, textures,
  fonts, Kenney-or-other kits beyond their licence. User-supplied files,
  Instagram library, CC/licensed, or original synthesis only. Reference
  reels: study numbers/style only, new story + new characters.

## SPEED priority (60-120s creation target)

The upstream quality loop (4 verifier rounds, 2K at ~4fps ≈ 10min for 67s,
~40s bundle per still batch, 60-110GB of bundle temp) is **not** our default.
Speed comes from reuse, not from skipping voice/QA basics:

1. **Template reuse, never from zero.** Copy `templates/bridge/` into a
   pre-scaffolded Remotion project (`src/videos/<name>/`, register composition
   next to the existing one); change only `story.ts` (shots/cameras), cast
   roles/colours, set layout in `build.ts`, and script/voice. Keep final look
   values (below) untouched unless the shot is broken.
2. **Cached bundle / warm project.** Keep ONE warm project with `node_modules`
   installed and bundle cached; reuse it across shorts. Set
   `REMOTION_TMP` to a roomy workspace tmp folder (bundles copy `public/`,
   ~1.3GB upstream, and are never auto-deleted — clean only our own
   `remotion-webpack-bundle-*` when nothing is rendering; ask before sweeping
   shared temp). No `npm install` in the skill folder; installs only with
   user approval, in a project copy. First-ever install/bundle is setup time,
   say so — the 60-120s target is for a warm template-swap short.
3. **Parallel voice + build.** Lock script → start Piper voice + word timings
   (`words.json`) in background *while* writing `story.ts`/cast/set from the
   script's beat table; start synthesized SFX/music event table from the same
   beats. Join on `words.json`; hand-fix timings once. Everything timed to words.
4. **1080x1920, 30fps default** (not upstream 2K `--scale 1.3333`). 2K only
   if user asks / final archive, and warn it is minutes, not seconds.
   Stills at 0.5 scale, only hero + turn + payoff frames (3-6), side-by-side
   vs reports' numbers — one fix round max in speed mode, fix 3 worst only.
5. **Render once, in background**, h264 crf 16-17, mux voice mix
   (`-map 0:v:0 -map 1:a:0`, Remotion writes a silent track), probe +
   loudness + 3 sampled frames, send small faststart preview, keep master.
   If render will exceed the target, say the real ETA/progress — never fake
   "done", never ship stills as the reel.

## Pipeline (condensed; numbers in SKILL.original.md)

1. **Topic + facts:** one surprising true/visual story, physical cause→effect,
   everyday analogy. Facts + sources at top of `SCRIPT.md`. What-if/legend =
   frame as imagined, honesty note; never present legend as documented history.
2. **Script** 55-70s, ~3.5-4.1 words/s, sentences ~13 words, plain spoken:
   hook (absurd fact) → setting (year/place/pride, present tense, numbers) →
   escalation 3-6 beats (mock/doubt, short dialogue, 1-2 exaggeration jokes) →
   mystery "Wait…?" → pivot "You see," + analogy → consequence/rule →
   callback/ironic payoff. Never narrate what the viewer already sees.
   Template: `templates/SCRIPT_example.md` (bridge script — structure only, don't reuse its story).
3. **Voice + `words.json`** (see locks; parallel with step 4). Transcribe-back
   check word-for-word; trim silences by audio level; re-check after any trim.
4. **Shot plan `story.ts`:** `SHOTS` (id, a/b frames, light day/golden, crowd,
   `tau`), `XFADE` at place/time changes, `FLASH_AT` after hook, `CAMS`
   `{f,dur?,cut?,s:f=>{pos,look,fov,roll}}`, `KICKS` impact flip-shakes,
   `DOF/dofAt`, `FOREGROUND` near props (~1/3 of shots). Every visual reaction
   lands 0-3 frames *before* its word. Hard cuts only on big jumps; else
   smootherstep glides 18-40f, every hold creeps (push-in 0.15-0.35%/f, 0.6%/f
   on punch words; no static hold ≥4f), rolls 4-5°, no hand-held float.
5. **World:** `lights.ts` (LIGHTS + sky/fog palette per light, sun frozen per
   shot, camera-relative), `shade.ts` two-tone + `untone()`, `build.ts` town/
   houses/props recoloured + sight-line culling (cameras end up inside houses),
   `paint.ts` HD Canvas2D painted textures, seams as dark tints, `world.ts`
   sky shader, fog = horizon colour, per-frame posing. Set density/lighting
   from the start, hero shot first.
6. **Characters:** `toon.ts` Canvas2D Pen API, 600x1000 design canvas, soles
   y=975, bean heads (h/w ~0.94, narrower chin), stick limbs ~0.055 head-width,
   plum ink `#241726` heavier bottom/shadow side, 14 expressions, ~3.5
   head-heights, legs 1.4 HH, walk bob 3-7%, lean 1-7°, planted 0.8m stride,
   blinks 0.5-2.3s/4f, no blush/eye highlights. `cast.ts` camera-facing
   billboards/crowds/fx cards on `NOINK` layer (world ink never outlines cards),
   `cardshade.ts` cards lit by scene light, no emissive, tight contact shadow
   + sun-direction tail, golden rim inner-only (never offset outer copy).
7. **Post** (`Bridge.tsx`): ink → lens pre → lens main → bloom (thr 1.0,
   int .5, 6 levels, radius .6) → NEUTRAL tonemap → grade, MSAA 4. Ink own
   pass before blur or DOF overwrites it. Pixel params scale with height/1920.
   Grain OFF (reference has none; quadruples file size).
8. **Sound** (`templates/audio/`: timeline/sfx_gen/sfx/music/instruments/dsp/
   mix.py + `cues.md`): event table → synthesized SFX + original march-style
   score, ducked under voice (our levels, see locks). Lock picture time
   constants before sound; timing change = re-run sound. Output 48kHz mix +
   stems. Synthesized/original or CC0-recorded only — no downloaded tracks.
9. **Look check (speed version):** `templates/scripts/bridge-stills.mjs`
   hero/turn/payoff stills, `sbs_sheet.py` vs numbers in reports (not vs
   copied frames for content), Megha self-verdict per area /10 + numbered
   fixes with frame numbers. Full look-match loop (sandbox per owner
   cam/world/mat/char/post, `bridge_merge.py`, verifier rounds) only when
   user asks "make it look exactly like X" — it is hours, say so first.
10. **Final + QA:** render (above), `templates/scripts/short_qa.py` every-frame
    black/white/frozen/pop + loudness + sheets; fix flags; ffprobe
    1080x1920/30/duration; deliver MP4 + script/beat table + honesty note.

## Final look values (bridge, after 4 upstream verifier rounds — start here)

- Light day: az75/el48, lit [1.58,1.5,1.33], shade [.30,.29,.36], lift
  [.05,.06,.11] cool only in shade, sky #3e7fd2→#b8d0ec, fog=horizon 25→300m,
  uSat 1.08. Golden: az6/el7 backlit, key #FFB36B×1.5, violet-blue shade
  (facade ≈#444380), sky #ffc47c→#8a6f8a, peach fog past 50m, sun disc #ffcf9e+bloom.
  Shadows violet/blue, never brown/grey-black. Never lemon, never lavender lit faces.
- Albedos muted brick/cream/ochre/terracotta, plinth/cornice/sills/hoods/step/
  chimney, heights 7/8.4/9.8m; stone saturation -35%; ochre deck, near-black seams.
- Ink #030303, 5.1px near (6m) → 3.3px far (90m) @1080x1920, creases ×0.8 from
  35°, depth jumps from 1%, fog tint 0.3 far only. Character ink plum, separate.
- Lens DOF cInf @1080: hook/CU 15-16, CU 12-14, MS 10-12, park 7, golden sway
  5, wides/aerials 0. Focus on front-row eyes. DOF ~1/3 of screen time.
- Colour: day luma ~.57, p5 ~.23 (no crushed blacks), chroma C* p90 ~55,
  saturation 0.38-0.65. Lighting changes with beats (noon→sunset→night-blue).

## Readability traps (check every prop/shot)

One-rope swing reads as hanging (two ropes + wide plank + A-frame, legs clear
arc) · props <2m from lens = cut-off blobs, re-check after camera moves ·
edge-cut foreground bush = "green ball", recognisable or gone · flag colours
carry countries, use period-correct · painted signs need unlit material or
side sun greys them · rails at chest height cross torsos, lens ~2.5m crosses
legs · flat holds read as freezes in QA, creeping push-in always.

## Machine / safety (verified 2026-12-16, scripts grep-scanned, none run)

Node v24.22.1, Python 3.12.3, ffmpeg 8.1.2 on this machine. Needs Remotion +
`@remotion/three` in the *project* (not installed by this integration;
Remotion licence: free for individuals/small teams under their terms, paid
above their threshold — check before commercial scale-up). Safety scan:
**no network code, no API keys/credentials, no paid APIs, no destructive
commands** in templates; only `process.env.REMOTION_TMP/BRIDGE_ENTRY` reads
and `subprocess` calls to ffmpeg (`mix.py`, `short_qa.py`). Kenney CC0 props
referenced by upstream build must be licence-checked/local if used — do not
download asset packs without approval. Read any script before running it;
installs/paid APIs need user approval. Nothing uploaded.

## vs master-animated-shorts

Overlap: same story formula, voice-first, hook/beat, Remotion+three.js,
bean/flat characters in lit 3D, audit/QA, user locks. Unique here: the
*proven bridge template code itself* (ink/lens/grade/post values, painted
town, synthesized march+SFX pipeline) and measured reports from 20 reference
shorts — i.e. a ready-to-copy look. Master is broader/deeper on acting,
light-kit, nature, audit gate, story types A-E and 2D-canvas fallback.
Use this skill for fast bridge-look template swaps; master for new looks,
acting/light upgrades, or non-Remotion 2D rigs.
