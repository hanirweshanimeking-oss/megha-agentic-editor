---
name: faceless-shorts
description: Make narrated faceless vertical Shorts/Reels/TikToks fully in code on this machine — script, audible voiceover, word-synced captions, animated canvas/Three.js shots, procedural music/FX, headless-Chromium frame capture, ffmpeg MP4. Six styles - Deep Dive 3D (Zack D. Films-like 3D what-happens-if body/science), Night File 3D (unsolved mystery/true crime), Inside Out (flat 2D x-ray explainer), Stick Story (stick-figure survival steps), Paper Atlas (history in cut paper/maps), Tall Tale 3D (funny true story, 2D cartoon people in a sunny 3D world, one-word captions). Use whenever the user wants a faceless short/reel, a what-if explainer, a mystery/history/storytime short in code, or a video in one of these styles, even from just a topic. Rewritten in full 2026-12-14 for this machine; upstream original preserved untouched in SKILL.original.md; full file inventory in INVENTORY.md.
---

# Faceless Shorts — full skill, rewritten for this machine

You make a finished vertical short from a topic: script → voice → word timing →
captions → animated shots → sound/music → MP4. **Everything is code**: canvas
drawing and/or Three.js, headless Chromium capture, ffmpeg, local TTS,
procedural numpy sound. No AI images/video, no API keys, no credits.

Paths used below:

- `SKILL` = `~/workspace/custom-skills/faceless-shorts/`
- Original upstream skill: `SKILL/SKILL.original.md` (124 lines, untouched —
  read it when this file and the code disagree; the code wins)
- Inventory of every file: `SKILL/INVENTORY.md` (188 files as found)
- Verified finished example on this machine:
  `~/workspace/your_files/skill-videos/faceless-shorts/faceless-golden-kite-secret.mp4`
  (23.708 s, 1080×1920, 24 fps, H.264 + AAC, 5,394,035 B,
  integrated loudness measured −13.71 LUFS, mean −18.1 dB, max −0.9 dB)
  with project at `~/workspace/your_files/skill-videos/faceless-shorts/project/`
  (Inside Out engine, custom shots: golden kite / Veer / Adi story).

## 0. Voice-first rule (this user, non-negotiable)

**Never ship a music-only or captions-only video as the finished reel.**
The first Golden Kite render had music/FX and captions but no voice; the user
asked "Where is the voice?" and it had to be fixed with a Piper voiceover.
Therefore:

1. Plan the voice before rendering: Piper TTS on this machine (below), the
   user's own recording, or — only if they explicitly approve the ~0.9 GB
   download — Kokoro via `setup.sh`.
2. Voice must be clearly audible above music: dialogue first, music ducked
   under it, final loudness about **−14 LUFS** (measured −13.71 on the
   verified file), true peak about −1 dB.
3. `estimate.py` captions-only timing is a *draft/timing tool*, not a
   deliverable, unless the user explicitly asks for captions-only.
4. Before delivering, prove there is voice: check `data/narration.wav`
   exists (or the post-mix voice track), `mix.py` prints `voice: yes`, and
   run `volumedetect`/`loudnorm` analysis on the final MP4. If the mix
   printout says `voice: NO (captions-only)`, stop and fix it — do not
   deliver and do not describe it as finished.

## 1. This machine: what actually works (verified 2026-12-14)

| Piece | Reality here |
|---|---|
| Node | `node v24.22.1` at `/usr/bin/node` (skill needs 22+) |
| ffmpeg | `ffmpeg 8.1.2` at `/usr/bin/ffmpeg` (+ ffprobe) |
| System Python | `python3` 3.12 with numpy 1.26.4 + **scipy 1.11.4** — this is what runs `tools/mix.py` and `scripts/estimate.py` |
| Skill venv | `~/workspace/your_files/skill-videos/.venv/` — Playwright, Pillow 13.0.0, numpy, **Piper TTS** (`bin/piper`, `bin/python` 3.12.3). It does **not** have scipy, so `mix.py` fails under the venv python; use system `python3` for mix/estimate |
| Piper voice | `~/workspace/your_files/skill-videos/voices/en_US-lessac-medium.onnx` (63,201,294 B) + `.onnx.json`; 22050 Hz mono output. Verified: one line rendered to WAV, 1.86 s for "What if a golden kite chose you?" |
| Chromium | Playwright build works: `~/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`. Always pass it as `CHROME=...` to capture. **`/opt/meta-chromium` does not start standalone — do not use it** |
| Kokoro/Whisper | NOT installed. `scripts/setup.sh` was deliberately not run (see §9) |
| Capture check | Verified on the Golden Kite project: `CHROME=... FPS=24 node tools/capture.mjs check` → shot list + captions + `CHECK OK` |

Consequences: the upstream default pipeline (Kokoro voice + Whisper word
timing) is **not** available until setup is approved. The working substitute
is Piper (voice) + `estimate.py` timing or line-exact timing derived from
Piper clips (words spread inside lines, §5). Do not claim Kokoro/Whisper
quality or timings you did not produce.

## 2. Pick a style

