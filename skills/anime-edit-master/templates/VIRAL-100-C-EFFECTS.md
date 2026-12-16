# VIRAL-100-C — Effects / Styles (Entries 68–100)

Part C of the 100-entry viral anime-reel library. **Style lessons only:**
no assets, downloads, installs, paid tools, or copied templates. Every
effect below is paraphrased from public editing practice and rewritten as
an original, asset-free approximation for this skill's FFmpeg engine.

## How to read each entry

- **Visual** — what the viewer actually sees, and when it earns its place.
- **FFmpeg approx** — a starting filter sketch, not a tested command.
  Dry-run once on the local build; filter availability varies. `IN` = one
  clip slot, `t` = seconds inside the slot, beat times come from the
  measured beat grid. Keep the effect's peak centred on a beat.
- **Equivalent** — closest existing preset in `presets/`, plus the grade
  (`contrast / saturation / brightness / warm|cool / hue / vignette /
  sharpen`) and caption (`pop`, `colors`, `line_y`, sizes) settings that
  carry the same look inside `render_template.py` today.
- **Gap / honest no-equivalent** — what FFmpeg or the current engine
  cannot truly do. Never sell the approximation as the real thing.

Stacking rule: one colour world per reel, at most 2–3 effects at once
(e.g. grade + glow + grain), everything else is noise. Captions stay
real lyrics, synced word-for-word, in the reference style — effects
never excuse wrong or boring captions.

---

## 68. Soft Bloom Glow (Dreamy Halo)

- **Visual:** Highlights bleed into a soft halo; skin, eyes, blades and
  sky feel luminous. The default "pretty" finish for romantic, sad and
  slowed edits; stronger on the payoff shot only.
- **FFmpeg approx:** Split, blur one copy, screen it back:
  `[0]split[a][b];[b]gblur=sigma=25:steps=4[g];[a][g]blend=all_mode=screen:all_opacity=0.15`.
  Stronger music-video bloom: `sigma=40`, opacity `0.25`. Threshold the
  glow copy first (`curves` lifting only highlights) so shadows stay clean.
- **Equivalent:** `capcut-flash-glow-reveal` (payoff) or
  `capcut-aesthetic-lofi` (gentle). Grade: contrast 1.03–1.08,
  saturation 1.14–1.22, brightness +0.02, warm, vignette. Captions:
  soft white pop, no neon colours.
- **Gap:** Engine has no bloom pass; preset only implies it via grade.
  Whole-frame bloom also glows captions if applied after text — apply
  before caption burn-in.

## 69. Hard Aura Outline (Glowing Character Edge)

- **Visual:** A bright coloured rim traces the character silhouette
  against a darkened background — the viral "aura" still/montage look.
  One character, one aura colour, held 2–4 beats.
- **FFmpeg approx:** Needs a subject matte (alpha). With a matte:
  `[matte]gblur=sigma=8,curves=all='0/0 0.5/1 1/1',colorize` tinted to
  aura colour, screened under the sharp subject over a darkened,
  blurred background copy (`eq=brightness=-0.25,gblur=sigma=20`).
  Pulse: opacity `0.7+0.3*sin(2*PI*t/beat)`.
- **Equivalent:** `capcut-dark-villain-aura` / `capcut-slowed-aura`.
  Grade: contrast 1.16–1.22, saturation 1.05–1.28, brightness −0.06…−0.09,
  cool, vignette, sharpen. Captions: single aura-matching colour + white.
- **Gap / honest no-equivalent:** FFmpeg cannot segment a moving anime
  character. Without a supplied matte or a clip already shot on black,
  there is **no true aura outline** — only dark grade + vignette theatre,
  plus the engine-real `overlay{type:aura}` fixed-violet face-clear
  wash (preset-real `capcut-slowed-aura` aura@0.35, cap 0.5 warning,
  checked 2026-12-16, overlays 13/49 after travel+nature+food+alt), which is a whole-canvas wash,
  **not a matte/rim**. Do not fake an outline with whole-frame glow
  or the wash and call it aura outline. Matte workflow/lessons and
  honest routes: `../CAPCUT-MASK.md` B44-C.

## 70. Flaming / Liquid Aura (Energy Field)

- **Visual:** The outline boils and ripples like fire or liquid energy
  around the body; colour shifts blue→purple→pink across cuts. Peak
  power-up / villain-reveal moment, 1–2 beats, never the whole reel.
- **FFmpeg approx:** Matte from entry 69, then distort the glow layer:
  `displace` driven by a scrolling noise source, or time-varying
  `gblur=sigma='6+4*sin(2*PI*t*2)'` plus `hue=h='20*sin(2*PI*t)'` on the
  aura layer only, screened at 0.5–0.8 opacity.
- **Equivalent:** `capcut-dark-villain-aura` for menace,
  `montagem-phonk` for energy. Grade: contrast 1.18, saturation 1.3,
  brightness −0.04, cool, vignette. Captions: impact word only, aura colour.
- **Gap / honest no-equivalent:** Real flame/liquid simulation and
  body-tracked distortion do not exist in FFmpeg. Noise displacement is
  a wobble, not fire; without a matte it distorts the whole frame.

## 71. Glowing Eye / Single-Feature Pop

- **Visual:** Frame goes near-monochrome or very dark; one eye (or
  sword edge, ring, scar) burns in saturated colour. Instant hook frame
  and thumbnail.
