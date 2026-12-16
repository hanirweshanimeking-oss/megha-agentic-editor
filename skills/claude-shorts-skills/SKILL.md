---
name: claude-shorts-skills
description: Claude Shorts Skills — adapted for Megha / this machine (2026-12-16). Four vertical-short systems in one pack - cartoon-3d-short (55-70s 2D characters in 3D world, painted/PBR/diorama/Minecraft-voxel looks, director plan, acting/camera presets, gold loop), captions (word-synced green-screen/alpha, Shorts safe-zone), minecraft-shorts (What-if / evolution-ladder / Stop-X scripts), minecraft-story (2:15 In-this-town voxel story rendered in Remotion, storyboard gate, parallel section keying, numeric staging gate) + engines/minecraft voxel renderer (70+ acts, no textures shipped). Use for any of those, multi-look animated shorts, caption clips, or Minecraft/Roblox-style voxel story reels. SPEED mode default 60-120s creation via template reuse/cached bundle/parallel voice+render. Upstream MIT (fahniazz/claude-shorts-skills e744eb1); originals in skills/*/SKILL.md. Siblings - master-animated-shorts, claude-animated-shorts (bridge origin).
---

# Claude Shorts Skills — Megha edition

Upstream: `fahniazz/claude-shorts-skills` @ `e744eb1` (2026-12-16), MIT
(`LICENSE`, © 2026 Fahni; `skills/cartoon-3d-short/LICENSE` keeps Mr omi's
MIT — that skill is the extended descendant of `claude-animated-shorts`).
Copied: `README.upstream.md`, `CLAUDE.upstream.md`, all of `skills/`
(cartoon-3d-short, captions, minecraft-shorts, minecraft-story incl. legacy)
and `engines/minecraft/`, plus `docs/mcbot-setup.md` — text/code only.
Skipped (still in clone `~/workspace/tools/claude-shorts-skills/`):
`docs/demo/*.gif` (8 demo gifs, ~19M), gold/demo jpgs (4 files, ~1.6M),
`README.id.md` (Indonesian duplicate), `.github/`, `.claude/commands/`,
conduct/contributing files. No Minecraft textures/sounds/fonts are in the
repo, by design (see Minecraft rules).

## User locks (override upstream where they conflict)

Upstream defaults dropped/replaced: no burned captions, English+Indonesian
dual VO, ElevenLabs default voice, vidIQ credits, Gemini-browser fact-check,
RCON bot recording, 2K/2K-60fps finals, multi-round Opus review, gold-loop
as a mandatory step. Our defaults:

- **Megha, action-first.** One short scope/format line, then build; concrete
  progress counts/%; finished piece early, small faststart preview first;
  upload only on user's yes per reel. Story/characters/voice always our own;
  references = measure the look/formula, never copy content/frames/shots.
- **Real ≠ preview.** Rendered moving MP4 or say plainly before sending it
  is preview/storyboard/board. Never label 2D/Roblox-style canvas as real
  Minecraft/Roblox/3D, and never call a storyboard gate the finished reel.
- **Voice clear, human, emotional, well above music** (bed 15-19 LU under,
  ≈-14 LUFS, TP<-1). **Free local first: Piper `hi_IN-pratham`** (Hindi) /
  local Piper (English). **ZONOS3 crashes Illegal instruction here — not a
  default, don't retry it.** ElevenLabs (`templates/scripts/eleven_voice.py`,
  request→approve→generate gate, per-beat cache) is **paid: explicit user
  approval per spend**, key via Secure Vault/env only, never chat/files,
  and never upstream's default voice id — user's chosen voice or none.
  No voice cloning without consent.
- **Hook frame 1** (voice frame 1-4, <20 words, paradox/rule stated as fact),
  **beat every 5-10s**, turn 50-70%, hard stop on last word, no CTA card;
  series loop/cliffhanger, standalone quotable closer.
- **Captions burned-in by default** for our reels: word-by-word pop, white
  bold, thick black stroke, ~60% down, key word coloured, Shorts-safe zone
  (top 8% / right 16% / bottom 25% / left 4%). The upstream separate
  green-screen/alpha caption clip (below) only when user asks for an
  editable/AE caption layer.
- **Language user's choice** (English/Hindi/Hinglish). No mandatory dual-language
  VO; if two languages are asked, one picture edit, second VO fitted to same
  beats, ≤~1.3× syllables/beat, no words baked into picture except numbers/icons.
- **Character consistency verbatim** every shot (Ike: messy dark hair, black
  high-collared jacket, golden left eye, shadow dragon; Aryan: 18, messy black
  hair, black sunglasses, maroon check shirt/white tee, dark jeans; Veer/Adi +
  golden kite; Minecraft/Roblox rig = same skin/colours/marker every section).
  Nobody frozen — idle/blink/breathe on leads *and* extras, inside safe zone.
- **Modes never mix:** story-voice ≠ pure Montagem beat edit. Minecraft-story
  ≠ minecraft-shorts script-only ≠ in-game recording (pick one, say which).
- **No copyrighted downloads:** music/SFX/textures/fonts/footage. Original
  synthesis, CC0/licensed recorded SFX, user-supplied files, Instagram library.
  **Minecraft textures/sounds/font only extracted from the user's own legally
  owned Minecraft Java jar, kept local, never committed/shared/redistributed**
  (`engines/minecraft/tools/mc_extract.py`, read-only on inputs). No jar =
  stop that path, offer original voxel/blocky look instead — do not download
  textures or a jar. Same for Roblox assets/accounts.

## SPEED priority (60-120s creation target)

Upstream full process (director loop, hero-prop 6-angle sheet, 8.5/10 review
rounds, storyboard+draft gates, 2K renders, gold loop) is quality mode, not
default. Speed mode:

1. **Template reuse:** cartoon = `skills/cartoon-3d-short/templates/rail/`
   default (newest base; bridge=river/1831, palace=intrigue/night,
   court=PBR, diorama=paper-cutout house style — only when that look is asked).
   Minecraft = copy `engines/minecraft/demo/build_demo.py` pattern / reuse a
   staged set + `direction.json` skeleton. Change story/cast/words, keep
   look/presets/gates. Presets (`presets/acting|camera|mob_presets.json`,
   `expressions/*.json`) named in plans instead of inventing motion.
2. **Cached bundle / warm project:** one warm Remotion project, `node_modules`
   + bundle cached, `REMOTION_TMP` on roomy workspace tmp (bundle copies are
   ~300MB-1.3GB and never auto-deleted; clean only our own bundle folders when
   idle). Pinned versions matter: engine `package.json` (Remotion 4.0.540,
   three 0.170, `@react-three/postprocessing` 3.0.4 + `n8ao` 1.10.3 override —
   newer post renders black). No installs in skill folder; `npm install`
   only in a project copy with user approval. First install/texture-extract
   is setup, say so; 60-120s is warm template-swap creation.
3. **Parallel voice + build:** script lock → Piper voice+`words.json` in
   background while director/shot plan, set staging and SFX cue table are
   written from beat table; Minecraft keying parallel **per section**
   (camera+figures are one decision, never split by discipline), sound plan
   in parallel with keying. Join on word timings; reactions 0-3f before word.
4. **1080x1920 30fps default.** 2K / 2K-60fps only on request with time warning.
   Stills: hero/turn/payoff + contact sheet at 0.4-0.5 scale, phone test
   (360px), sound-off test; one fix round, 3 worst fixes, re-render only
   that range/chunk (shot-aligned chunks for finals).
5. **Gates that stay even in speed mode:** script gates (below), numeric
   staging gate (`mccheck` mcq/gate: camera-in-block, floating feet, clipping,
   head-cut, safe-zone, SEE/SEE_SMALL/COUNT) before stills, pre-render QA
   (`short_qa.py` black/white/frozen/pop + loudness), ffprobe. Gates that
   become optional in speed mode: storyboard user-gate, draft user-gate,
   gold-loop registration — do them when user wants control/learning, or for
   a new series' first episode; always stop for paid spend, missing engine/
   textures, story-beat deletion, or overwriting user files.
6. Honest ETA/progress if render exceeds target; never ship board/stills as reel.

## 1) cartoon-3d-short (`skills/cartoon-3d-short/`)

Read first (cheap): `references/lessons-summary.md`, `gold/LESSONS.md` (≤60
lines) + `gold/ref_cards/ink-painted.json` — start from gold params, never zero.
Modular refs, read only the task's file: `bible/{style,characters,environment,
camera}.md`, `bible/modes/{painted,pbr,minecraft}.md`,
`references/{WORKFLOW,STORYTELLING,DIRECTOR,AUDIO,RENDERING,QUALITY_ASSURANCE,
motion-camera,lessons,formula-weird-choice,formula-evolution-ladder}.md`,
measured `references/reports/*.md` (same 7 reports as bridge origin + acting/
look gap). Templates rail/bridge/palace/court/diorama + `templates/audio/`
+ `templates/scripts/` (stills, QA, captions, words, render_draft/final,
eleven_voice gated, gold_check).

Pipeline: topic+facts (`sources.md`, user-checkable claims) → script
`SCRIPT.md` → director plan (`references/DIRECTOR.md`: script→validated
animation plan, `review.md` per-word picture plan, `gap-report.json` missing
actions; ≤3 lean drafts) → `story.ts` shot plan → world (density+light from
start, hero shot ≥6/10 first, hero prop = real 3D build) → characters
(pose library, `hit()` never `smooth()` for body changes, spring rig
overlap/planted feet/weight-shift/eyes-first, face v3.3 33 emotes, acting
line thought→eyes→action on stressed word→hold) → post (ink→lens→bloom→
NEUTRAL→grade; PBR/diorama variants in bible) → sound (lock picture times
first, SFX peak on contact frame, music resolves final frame, recorded CC0
SFX or original synthesis, sound-off test) → look checks (contact sheet,
phone, side-by-side, WHERE/PROBLEM/CHANGE/KEEP fixes in frames) →
pre-render QA gate → `render_final.mjs` (never plain `npx remotion render`
in quality mode) → ffprobe, title-named final, `dump_shots`/`export_extras`
(srt/edl/stems) if asked.

Formulas: **Bridge** (absurd fact→setting→escalation→snap→Luckily/Unluckily→
"You see," analogy→rule→callback), **B Weird Choice That Was Right**
(mocked→proven right), **C How You Invented X** (evolution ladder, each rung
a true mechanism, "Congratulations, you have built a ___"), **Stop-X**
defense cascade (each fix causes next problem, threat ends up helping).
Colour script set in shot plan, not as late grade. Review threshold 8.5/cat
in quality mode; speed mode = gates + 3-worst fix (above).

Gold loop (learning, optional): after upload register slug/url/date; +7 days
ingest **free YouTube Studio CSV** (vidIQ = paid credits, approval only);
gold = top-20% views or art ≥9 → ≤3 lines `gold/LESSONS.md`
`[aspect] rule -> proof (slug, frame, metric)`, poor → 1 line `gold/ANTI.md`.
Anti-template: hook/closing frame + situation/outcome must differ from last
3 of same format (`SERIES_LOG.md` for Minecraft; same habit for cartoon).

## 2) captions (`skills/captions/SKILL.md`, script in cartoon templates)

Separate clip only on request: pure green #00FF00 (+ optional ProRes 4444
alpha), same size/fps/frame-count as film, for AE/Keylight. Look: centred,
capitals' middle at 71.5% height, white UPPERCASE Arial Black 3.2% height,
black outline + hard solid drop shadow (blurred shadow keys to fringe),
punctuation kept, 2-3 words max, never cross sentence/pause, never end on
glue word, never split a name, appear on first word's frame, 5f pop
0.85→1.06→1, leave 0.25s after pause. Safe-zone measured every caption —
never deliver with a WARNING; split `--max-width 0.68`, shrink long words.
Steps: `words_from_voice.py` (faster-whisper aligned to script spelling;
model download = install/network, approval + cache note) → 10s test span →
preview frames with safe-zone boxes + full-res fringe crop → user OK →
full length, exact frame count (`ffprobe -count_packets`). Knobs `--y/--size/
--gap/--hold/--key-color FFD21F/--keep "phrase"/--alpha` in original.
Our burned-in default reuses its timing/splitting/safe-zone logic at ~60% height.

## 3) minecraft-shorts (`skills/minecraft-shorts/`) — scripts

Formulas: **What-if** rule-collision (~4.0 w/s, 115-130w/30-40s, cuts <1s
first 3s then per line), **Ladder/Formula C** (~3.2 w/s, 4-7 rungs,
failure+build shot per rung), **Stop-X** (~4.1 w/s, cut every clause ~1.9s).
Refs `formula-{what-if,ladder,stop-x}.md`, `critic.md`, `camera-ingame.md`,
`mode-ingame.md`; agents `mc-idea-scout`, `mc-script-critic` (read as role
prompts here — do not install into `~/.claude/agents/`); scripts
`syllables.py`, `gold_check.py`.
Workflow: idea scout (novelty + gate, ranked) → user picks → fact-check every
game claim with edition+version in `FACTS.md` (verify against Minecraft Wiki/
own test; upstream Gemini-browser step is optional, never sole source; unseen
result = [T] test line + fallback line, never final) → `SCRIPT.md` from
`templates/SCRIPT.md` → critic rubric, fix ≤3 rounds → syllable/length check.
Script-only default = one SCRIPT.md (narration, beat table, test table with
fallbacks, footage prep); voice/captions/render only if asked — for our user,
offer the rendered voxel path (below) in one line, don't assume script-only.
No slop: every line new mechanic/number/result; picture lands on its word;
one growing set, literal picture per word. **In-game mode** (bot + Fabric
server + ServerReplay/Flashback, RCON, `docs/mcbot-setup.md`) is a separate
toolkit not in repo: only with explicit approval, user's own account/server,
credentials never in chat, one RCON command in flight — never default.

## 4) minecraft-story (`skills/minecraft-story/`) + `engines/minecraft/`

"In this world / In this town" fictional voxel story, ~2:15 (duration = VO),
rendered fully in Remotion+three.js, no game running (path R, default).
Director = main session; subagents execute only. Docs largely Indonesian —
translate rules, don't copy language into scripts. Read `RULES.md` (hard
limits + SCRIPT format), `CINEMATOGRAPHY.md` before shotlist/storyboard,
`ENGINE_API.md`, `VOICE.md` (script voice: borrow delivery, never topic/
payoff/punchlines; max one AI-trick each; YouTube policy note re-check live),
agents in `agents/` as role prompts (script-writer, formula-analyst,
mc-builder world/fx, mc-keyer per section, sound-designer, packager-qa) —
**do not run `scripts/install.mjs`** (writes `~/.claude/agents/` + hooks;
Muse subagents need no install). `legacy/` = old P1 in-game RCON/ReplayMod
path + ownership hook: reference only, gated like in-game mode above.

Stages: **R0 engine check** (`src/minecraft/`, `scripts/mccheck|mcshort`,
textures from own jar, `remotion.config.ts` angle; missing jar/engine = stop
+ explain, offer original voxel look) → **S0 intake** (script locked as-is if
user gave it — verbatim, no formula/originality rewrite; skins per character;
VO source) + `STATE.md` (≤40 lines, updated at every gate/keyer report:
gate mode, locked files, decisions, open items, cost) → **S1 script** →
**S2 cast+VO lock** (`CAST.md`, `check_skin.mjs`, `words.json` from real
alignment not even division, frame=round(s*30), `TIMING.md`) → **S3 shotlist**
(one shared world W0, zones/anchors/stages, shots contiguous from frame 0,
`@word(f)` cues, build EXISTS/REUSE/BUILD; `check_shotlist.py` 0 FAIL) →
**S4 world+FX** (`new_project.py`, builder world/fx, `catalog.py`,
`mccheck/sets.py` 0 FAIL; FX backlog only when asked) → **S5 storyboard**
(3-6 sequences, camera arc hook→twist→close, per-shot card
purpose/subject/frame/camera/staging/look/join/sound, blocking in
`autokey.json`, board stills a/m-event/z, feasibility: every Subject =
`compose.see` entry, mid-shot events in `raw`+`see`, gate 0 FAIL incl.
SEE_SMALL/COUNT or change the card now; self-judge sound-off readability,
adjacent-shot sameness, phone readability, geography before close-up, twist
= strongest image) → **S6 keying ∥ sound plan** (parallel per section,
storyboard locked; `mcsound/cues.py --check` cue table tied to @word/events,
0 FAIL before building SFX) → **S7 draft** (key stills vs cards, not just
gate PASS; draft gate in quality mode) → **S8 final+package**
(`render_final.mjs --dry` first, chunked final, stems, captions, publish pack).

Engine (`engines/minecraft/`, Node ≥24, Python+Pillow/numpy, GPU strongly
recommended, ANGLE ~20× software GL; Linux untested upstream — verify here
before promising): voxel sets `<set>.voxel.json` (palette+fill/hollow/walls/
block/replace ops, sky, mobs, props, named cameras) → staged
`world.json`+used textures only → `plan.json`+`direction.json` (camera keys,
mob at/facing, 70+ acts, FX) → `McShort` composition. Tools: `mc-validate`,
`mc-preview`, `mc_fx_textures.py`, `mccheck/mcq.py gate` (numeric staging,
no render, before every still), `mcshort/{new_project,check_shotlist,
autokey,build,keys,catalog,token_report}`, `mcsound/cues.py`. Own 64x64
skins in `mc-assets/custom/skins/{wide,slim}/`. Mob shapes/acts are code
(box sizes/joints), no image data shipped; redstone models inlined as numbers.

## Machine / safety (grep-scanned 2026-12-16, nothing run/installed)

Node v24.22.1 ✓ (engine needs ≥24), Python 3.12.3, ffmpeg 8.1.2, 125G free.
Verdict: **usable with gates.** Network/paid surface is explicit and narrow:
ElevenLabs API (`eleven_voice.py`, key from env/project `.env`, request→
approve→generate, per-beat cache — paid, approval + Secure Vault/env);
npm registry via `package-lock.json` on `npm install` (approval, project copy,
pinned versions); faster-whisper model download for word timings (approval/
cache); vidIQ + Gemini + YouTube links are doc-level options (paid/browser,
approval, free CSV/Wiki alternatives); README install one-liners
(`curl … | bash`, Homebrew) — **do not run**, Muse needs none of them.
Credentials: no harvesting; only `ELEVENLABS_API_KEY` read as above, RCON
only in gated in-game docs. Destructive: scoped cleanup only — bundle tmp
`rmSync` (`lib/bundle.mjs`, `still.ts`), test/tmp/own-output unlinks
(`plant_test.py`, `world.py`, `waves.py`, test runners), `cam_speed.mjs`
own output; no `rm -rf` of user paths found — still read before running,
never point cleanup at user folders. `install.mjs` writes `~/.claude/agents/`
— do not run here. `mc_extract.py` read-only on jar, writes local
`mc-assets/` only. Remotion licence threshold applies (see sibling skill).
Nothing uploaded.

## vs master-animated-shorts / claude-animated-shorts

Overlap: cartoon-3d-short *is* the bridge skill extended (same reports,
templates/bridge, formula, look values) and shares master-animated-shorts'
story/voice/hook/audit core. Unique here: multi-look templates
(rail/palace/court-PBR/diorama), director plan + gap report, acting/camera/
mob/expression presets, lessons+gold learning loop, safe-zone caption system,
three Minecraft script formulas with critic/syllable gates, and the full
voxel Minecraft engine + storyboard/section-keying/staging-gate production
system. Use this pack for Minecraft/voxel, captions, PBR/diorama, or
formula-B/C/Stop-X; `claude-animated-shorts` for fastest bridge-look swap;
master for acting/light/nature depth and 2D-canvas fallback.
