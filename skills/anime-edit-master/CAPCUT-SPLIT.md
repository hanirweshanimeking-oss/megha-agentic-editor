# CAPCUT-SPLIT — Split-Panel / Grid / Tier-Board Layouts (shipped: 4 presets)

Status: **shipped** (B13-B engine 2026-12-16; presets since): preset
field `layout {type: duo-stack|manga3|grid4|tier4, gutter, gutter_color}` +
CLI `--split/--split-gutter/--split off`, first N ordered `--clips` as
cells for the whole beat-rounded duration, xstack + black cover-box
beat reveal (§7 order), report `layout` object. **Preset-real in 4 of
49 presets:** `capcut-split-duo` (`duo-stack`), `capcut-manga-panels`
(`manga3`), `capcut-grid4-recap` (`grid4`), `capcut-tier-list`
(`tier4` S/A/B/C rows, position only — no tier letters, header
column, rank badges or per-row labels) — route via
`templates/ROUTING.md`; hero accents do not combine (explicit errors). Synthetic
smoke / pixel checks cover all four layouts (tier4 in
`templates/tests/test_templates.py`); taste with real clips is still
unjudged. The rest of this doc (labelled tier boards, duo-side,
strips, feature+3, collapse exit, pop/flash) remains proposal.
Style/layout research for anime reels. No paid tools, no installs, no
downloaded/copyrighted assets. All geometry is for a **1080×1920 (9:16)**
canvas.

## 1. What the research says (paraphrased)

- **Templates vs manual split.** CapCut collage templates give fixed slots
  (2, 3, 4, even 19 clips) with fixed durations; building a split manually
  from separate overlay layers is the route when you need control over each
  panel's size, position, start time, duration and audio. A still collage, an
  animated template and a true split screen can look identical in one frame
  but behave very differently over time.
  https://capcutguide.com/capcut-collage-templates/
- **Manual CapCut method.** Lock the project ratio to 9:16 first, put the
  extra clips on overlay tracks, pinch/resize each into its section, then use
  the **Mask** tool (Rectangle or Split) to crop each layer cleanly into its
  panel so layers don't overlap messily. Stack vertically (top/middle/bottom)
  or side-by-side into a grid.
  https://editing4uu.com/khalak-dikhla-ja-viral-reelscapcut-template/
  https://www.anyrec.io/how-to-make-a-split-screen-video/
- **Choosing 2 / 3 / 4.** Two-up suits comparing two subjects (vertical
  divider for portraits, stacked panels give landscape clips more width).
  Three-grid suits three equal-weight moments, but each panel is small on a
  phone — avoid distant faces and text-heavy frames. Four-grid suits a
  balanced set of simple subjects; four busy scenes in 9:16 go unreadable.
  A "feature + support" layout (one hero panel, smaller context panels) is
  the escape hatch when one clip deserves most of the canvas.
  https://capcutguide.com/capcut-collage-templates/
- **Multi-panel storytelling.** Side-by-side, 3-up and 4-grid layouts work
  when every panel contributes to one idea; keep subject eye-lines at similar
  heights across panels, snap edits to the same timecode, use minimal
  borders, mark musical beats and trim so panel movements land together,
  keyframe matched pans/zooms across tiles, and keep captions from covering
  key detail in any panel.
  https://www.capcut.com/ideas/seedance-2-0-for-split-screen-editing
- **Manga/comic panels in CapCut.** Build the page manually: base clip on the
  main track, second/third clips as overlays, Rectangle mask on each,
  resized/positioned into comic panels. Keyframe panel scale (small → larger
  over ~1 s) so panels move instead of sitting still; add speech-bubble style
  text for dialogue/action words; comic/halftone effects and wipe/page-turn/
  zoom transitions sell the page feel. Panel layout guides the eye in comics;
  in video, timing rhythm does the same job.
  https://capcutmoda.com/blogs/how-to-make-a-comic-video-in-capcut/
