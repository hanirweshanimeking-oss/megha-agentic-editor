---
name: ai-video-editor
description: Edit a talking-head video end to end for free on this machine. Asks a few questions, cuts silent parts and mistakes (retakes, false starts) using local Whisper when installed, adds code-drawn motion graphics in one of 7 Nafay 3D styles, and renders the final MP4 with Playwright Chromium + ffmpeg. English and Hindi. Use when the user gives a video file and wants it edited, cut, or given motion graphics. Original upstream skill preserved in SKILL.original.md; file inventory in INVENTORY.md.
---

# AI Video Editor — full skill, rewritten for this machine

Turns a raw talking-head recording into a finished video: silences and mistakes cut,
motion graphics in one of seven styles, synthesized sound effects, optional word-by-word
captions, loudness normalized for YouTube. Everything runs locally with free tools:
faster-whisper for transcription, ffmpeg for cutting/encoding, headless Chromium
(Playwright) for drawing graphics frame by frame. You, the agent, are the editor:
you decide the cuts and write the graphics code (`story.js`).

Provenance: uploaded skill by Nafay 3D (youtube.com/@nafay3d). The untouched upstream
text is `SKILL.original.md` in this folder; every file here is catalogued in
`INVENTORY.md`. This file preserves the original workflow and adds what actually
works on this machine, verified 2026-12-14.

`SKILL` below means this folder: `~/workspace/custom-skills/ai-video-editor`.
`WORK` means the project folder for one edit (contains `cut.mp4`, `story.js`, `edit.json`).

## This machine: what is installed, what is not (verified 2026-12-14)

- System: Python 3.12.3 (`/usr/bin/python3`, PEP-668 locked — do not pip-install into it),
  ffmpeg/ffprobe 8.1.2, Node v24.22.1. No system Chromium on PATH; Playwright's own
  Chromium is installed (`~/.cache/ms-playwright/chromium-1259` + headless shell).
- Working venv: `~/workspace/your_files/skill-videos/.venv/bin/python` with
  Playwright 1.66.0, Pillow 13.0.0, numpy 2.5.5, Piper TTS 1.9.1. Use this Python
  for every script below. Below, `PY` means that path.
- **faster-whisper is NOT installed** (`setup.py --check` reports only it missing,
  `nvidia_gpu: false`). Therefore `transcribe.py` cannot run yet, and the first
  transcription would also download a model (small.en ≈ 0.5 GB, large-v3-turbo ≈ 1.6 GB).
  Do not install it or download models without asking the user first. Until then,
  time graphics by hand from a supplied script/voiceover timings.
- Verified end to end with this engine: Warm Canvas render via `scripts/render.py`
  produced `~/workspace/your_files/skill-videos/ai-video-editor/ai-editor-hackathon-agent.mp4`
  (20.0 s, 1280×720, 24 fps, H.264 + AAC, Piper voiceover). Caveat: no talking-head
  footage was supplied for that video, so the presenter footage was synthesized
  placeholder animation — never present placeholder footage as the user's recording.
- `--help` verified working with the venv Python: `render.py`, `transcribe.py`,
  `cut.py`, `setup.py --check`. `preview.py` and `captions.py` were read in full but
  not executed here; treat their commands as unverified until run.

```bash
PY=~/workspace/your_files/skill-videos/.venv/bin/python
SKILL=~/workspace/custom-skills/ai-video-editor
```

## 0. Setup (first time only)

```bash
$PY "$SKILL/scripts/setup.py" --check
```

Prints JSON: python version, OS, `ok`, `missing`, `actions`, `nvidia_gpu`.
On this machine today it reports `missing: ["faster-whisper"]` and exits 1; everything
else (ffmpeg, Playwright + Chromium, numpy, pillow) is present.
Only if the user approves installing: `$PY "$SKILL/scripts/setup.py"` pip-installs
faster-whisper/playwright/numpy/pillow into the venv and downloads Chromium (~150 MB)
if absent. It never installs ffmpeg (already present here; upstream hints:
Windows `winget install Gyan.FFmpeg`, macOS `brew install ffmpeg`, Linux apt).
Ask before installing anything system-wide or downloading Whisper models.