- **FFmpeg approx:** Dark base `eq=saturation=0.25:brightness=-0.08`,
  plus a radial masked colour copy: `geq` alpha circle centred on the
  eye coordinates, blurred (`gblur=sigma=6`), `overlay` with screen.
  Coordinates must be picked per clip.
- **Equivalent:** `quote-portrait` (B/W → colour pop) or
  `capcut-manga-panel`. Grade: contrast 1.28, saturation 0.32,
  sharpen. Captions: one red/violet word, rest white.
- **Gap:** No eye tracking. If the head moves, a fixed circle misses;
  use only on near-static close-ups or reposition per cut. Honest
  fallback: selective-colour grade (entry 85) with no local mask.

## 72. Radial Speed Lines

- **Visual:** White/black streaks radiate from the subject or vanishing
  point on impact, dash and scream beats; background feels like it is
  tearing past. 0.2–0.5 s bursts, centred on the hit.
- **FFmpeg approx:** Generate lines procedurally — `color=black`,
  `geq` with angular stripes `lt(mod(atan2(Y-H/2,X-W/2)*40,2),1)`
  masked to an outer ring, then `blend=all_mode=screen:all_opacity=0.35`
  (white lines) or multiply (black lines). Animate by rotating phase
  with `t`. Directional variant: `boxblur` stretched horizontally on a
  duplicated edge layer.
- **Equivalent:** `capcut-speed-lines-anime` (wind/speed-line joins,
  hot grade, impact words, speedlines@0.35 static white radial-ray
  overlay, face-clear centre). Grade: contrast 1.14, saturation 1.32,
  warm, sharpen, vignette. Captions: big impact word, pop, white/yellow.
- **Gap:** Shipped lines are static procedural rays; animated/
  hand-drawn manga lines vary in length/density over time. Keep
  opacity ≤0.5 (preset 0.35) or it reads as a cheap overlay.

## 73. Impact Frame / Manga Burst

- **Visual:** One or two frames invert to stark black-white (or red-
  black) line art on the hardest hit, then colour slams back. The
  single most-shared "edit" frame in fight reels.
- **FFmpeg approx:** Duplicate the hit frame, process it:
  `eq=saturation=0:contrast=2.2,edgedetect=low=0.1:high=0.4,negate`
  (white lines on black) or `threshold` for posterised ink. Splice
  2–4 frames at 30 fps exactly on the beat, optionally with
  `scale=iw*1.06:ih*1.06,crop` punch.
- **Equivalent:** `capcut-manga-panel` (near-monochrome contrast,
  panel joins) + `fast-beat`. Grade: contrast 1.28, saturation 0.32,
  sharpen. Captions: none on the impact frame; word lands after.
- **Gap:** `edgedetect` on coloured anime gives messy double lines, not
  clean ink. Works best on high-contrast close-ups; test the exact
  frame and reject if the silhouette does not read at phone size.

## 74. RGB Split (Static Chromatic Aberration)

- **Visual:** Red and blue fringes offset from edges — lens damage,
  VHS, cyberpunk. Subtle (2–4 px) = filmic; strong (8–14 px) = glitch
  poster look.
- **FFmpeg approx:** `rgbashift=rh=6:bh=-6:edge=smear`; vertical flavour
  `rgbashift=rh=3:bv=3:gh=-2`. Combine with entry 68 bloom at 0.2
  opacity for the retro-glow version.
- **Equivalent:** `capcut-glitch-rgb` — slice/pixelize joins plus
  **band-slice + true RGB channel split preset-real** (`glitch{}`
  `slice=true` fixed 8 horizontal bands before time-gated
  `rgbashift`, 3 heroes/0.5 beat/8px; RGB also in
  `fast-beat`/`montagem-phonk` at 2 heroes/6px with
  `slice=false`, true RGB 3 of 49; `glitch{}` 4 of 49, `slice=true` 2 of 49 incl. slice-only alt). Grade:
  contrast 1.18, saturation 1.35, brightness −0.02, hue 10, cool,
  sharpen. Captions: cyan `#00f6ff` / magenta `#ff2ea6` / white pop.
- **Gap:** The split and band-slice are beat-window hero accents,
  not a constant whole-reel offset; band-slice is fixed 8
  horizontal bands only (even +dx / odd -dx, smear edges,
  pure-edit only). Constant split on faces looks broken; keep
  ≤4 px except on beats
  (entry 75).

## 75. RGB Glitch Burst (Beat-Synced)

- **Visual:** Frame tears into offset colour channels and slices for
  3–6 frames on a kick/snare, then snaps clean. Villain, phonk and
  system-error edits.
- **FFmpeg approx:** Engine route first: `glitch.slice=true`
  (fixed 8 horizontal bands, even +dx / odd -dx,
  dx = `2*max(rgb_shift,8)`px at 1080w scaled, smear-clamped
  edges) in the same beat-centred hero window, before
  `rgbashift`; slice-only `rgb_shift=0` works, pure-edit only.
  Hand-built alternative: time-gated `rgbashift` plus `crop`-band
  offsets, or xfade `hlslice`/`vuslice`/`pixelize` joins at
  0.08 s. Add `noise=alls=25:allf=t` only inside the burst window.