- **Mask craft.** A split needs at least two aligned layers; Linear/Mirror
  masks make the classic split/clone seam, feathering softens the seam, and
  keyframes are required if the subject (or seam) moves. Timeline snapping
  keeps overlay clips aligned.
  https://editlogic.io/creative-video-masking-split-screen-overlays-in-capcut-desktop/
- **ffmpeg stacking rules.** `hstack` = side by side (all inputs same
  **height** + pixel format), `vstack` = top-to-bottom (same **width** +
  format), `xstack` = arbitrary layout via explicit `layout=x_y|...`
  top-left coordinates (with `w0`/`h0` = width/height of input 0), plus a
  `fill` colour for uncovered pixels. None of them resize anything —
  normalize (scale/crop/fps/format/SAR) every input first, keep tile
  dimensions even for yuv420p/libx264, and use `shortest=1` or the shorter
  clip freezes on its last frame.
  https://www.ffmpeg-cookbook.com/en/articles/side-by-side-video/
  https://www.ffmpeg-micro.com/blog/put-two-videos-side-by-side-with-ffmpeg-hstack-vstack-xstack
  https://dankdev.com/Blog/ffmpeg-side-by-side-videos

## 2. Shared rules (all layouts)

- **Canvas:** 1080×1920, 30 fps assumed. Every cell dimension **even**
  (yuv420p). Cell coordinates below are `(x, y, w, h)`, origin top-left.
- **Gutter:** default **12 px** black (manga ink line). 0 px = seamless
  CapCut-collage look; 8 px = thin; 16–24 px = bold manga page. White
  gutter reads as paper/manga page, black reads as cinematic. Pick one per
  reel; don't mix.
- **Border option:** instead of gutter gaps, draw a 4–6 px `drawbox` frame
  inside each cell edge after stacking (keeps cells full-size).
- **Normalize every clip to its cell** (crop-to-fill, never stretch):
  `scale=W:H:force_original_aspect_ratio=increase,crop=W:H,setsar=1,fps=30,format=yuv420p`
  Bias the crop toward faces: `crop=W:H:(iw-ow)/2:(ih-oh)*0.3` keeps heads
  in frame better than a dead-centre crop for portrait cells.
- **Eye-line matching:** faces at similar heights across panels; a panel
  whose eyes sit much lower/higher than its neighbour looks like a mistake.
- **One colour world:** grade panels to match before stacking; a split makes
  mismatched colour/brightness twice as obvious.
- **Busy-ness budget:** total motion across panels is what the eye reads.
  4-grid = 4 simple, large-subject clips. If a clip needs reading (small
  face, detail), it doesn't belong in a quarter panel — promote it to hero
  or full-screen.
- **Audio:** one track only (the song). Panel clips are muted; their
  internal action peaks are trimmed to land on beats instead.

## 3. Layout A — 2-split duo (VS / pair)

Best for: two characters, before/after, form vs form, reaction pair.

**A1. Stacked (default for landscape-ish clips)** — each panel 1080×960
(9:8, generous width):

| Cell | x | y | w | h |
|---|---|---|---|---|
| Top | 0 | 0 | 1080 | 960 |
| Bottom | 0 | 960 | 1080 | 960 |

Gutter-12 variant: panels 1080×954 at y=0 and y=966, black strip y=954–965.

**A2. Side-by-side (portrait clips / face-off)** — each panel 540×1920
(very narrow 9:32; faces and vertical action only):

| Cell | x | y | w | h |
|---|---|---|---|---|
| Left | 0 | 0 | 540 | 1920 |
| Right | 540 | 0 | 540 | 1920 |

Gutter-12 variant: panels 534×1920 at x=0 and x=546.

**A3. Asymmetric duo 60/40 (hero + support):** hero 1080×1152 at y=0,
support 1080×768 at y=1152. Use when one character is the subject and the
other is context/reaction.