## 1. Ask first

Before touching the video, ask in one go (short numbered list; defaults in brackets
so the user can just say "defaults"). Skip anything already answered.

1. **Cut silent parts?** yes / no [yes]. Pace: natural (keeps 0.3 s pauses) or tight (0.15 s) [natural].
2. **Cut mistakes?** Retakes, false starts, repeated lines, "wait let me redo that": yes / no [yes].
   Show the mistake-cut list for approval first? [yes]
3. **Style** (from `styles/index.json`; one line each — full guide in §5):
   Warm Canvas (calm editorial, speaker stays on screen; best default),
   Creator Motion Graphics (punchy dark kinetic type),
   Clean Tech (light crisp UI cards),
   Software Walkthrough (mock app screens, cursor, clicks),
   Data Story (dark charts and counters),
   Chalk Talk (hand-drawn chalkboard),
   Pop Info (flat illustrated infographic with a character),
   or "no graphics" (just the cut, captions if wanted).
4. **Language:** English, Hindi, or Hindi/English mix [detect].
5. **Captions:** yes / no [no]. For Hindi: Devanagari or Roman (Hinglish)?
6. **How much graphics:** light (key moments only) / medium [light].
7. **Check-ins:** review graphics plan and stills before final render? [yes]

Also confirm scope in one short line before generating, per this user's preference,
and state honestly if no real footage was supplied (placeholder presenter) or if
Whisper is unavailable so timings will be hand-made.

## 2. Transcribe (needs faster-whisper — ask before first install/download)

```bash
$PY "$SKILL/scripts/transcribe.py" "VIDEO" --lang en|hi|auto [--model NAME] [--device auto|cpu|cuda] [--work FOLDER]
```

- Creates `WORK` = `<video name>_edit` next to the video (or `--work`), containing
  `transcript.json` (every word: index `i`, text `w`, start `s`, end `e`, confidence `p`),
  `transcript.txt` (readable phrases `[start-end] wA-wB: text` with `(pause Ns)` lines;
  low-confidence words marked `~`), `audio16k.wav`, and `edit.json` project state.
- Model choice: English on CPU → `small.en`; English on NVIDIA GPU or any Hindi/mixed
  → `large-v3-turbo` (smaller models are weak at Hindi). `--model medium.en` is a
  middle ground for English. First run downloads the model once and caches it.
- This machine has no NVIDIA GPU, so Hindi/turbo on CPU takes roughly as long as the
  video or longer — warn the user before a long run.
- The initial prompt deliberately includes fillers ("Umm, so, uh…") so Whisper keeps
  "um/uh" and restarts instead of cleaning them up; that is what makes mistake-finding possible.
- Fails cleanly if the video has no audio track. Quote paths; video paths often contain spaces.

**Without Whisper (current state):** skip §2–§4's automatic parts. Build `WORK` by hand:
a `cut.mp4` (the supplied footage, or clearly-labelled placeholder), an `edit.json`
(see §6), and a `story.js` timed from the script/voiceover. This is exactly how the
verified 20 s hackathon-agent video was made.

## 3. Find the mistakes (skip if user said no; needs transcript)

Read `WORK/transcript.txt`. Look for:

- **Retakes:** same sentence/opening said twice or more. Keep the LAST complete take;
  remove earlier attempts entirely, including half-finished words.
- **False starts:** phrase stops mid-thought and restarts. Remove the abandoned part.
- **Explicit redo cues:** "let me say that again", "cut that", "one more time", "wait", "sorry".
  Remove the cue and the take it refers to.
- **Filler at start/end:** "okay, recording", "is this on", trailing "and, um, yeah".
- Fillers inside sentences: remove only clusters or long ones; single "um/uh" sounds
  natural. Hindi "matlab", "toh", "na" are normal speech — keep them.