| Style (`styles/<id>/`) | Look | Use for | Example in repo | Length |
|---|---|---|---|---|
| **Deep Dive 3D** `deep-dive` | Sculpted 3D people in sunlit sets → cyan x-ray body → macro inside-body (blood vessel), shallow focus, camera always moving | Body/health/science "what happens if…?" | *What happens if you hold your breath?* 37.383 s, 10 lines, 11 shots, music `tension`, voice `am_michael` | 30–45 s |
| **Night File 3D** `night-file` | Dark 3D places, ONE light, faceless people (witness = black + red rim, subject = solid glowing red), typewriter dates, evidence inserts, grain | Unsolved mystery, true crime, "this happened in 1971" | *The man who jumped out of a plane* (D.B. Cooper) 36.23 s, 11 lines/shots, `tension`, `am_onyx` x0.95 | 30–45 s |
| **Inside Out** `inside-out` | Flat 2D hero, x-ray cutaways, organs/props as clean vector shapes, bold 1–3-word captions, one yellow word, punchy cuts | Lighter/faster what-if explainer; also good for simple original stories (Golden Kite used it) | *What if you swallow gum?* 35.954 s in data (STYLE.md says 30 s — trust data), 11 lines/shots, `bed`, `am_michael` | 25–45 s |
| **Stick Story** `stick-story` | Ink-black stick people, big white acting eyes, flat rooms day/night, gold numbered step cards | "What would you do if…?" survival steps, life hacks | *What if the power went out for 3 days?* 33.833 s, 12 lines/shots, `bed`, `am_puck` | 30–45 s |
| **Paper Atlas** `paper-atlas` | Cut paper on aged parchment, maps, crimson routes, gold date ribbons, wax seals, period figures, serif captions on torn strips | History, "how X happened" | *How one bakery burned down London* (1666) 40.924 s, 10 lines/shots, `tension`, `bm_george` | 30–45 s |
| **Tall Tale 3D** `tall-tale` | Flat 2D cartoon people (big round white heads, ink outlines, bean bodies) acting in a sunny saturated 3D small-town world, camera always moving, **one-word captions** centre screen | Funny/clever true story, con, loophole, storytime | *The girl who was mailed to grandma* (1914) 51.723 s, 20 lines, 21 shots, `bounce`, `am_michael` x1.05 | 40–60 s |

Routing: body/science what-if → Deep Dive (Inside Out for lighter 2D) ·
creepy/unexplained/true crime → Night File · survival/steps → Stick Story ·
historical event → Paper Atlas · funny true story → Tall Tale. If it is not
obvious, ask once. **Read the chosen style's `STYLE.md` in full before
planning**, and look at its `style-sheet.png`. Each style folder is
`style-sheet.png` + `STYLE.md` + `example/` (a complete project that renders
as-is). Inside Out is the only style with no `sheet.html`/`src/sheet.js`.

2D styles (inside-out, stick-story, paper-atlas) render fast and are the
safe default on this machine. 3D styles (deep-dive, night-file, tall-tale)
use vendored Three.js r170 in headless Chromium; without a GPU expect
software-GL cost (~2 s/frame at reduced quality, §10) — warn about render
time, QA with a contact sheet first, render in background.

## 3. Intake and plan (keep it to one screen each)

Ask only what is unknown, all at once, defaults filled in: topic (or offer
3 ideas), optional reference link whose *format* they like, length
(default ~30 s), voice (default Piper `en_US-lessac-medium` here; upstream
Kokoro list only if setup approved), voiceover mode (AI voice default ·
their own recording · captions-only only on explicit request), music
(built-in bed · none · their royalty-free file), end line/handle.
"Just go" = defaults.

Then show one plan screen and wait for "Build it?": title · full narration
one line per cut with caption chunks (`WHAT IF *YOU | SWALLOW *GUM?`) ·
shot list (what we see, what moves, which word it lands on) · new kit
components if any · facts and sources. For this user, keep the plan short
and in simple English; confirm format/scope in one line before generating,
and deliver early partial batches (contact sheet / first seconds) instead
of long silent waits.

### Script rules (upstream + this user)

- Write like a person talking to a friend: flowing sentences with connecting
  words ("Well,", "where", "but", "so", "which means"), not caption-like
  fragments. ~90–110 words for 35 s; ~2.8 words/sec at speed 1.0.
- **A line is a CUT, not a sentence.** Split each sentence into 1–3 lines at
  natural pauses so the picture changes every 1.5–3.5 s while the voice
  flows. (Kokoro `voice.py` speaks whole sentences in one pass and finds
  cuts inside; with Piper, synthesise per sentence or per line and keep
  line windows honest, §5.)
- Shape: hook question/fact in the first 2 seconds → escalation → myth or
  surprise → twist ("but if you…") → punchy last line that loops, or for
  this user's serial stories a **Part 2 cliffhanger**.
- This user's reel formula: hook in 2 s, a dopamine beat every 5–10 s so
  viewers don't scroll, one visual motif + one colour world, middle twist,
  cliffhanger ending, dialogue first with low underscore, character
  consistency locked (same look/props/colours every shot — reuse the exact
  character description/look object; inconsistency counts as failure).
- Numbers written as spoken ("seven", "nineteen seventy-one"); captions may
  show digits ("7", "1971").
- Original writing only: borrow a format, never another creator's script,
  shots or frames. Every fact checked against a reliable source and listed
  in `script.json` `"sources"`. Health: accurate, no gore, no scary
  misinformation. True crime: primary sources, respect victims/families,
  never accuse a real living person, no faces/gore/weapons shown.
  Safety advice checked against official sources (Red Cross, Ready.gov, CDC).