Centre seam is where a "VS" badge / name pair / caption line naturally sits
(see §7) — design the seam as a feature, not an accident.

## 4. Layout B — 3-panel manga

Best for: build-up → action → reaction; three forms/stages; manga-page feel.

**B1. Hero + 2 (recommended manga page):**

| Cell | x | y | w | h |
|---|---|---|---|---|
| Hero (top) | 0 | 0 | 1080 | 960 |
| Bottom-left | 0 | 960 | 540 | 960 |
| Bottom-right | 540 | 960 | 540 | 960 |

Gutter-12 variant (tested, §8): hero 1080×954 at (0,0); bottom cells
534×954 at (0,966) and (546,966); `xstack … fill=black` paints the gutters.

**B2. Three stacked strips:** 1080×640 each at y=0 / 640 / 1280.
Gutter-12: 1080×632 at y=0 / 644 / 1288. Strips are wide and short — good
for eyes/weapon/landscape detail shots, bad for full bodies.

**B3. Tall-left + 2 right:** left 540×1920; right cells 540×960 at
(540,0) and (540,960). Mirror it (tall-right) to flip reading direction.
Gutter-12: left 534×1920; right 534×954 at (546,0) and (546,966).

Manga dressing (style only, drawn/generated by us — no template assets):
white gutter + black cell borders, one short speech-bubble line per panel
max, halftone/speed-line overlay kept subtle, panel scale-pop on reveal
(§6). Don't dress every panel — one dressed panel per page reads stronger.

## 5. Layout C — 4-grid

Best for: four forms, four characters, "all of them" moment, tier teaser.

**C1. 2×2 grid (default):** cells 540×960 at (0,0), (540,0), (0,960),
(540,960). Gutter-12 variant (tested, §8): cells **534×954** at (0,0),
(546,0), (0,966), (546,966), `fill=black`.

**C2. Four stacked strips:** 1080×480 each at y=0/480/960/1440.
Gutter-8 (12 gives odd 471): 1080×474 at y=0/482/964/1446.
Strips suit eye close-ups / aura colours / name cards, not action.

**C3. Feature + 3:** hero 1080×1080 top; three cells 360×840 at
(0,1080), (360,1080), (720,1080). Hero carries the moment, trio is chorus.

Warning from research + common sense: four busy action clips at 540×960
each are unreadable on a phone. 4-grid clips must be simple, big-subject,
and colour-separated (different aura/background colour per cell helps the
eye parse the grid instantly).

## 6. Layout D — Tier board

Shipped subset: `capcut-tier-list` (`tier4`) — four full-width
S/A/B/C rows, one clip per row, covers lift C→B→A→S last;
**position only, no labels** (no S/A/B/C letters, header/label
column, rank badges or per-row names). D1–D3 below are the
labelled-board proposal beyond that shipped subset.

Best for: power ranking, "strongest forms", S/A/B/C reveal countdown.

**D1. Header + 4 rows × (label + 3 tiles)** (tested geometry, §8):

| Element | x | y | w | h |
|---|---|---|---|---|
| Title header | 0 | 0 | 1080 | 240 |
| Row r (r=0..3) | 0 | 240 + 420·r | 1080 | 420 |
| └ Tier label (S/A/B/C) | 0 | row y | 180 | 420 |
| └ Tile 1 / 2 / 3 | 180 / 480 / 780 | row y | 300 | 420 |

240 + 4×420 = 1920 exactly. Tiles are 300×420 (5:7 portrait — face/upper
body crops). Fewer than 3 characters in a row: leave the tile as dark
silhouette/empty panel, don't stretch the others (grid discipline is the
look). More than 3: shrink to 4 tiles of 225×420 (180 + 4×225 = 1080) —
225 px wide is face-only territory; prefer cutting characters.