- Never remove content just for being informal. Never reorder sentences.

Write `WORK/edits.json` (word indices inclusive, from transcript.txt):

```json
{ "remove": [ {"from": 41, "to": 58, "why": "first take of the intro"},
              {"from": 203, "to": 207, "why": "false start"} ],
  "remove_times": [ [61.2, 64.0] ] }
```

`remove_times` (raw second ranges) is optional. Preview the plan:

```bash
$PY "$SKILL/scripts/cut.py" WORK --dry-run --style STYLE --captions yes|no [--no-silence] [--pause 0.15]
```

`--dry-run` writes `cut_plan.json` and prints the summary JSON including
`mistake_cuts` (from_s, to_s, why, removed text). If the user wanted approval,
show that list and wait; adjust `edits.json` if they disagree.

## 4. Cut

```bash
$PY "$SKILL/scripts/cut.py" WORK --style STYLE --captions yes|no [--no-silence] [--pause 0.3] [--min-gap 0.6] [--height 1080]
```

- Silence cutting is energy-based (10 ms frames, adaptive threshold, 60 ms speech
  hold so soft word endings survive) and never cuts through a word Whisper heard.
  `--pause` = seconds of pause left where a long pause was removed (0.3 natural,
  0.15 tight); `--min-gap` = pauses shorter than this are left alone (default 0.6).
- Mistake cuts run from just after the previous kept word to just before the next,
  so joins sound natural. Audio is sliced on the same frame grid with 6 ms fades —
  no clicks. Video is frame-accurate, constant fps (snapped to 24/25/30/50/60),
  scaled/cropped to 16:9.
- Writes `cut.mp4` (1080p by default; `--height 2160` keeps 4K, 720 for smaller),
  `transcript_edited.txt/json` with NEW times, `cut_plan.json`, updates `edit.json`
  (`style`, `captions`, `fps`, `height`, `cut_seconds`), prints summary:
  original/edited/removed seconds, removed by reason, pieces kept.
- No-graphics edit: use `--style warm-canvas` (only sets caption look), then an
  empty story `var EDIT = { D: <cut_seconds>, SPANS: [], draw() {}, score() {} };`
  and go straight to render.
- Limits: 16:9 only (vertical/square sources are center-cropped to 16:9 — for
  vertical reels use the faceless-shorts skill instead). One continuous recording
  per edit; join clips first with ffmpeg if needed.

## 5. The seven styles — when to use each

Read `styles/index.json` for ids/fonts, then the chosen style's `style.md` (look,
rules, sound, helpers) and its `base.js` from the `STYLE:` banner to the end
(helpers + demo scenes). Ignore style.md parts about storyboards, asking for a
topic, the player, target duration or rendering — this skill handles those.
Never reuse a demo's story/topic unless the user's content asks for it.

| id | Family | Use when | Look in one line |
|---|---|---|---|
| `warm-canvas` | Talking Head | Default for talking heads; calm explainers; speaker must stay visible | Full-frame speaker + serif captions, then warm off-white canvas, white cards, speaker in rounded PiP (272×384) |
| `creator-motion-graphics` | Kinetic Type | High-energy business/creator hooks, bold claims, numbers | Near-black, huge Anton caps slamming in, one yellow serif accent word, highlighter, stamps, mockups, grain |
| `clean-tech` | Kinetic Type | Tech/AI/product explainers, calm and credible | Cool off-white dot grid, Inter Tight rising words, white UI cards, one electric-blue accent, green checks |
| `software-walkthrough` | Screen and UI | Tutorials: show the clicks, app flows, automations | Code-drawn app window on gradient desktop, cursor + click ripples, camera zooms, spotlights, step pills |
| `data-story` | Data | Numbers, trends, comparisons — real sourced data only | Deep ink, Archivo + IBM Plex Mono, charts drawing to scale, source line always on screen |
| `chalk-talk` | Hand-Drawn | Teaching an idea step by step, maths, lessons | Long green slate, visible chalk stick writes everything, dust, camera tracks, eraser wipe |
| `pop-info` | Illustrated | Friendly infographic, one idea, character emotion | Flat-vector scene, small character, teal thought bubble with counting number, iris wipe |