## 4. Project layout and file formats

Start from the style example; never edit the example in place.

```bash
SKILL=~/workspace/custom-skills/faceless-shorts
bash $SKILL/scripts/new_video.sh <style> <short-name> [--dir <parent>]
# upstream default parent is ~/faceless-shorts/<short-name>/; on this machine
# prefer a workspace parent, e.g. --dir ~/workspace/your_files/skill-videos/<style>
# refuses to overwrite an existing folder; removes stale narration/mix wavs;
# creates renders/ and review/
bash $SKILL/scripts/new_video.sh --list   # list styles
```

A project contains:

```
script.json            title, voice, speed, lead, outro, gap, music, sources, lines[]
index.html             1080x1920 canvas shell (+ hidden #gl canvas + importmap for 3D)
sheet.html             1920x1080 style-sheet shell (all styles except inside-out)
fonts/                 Inter-Black (+ ExtraBold / Caladea-Bold / FreeMonoBold per style)
src/main.js            boot + draw(t) + window.OP capture API + preview player
src/shots.js           THE per-video file: shot list + sound cues (rewrite this)
src/sheet.js           draws style-sheet.png with the style's own kit (except inside-out)
src/core/lib.js        W/H/FPS, palette C, math, canvas primitives (identical all 6)
src/core/timing.js     L(i), Le(i), Wd(word,line), T.dur (identical all 6)
src/core/captions.js   caption chunking/timing + style renderer
src/core/kit.js        style component zoo (2D styles + night-file evidence kit)
src/core/board.js      style-sheet board helpers (5 styles; not inside-out)
src/core/engine.js     3D only: Three.js renderer/post (bloom, DOF, grade)
src/core/sdf.js        3D people styles: SDF sculpting (deep-dive = night-file)
src/core/human.js      3D people: sculpted Human (deep-dive = night-file)
src/core/sets.js       deep-dive sets        src/core/sets3d.js  night-file sets
src/core/look2d.js     deep-dive 2D overlay  src/core/toon.js    tall-tale people
src/core/world.js      tall-tale 3D sets     src/core/props.js   tall-tale props
tools/capture.mjs      headless-Chrome capture (identical all 6)
tools/mix.py           procedural soundtrack (tall-tale variant adds bounce/FX)
vendor/                3D only: Three.js r170 + addons (identical in 3 styles)
data/lines.json        {duration, voice?, speed?, estimated?, lines:[{i,text,start,end}]}
data/words.json        [{w, line, s, e}]  word start/end seconds
data/words.txt         human-readable word dump (words.py; absent in inside-out example)
data/cues.json         {duration, cues:[{t,type,gain?,dur?,pan?}]} from capture cues
data/narration.wav     voice track (voice.py / words.py --audio / Piper build)
data/mix.wav           final soundtrack from mix.py (48 kHz stereo)
renders/  review/      output MP4s / contact sheets and frames
```

`script.json` line: `{ "text": "...", "caps": "CHUNK *KEY | NEXT *KEY",
"gap": 0.3, "break": true }` — `gap` = pause after the sentence ending on
that line; `break` forces a sentence break for Kokoro grouping. Top level:
`lead` (silence before first line, ~0.3–0.6), `outro` (~0.9–1.4), `gap`
(default sentence pause), `speed`, `music`: `"bed" | "tension" | "bounce"
(tall-tale mix only) | "none" | "audio/track.mp3"`, `sources`: [...].

Timing invariant: `lines.json` + `words.json` are the single clock.
Shots, captions and cues all derive from them, so re-timing (new voice,
estimate → real voice) re-times the whole film. Never hard-code shot times
in seconds when `cut(i)`/`Wd(...)` can express them.


## 5. Voice and timing: the three routes

### Route A — Piper on this machine (default here)

Piper binary: `~/workspace/your_files/skill-videos/.venv/bin/piper`,
model `~/workspace/your_files/skill-videos/voices/en_US-lessac-medium.onnx`.
Useful flags (verified via `--help`): `-m MODEL`, `-c CONFIG`, `-i FILE`,
`-f OUT.wav`, `--length-scale` (>1 slower), `--sentence-silence`,
`--volume`. Piper is a US-English voice; for Hindi/Hinglish lines expect
accented delivery — say so, keep lines simple, and offer the user's own
recording as the better option. Never promise a Hindi voice that is not
installed.

Two sub-routes:

**A1. Verified Golden Kite shape (estimate → render → voice over).**
Timing came from `estimate.py`; shots/captions/music rendered first; Piper
voice per line was then placed at each `lines.json` start, ducked over the
music bed, loudness-normalised to ≈−14 LUFS (measured −13.71 LUFS).
The exact historical post-mix command was not preserved in the project, so
treat the ffmpeg graph in §7 as reconstructed — components verified,
graph itself **unverified end-to-end**; always measure the result.
Risk: a Piper line longer than its estimated window overlaps the next
line. Measure every clip; if it does not fit, shorten the line text,
re-estimate with a slower `--wps`, or use A2.