**D2. No-header 4-row board:** rows 1080×480 (label 180 + 3 tiles
300×480). Title becomes an overlay caption instead. Bigger tiles, but the
title then fights the top row for space — D1 is cleaner.

**D3. 3-row big board:** header 240 + 3 rows × 560; label 240 wide +
3 tiles 280×560 (240 + 3×280 = 1080). For S/A/B only, when tiles need to
breathe.

Tier label colours: one flat colour per row (S gold/red, A purple, B blue,
C grey is a common convention — ours to choose per reel, keep contrast with
the letter). Row background slightly darker than tiles so tiles pop.

## 7. Beat reveal order

Panels should **arrive on beats**, not all be present from frame 1 — the
reveal sequence is the dopamine mechanic. Unrevealed cells show: black,
dark blurred version of the clip, or silhouette. Blurred-dark reads best
(promises content without giving it away).

| Layout | Reveal order | Why |
|---|---|---|
| A duo | Panel 1 on beat 1 → panel 2 on beat 2 → VS badge/caption pop on beat 3 → both punch-zoom/flash on drop | Contrast lands as a one-two |
| A duo (alt) | Both simultaneously on the drop | Only when the pair *is* the hook (frame-1 hook rule) |
| B manga hero+2 | Bottom-left → bottom-right → **hero last** | Small panels build, hero pays off; reading order still ends on hero |
| B strips | Top → middle → bottom (reading order) | Manga page read |
| C 4-grid | TL → TR → BL → BR (Z-order), one per beat; all four flash/zoom together on the drop beat after | Eye path is predictable; group hit is the payoff |
| C 4-grid (alt) | Diagonal pairs (TL+BR, then TR+BL) | Faster, two beats; good at high BPM |
| D tier | **Bottom row first, rising to S last**; within a row, tiles left→right on sub-beats or whole row at once | Countdown logic — S-tier is the cliffhanger/payoff |
| Any | Final beat: collapse to one panel full-screen (hero clip continues) | Grid is a build; full-screen is the release. Don't end on the grid unless it's a loop frame |

Timing guidance:
- One reveal per beat at moderate tempo; at fast phonk tempos use every
  2 beats per panel or diagonal pairs — a reveal the eye can't register is
  just flicker.
- Trim each panel clip so its internal action peak (hit, eye flare, aura
  burst) lands **on or just after** its reveal beat, not before it.
- Reveal animation: 3–5 frame scale-pop (panel scales 1.06→1.0) or a
  2-frame white flash on the cell border. Longer animations smear the beat.
- Hold the completed grid at least ~0.5 s before collapsing/exiting, or the
  viewer never reads the full composition.

Implementation options (proposal, cheapest first):
1. **Cover boxes:** render full grid, overlay a black/blurred box per cell
   with `drawbox … :enable='lt(t,REVEAL_T)'`. Clip plays underneath unseen,
   so trim offsets must account for hidden play time. Cheap, one pass.
2. **Segment render:** render one segment per reveal state (state changes
   only on beats), concat. Exact control, more renders, but each segment
   is short. Recommended for tier boards (many states).
3. **Overlay enables:** base = empty board, each panel clip overlaid with
   `overlay=x:y:enable='gte(t,REVEAL_T)'` and its own `setpts` offset so
   the clip starts at reveal. Middle cost, cleanest timing semantics.

## 8. Text-safe zones

Platform UI (top bar, right-side action rail, bottom caption/profile area)
varies by app and version — these are **conservative design margins, not an
official spec**. Verify on a real phone preview before publishing.

- Keep essential text inside **x ∈ [64, 880], y ∈ [260, 1400]** approx.
  Right rail (like/comment/share) eats the right ~160 px in the lower
  two-thirds; bottom ~420 px carries caption/profile/music ticker; top
  ~240 px carries status/search UI.
- **Panel labels** (names, VS, tier letters): inset ≥28 px from cell edges,
  never straddling a gutter unless it's the deliberate centre badge.
  Minimum readable label size at 1080 wide: ~44 px font for names,
  ~64 px+ for the main caption/hook line.