Per-style essentials (from each `style.md`, all read in full):

- **Warm Canvas** (`has_aroll: true`, the only one): two modes only. Mode 1 full-frame
  A-roll, at most one centered Fraunces caption (key words sky blue `#4f9cf0`) + small
  side chips. Mode 2 canvas `#f7f5f4`, content in left column `COLX`, PiP right.
  Helpers: `canvasBG(), pip(), fullARoll(), caption(), titleChip(), sideChip(),
  chapterCard(), shadowCard(), tag(), enter(), dashArrow(), cardFooter(), toneText()`,
  icons, `SERIF/SANS/LS`, palette `C`. Gentle motion, no bounce/shake. Sound: paper
  slides, wooden taps, one quiet pad; no chimes/pings/beat. Min sizes at 1280×720:
  headlines ≥52 px, captions ≥60 px, card titles ≥28 px.
- **Creator Motion Graphics**: Anton caps 80–220 px, Instrument Serif italic yellow for
  the one emotional phrase, green only for money/growth, red only for the wrong idea.
  Helpers: `slam, row, swipe, slamMarked, strike, scribble, handArrow, drawYaw, bubble,
  background, finishing, chrome`. Proof = code-drawn mockups with invented names, no
  real logos/people/receipts; label illustrative figures. Hook <2 s, something new
  every 0.5–1.5 s. Also works over footage: `FOOTAGE.full(c)`, darken 55% black, kinetic words on top.
- **Clean Tech**: Inter Tight 800 statements (never all caps), JetBrains Mono labels,
  blue `#2f5bff` only accent, green only for done. Shared ui-kit: `rise, riseLine,
  pillBehind, typed, softCard, checkMark, composite, padBed` + `background, cam,
  promptCard, node`. Clean pushes/zoom-throughs, no glitches. Statements ≥78 px.
- **Software Walkthrough**: invented app only — never copy a real product's UI/name/logo.
  DM Sans/DM Mono, accent `#5b5bf6`, yellow only for spotlight edges. Cursor waypoints
  `CURSOR`, camera `CAM` zooms 1.2–1.6×, every click shows a result within 0.1 s,
  3–5 s per step, dark step pill bottom-left. Helpers: ui-kit + `wallpaper, appWindow,
  spotlight, cursor, titleCard, stepCallout, notification, outroCard` and app pieces.
- **Data Story**: real sourced numbers plotted to scale, no invented values, no cropped
  axes; "Source: …" bottom-left every frame; estimates labelled; if a number cannot be
  verified, ask. One accent per idea (coral main, teal support, sand `#f2c14e` = remember
  this), max three colours. Helpers: ui-kit + `background, source, tag, cam, popAt`
  (monotone curve), `inverseYear, cmpCard`. Headlines ≥50 px, key numbers ≥100 px.
- **Chalk Talk**: one continuous board (2700 wide), no cuts; Cabin Sketch titles, Kalam
  notes; white content, yellow main idea, pink emphasis, blue side notes. Everything is
  chalked on in order by a visible stick with dust; eraser wipes for the takeaway.
  Helpers: `board, tooth, chalkLine, chalkText, layoutText, drawCounter, wipeMask,
  chalkStick, eraser, tray, dust, camAt`. Sound: room tone + chalk scratch, no music.
  Headings ≥90 px, writing ≥56 px.
- **Pop Info**: original flat vector art, no images/outlines/brands; 680×383 design
  space scaled by `renderAt()`; one character with a strong simple emotion; idea in a
  teal bubble with mascot + counting number + pill tag; dotted path, pin, iris wipe.
  Helpers: `drawRoom, drawShelf, drawShopper, drawBubble, drawPath, drawWipe, wobble,
  blink`. Numbers real or clearly framed as examples. Sound soft/toy-like, sparse.