**A2. Recommended clean shape (voice first, then timing).**
Synthesise each line (or sentence) with Piper, measure real durations,
build `data/narration.wav` by concatenating clips with `lead`/`gap`/`outro`
silence, write exact `data/lines.json` from those durations, and spread
words inside each line window by length/punctuation (the same fallback
`words.py` uses without Whisper) to write `data/words.json`. Then
`mix.py` sees `narration.wav`, prints `voice: yes`, ducks music itself,
and captions/shots sync to the real voice. This is the upstream design
with Piper substituted for Kokoro; **unverified end-to-end on this
machine** (Piper, estimate, capture check and mix components each
verified separately) — run `check` + contact sheet + loudness before
claiming success.

### Route B — upstream Kokoro + Whisper (only after setup approval, §9)

```bash
$SKILL/scripts/py $SKILL/scripts/voice.py <project>     # Kokoro -> narration.wav + exact lines.json
$SKILL/scripts/py $SKILL/scripts/words.py <project>     # Whisper small.en word times -> words.json/txt
$SKILL/scripts/py $SKILL/scripts/words.py <project> --audio <their.m4a>  # own recording route
```

`voice.py` (114 lines): downloads Kokoro-82M ONNX + voices (~340 MB) from
the kokoro-onnx GitHub release into `~/.faceless-shorts/kokoro`; groups
lines into whole sentences, speaks each in one pass at 24 kHz, trims
silence, finds intra-sentence cut points by synthesising lines separately
and snapping to nearby pauses, applies lead/gaps/outro, peak-normalises
to 0.9. Voices: `am_michael` (default explainer), `am_puck`, `am_fenrir`,
`am_onyx`, `af_heart`, `af_bella`, `af_nicole`, `bm_george`, `bm_fable`,
`bf_emma`. `words.py` (95 lines): faster-whisper `small.en`, CPU int8,
word timestamps (+0.04 s start correction), aligns script spelling to
heard words via SequenceMatcher, unmatched words share neighbour time;
`--audio` converts a user recording to 24 kHz mono `narration.wav` and
rebuilds line times (requires Whisper). Without Whisper, if Kokoro line
times exist, words are spread inside exact line windows.

### Route C — estimate (drafts, framing, captions-only if explicitly asked)

```bash
python3 $SKILL/scripts/estimate.py <project> [--wps 2.8]
```

Stdlib only. Reads speed/lead/gap/outro from `script.json`; word duration
by letters, comma +0.16 s, sentence punctuation +0.32 s. Writes
`data/lines.json` (`estimated:true`) + `data/words.json`. Good for
blocking shots before voice exists — but see §0: not a final deliverable
for this user.

### Caption timing rules (all styles except tall-tale share the chunker)

- `caps` split by `|`; prefix a word with `*` to highlight it (usually the
  one yellow/crimson/gold keyword). 2–3 words per chunk (night-file 2–5,
  paper/stick 2–4). Keep captions 1–3 words for this user where style allows.
- Chunk start = start of its first spoken word − 0.05 s (matched by
  spelling/prefix after the previous chunk; proportional fallback).
  **Start each chunk with the exact spoken word** (digits allowed after
  that: "1971" can follow a chunk starting "nineteen"). Chunk end = next
  chunk start, or line end + 0.35 s across a long gap; last chunk ends at
  duration. A caption must never appear before its word is spoken.
- No `caps` → auto chunks (uppercase 2–3 words, longest highlighted):
  draft only, always hand-write caps for delivery.
- Renderers: deep-dive sentence-case Inter 900, y1480, size118, white/
  yellow, outline 22 · inside-out UPPERCASE y1400 size150, pop-in, action
  stays y250–1250, caption zone ≈y1250–1550 · night-file FreeMono
  typewriter y1560 cream/red, types on over 0.35 s · paper-atlas Caladea
  serif on torn strip y1640 ink/crimson · stick-story sentence-case dark
  bar y1690 white/gold, auto-shrink · tall-tale one word at a time y1340
  size88 white/black outline, short words pair with next if ≤11 chars,
  start −0.03 s, punctuation kept, no highlight.
- Labels/pills/step-cards must not enter the caption zone or cover faces.

## 6. Shots: architecture and shared engine APIs

Rewrite `src/shots.js` per video. Contract (from `main.js`): export
`buildShots(...)` returning `[{t0, t1, name, draw(t, u, dt)}]`; for 3D,
`buildShots(E)` receives the engine and shots render their scene then
`blit()`/overlay. `draw(t)` must be a **pure function of time** — capture
seeks randomly for check/sheet/frames; no accumulated state, no
`Math.random()` without a seed (`rnd(seed)` in lib is deterministic).
Reset poses/materials at the start of every shot draw (examples do this;
stale pose from another shot is the classic bug).

Timing helpers (`core/timing.js`, identical in all 6):
`loadTiming()`, `T={dur,lines,words}`, `L(i)` line start, `Le(i)` line
end, `lineWords(i)`, `Wd(word, line, which='s')` start (or `'e'`) of a
spoken word — prefix-matched, **throws if missing**, so script edits fail
loudly instead of drifting. Convention: shot cut = `L(i) - 0.08` (2D) or
`L(i) - 0.10` (3D); long lines get two shots split at a `Wd(...)` landing;
key visual beats (gulp, stamp, blackout, PASS slam) land on `Wd(...)`.