- **Equivalent:** `capcut-glitch-rgb`, 1-beat cuts, transitions
  `pixelize/hlslice/diagtl/vuslice`, ending `SYSTEM ERROR`, with
  band-slice (`slice=true`) + true RGB-split heroes preset-real
  (`glitch{}` in 4 of 49 presets, RGB in 3 incl.
  `fast-beat`/`montagem-phonk` with `slice=false`, `slice=true`
  in 2 incl. slice-only `capcut-alt-double-exposure-dissolve`). Captions:
  cyan/magenta pop, glitch word on the burst.
- **Gap:** True datamosh (motion-vector corruption) has **no FFmpeg
  equivalent**. Band-slice + RGB heroes is real but fixed-8-band
  horizontal only with smear edges; do not label it datamosh.

## 76. VHS Tape Look

- **Visual:** Washed warm colour, lifted blacks, soft image, tracking
  noise, occasional horizontal tear; optional `PLAY` / timestamp text.
  Nostalgia, sad-AMV and 90s-anime edits.
- **FFmpeg approx:** Layer in order: soften `gblur=sigma=0.8`; grade
  `eq=contrast=0.88:saturation=1.1:brightness=0.03`,
  `colorbalance` toward amber mids, reds up / blues down; lift blacks
  with `curves=all='0/0.08 1/1'`; `rgbashift=rh=2:bh=-2`;
  `noise=alls=12:allf=t`; vignette `vignette=PI/5`. Tracking bar: a
  bright `geq` band scrolling slowly, screen-blended at low opacity.