All styles: frame is a pure function of `t`; seeded randomness only; fill the frame;
phone-readable type; each frame well under 50 ms; facts/numbers double-checked.

## 6. Plan the graphics, write story.js

Read in order: (1) `references/story-guide.md` — always; (2) `styles/STYLE/style.md`;
(3) `styles/STYLE/base.js` from the `STYLE:` banner; (4) for Warm Canvas,
`references/example-story-warm-canvas.js` (complete 21.8 s working story);
(5) `WORK/transcript_edited.txt` (or the hand-timed script).

Pick beats where a visual makes the idea clearer: a list, number, comparison,
process, key term, before/after, named tool. Light ≈ one beat per 30–60 s;
medium ≈ one per 15–30 s. Leave personal/emotional lines on plain footage.
Per beat note: start/end, words illustrated, what is on screen, enter/exit.
If check-ins were requested, show the beat table and wait for OK.

### The story.js contract (from story-guide.md + engine/player.js)

Page load order: `styles/<style>/base.js` → your `story.js` → `engine/player.js`.
Design space is always **1280×720**; the renderer upscales sharply (hidpi shim).

```js
var EDIT = {
  D: 312.4,                              // cut.mp4 length = edit.json "cut_seconds"
  SPANS: [[12.1, 18.6], [40.0, 52.3]],   // graphics on screen; outside = plain footage
  draw(ctx, t) { ... },                  // frame t, only called inside a span
  score(k) { ... },                      // all SFX, same times as picture
};
```

- Times are edited-video seconds. Start a span 0.1–0.3 s before the first word it
  illustrates; end when the idea is done; leave plain footage between spans; spans never overlap.
- Every frame is a pure function of `t` (workers draw out of order). Use
  `CM.rng(seed)` / `CM.noise1(seed)`, never `Math.random`. Cache static layers
  once with `CM.layer(w,h)`, not per frame. Keep frames <50 ms.
- Declare `TL`, `CUTS`, `PUNCH`, `SCENES` with `var` if reusing those names
  (base.js declares them `var` so story.js can redefine). Name scene functions
  freshly (`gfxIntro`, `gfxSteps`). Never assign `window.scoreSound`/`window.seek`;
  don't redefine style helpers unless changing them everywhere.
- Devanagari text works in every style (falls back to Noto Sans Devanagari).

Footage helpers (defined by player.js):

```js
FOOTAGE.full(c, z = 1, fx = 0.5, fy = 0.38)   // full frame, zoom z around face point
FOOTAGE.draw(c, x, y, w, h, z, fx, fy)        // cover-fit into any rect (PiP, cards)
gfxInOut(c, t, a, b, drawFn, { type, d })     // full-screen span with entrance/exit:
                                              // type 'push' | 'up' | 'fade' | 'cut', d seconds each
```

Warm Canvas A-roll helpers (`fullARoll`, `pip`, `arollFeed`) already use FOOTAGE —
call them directly. Other styles are full-screen beats wrapped in `gfxInOut`
(voice continues, then cut back to speaker), or use the style's own transitions
inside one span. Useful pattern: one function per beat with local time, a `BEATS`
array mapped to `SPANS`, `draw` dispatching via `gfxInOut`, `score` per beat.

### Engine architecture (so you can debug it)

- `engine/page.html`: template with 1280×720 canvas, preview scrub bar + span marks;
  placeholders filled by `common.build_page()` from `style.json` fonts.
- `engine/player.js`: `FOOTAGE` (a `<video>` in preview, an `<img>` swapped per frame
  when rendering), `gfxInOut` transitions, preview play/scrub/sound, and render hooks
  `__renderFrame(t, jpegB64, quality)`, `__renderStill`, `__renderSfx`, `__sfxChunk`;
  sets `window.__ready` after fonts load. Points Warm Canvas `AR.el` at real footage.