`core/lib.js` (identical all 6): `W=1080, H=1920, FPS=30` (capture FPS is
an env override, §7 — pick 24 or 30 and keep it consistent), shared mutable
`ctx`, `setCtx`, palette `C` (skin `#E8B89A`, pink `#E57A8A`, red
`#D62839`, cyan `#4FD1E8`, yellow `#FFD43B`, bg `#F4F1EA` + shades),
`clamp, lerp, seg, eo, eio, eob` (ease-out-back), `rnd(seed)`, `TAU`,
primitives `rr, circle, ell, line, fillAll, bigText`.

`main.js`: boots fonts → script → timing → captions → shots, exposes
`window.OP` (`ready`, `dur`, `shots`, `draw(t)`, cues) for capture.
2D: punch-in on cut (inside-out 0.13/0.32 s + white flash; paper/stick
0.06/0.25 s), slow push `zoom` (default 0.06) toward `cam`, fade in/out,
captions last. 3D: hidden WebGL canvas sized by `?res=`, engine render,
blit to 2D canvas, overlays + captions. Preview (`?preview`, `?t=12.4`)
plays `data/mix.wav` / holds a frame.

Sound cues: shots export cue list `{t, type, gain?, dur?, pan?}` via
`window.OP`; `capture.mjs cues` writes `data/cues.json`; `mix.py`
synthesises them. Cue times should also derive from `L(i)`/`Wd(...)`.

### Style kits (what to reuse before drawing anything new)

- **Inside Out `kit.js`** (345 lines): `gum, stomach, stomachTop, heart,
  stopwatch, calendar, pill, tag, redX, arrow, warning, chomper, burst,
  speedLines, shockLines, room, xray, insideStomach, makeGut/gutTube,
  armPose, MOUTH, FOOD_PATH, man, foodAt`. `K.man({x,y,s,arm,armL,finger,
  eyes,mouth,chew,brow,smirk,frown,look,xray,pulse,holding,inside})` —
  origin at chest, s=1 head top ≈−480, feet ≈+620; close-up s1.6–2.0;
  `holding:(x,y)=>...` draws a prop in the hand (never float props);
  `foodAt(u)` mouth→stomach path. Golden Kite added local helpers
  (`kite()`, `night()`, `paperCard()`) in its shots.js — copy that pattern:
  new motif = small local helper + locked character look.
- **Stick Story `kit.js`**: palette `P`, `FLOOR=1350`, `GROUND=1560`,
  `person({x,y,h,dir,walk,arms,legs,look,mood,lean,hold,blink,cap,glow})`
  moods calm/happy/worried/scared/determined/sleepy, `bigHead`, rooms
  `livingRoom/kitchen/hallway`, props phone/bottle/can/flashlight/
  backpack, graphics `stepCard/check/cross/counterPill/thought/
  cinemaBars/captionBar`. Night scenes need `glow:true`; full body h≈840;
  eyes react before the body does.
- **Paper Atlas `kit.js`**: `cut(path,fill,{shadow,edge})` paper-cut
  primitive, `P_rr/P_circ/P_poly`, `parchment(seed)`, `landPts`,
  `map({highlight,route,labels,seed})` (invented landmass — for real
  geography draw simplified real outlines in shots, as the London example
  does), `dashedRoute, compass, label`, `figure({x,y,h,dir,role,walk,
  arm})` roles king/queen/sailor/scholar/guard/merchant/worker,
  `hall, harbor, ship, ribbon, seal, timeline, slip, captionStrip`.
  Labels/timeline above y1450; map labels on slips; no battles/violence,
  no invented quotes.
- **Night File `kit.js`** (2D evidence) + **`sets3d.js`** (3D):
  `witnessMat, subjectMat, lightCone, corridor` (flicker update),
  `houseNight, caseWall(photoCanvases), planeCabin().update(t,{door,rain,
  flash})`; 2D `figure, beam, polaroid, caseFile, clock, cassette, marker,
  redCircle, dateStamp, redacted, filmLook, captionMono`. People are
  `Human` with `face:false` + `setAllMaterial`; sitting hips y0.66,
  hips/knees 88°. Red is reserved for subject/evidence.
- **Deep Dive `sets.js` + `look2d.js`**: `kitchen(E), xrayStage(E),
  xrayMaterial(color,strength), insides()` → `{group,stomach,heart,lungs}`,
  `vessel(E).update(t,camZ,co2,dark)`; overlay `caption, label, pill,
  warning, blackout` (look2d CAPLOOK y1560 is for sheet captions; film
  captions use captions.js y1480 — do not mix).
- **Tall Tale `toon.js`**: `INK, shadeOf, drawToon(g,look,st), PROPS,
  Toon`. Look locks a character: `body, shade, pattern`
  plain/check/stripes/overalls/vest/apron/stamps, `patCol, hat`
  none/cap/bowler/boater/beanie/visor/tophat/bun/flower/bow/mailcap,
  `neck` none/bowtie/tie/scarf/collar, `extra` mustache/glasses/freckles/
  blush/pencil/monocle, `kid, stamps, head, hairCol`. State per frame:
  `mood` neutral/smug/happy/laugh/shock/worried/angry/sad/sly/proud/tired/
  dizzy, `look, blink, talk, sweat, tears, armL/armR` (degrees), `legs`
  stand/walk/run/sit/jump, `phase, lean, bob, squash, holdL/holdR, flip`,
  and `v` — a redraw key you must change when a parameterised prop
  (book title, cash amount, stamp count) changes. `new Toon(look,{height,
  res,castShadow})`, `.set(st)` redraws only on state change, `.face(cam)`,
  `.tint`, `.restyle(patch)`, `.at(x,y,z)`. PROPS: parcels, book, ticket,
  purse, letters, rubberStamp, stamp, cash, bill, stack, paper, mirror,
  cup, key, sign.