- **Main caption** in split layouts: place it on the horizontal seam
  (duo A1 seam y=960; manga B1 seam y=960; 4-grid C1 seam y=960) — the seam
  band is the one place text doesn't cover a face in any panel. Centre it
  horizontally but shift left of the right rail (centre ≈ x 470, not 540).
- **Tier board:** title inside the 240 px header (but header top 240 px is
  partly under top UI — keep title text in y ∈ [90, 230] of the header, or
  accept it as decoration and repeat the hook in the seam caption).
  Tier letters centred in the 180 px label column are safe (left side).
- Speech bubbles (manga): inside their panel, top corner, tail toward the
  speaker; one short line; never crossing into a neighbouring panel.

## 9. ffmpeg chains (proposal patterns)

Normalize helper (per clip, W/H = its cell size):
`[i:v]trim=START:END,setpts=PTS-STARTPTS,scale=W:H:force_original_aspect_ratio=increase,crop=W:H,setsar=1,fps=30,format=yuv420p[ci]`

**A1 duo stacked, gutter 12** (vstack needs equal widths; gutter is an
explicit black strip input):
```
[0:v]…scale=1080:954…[a];[1:v]…scale=1080:954…[b];
color=c=black:s=1080x12:r=30[g];
[a][g][b]vstack=inputs=3:shortest=1[v]
```
**A2 duo side-by-side:** same shape with `hstack`, cells 534×1920,
gutter strip 12×1920. (`hstack` needs equal heights.)

**B1 manga hero+2 / C1 4-grid** (xstack, gutter via offsets + fill):
```
[a][b][c]xstack=inputs=3:layout=0_0|0_966|546_966:fill=black:shortest=1[v]
[a][b][c][d]xstack=inputs=4:layout=0_0|546_0|0_966|546_966:fill=black:shortest=1[v]
```
**B2/C2 strips:** `vstack=inputs=3|4` of 1080-wide cells (+ gutter strips).
**B3 tall+2:** `xstack=inputs=3:layout=0_0|546_0|546_966:fill=black`.

**D1 tier board:** build each row with `hstack` (label + 3 tiles, all
420 high), then `vstack` header + 4 rows (all 1080 wide):
```
[lbl][t1][t2][t3]hstack=inputs=4:shortest=1[row0]; … rows 1–3 …
[hdr][row0][row1][row2][row3]vstack=inputs=5:shortest=1[v]
```
⚠ **Label-reuse trap (hit in testing):** a filter output label can be
consumed only once. Reusing `[row]` four times in one `vstack` silently
produced a 1080×1380 output instead of erroring. To reuse a stream, insert
`split=4[r1][r2][r3][r4]` first. In real renders each row is built from
different clips anyway, so this only bites placeholder/test graphs.

General: `shortest=1` on every stack (or pre-trim all panels to identical
duration — preferred, since reveal timing is planned). Map audio from the
song input separately; panel audio is dropped.

## 10. Synthetic test (run 2026-12-16, ffmpeg 8.1.2)

Colour-source panels (no real clips), ultrafast/crf18, outputs in
`/tmp/split-test/` (scratch, not deliverables):

| Test | Chain | Result |
|---|---|---|
| C1 4-grid gutter-12 | 4× `color` 534×954 → `xstack layout=0_0\|546_0\|0_966\|546_966:fill=black`, 2 s | ✅ 1080×1920, 30 fps, 60 frames |
| A1 duo stacked gutter-12 | 2× 1080×954 + 1080×12 black strip → `vstack=inputs=3`, 1 s | ✅ 1080×1920, 30 frames |
| B1 manga hero+2 gutter-12 | 1080×954 + 2× 534×954 → `xstack layout=0_0\|0_966\|546_966:fill=black`, 1 s | ✅ 1080×1920, 30 frames |
| D1 tier (first attempt) | header + `[row]` reused ×4 → `vstack=inputs=5` | ⚠ 1080×**1380** — label reuse silently wrong (see §9) |
| D1 tier (fixed) | same + `split=4` before `vstack` | ✅ 1080×1920, 30 frames |