- `engine/hidpi.js`: when `__RENDER.scale > 1`, enlarges canvas backing stores and
  translates transforms/drawImage/patterns/shadows/filters, so 1280×720 code renders
  sharp 1080p (scale 1.5) or 4K (scale 3) unchanged.
- Every `base.js` starts with shared `CM` (`clamp, lerp, span, hash, rng, noise1,
  ez{out3,in3,inout3,outExpo,back,spring}, layer`) and `SFX` (Web Audio, no files:
  `kit/live/render/hz`; kit has `play, voice, hiss, music, drone, duck, finish`).
  Named sounds: `slam, boom, pop, tick, click, whoosh, riser, glitch, ping, send,
  keys, marker, strike, tapeStop, stamp, shimmer, sparkle`. Clean/data/software/warm
  also include a ui-kit (`rise, riseLine, pillBehind, typed, softCard, checkMark,
  composite, padBed`, …). After the `STYLE:` banner: palette `C`, helpers, demo
  scenes, `explainer`, `scoreSound` — a worked example to copy patterns from.
- Fonts: `assets/fonts/fonts.css` (241 embedded `@font-face` rules, 4.7 MB) for the
  browser; `assets/fonts/ttf/` (12 files) copied to `WORK/.fonts` for caption burn-in.

### Sound rules

- `score(k)`: `k.play(name, t, opts)` plus `k.voice()`, `k.hiss()`, `k.drone()`,
  `k.music()`. Each style's demo `scoreSound` shows its palette.
- Mix always renders in voiceover mode: music bus low, `soft` sounds at 55%.
  Sparse: one sound per visual event that deserves one, never more than two at once.
- No chimes, bells, pings, sparkles or high-pitched game pops (`ping`, `shimmer`,
  `sparkle`, `pop`) under speech, and no music beat under speech — even though the
  kit contains them. (Style demos for full-mix/no-voiceover may use more; when a
  real voice is present, the voiceover rule wins.)
- Every sound time comes from the same `TL` numbers as the picture.

### Taste rules

- Graphics only where they communicate: list, number, comparison, process,
  definition, before/after. Never decoration. Plenty of video stays plain footage.
- Never a small coloured label/tag above a title; supporting text below or beside.
- One idea per beat; on-screen words short (2–6 words), spelled as spoken.
- Facts/numbers shown must match what the speaker said / verified sources.

### This user's reel formula (apply on top)

- Hook in the first 2 seconds; a new beat every 5–10 seconds so viewers don't scroll;
  one visual motif + colour world; a middle twist; end on a cliffhanger / Part 2 pull.
- Voice-first, dialogue-led: voice above music/SFX always; low underscore only.
  If the user supplies real talking-head audio, keep their voice — never replace it
  with TTS. Piper TTS only when no voice was supplied, and say so.
- Character consistency is non-negotiable: reuse locked character descriptions
  verbatim in every scene/prompt (e.g. Ike Dragon, Aryan, Veer/Adi locks in memory).
- Simple English / Hindi (Hinglish) wording; short lines. Confirm format/scope in
  one short line before generating; deliver partial batches early on long renders.

### Hand-built project (no Whisper) — exact shape that worked here

`WORK/` needs `cut.mp4`, `story.js`, and `edit.json`:

```json
{"style": "warm-canvas", "captions": false, "fps": 24, "height": 720, "cut_seconds": 20.0}
```

Set `EDIT.D` to `cut_seconds`. `render.py` warns if `EDIT.D` and `cut.mp4` duration
differ by more than 0.6 s.

## 7. Check, stills, preview — look before rendering

```bash
$PY "$SKILL/scripts/render.py" WORK --check          # loads page; JSON: ok, duration, spans, graphics_seconds, output size
$PY "$SKILL/scripts/render.py" WORK --stills auto    # 3 stills per span -> WORK/stills/contact.png
$PY "$SKILL/scripts/render.py" WORK --stills 2,7,14,18   # stills at chosen seconds
```