- **Tall Tale `world.js` / `props.js`**: canvas textures
  `T.planks/wallpaper/brick/siding/dirt/grass/felt`, `facade, signBoard,
  sky, clouds, sunlight, hills, tree, pole, wire, lamp, barrel, crate,
  car, fence, bunting, mainStreet, interior, meadow, snapshot`;
  `house` (with `.door`), `signpost, platformScale().set(lbs), rails,
  train().update(t,speed), cubbies, mailSack, parcel, desk, poster,
  chickCrate().update(t)`. Main street: road x−4..4, boardwalks ±4..6
  (feet y0.18), fronts ±6.2; interior counter top y1.26. Build sets once,
  separate Toon instances per set, camera within ~60° of facing or the
  cut-out edge shows; `face(cam)` every frame.

### 3D engine (`core/engine.js`, deep-dive = night-file; tall-tale variant)

`makeEngine(canvas,{w,h,samples,shadowSize})`, `E.render(scene,cam,look)`
with ACES tone mapping (tall-tale: Neutral + saturation grade), shadows,
RoomEnvironment IBL, Bokeh depth-of-field, UnrealBloom, vignette/grain/
warm grade; `lightRig`, `camera(fov)` (far 120; tall-tale 800). URL params
`?res=&aa=&shadow=` flow through capture `QS`. `core/sdf.js`: sphere/
ellipsoid/capsule/rbox/torus, `smin/smax/ssub`, `noise3`, surface-nets
`mesh(f,bounds,step,color)`, `rgb`. `core/human.js`:
`new Human({skin,shirt,pants,shoes,hair,iris,face,scale})`, `.group`
(feet y0, faces +z), `.hips/.spine/.head/.parts[0]` torso,
`.pose({spine,head,shL,elL,shR,elR,hipL,knL,hipR,knR,lid,look})`,
`.walk(phase,amt)`, `.setBodyMaterial(mat|null)` (x-ray body, head stays
real), `.setAllMaterial(mat)` (night-file silhouettes). Header comment
mentioning `setXray/setLook` is stale — those methods do not exist.
Pitfalls: camera inside a light cone washes the frame; seat backs/props
block the subject; overlays on faces; avoid hand close-ups; x-ray
everywhere except the head (deep-dive).

`core/board.js` (5 styles): 1920×1080 style-sheet board —
`startBoard, panel, frame, cell, small, swatches, rules`. Its comment
mentions `capture.mjs stylesheet`, but capture has **no stylesheet mode**;
regenerating a style sheet means serving `sheet.html` and screenshotting
it manually (**unverified** route). Vendored Three.js is r170 (MIT,
691,648 B minified) + RoomEnvironment + postprocessing/shader addons,
byte-identical in the three 3D styles; do not edit vendor files.


## 7. Exact working pipeline on this machine

```bash
SKILL=~/workspace/custom-skills/faceless-shorts
export CHROME=$HOME/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome
export FPS=24            # Golden Kite verified at 24; 2D examples designed at 30.
                         # Pick one per project and keep check/sheet/video consistent.
PROJ=~/workspace/your_files/skill-videos/<style>/<short-name>   # your project dir

# 1) New project from a style example (or cp -r the example manually)
bash $SKILL/scripts/new_video.sh inside-out <short-name> \
  --dir ~/workspace/your_files/skill-videos/inside-out

# 2) Write $PROJ/script.json (lines + caps + music + sources), then timing.
#    Draft/estimate timing (stdlib, system python):
python3 $SKILL/scripts/estimate.py $PROJ
#    ...or build narration.wav + exact lines/words from Piper first (Route A2).

# 3) Rewrite $PROJ/src/shots.js (one shot per line, cut(i), Wd(...) landings).

# 4) Check: boots the page, prints duration/shots/captions, draws every 0.25 s.
cd $PROJ && node tools/capture.mjs check        # must print CHECK OK

# 5) Sound cues from shots -> data/cues.json, then mix (SYSTEM python3: scipy).
node tools/capture.mjs cues
python3 tools/mix.py .                          # must print "voice: yes" for final
#    ("voice: NO (captions-only)" = draft only; see voice-first rule)

# 6) Contact sheet QA (every 1 s, 6 cols) and full-size key frames.
node tools/capture.mjs sheet review/all.jpg 1 6
node tools/capture.mjs frames review/f "4.2,4.6,12.0"

# 7) Render. Uses data/mix.wav if present; otherwise SILENT audio + warning.
node tools/capture.mjs video renders/<short-name>.mp4
#    draft: node tools/capture.mjs video renders/draft.mp4 --draft
#    range: node tools/capture.mjs video renders/part.mp4 4 9
```