- **Equivalent:** `capcut-aesthetic-lofi` (soft warm, gentle fades,
  vhs@0.35 overlay) is the closest preset. Grade: contrast 0.98–1.03, saturation 1.08–1.14,
  brightness +0.02…+0.04, warm, vignette. Captions: small elegant white,
  no pop. Engine look is now `overlay{type:vhs}` (engine-real:
  feathered tracking band travelling down + scanlines + chroma fringe
  + 0.7Hz flicker capped 0.03 amplitude, opacity taste cap 0.5
  warning; preset-real in `capcut-aesthetic-lofi` at vhs@0.35
  (preset JSON checked 2026-12-16; switch from grain@0.2 kept
  overlays preset-real 8/49 at that switch (slowed-aura aura@0.35 later 9/49, then travel+nature 11/49), grain presets 2→1, total changing —
  recheck; `CAPCUT-OVERLAYS.md`
  §4). `overlay{type:retro}` is faded film warmth only, never VHS.
- **Gap:** no tape-dropout simulation, head-switching noise, scratches,
  date stamp, band tear/jog, wobble, or softness/chroma-bleed blur in
  the `vhs` type; the recipe above stays the doc-only grade + grain +
  shift alternative. `PLAY` text is just a caption line — keep it
  original, not a copied camcorder UI asset.

## 77. CRT Scanlines / Retro Screen

- **Visual:** Fine horizontal (and faint vertical) lines, phosphor
  bloom, slight barrel curve — arcade, retro-game and lo-fi edits.
- **FFmpeg approx:** `geq=lum='if(eq(mod(Y,3),0),lum(X,Y)*0.72,lum(X,Y))'`
  style row darkening, or overlay a generated stripe pattern at
  0.15–0.25 opacity; add entry 68 bloom (sigma 4, screen 0.25),
  `noise=alls=8:allf=t`, `vignette=PI/4`, `rgbashift=rh=2:bh=-2`.
  Optional `lenscorrection` for curvature.
- **Equivalent:** `capcut-glitch-rgb` grade family or
  `capcut-aesthetic-lofi` for softness. Captions: monospace-feel bold
  white/green, minimal.
- **Gap:** `geq` per-pixel is slow at 1080×1920 — pre-render the stripe
  pattern once or render at slot level. No aperture-grille RGB triads
  without a generated pattern; horizontal lines alone read fine.

## 78. Film Grain (Clean Cinematic)

- **Visual:** Fine animated grain over a clean grade; kills the
  "digital plastic" feel, unifies mixed-source clips. Almost every
  cinematic/sad/romantic reel.
- **FFmpeg approx:** Simple: `noise=alls=10:allf=t` (luma+chroma) or
  luma-only `noise=c0s=14:allf=t`. Finer: generate noise at half size,
  `scale` up with neighbour, screen at 0.08–0.12 opacity. Grain goes
  **last**, after grade and glow, before captions.
- **Equivalent:** `capcut-cinematic-slow-zoom` (muted film grade,
  minimal text). Grade: contrast 1.06, saturation 1.12, cool,
  vignette. Captions: small, low, white.
- **Gap:** Engine grade has no grain field. Too much grain destroys
  compression budget on Reels — 8–14 strength, verify on the exported
  file, not the preview.

## 79. Halation + Dust (Warm Film Bleed)

- **Visual:** Red-orange halo bleeding from bright edges (windows,
  sky, white hair), plus sparse dust specks and scratches. Warm
  memory / golden-hour romance.
- **FFmpeg approx:** Halation = entry 68 bloom but tinted:
  glow copy through `colorbalance=rs=0.25:bs=-0.2` and
  `eq=saturation=1.4`, screen 0.18. Dust = sparse noise:
  `noise=alls=60:allf=t` thresholded with `curves` so only rare specks
  survive, screen 0.1, slight downward drift via `crop` pan.
- **Equivalent:** `capcut-couple-love-story` / `lyrics-pop` warm
  grades. Grade: contrast 1.05, saturation 1.22, brightness +0.02,
  warm, vignette. Captions: warm white/yellow pop lyrics.
- **Gap:** Real halation is highlight-thresholded and red-specific;
  tinted whole-frame bloom also warms shadows. Threshold the glow copy
  (entry 68) or accept the softer fake. No scratch/dust assets — all
  procedural, by design.

## 80. Neon Cyberpunk Grade

- **Visual:** Cyan shadows, magenta/pink highlights, crushed blacks,
  saturated city-night colour. Tokyo-night, villain-tech and phonk
  edits.
- **FFmpeg approx:** `eq=contrast=1.18:saturation=1.35:brightness=-0.02`,
  `colorbalance=bs=0.18:bh=-0.1:rh=0.15:rm=-0.05` (blue shadows, red
  highlights), `hue=h=8`, `vignette=PI/5`, sharpen
  `unsharp=5:5:0.8`. Optional `rgbashift=rh=3:bh=-3`.
- **Equivalent:** `capcut-glitch-rgb` grade exactly (hue 10, cool,
  saturation 1.35). Captions: cyan/magenta/white pop — caption colours
  must match the grade's two neons, never a third.
- **Gap:** Split-toning via `colorbalance` is global; skin can go
  magenta. Anime skin is flat colour, so it survives better than live
  action — still check faces first.

## 81. Dark Villain Grade

- **Visual:** Cold, desaturated-dark frame, deep vignette, one accent
  colour (red/violet) surviving; subject emerges from black. Menace,
  attitude and slowed-aura reels.
- **FFmpeg approx:** `eq=contrast=1.22:saturation=0.92:brightness=-0.09`,
  cool balance `colorbalance=bs=0.1:bm=0.05`, `vignette=angle=PI/4.5`,
  sharpen; open on a blurred dark copy (`gblur=sigma=18`,
  brightness −0.2) resolving to sharp on the beat.
- **Equivalent:** `capcut-dark-villain-aura` (blurred dark open, cold
  vignette, fadeblack joins, red-violet menace text, dark-beat
  heroes `dark{}` 2/0.5 beat/0.6/min-gap 8 checked 2026-12-16) or
  `voice-cold-monologue` (no `dark{}` — voice banned). Dark-beat
  envelope `dark{heroes,beats,strength,min_gap_beats}` (defaults
  3/0.5/0.5/4) is also preset-real in `capcut-attitude-slow-walk`
  (2/0.5/0.5/min-gap 8) and `capcut-alt-double-exposure-dissolve`
  (1/0.5/0.45/min-gap 8), 3 of 49 checked 2026-12-16: factor
  `1-strength*raised-cosine` centred on the incoming beat, min
  `(1-strength)` on the beat frame, gated `geq` toward
  black/neutral (no hue shift); strength 0–1 hard, taste warning
  >0.85, lyrics ≤0.35, layout excluded, stills eligible,
  absent = legacy bit-identical, report `dark_slots`; gated `geq`
  expensive at 1080×1920 (~4s/5 frames measured). Captions: sparse, red/violet + white, low pop.
- **Gap:** Without a matte there is no true aura outline (entry 69;
  the `aura` overlay is a fixed-violet face-clear wash, not a
  matte — `../CAPCUT-MASK.md` B44-C); darkness
  plus vignette is the honest version. Crushing blacks hides bad clips
  but also hides the character — keep eyes/face above the crush.

## 82. Pastel Dream / Shoujo Soft

- **Visual:** Lifted blacks, low contrast, pink-cream highlights,
  gentle bloom; everything feels like a memory or first love.
- **FFmpeg approx:** `eq=contrast=0.94:saturation=1.05:brightness=0.05`,
  `curves=all='0/0.1 0.5/0.55 1/1'`, warm-pink balance
  `colorbalance=rh=0.08:bh=-0.05`, bloom sigma 30 screen 0.2
  (entry 68), fine grain `noise=alls=6:allf=t`.
- **Equivalent:** `capcut-aesthetic-lofi` / `capcut-couple-love-story`
  (thin pink border). Grade: contrast 1.0, saturation 1.08,
  brightness +0.04, warm, vignette. Captions: small soft white/pink,
  slow fades, no hard pop.
- **Gap:** Pastel on already-bright clips washes to white; pull
  brightness down and let curves do the lift. Engine has no curves
  field — grade fields approximate it.

## 83. Golden Warm Cinematic

- **Visual:** Amber highlights, teal-leaning shadows kept subtle, rich
  skin/hair, gentle vignette — festival, mass-entry, hero and
  golden-hour edits.
- **FFmpeg approx:** `eq=contrast=1.1:saturation=1.24:brightness=0.02`,
  `colorbalance=rs=0.08:rm=0.12:bm=-0.08:bh=-0.05`, warm,
  `vignette=PI/5`, mild sharpen. Animate warmth rising into the drop:
  `eq=saturation='1.1+0.2*t/D'` per slot.
- **Equivalent:** `mass-dance-festival` (hot warm grade, gold frame)
  or `capcut-attitude-slow-walk`. Captions: big white/yellow pop hook
  words; gold frame if preset provides it.
- **Gap:** Global warmth yellows whites (uniforms, sky). Acceptable in
  mass edits, wrong in clean edits — that is entry 84's job.

## 84. Cold Blue / Teal Clean Grade

- **Visual:** Blue-steel shadows, clean whites, high clarity — genius,
  ice, rain, night-city and cold-monologue edits.
- **FFmpeg approx:** `eq=contrast=1.12:saturation=1.12:brightness=-0.01`,
  `colorbalance=bs=0.12:bm=0.06:rh=-0.04`, cool, vignette, sharpen
  `unsharp=5:5:0.7`. Rain/snow slots: add entry 96 particles.
- **Equivalent:** `voice-cold-monologue` (dark cool grade, low pop
  captions, ducked phonk bed) or `capcut-slowed-aura` violet-cold.
  Captions: white + ice-blue, calm pop, never bouncy.
- **Gap:** Cold grade + cold captions + cold music is the whole mood;
  one warm clip breaks the colour world. Re-grade or cut the clip.

## 85. Black-and-White → Colour Pop (Selective Colour)

- **Visual:** Reel opens monochrome (memory, defeat, past), colour
  floods in on the transformation/drop; or one colour family stays
  while the rest desaturates.
- **FFmpeg approx:** Two-slot version: `eq=saturation=0:contrast=1.15`
  slots, then full-colour slot with flash (entry 95). In-slot ramp:
  `eq=saturation='min(1.25, t*1.5)'` timed to the beat. Selective:
  `huesaturation` style isolation is limited — approximate with
  `colorize`-free trick: desaturated base + colour copy masked by
  `geq` chroma threshold, screen/overlay.
- **Equivalent:** `transformation-loop` (B/W first half → colour) and
  `quote-portrait`. Grade B/W half: contrast 1.28, saturation 0.32;
  colour half: saturation 1.25–1.32, warm. Captions: grey-white →
  coloured pop at the turn.
- **Gap:** True hue-isolation (only red stays) has no clean single
  FFmpeg filter; chroma-threshold masks fringe badly on gradients.
  The timed B/W→colour turn is the reliable, honest version.

## 86. Text Pop (Word-by-Word Impact Captions)

- **Visual:** One to three huge words slam in per beat, key word in
  accent colour, slight scale overshoot; the caption *is* the edit.
  Phonk, attitude and hook reels.
- **FFmpeg approx:** ASS captions with per-word timing and
  `\fscx/\fscy` scale animation (120% → 100% over 80 ms) or
  `drawtext` with `fontsize` expression per word. Engine route: preset
  `text.pop=true`, `line_size` 88–100, `line_y` ~0.72, 2–3 colours.
- **Equivalent:** `montagem-phonk`, `fast-beat`, `lyrics-pop`. Grade:
  dark/hot so text reads (contrast 1.15, saturation 1.25, vignette).
  Captions: pop on, accent = grade's accent colour.
- **Gap:** Pop without real lyric timing is decoration. Words must be
  the actual lyrics/voice, synced word-for-word; never invent caption
  text to fill beats. Bounce easing beyond ASS scale tags needs
  per-frame rendering.

## 87. Karaoke Highlight Captions

- **Visual:** Full lyric line visible, each word lights up in accent
  colour exactly as sung; viewer reads ahead and sings along. Full-song
  lyric reels.
- **FFmpeg approx:** ASS `\k` (or `\kf` sweep) tags per word with
  measured word timings; primary colour = accent, secondary = white,
  thick outline. Engine approximation: `capcut-karaoke-highlight`
  highlights line-by-line in cycling colours on 4-beat clips.
- **Equivalent:** `capcut-karaoke-highlight`; for full songs,
  `lyrics-pop` / `slow-smooth-lyrics` pacing. Grade: warm, contrast
  1.06, saturation 1.18, vignette so text stays readable. Captions:
  big, low-centre, one line at a time.
- **Gap:** Word-level `\k` needs word timings from the actual audio
  (user-supplied song + transcription/alignment). Line-level highlight
  is the honest fallback — do not claim karaoke sync without word times.

## 88. Text Behind Subject (Masked Title)

- **Visual:** Giant title sits behind the character; head/shoulders
  occlude the letters, creating depth. Poster-style hook frame.
- **FFmpeg approx:** Three layers: background clip → title text →
  subject matte on top. With a matte: `overlay` text, then `overlay`
  matted subject. Without one: fake depth by placing title high
  (`title_y` 0.08–0.12) so the head naturally overlaps its baseline.
- **Equivalent:** `capcut-text-hook` (big hook text frame 1) with
  title size 100+. Grade: slightly darkened/blurred background slot so
  title and subject separate. Captions: title only on hook; lyrics low.
- **Gap / honest no-equivalent:** No subject segmentation in FFmpeg or
  engine, so true behind-subject text needs a supplied matte or a
  still cut-out. The high-title fake is fine — label it as layout, not
  masking.

## 89. Mask Reveal (Circle / Split / Shape Wipe)

- **Visual:** Next shot reveals through an expanding circle, split
  line or shape centred on the face/eye; guess-reveal and
  transformation edits.
- **FFmpeg approx:** xfade joins already in engine: `circleopen`,
  `circleclose`, `diagtl`, slice wipes, 0.25–0.4 s, centre on beat.
  Custom mask: `geq` alpha radius growing with `t`, `alphamerge` +
  `overlay` over previous shot.
- **Equivalent:** `capcut-guess-reveal` (circleopen joins only,
  question → hints → answer) and `capcut-manga-panel` panel-open
  joins. Grade: blur-open cold for tease, full colour for reveal.
  Captions: question title, timed hints, answer pop.
- **Gap:** Shape masks (heart/star/eye silhouette) need a generated
  alpha pattern per shape — doable with `geq` maths, not in engine.
  Mask must reveal *information* (face, answer), not just decorate.

## 90. Freeze Frame Impact Hold

- **Visual:** Motion stops dead on the strongest pose for 0.3–1 s
  while text/sound hits, then motion resumes or cuts. Attitude,
  ranking and quote edits.
- **FFmpeg approx:** Extract frame at beat time, `loop`/`tpad` it for
  the hold, concat between motion segments; add slow push
  `zoompan=z='1+0.04*t/D'` so the freeze still breathes, plus entry 73
  impact treatment on the first frozen frame if wanted.
- **Equivalent:** Engine `freeze` heroes — **preset-real in 6 of
  35** (`capcut-beat-sync-shake`, `capcut-dark-villain-aura`,
  `capcut-velocity-ramp`, `montagem-phonk`, `transformation-loop`),
  opt-in elsewhere via `--freeze-beats`/`--freeze-slots`; plus
  `capcut-ranking-top5` (#1 held longest), `quote-portrait`,
  `capcut-attitude-slow-walk` push-in. Captions: name/quote lands
  during freeze, never before.
- **Gap:** The freeze hold is the slot's final beats (through the
  outgoing transition), not an arbitrary mid-clip freeze→resume
  inside one slot. Freezing a blurry motion frame looks like a
  mistake — pick the sharpest pose frame.

## 91. Velocity Ramp (Slow-Mo Dip → Snap)

- **Visual:** Action crawls at 0.3–0.5× on the lyric, then snaps to
  1.5–2× through the hit; the classic CapCut velocity feel.
- **FFmpeg approx:** Segment-wise `setpts`: slow segment
  `setpts=2.5*PTS`, fast segment `setpts=0.6*PTS`, or smooth ramp with
  `setpts` expression integrating a speed curve; `minterpolate` for
  slow segments if source fps allows. Keep total slot = whole beats.
- **Equivalent:** `capcut-velocity-ramp` (slow-on-beat dip → snap,
  zoom/hblur joins). Grade: contrast 1.12, saturation 1.24, sharpen,
  vignette. Captions: word stretches over slow part, pop on snap.
- **Gap:** Frame interpolation on anime line art ghosts badly;
  duplicated-frame slow-mo (hold frames) often looks more "anime".
  Engine approximates velocity with joins — true per-clip ramps are an
  extension, and audio must stay on the measured grid regardless.

## 92. Beat Shake / Punch Shake

- **Visual:** Frame jolts a few pixels on kicks, bigger on the drop;
  energy without cutting. Phonk and fight edits.
- **FFmpeg approx:** Overscale then crop with time-varying offset:
  `scale=iw*1.06:ih*1.06,crop=iw/1.06:ih/1.06:x='(iw-ow)/2+8*sin(2*PI*t*beat_hz)*exp(-3*mod(t,beat))':y='(ih-oh)/2+6*cos(2*PI*t*beat_hz)*exp(-3*mod(t,beat))'`
  — impulse on each beat, decaying. Rotation flavour: `rotate` ±0.01 rad
  with the same envelope.
- **Equivalent:** `capcut-beat-sync-shake` (1-beat cuts, shake on drops
  only). Grade: hot, contrast 1.15, saturation 1.28, vignette.
  Captions: pop words, shake never applied to caption layer.
- **Gap:** Shake on every beat = seasickness. Drops and hardest hits
  only; amplitude ≤10 px at 1080 wide. Engine shake is preset-level
  design, verify amplitude on export.

## 93. Crash Zoom / Punch-In

- **Visual:** Instant 1.3–1.8× zoom into face/eyes on a word or hit,
  sometimes chained (zoom, zoom, zoom) across three beats.
- **FFmpeg approx:** `zoompan` with stepped `z` per beat, or
  scale+crop with `z='1+0.5*lt(mod(t,beat),0.1)'` impulse; smooth
  version `zoompan=z='min(1.5,1+0.5*t/D)':d=1` per slot. Centre on the
  face coordinates, not frame centre, when the subject is off-axis.
- **Equivalent:** `fast-beat` zoom joins, `capcut-countdown-drop`
  zoom/flash joins, `capcut-cinematic-slow-zoom` for the slow version.
  Grade: sharpen so zoomed frames hold. Captions: word pops with zoom.
- **Gap:** Zooming a 1080 source past ~1.6× softens visibly; punch-ins
  are short, so brief softness reads as energy. No face tracking —
  fixed centre per clip.

## 94. Motion Blur Trails / Directional Smear

- **Visual:** Fast moves streak into directional trails; whip pans and
  dashes feel faster than the frame rate. Velocity and transition
  energy.
- **FFmpeg approx:** Frame blending `tblend=all_mode=average` or
  `tmix=frames=3` for trails; directional: `boxblur` with long
  horizontal radius on a duplicated layer blended 0.4, or
  `gblur=sigma=8` masked to edges. xfade `hblur` joins already give
  the transition version.
- **Equivalent:** `capcut-velocity-ramp` hblur joins, `fast-beat` whip
  joins. Grade: saturation up slightly (blur eats colour), sharpen
  base layer only. Captions: unaffected, stay crisp.
- **Gap:** True optical-flow motion blur has no practical FFmpeg
  equivalent here; `tmix` trails ghost on cuts — apply inside slots,
  never across a cut.

## 95. Flash White / Light Leak Hit

- **Visual:** Frame blows to white (or warm leak from one corner) for
  2–5 frames on the drop/reveal, then the money shot. Transformation
  and glow-reveal edits.
- **FFmpeg approx:** Preset-real `flash{heroes,beats,strength,
  min_gap_beats}` raised-cosine brightness envelope centred on the
  incoming beat (peak `strength` ≤0.6, zero at window edges), or
  splice white frames with 0.06 s `fadewhite` xfade. Leak: radial
  `geq` gradient from a corner, warm tint, screen with the same
  decaying envelope (doc-only).
- **Equivalent:** True white-flash heroes preset-real in 3/49 —
  `capcut-countdown-drop` (2 heroes/0.5 beat/0.45, first flash on
  the drop), `transformation-loop` (2/0.5/0.4, opening +
  colour-reveal poses) and `capcut-food-warm-pop` (1/0.5/0.35,
  dish reveal); opt-in elsewhere via preset copy (no
  `--flash` CLI), stills eligible, no voice mode, lyrics ≤0.35.
  `capcut-flash-glow-reveal` is the fadewhite-join + grade version
  (dark build → flash-white payoff, money shot last) and ships no
  `flash{}`. Grade: dark before, full colour after — contrast is
  the effect. Captions: reveal word after the flash, not during.
- **Gap:** Flashing more than ~3 times per reel or above safe rates is
  a photosensitivity risk and looks cheap. One build, one flash, one
  payoff. Warm light-leak hit remains doc-only (above). Flash+dark
  (`dark{}`, entry 81) on one slot compose multiplicatively with a
  per-slot warning — do not stack them by accident.

## 96. Procedural Particles (Sparks / Embers / Snow / Petals / Confetti)

- **Visual:** Drifting sparks around a fighter, embers in a villain
  shot, snow/petals in a sad/romantic shot, falling confetti pieces
  on a birthday/celebration payoff; depth and atmosphere without new
  footage.
- **FFmpeg approx:** Generate sparse noise (entry 79 dust method),
  tint warm for embers / white for snow, drift with `crop` pan
  (up = embers, down = snow), screen 0.15–0.35, two layers at
  different scale/speed for parallax. Blur far layer `gblur=sigma=3`.
- **Equivalent:** Confetti is preset-real: `capcut-birthday-celebration`
  ships `overlay{type:confetti}` @0.35 (checked 2026-12-16) —
  procedural axis-aligned coloured rectangles, quarter-res hash grid,
  fall + sway, screen blend under text. Particles are engine-real
  (`overlay{type:particles}`, opt-in via preset copy) and preset-real
  in 2/49 as of 2026-12-16 (`capcut-nature-scenery-green`
  particles@0.12, `capcut-food-warm-pop` particles@0.15): the birthday
  switch particles@0.25 → confetti@0.35 kept whole-canvas overlays at
  7/49 then (recap retro@0.35 later took them to 8/49, checked
  2026-12-16) and dropped the particles preset count 1 → 0 at that
  switch (nature+food later 0→2). Pair particles with
  `capcut-dark-villain-aura` (embers), `capcut-sad-piano-memories`
  (snow), `capcut-couple-love-story` (petals). Grade: dark/soft base
  so particles/confetti read. Captions: minimal.
- **Gap / honest no-equivalent:** Procedural specks are not shaped
  petals/sparks and do not react to the character. Confetti is
  face-thinned, not face-clear, screen blend washes it out on white,
  opacity >0.4 is an engine taste warning (not an error), it costs
  ~1.7× particles, and rectangles have no rotation/flutter/depth or
  paper physics — no balloon shapes, no sticker library. At low
  opacity they read as atmosphere; at high opacity they read as
  noise. No particle/confetti assets are downloaded — ever.

## 97. Halftone / Manga Print

- **Visual:** Image breaks into comic dot screens, ink blacks, paper
  white; manga-panel and retro-print edits, cover frames.
- **FFmpeg approx:** Approximate with `edgedetect` ink layer over a
  posterised base (entry 98), plus dot pattern overlay: generated
  grid of dots via `geq` (`lt(mod(X,8)*mod(Y,8),... )`) multiplied at
  low opacity, sized 6–10 px. Desaturate toward paper:
  `eq=saturation=0.4:contrast=1.2:brightness=0.04`.
- **Equivalent:** `capcut-manga-panel` (thick black frame,
  near-monochrome contrast grade, panel joins). Captions: bold black
  on white box feel — white text with heavy outline in engine terms.
- **Gap:** True halftone (dot size ∝ luminance) needs a custom `geq`
  threshold per cell — possible but slow and fiddly; the overlay fake
  is uniform dots. Say "print-style", not "halftone", unless the real
  threshold version is built and verified.

## 98. Posterize / Cel Crush

- **Visual:** Colours collapse to flat bands, gradients become steps —
  bold graphic-novel / limited-palette look; hides compression and
  mixed sources.
- **FFmpeg approx:** `format=rgb24,curves` quantising is limited; use
  `palettegen`/`paletteuse` with `max_colors=32` per slot, or
  `geq` rounding each channel to steps of 32. Follow with sharpen and
  saturation +0.1 to restore punch.
- **Equivalent:** `capcut-manga-panel` family; no dedicated preset.
  Grade: contrast 1.18, saturation 1.05–1.2, sharpen. Captions: flat
  white/accent, heavy outline, poster style.
- **Gap:** Palette generation is two-pass and per-clip; skin/hair
  banding can look broken on close-ups. Best on wide/action shots and
  short bursts, not full lyric reels.

## 99. Duotone / Gradient Map

- **Visual:** Shadows map to one colour, highlights to another
  (black→red, navy→cream, purple→pink); instant poster identity for
  a character or arc.
- **FFmpeg approx:** `format=gray` luminance driving a two-colour ramp
  via `curves` per channel: e.g. red channel `0/0.1 1/1`, green
  `0/0 1/0.85`, blue `0/0.25 1/0.6` for navy→cream. Or `colorize` /
  `hue`+`eq=saturation` monochrome tint for the one-colour version.
- **Equivalent:** `quote-portrait` B/W base with tinted grade;
  `capcut-slowed-aura` violet world. Captions: highlight colour of
  the duotone + white.
- **Gap:** Engine grade has warm/cool/hue only — duotone curves are an
  extension. Flat anime shading duotones beautifully; detailed
  backgrounds can turn muddy, so test the busiest clip.

## 100. Seamless Loop / Rewind Ending

- **Visual:** Last frame matches the first (same pose, colour, text
  position) so the reel loops invisibly; or a quick reverse-rewind
  whips back to the hook. Watch-time multiplier for short edits.
- **FFmpeg approx:** Loop: choose first/last slot from the same clip
  moment, match grade/caption position, 0.2 s dissolve across the
  seam if needed. Rewind: `reverse` the final 0.5–1 s at 2×
  (`setpts=0.5*PTS`) with entry 75 glitch + entry 94 trails, landing
  exactly on frame 1.
- **Equivalent:** `transformation-loop` (loop-style ending). Grade:
  identical first/last — one colour world, no grade drift. Captions:
  hook word reappears as the loop restarts; ending text must not break
  the seam unless rewind style.
- **Gap:** A loop is an editing choice, not a filter: if first/last
  frames differ in pose or text, no effect hides it. Verify by playing
  the exported file looped twice before calling it seamless.

---

## Quick picker

| Goal | Entries | Preset family |
|---|---|---|
| Villain / aura / menace | 69, 70, 71, 81, 96 | `capcut-dark-villain-aura`, `capcut-slowed-aura` |
| Phonk / maximum energy | 72, 73, 75, 86, 92, 93, 95 | `montagem-phonk`, `fast-beat` |
| Sad / romantic / memory | 68, 76, 79, 82, 85, 96 | `capcut-sad-piano-memories`, `capcut-aesthetic-lofi` |
| Lyrics / full song | 86, 87 (+78 grain) | `lyrics-pop`, `capcut-karaoke-highlight` |
| Cinematic / clean | 78, 83, 84, 90, 93 | `capcut-cinematic-slow-zoom` |
| Retro / glitch / print | 74, 75, 76, 77, 97, 98, 99 | `capcut-glitch-rgb`, `capcut-manga-panel`, `retro` overlay (faded film, not VHS), `vhs` overlay preset-real in `capcut-aesthetic-lofi` vhs@0.35 (checked 2026-12-16) |
| Reveal / transformation | 85, 88, 89, 95, 100 | `capcut-flash-glow-reveal`, `transformation-loop` |

## Sources (style research, paraphrased — URLs verbatim)

- Aura/glow stacking in mobile editors (cutout + duplicated layers +
  glow/ripple effects): https://www.instagram.com/reel/DaC-4tixCE6/ ,
  https://www.facebook.com/Deviljin79/videos/798936902416616/ ,
  https://www.instagram.com/reel/DWqW3XoEu9o/ ,
  https://www.instagram.com/reel/DRsUnivgsXL/ ,
  https://www.instagram.com/reel/DU_eH-nAuzi/
- Eye-split / masked-overlay trend structure:
  https://www.facebook.com/reel/1068440466224518/
- VHS/CRT layering (soften → warm washed grade → grain → damage →
  scanlines → dust → phosphor bloom):
  https://invideo.io/faq/how-do-you-recreate-a-90s-anime-vhs-or-crt-look-on-ai/ ,
  https://clipmind.top/blog/vhs-look-final-cut-pro ,
  https://www.instagram.com/reel/DcCxGLAp6x3/
- AMV style families (hype/dark/glitch/phonk/velocity/manga/retro-VHS/
  dreamscape/eclipse) and caption styles: https://celcut.com/amv-maker
- FFmpeg glow/bloom, RGB shift, grain, vignette recipes:
  https://github.com/rajbharti06/ultimate-video-editing-skills/blob/HEAD/skills/ultimate-video-editor/ffmpeg-recipes/pro-effects.md ,
  https://github.com/dasein108/slope-studio/blob/HEAD/docs/30-animation/effects/ffmpeg-recipes.md ,
  https://deepwiki.com/kamens/claw-draws-claw/5.1-crt-post-processing ,
  https://docs.rs/ff-filter/0.18.2/ff_filter/graph/struct.FilterGraph.html
- Caption/mask/freeze vocabulary (karaoke highlight, word-by-word,
  text-behind-subject, freeze frame, mask shapes):
  https://files.leadconnectorhq.com/file/6af31476512d2edab675782a/lingo.pdf ,
  https://sheetly.org/cheatsheets/capcut ,
  https://creator.workstack.net/learn/tutorials/hands-on-capcut-walkthrough/