Open `WORK/stills/contact.png` and actually look at it: clipped/overlapping text,
small type, graphics covering the face, off-style colours, wrong words. Fix and
repeat until right. Show the contact sheet to the user if check-ins were requested.
Optional live preview with sound (unverified on this machine; run in background,
share the printed localhost link, default port 8765):

```bash
$PY "$SKILL/scripts/preview.py" WORK [--no-open]
```

## 8. Render

```bash
$PY "$SKILL/scripts/render.py" WORK [--out final.mp4] [--height 720|1080|1440|2160]
    [--preset veryfast|slow] [--crf 18] [--sfx-gain 1.0] [--workers N]
    [--no-captions] [--no-normalize]
```

Exact command that produced the verified video here:

```bash
PY=~/workspace/your_files/skill-videos/.venv/bin/python
SKILL=~/workspace/custom-skills/ai-video-editor
$PY $SKILL/scripts/render.py ~/workspace/your_files/skill-videos/ai-video-editor/project \
  --check
$PY $SKILL/scripts/render.py ~/workspace/your_files/skill-videos/ai-video-editor/project \
  --stills 2,7,14,18
$PY $SKILL/scripts/render.py ~/workspace/your_files/skill-videos/ai-video-editor/project \
  --out ../ai-editor-hackathon-agent.mp4 --height 720
```

How it works: serves WORK + skill on localhost, opens parallel Playwright pages
(default workers = half CPU cores, max 4; spans chunked at 240 frames), feeds each
graphics frame the exact cut-footage JPEG, encodes chunks with x264, renders SFX
offline at 48 kHz, overlays chunks on `cut.mp4`, burns captions if on, mixes voice
(`cut.wav` if present, else cut.mp4 audio) + effects, loudness-normalizes to
**-14 LUFS** (TP -1.5, LRA 11) with a 0.97 limiter, AAC 192k, faststart MP4.
Plain-footage spans cost nothing extra; expect a few graphics frames/sec on a laptop.
`--preset slow` = smaller/slightly better file; `--sfx-gain 0.7` = quieter effects;
`--no-normalize` keeps original loudness. Prints JSON `{output, seconds, sfx_peak}`.
Tell the user where the file is, how much was cut, and what graphics were added.

## 9. Captions pipeline

- On when `edit.json` `captions: true` (set via `cut.py --captions yes`) and
  `--no-captions` not passed. `render.py` then calls `scripts/captions.py`
  automatically; run it alone only to inspect `captions.ass` (unverified here):
  `$PY "$SKILL/scripts/captions.py" WORK`.
- Text from `transcript_edited.json` words; chunks of ≤5 words / ≤30 chars, split on
  >0.45 s gaps and sentence punctuation; current word highlighted; hidden while
  graphics are on screen (inside `EDIT.SPANS` ±0.05 s).
- Per-style font/size/colours (at 1080p): creator Inter-800 74 uppercase yellow
  highlight; warm Fraunces-600 80 blue; clean InterTight-800 74; software DM Sans-700
  72; data Archivo-800 74 coral; chalk Kalam-700 82; pop Fredoka-700 78.
  Devanagari words switch to Noto Sans Devanagari 700 (Kalam for chalk).
- Fix a misheard word: edit its `"w"` in `transcript_edited.json`, or add `"cap"`
  (shown instead of `"w"`). Hindi in Roman letters: add `"cap"` with Roman spelling
  to each word. Then re-render; nothing else needs redoing.

## 10. Fixing things later

- Cut is wrong: edit `edits.json` (or `--no-silence` / another `--pause`), re-run
  `cut.py`, re-read `transcript_edited.txt`, shift story times if words moved, re-render.
- Only graphics changed: edit `story.js`, re-run `render.py` only.
- Caption word wrong: edit `transcript_edited.json` (`w`/`cap`), re-render.