`capture.mjs` (122 lines, identical all styles) serves the project on
localhost, drives headless Chromium over DevTools protocol, waits for
`window.OP.ready`, collects page exceptions/console errors (any error =
`CHECK FAILED`). Modes: `check`, `cues`, `sheet <out> [step=0.5] [cols=9]`
(216×384 tiles, timestamped), `frames <dir> "t1,t2"`, `video <out>
[start end] [--draft]` (JPEG frames piped to ffmpeg libx264 CRF18
veryfast / draft CRF28 ultrafast, AAC 192k, faststart), `preview`
(http://127.0.0.1:8765/). Env: `CHROME` (required here — its built-in
search does not include the Playwright path), `FPS` (default 30), `QS`
(extra query string, e.g. `&res=0.6&aa=0&shadow=1024`), `SOFTWARE_GL=1`
(SwiftShader). **Trap:** `video` succeeds with silent audio if
`data/mix.wav` is missing (prints `SILENT: no data/mix.wav`) and succeeds
with music-only if narration is missing. Read the output every time.

Iterate one shot without a full render:
`node tools/capture.mjs frames review/f "4.2,4.6"` after each shots.js edit.

### Piper voiceover (verified binary/model; per-line placement reconstructed)

```bash
PIPER=~/workspace/your_files/skill-videos/.venv/bin/piper
MODEL=~/workspace/your_files/skill-videos/voices/en_US-lessac-medium.onnx
echo "What if a golden kite chose you?" | $PIPER -m $MODEL -f /tmp/line.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/line.wav
```

For Route A1 (voice over an already-rendered music video), generate one
WAV per `script.json` line, verify each fits its `lines.json` window
(`end-start`, plus gap), then place clips at line starts with `adelay`,
duck the existing audio under the voice with `sidechaincompress`, and
loudness-normalise. Reconstructed graph (**unverified end-to-end** —
measure loudness and listen-check the result; adjust thresholds by ear):

```bash
# voice.wav = all Piper lines placed at their line starts (build with a
# small python/ffmpeg concat using data/lines.json starts), then:
ffmpeg -i renders/<name>-music.mp4 -i voice.wav -filter_complex \
 "[1:a]asplit=2[v][sc];[0:a][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[duck];\
  [duck][v]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k renders/<name>.mp4
```

Prefer Route A2 when starting fresh: voice inside `mix.py` gets its
built-in ducking (below) and exact caption sync, no post graph needed.

### Soundtrack (`tools/mix.py`, system python3)

numpy+scipy, output `data/mix.wav` 48 kHz stereo. Reads `data/cues.json`,
optional `data/narration.wav`, `script.json` music. Procedural FX
(soft/rounded, low-passed ≤5 kHz, per-cue gain/dur/pan): inhale,
heartbeat, whoosh, slide, pop, plop, gulp, boing, bubbles, sizzle,
sparkle, thud, slam, tock, zip, alarm; tall-tale mix adds ding, chirp,
chug, stamp. Music: `bed` = 100 BPM pad + pluck arpeggio I–vi–IV–V;
`tension` = low drone + minor pulse/pings; `bounce` = 118 BPM oom-pah
comedy (**tall-tale mix only** — `"music":"bounce"` in another style's
mix.py tries to load a file named `bounce` and fails); `none`; or a path
to the user's own royalty-free track (loaded via ffmpeg). Voice RMS is
normalised to −19 dB before mixing; music sits at −24 dB with voice
(−20 without) and ducks up to 55% following smoothed voice level.
Master is tanh soft-clipped, peak-normalised −1 dBFS — that is **not**
loudness normalisation, so finish with ffmpeg `loudnorm=I=-14:TP=-1`
(single pass is what the verified file used, landing at −13.71 LUFS;
two-pass measured loudnorm is more accurate if time allows).

### Verify every render (no exceptions)

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate \
  -show_entries format=duration,size -of default=noprint_wrappers=1 renders/<name>.mp4