Pixel check on extracted grid4 frame (PIL): TL red (253,0,0), TR green
(0,127,0), BL blue (0,0,254), BR yellow (253,253,0) at cell centres;
vertical gutter pixel (540,477) and horizontal gutter pixel (267,960) both
black (0,0,0) — geometry and gutter placement exact.

## 11. Preset design proposal (subset implemented: type/gutter/gutter_color)

A preset is data, not code — one JSON object per layout, consumed later by
whatever renderer is approved:

```json
{
  "name": "manga-hero2",
  "canvas": [1080, 1920],
  "gutter": 12,
  "gutter_color": "black",
  "border": {"width": 0, "color": "white"},
  "cells": [
    {"id": "hero", "x": 0,   "y": 0,   "w": 1080, "h": 954, "role": "hero",    "reveal_beat": 3},
    {"id": "bl",   "x": 0,   "y": 966, "w": 534,  "h": 954, "role": "support", "reveal_beat": 1},
    {"id": "br",   "x": 546, "y": 966, "w": 534,  "h": 954, "role": "support", "reveal_beat": 2}
  ],
  "reveal": {"mode": "cover|segment|overlay", "hidden": "blur-dark",
             "pop_frames": 4, "hold_after_complete_s": 0.5,
             "exit": "collapse-to-hero|hold|loop-frame"},
  "caption": {"anchor": "seam", "y": 960, "center_x": 470, "max_width": 820},
  "labels": {"inset": 28, "min_font_px": 44}
}
```

Preset catalogue to define: `duo-stack`, `duo-side`, `duo-6040`,
`manga-hero2`, `manga-strips3`, `manga-tall-left`, `grid4`, `strips4`,
`feature3`, `tier4x3`, `tier3x3`. Validation rules for a future loader:
all cell dims even; cells + gutters tile the canvas exactly (no overlaps,
no uncovered pixels except declared gutter/fill); reveal_beat values are a
permutation of 1..N (or explicit simultaneous groups); caption anchor
inside text-safe zone; role `hero` appears at most once.

## 12. Honest gaps

- **Geometry proven, taste not.** Synthetic colour panels prove the maths
  and chains; whether any layout looks SSS-level with real clips (crop
  choices, eye-lines, colour match, busy-ness) is unjudged until rendered
  with real footage and reviewed against a reference.
- **Reveal timing synthetic-tested only.** Cover mode is implemented and
  pixel-verified on colour clips (covers lift on beats); beat-reveal feel
  (pop frames, hold length) needs a real-song test. Segment/overlay modes
  remain designed, not rendered.
- **Text-safe margins are estimates**, not platform specs; UI overlays
  differ per app/version/device. Needs on-phone verification.
- **CapCut parity is manual-equivalent only.** This doc mirrors what
  CapCut templates/masks do; it does not reproduce CapCut's proprietary
  template animations, and no CapCut template assets were used or copied.
- **Crop intelligence absent.** Centre/head-biased crop is a heuristic;
  face-aware crop per panel (so faces survive 534-px-wide cells) is future
  work, as is automatic eye-line alignment.
- **Tier tiles at 300×420** will crop most action clips to faces; whether
  stills/portraits beat moving clips in tier tiles is an open taste call.
- Engine subset built (see status header): `layout{type,gutter,gutter_color}`
  for duo-stack/manga3/grid4/tier4 with cover reveal (tier4
  position only, no labels). The full §11 schema
  (cells/reveal/caption/labels objects, labelled-tier/strips/feature
  layouts, collapse exit, pop frames) is still proposal.