## 11. Quality checks before delivering (always)

1. `ffprobe` the output: duration matches `EDIT.D`, 16:9 size as intended, fps,
   H.264 video + AAC audio present. Example:
   `ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 final.mp4`
2. Frame check: extract/inspect stills at hook, each beat, and ending
   (`render.py --stills …` contact sheet, or ffmpeg thumbnails of final.mp4).
   No clipped text, no face covered, readable on a phone.
3. Loudness/voice: voice clearly above music/SFX; render normalized to -14 LUFS
   unless `--no-normalize`. If in doubt check with
   `ffmpeg -i final.mp4 -af loudnorm=print_format=json -f null -` (unverified here)
   and listen/verify an audio stream exists — never deliver a silent video as finished.
4. Sync: graphics/SFX land on the words they illustrate; captions match speech.
5. Honesty: state if footage/presenter/voice was synthesized placeholder, if
   Whisper was unavailable and timings were hand-made, and exact output path/size/duration.

## 12. Gotchas

- System Python is PEP-668 locked; always use the venv `PY`. `setup.py` falls back to
  `--break-system-packages` — do not let it do that to system Python here.
- faster-whisper missing + model downloads (0.5–1.6 GB) + CPU turbo slowness: ask first.
- `EDIT.D` must equal `cut_seconds`; mismatch >0.6 s warns, graphics drift otherwise.
- Spans overlapping or extending past `D` break compositing; keep them sorted, disjoint.
- `Math.random` in story.js = flickering/non-deterministic frames across workers.
- Redefining `TL/CUTS/PUNCH/SCENES` with `const` throws; use `var`. Assigning
  `window.scoreSound`/`window.seek` breaks the player.
- Vertical/square source is center-cropped to 16:9 by `cut.py` — warn the user;
  vertical reels belong to faceless-shorts, not this skill.
- Long videos: agent reads full transcript + writes graphics code — heavy usage;
  graphics render is a few fps, so warn before rendering long spans; deliver stills first.
- Captions need `transcript_edited.json`; hand-built projects without it must keep
  captions off or supply that file.
- `render.py` error "no style chosen" / "cut.mp4 not found" / "story.js not found":
  fix `edit.json` / WORK contents; its hint mentioning `story_tools.py` is stale —
  no such script exists in this folder.
- Preview server binds 127.0.0.1 only; share the printed link, stop it when done.

## 13. Safety and boundaries

- No secrets/API keys in chat, story.js, or project files; this skill needs none —
  everything is local and free. No paid services, uploads, or publishing without
  the user's explicit approval; confirm before posting anywhere.
- No real logos, brand names, real people, or fake receipts/messages in mockups
  (Creator/Software/Clean Tech); invented generic names only. Data Story numbers
  must be real and sourced, or labelled estimates/examples.
- Never present synthesized placeholder presenter footage or Piper TTS as the
  user's own recording/voice. Label it placeholder every time.
- Keep the user's footage local; do not upload it to third-party services.
- Do not install packages/models or change system state without asking (§0).

## File map (see INVENTORY.md for the full table)

- `SKILL.original.md` upstream skill (untouched) · `README.md` user summary ·
  `requirements.txt` faster-whisper/playwright/numpy/pillow
- `references/story-guide.md` story contract · `references/example-story-warm-canvas.js`
- `engine/page.html` template · `engine/player.js` FOOTAGE/gfxInOut/render hooks ·
  `engine/hidpi.js` sharp upscale shim
- `scripts/setup.py` check/install · `transcribe.py` Whisper · `cut.py` silence/mistakes ·
  `render.py` frames+SFX+mix · `captions.py` ASS captions · `preview.py` localhost preview ·
  `common.py` shared helpers/server
- `styles/index.json` + 7 × (`style.md`, `style.json`, `base.js`)
- `assets/fonts/fonts.css` embedded webfonts · `assets/fonts/ttf/` caption fonts ·
  `assets/fonts/web/` Devanagari woff2