ffmpeg -i renders/<name>.mp4 -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume'
ffmpeg -i renders/<name>.mp4 -af loudnorm=print_format=json -f null - 2>&1 | tail -20
```

Expect 1080×1920, chosen FPS, H.264+AAC, mean volume well above −50 dB
(verified file: −18.1 dB mean, −0.9 max), integrated ≈−14 LUFS,
true peak ≈−1 dB. Then visual QA (§8). A render you have not looked at
and measured is not done.

## 8. Quality checks before delivery

Contact sheet every 0.5–1 s + key frames full size. Check, in order:

1. **Voice**: present, intelligible, louder than music everywhere, no
   overlapping lines, no clipped words at cuts. (User asked "Where is
   the voice?" once — never again.)
2. **Hook**: first 2 s already show the question/motif; no slow fade-in
   wasting the hook. Beat every 5–10 s; twist; cliffhanger/punchline end.
3. **Sense**: each shot reads instantly, one visual mode per shot, picture
   matches the words being spoken at that second.
4. **Captions**: 1–3 words, one highlighted keyword, never early, never
   covering faces/action, inside the style's caption zone, readable at
   phone size.
5. **Collisions**: labels/pills/step-cards off faces, props in hands (not
   floating), nothing important under platform UI zones (bottom ~350 px,
   right rail), character look identical in every shot.
6. **Palette/mode**: style rules obeyed (cyan = x-ray only in Inside Out,
   red = subject/evidence in Night File, crimson = route/fire in Paper
   Atlas, gold step cards in Stick Story, one-word captions in Tall Tale).
7. **Sound**: FX land on their visual beats, music ducks under voice,
   no harsh clipping, loudness ≈−14 LUFS / TP ≈−1.
8. **Facts**: every claim sourced in `script.json`; numbers/dates correct;
   safety/health/crime rules in §3 obeyed.

Deliver: the MP4 (share a copy if >35 MB), a cover frame (best hook frame
via `frames`), title + caption + 5–8 hashtags, and offer one precise
revision round. State duration, style, and that voice is included.
Never present a storyboard, stills, or a captions-only draft as the reel.

## 9. setup.sh: what it would install, why skipped, how to enable

`scripts/setup.sh` (33 lines) checks Node 22+, ffmpeg/ffprobe, Chrome;
builds a private venv at `${FACELESS_HOME:-~/.faceless-shorts}/venv`
(preferring `uv` Python 3.11, else Python 3.10+); installs
`numpy scipy kokoro-onnx faster-whisper`; downloads Kokoro (~340 MB) and
Whisper `small.en` (~0.5 GB) — **~0.9 GB total** — then prints "All set".
`scripts/py` (6 lines) execs that venv's python if present, else system
`python3` (here: system, which is why `mix.py` gets scipy but
`voice.py`/`words.py` cannot run). `scripts/selftest.sh` (29 lines)
builds every style in `~/faceless-shorts/_selftest`, voice+words (or
`--no-voice` estimate), check/cues/mix/sheet, 2–6 s draft, volumedetect
mean > −50 dB, prints `SELFTEST PASSED/FAILED`.

It was skipped deliberately: large download, Piper already works,
Playwright Chromium already works, system scipy already exists.
**Do not run setup.sh without asking the user first** (download + disk).
If they approve: `bash $SKILL/scripts/setup.sh` until "All set", then
`bash $SKILL/scripts/selftest.sh` must print `SELFTEST PASSED` and you
inspect its sheet/clip before using Kokoro voices or Whisper timing.
That enable path is **unverified on this machine**. Note setup also
changes `scripts/py` resolution to the new venv — re-verify `mix.py`
still runs afterwards.

## 10. 3D rendering cost and gotchas

- Software GL (no GPU in headless here): prefix capture with
  `SOFTWARE_GL=1 QS='&res=0.6&aa=0&shadow=1024' FPS=24`; expect roughly
  2 s/frame (a 35 s film at 24 fps ≈ 840 frames ≈ half an hour — estimate,
  tell the user, render in background, QA sheet/frames first, draft range
  renders for timing checks). Prefer 2D styles for same-day delivery.
- `CHROME` must be the Playwright Chromium path; `/opt/meta-chromium`
  does not start standalone. Capture's own Chrome search misses Playwright.
- Venv python has no scipy → `mix.py` under venv fails. System `python3`
  for `mix.py`/`estimate.py`; venv only for Piper/Playwright/Pillow.
- `video` with no `mix.wav` = silent success; `mix.py` with no
  `narration.wav` = music-only success. Both print warnings — read them.
- `"music":"bounce"` outside tall-tale fails; tall-only FX
  (ding/chirp/chug/stamp) exist only in tall-tale's mix.py.
- Caption chunk must start with the spoken word or timing falls back to
  proportional guessing; `Wd()` throws on missing words after script edits
  — fix shots.js, don't silence it.
- Estimate timing + Piper clips can overlap; measure clip durations.
- Inside Out example has no `words.txt`/sheet; its data duration
  (35.954 s) disagrees with STYLE.md (30 s). Trust data/code over prose.
- `human.js` header API names are stale; `board.js` stylesheet mode does
  not exist in capture. Deep-dive sheet captions (look2d y1560) differ
  from film captions (captions.js y1480).
- Tall Tale: change Toon state `v` for parameterised props; keep camera
  near-frontal; feet heights differ per set (boardwalk 0.18, counter 1.26).
- Fonts are local files via `@font-face`; a missing font silently falls
  back and breaks caption metrics — check frames, not just `CHECK OK`.

## 11. Adding a new style (upstream recipe)

Create `styles/<new>/style-sheet.png`, `STYLE.md`, and a complete working
`example/` (copy Inside Out's tools/index/main/lib/timing/captions as the
base, build new kit + shots), add a row to the style table in
`SKILL.original.md`/README upstream and §2 here, run selftest. A style is
not done until its example renders end-to-end with voice and passes §8.
Ask before adding styles the user did not request.

## 12. Publishing and safety

- **Never publish, upload, or host publicly without the user explicitly
  asking** and confirming title, visibility and category first. The
  upstream original describes a Zapier/YouTube upload route (validated
  once upstream, **unverified on this machine**, and it involves
  temporarily hosting the file publicly) — treat it as opt-in only,
  explain the public-hosting step before using it, and never make it the
  default ending of a build.
- Never spend money/credits or generate AI images/video as part of this
  code-only skill. Never overwrite a user project without asking
  (`new_video.sh` already refuses existing folders).
- Original stories/scripts only; format inspiration is fine, copying
  another creator's words/shots/frames is not. Check facts; health
  accuracy; true-crime respect; safety advice from official sources.
- Mark anything you did not run as unverified (this file does). Report
  render time, loudness and QA honestly; if a style/voice cannot be done
  here, say so plainly and offer the closest working alternative
  (usually: 2D style + Piper voice, delivered as a real moving MP4).
