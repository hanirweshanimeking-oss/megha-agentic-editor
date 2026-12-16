# VIRAL-100-A — TRANSITIONS (entries 1–34 of 100)

Top viral transition **styles** for anime reels, catalogued as style lessons
only. Nothing here copies a CapCut (or any app's) template, asset, music,
font, overlay, or preset file: names below are generic editor vocabulary,
descriptions are paraphrased, and every implementation note points at our
own engine (`render_template.py` + `presets/*.json`) or says plainly that
we cannot do it yet.

Companion files: `TRANSITIONS.md` owns xfade grammar (which name, how long,
which direction, when it is spam); this file owns *which viral style to
reach for* and how close our engine gets. Where the two disagree on a
duration, `TRANSITIONS.md` wins — it was checked against this machine's
ffmpeg (8.1.2, 58 named xfade transitions + `custom`).

## How to read an entry

- **Style** — what the viewer sees, in one line.
- **Viral use** — the anime-reel job it is actually hired for (drop,
  reveal, transformation, loop…), not "looks cool".
- **Duration** — the join itself, centred on a measured beat unless said
  otherwise. Ranges marked *(folklore)* come from creator guides whose
  numbers disagree with each other; treat them as starting points to
  test-render, not measurements. Unmarked ranges match `TRANSITIONS.md`.
- **Our equivalent** — the xfade name(s) and/or preset(s) that already do
  this, checked against `presets/*.json` on 2026-12-16 (49 presets).
- **Gap / approx** — `real` = engine does this properly; `approx` = close
  illusion, label it as such to the user; `gap` = engine cannot do it,
  clip choice or a future feature must carry it. Never promise an
  `approx`/`gap` entry as the real CapCut/Alight feel.

Engine facts that bound every entry (from `TRANSITIONS.md`): a preset's
`transitions` list **cycles** join after join, every join in a preset
shares one `transition_s` (0.05–1.0 s), and each join is **centred on a
beat**. So a "once on the drop" style below only lands once if the cycle
length and beats-per-clip put it there, or the preset is short. Shake,
velocity, freeze, and glitch are separate hero systems in the engine
(decaying shake on ≤3 hero slots; piecewise speed curve on hero slots;
freeze-frame hold preset-real in 7 of 49 presets plus
`--freeze-slots`/`--freeze-beats`; `glitch{}` preset-real in
4 of 49 (true RGB-split heroes 3 of 49, `slice=true` 2 of 49);
white-flash heroes preset-real in 3 of 49;
dark-beat heroes preset-real in 3 of 49 checked 2026-12-16) — they
are not xfade names and do not cycle.

---

## A. Beat impact — the join is the hit

### 1. Hard beat cut (smash cut)
- **Style:** No blend at all; clip B replaces clip A exactly on the kick,
  ideally mid-action so motion continues across the cut.
- **Viral use:** The default phonk/AMV join; every other style in this
  catalog is an accent *against* this baseline. Also the hook join
  (frame 1 already moving).
- **Duration:** 0 s (one frame boundary).
- **Our equivalent:** 1-beat slots with the shortest `transition_s` in
  `fast-beat` (0.16 s) / `capcut-beat-sync-shake` (0.12 s) approach it.
- **Gap / approx:** *approx* — the engine always xfades; there is no
  true zero-duration cut mode. A 0.08–0.12 s join reads as a cut at reel
  speed, but do not call it a hard cut in a render report.

### 2. Velocity speed-ramp (fast → slow → fast)
- **Style:** Clip races in, brakes into slow motion on the money frame
  (eyes, fist, aura flare), then accelerates out into the next clip.
  The join is hidden inside the speed change.
- **Viral use:** The single most-copied anime-edit move: power-up,
  transformation, walk-in aura, attack landing. Guides agree it is the
  defining velocity-edit trend [S1][S5]; exact curve numbers vary
  *(folklore)*.
- **Duration:** Whole slot, not just the join; slow floor centred on the
  beat, rush wings either side. Hero slots need ≥2 beats.
- **Our equivalent:** Engine `velocity` heroes (piecewise
  rush→brake→slow-floor→brake→rush) in `capcut-velocity-ramp` and
  `montagem-phonk`; joins `zoomin`/`hblur` at 0.18–0.20 s.
- **Gap / approx:** *real, bounded* — true retiming exists, but hero
  count is capped (≤3 sensible) and slow floors are limited
  (0.10–0.45×) by source frame rate; no optical-flow interpolation, so
  very slow floors on 24 fps anime will step. Say so before promising
  buttery slow-mo.

### 3. Punch-in zoom (pull-in)
- **Style:** Frame rushes toward the subject and lands, still moving
  forward, in the next clip — closer = stronger.
- **Viral use:** Drop reveal, face/eye money shot, countdown payoff,
  slideshow beat. The signature short-form zoom [S2].
- **Duration:** 0.12–0.30 s.
- **Our equivalent:** xfade `zoomin` (used in 11+ presets; e.g.
  `capcut-countdown-drop`, `capcut-photo-slideshow-beat`,
  `capcut-ranking-top5` at 0.10–0.18 s) + `push_in` crop pan.
- **Gap / approx:** *real* for the join; centre-weighted, so both clips
  need the face near centre or the zoom lands on empty frame. Every-join
  zoomin = seasickness (TRANSITIONS rule: hold for phrase starts).

### 4. Pull-out zoom (zoom-out reveal)
- **Style:** Camera jerks backward out of a close-up and keeps pulling
  back as the wider next shot settles — context reveal.
- **Viral use:** "It was him all along" reveals, outfit/full-body
  reveal after a face close-up, ending pull-back.
- **Duration:** 0.15–0.35 s *(folklore — guides mirror the punch-in)*.
- **Our equivalent:** None directly. Fake with `circleclose` /
  `fadeblack` into the wide shot, or start the incoming clip wide with
  `push_in` reversed in clip choice.
- **Gap / approx:** *gap* — ffmpeg xfade has **no zoom-out** transition
  (`TRANSITIONS.md` §3). Label any substitute an approximation.

### 5. Zoom-blur burst (radial warp)
- **Style:** Both shots smear into streaks radiating from centre and
  burst open on the next shot; stronger and blurrier than a punch-in.
- **Viral use:** Teleport/dash arrival, domain expansion, speedster
  entrance, phonk drop where a clean zoom feels too polite.
- **Duration:** 0.15–0.30 s *(folklore)*.
- **Our equivalent:** `zoomin` + `hblur` alternating (`fast-beat`,
  `montagem-phonk`) is the nearest cycle; `radial` adds the swirl
  component for aura scenes.
- **Gap / approx:** *approx* — no true radial zoom-blur in the engine;
  `hblur` smears horizontally, not radially. Reads as energy, not as a
  warp tunnel.

### 6. White flash (flash frame)
- **Style:** Frame blows out through white for a few frames and opens
  on the next shot — camera flash / power flash.
- **Viral use:** The drop, transformation completion, glow-up reveal,
  countdown payoff. Guides consistently rank flash among the core
  viral joins [S1][S3].
- **Duration:** 0.08–0.20 s; the one-frame version is a single white
  frame on the beat [S6].
- **Our equivalent:** xfade `fadewhite` (`capcut-flash-glow-reveal`
  0.25 s — trim toward 0.15 s; `capcut-countdown-drop` 0.10 s;
  `capcut-photo-slideshow-beat`).
- **Gap / approx:** *real*. Budget: at most the drop join + final money
  shot. Flashing every 2 beats destroys the drop (TRANSITIONS rule 5).

### 7. Black dip (blink / dip-to-black)
- **Style:** Picture sinks through black and the next shot emerges from
  darkness — a blink, a withheld reveal.
- **Viral use:** Villain entrance, menace build, chapter break,
  cliffhanger end, slowed-aura dread.
- **Duration:** 0.30–0.60 s.
- **Our equivalent:** xfade `fadeblack` in `capcut-dark-villain-aura`
  (0.32 s) and `capcut-slowed-aura` (0.45 s) for the through-black
  join; for a hero-slot dip centred on the incoming beat (not a
  join), dark-beat heroes `dark{heroes,beats,strength,min_gap_beats}`
  (defaults 3/0.5/0.5/4, factor `1-strength*raised-cosine`, min
  `(1-strength)` on the beat frame, gated `geq` toward
  black/neutral, no hue shift) are preset-real in 3 of 49 checked
  2026-12-16 (`capcut-dark-villain-aura` 2/0.5/0.6/min-gap 8,
  `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap 8,
  `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8; strength 0–1
  hard, taste warning >0.85, lyrics ≤0.35, voice banned, layout
  excluded, stills eligible, flash+dark multiplicative with
  per-slot warning, absent = legacy bit-identical, report
  `dark_slots`; gated `geq` expensive at 1080×1920, ~4s/5 frames
  measured).
- **Gap / approx:** *real*. Through-black on every join becomes a
  slideshow of posters; break it with one `radial`/`zoomin` reveal.

### 8. Camera-shake hit
- **Style:** Whole frame jolts on the cut like an impact/bass hit, then
  decays to stillness; often stacked on a punch-in.
- **Viral use:** Phonk drops, punch landing, aura pulse, "attitude"
  beat-sync. Shake+zoom on downbeats is a named viral pattern [S1].
- **Duration:** Decay ≈0.2–0.5 s total, peak exactly on the beat
  *(folklore for exact curves — guide numbers vary widely [S5])*.
- **Our equivalent:** Engine `shake` heroes (decaying, amp/decay/freq/
  angle) in `capcut-beat-sync-shake`, `fast-beat`, `montagem-phonk`,
  `capcut-speed-lines-anime`, and small/slow in
  `capcut-dark-villain-aura`; joins `smoothleft/right` + `zoomin` +
  `hblur` at 0.12–0.20 s.
- **Gap / approx:** *real, bounded* — heroes only (≤3), never spam;
  mirrored-edge handling means very large amps are capped (amp ≤16).
  Do not promise Alight-style oscillate stacks.

### 9. Skew / tilt shake (rotational jolt)
- **Style:** Frame shears and tilts a few degrees on the hit, snapping
  back level — a comic/anime impact wobble rather than a translation
  shake. Anime tutorials pair a skew-shake with zoom + slight rotation
  keyframes [S7].
- **Viral use:** Attitude edits, comedy punchline, manga-panel energy,
  "cold" character snap-to-camera.
- **Duration:** 0.15–0.35 s *(folklore)*.
- **Our equivalent:** `shake` with a steep `angle_deg` approximates the
  direction of travel; `squeezeh` adds the squash component (entry 11).
- **Gap / approx:** *approx* — no rotation/skew transform in the hero
  system; translation shake only. The tilt itself is a gap.

### 10. Bounce / spring settle
- **Style:** Incoming shot lands displaced or over-scaled, overshoots,
  and springs to rest — elastic arrival instead of a hard stop.
- **Viral use:** Cute/lyrics edits, photo-slideshow beats, character
  intro pop, soft AMV bounce between phrases.
- **Duration:** 0.25–0.45 s settle *(folklore)*.
- **Our equivalent:** `zoomin` at slideshow durations
  (`capcut-photo-slideshow-beat` 0.15 s, `capcut-birthday-celebration`
  0.18 s) gives arrival without overshoot; `push_in` keeps it moving.
- **Gap / approx:** *approx* — no spring/overshoot easing in xfade;
  arrival reads clean, not elastic.

### 11. Squash squeeze (anime squash hit)
- **Style:** Frame squeezes flat (horizontal or vertical) and the next
  clip unsqueezes — cartoon impact punctuation.
- **Viral use:** Countdown/drop accent, mass entry, comedy beat,
  landing slam. Once per reel, never a cycle.
- **Duration:** 0.08–0.18 s.
- **Our equivalent:** xfade `squeezeh` in `capcut-countdown-drop`
  (0.10 s); `squeezev` is valid ffmpeg, recommended in TRANSITIONS.md,
  not yet in any preset.
- **Gap / approx:** *real*. Cartoonish by design — wrong for villain/
  voice modes.

---

## B. Camera-motion joins — travel with the subject

### 12. Whip pan (horizontal)
- **Style:** Fast synthetic pan with heavy motion blur pushes clip A off
  and clip B in, same direction; B starts already moving [S2][S6].
- **Viral use:** The workhorse scene change: dash attacks, look-left/
  look-right trades, duo/versus exchanges, travel montage.
- **Duration:** 0.12–0.30 s fast; 0.40–0.60 s elegant.
- **Our equivalent:** xfade `smoothleft`/`smoothright` (most-used
  family in presets) or `hblur` for the blurrier whip; `capcut-duo-versus`
  uses hard `slideleft/slideright` (0.14 s) for the aggressive version.
- **Gap / approx:** *real*. Direction must follow subject motion
  (TRANSITIONS rule 4); alternating L/R for no reason reads as a
  metronome outside shake presets.

### 13. Vertical whip / drop swipe
- **Style:** Whip travelling up (rising, powering up) or down (falling,
  landing, defeat); built for 9:16 framing.
- **Viral use:** Aura rise, jump/landing, ranking countdown steps,
  lyrics chorus lift.
- **Duration:** 0.15–0.35 s; 0.4 s+ only slow/voice.
- **Our equivalent:** xfade `smoothup`/`smoothdown`
  (`capcut-karaoke-highlight`, `voice-cold-monologue`,
  `story-cliffhanger`); `slideup/slidedown` valid but unused.
- **Gap / approx:** *real*. Keep the face out of the seam path in
  portrait framing.

### 14. Speed-lines wind wipe
- **Style:** Streaky wind/speed-line wipe in the attack direction; the
  join itself looks like anime motion lines.
- **Viral use:** Shonen rush, dash/slash sequences, speedster and
  swordsman edits. Instantly reads "anime effect" — a feature here, a
  costume elsewhere.
- **Duration:** 0.10–0.20 s.
- **Our equivalent:** xfade `hlwind/hrwind/vuwind/vdwind` cycled in
  `capcut-speed-lines-anime` (0.14 s) with shake heroes.
- **Gap / approx:** *real*. Four directions in one cycle is the ceiling,
  not a starting point; match streak direction to the attack.

### 15. Spin / swirl rotation
- **Style:** Frame rotates fast around centre (with blur) and comes out
  of the spin on the next shot [S2]; 90–180° in under half a second or
  it nauseates [S6].
- **Viral use:** Transformation twirl, outfit change, dance/mass entry,
  portal/vortex scenes. Once or twice per reel maximum [S4].
- **Duration:** 0.20–0.40 s *(folklore)*.
- **Our equivalent:** xfade `radial` (clock-hand/aura sweep) in
  `capcut-dark-villain-aura`, `capcut-slowed-aura`, `montagem-phonk`,
  `transformation-loop` at 0.20–0.45 s.
- **Gap / approx:** *approx* — `radial` is a sweep wipe, not a true
  rotating frame; no rotation transform in the engine. Sells swirl/
  aura, not a camera spin.

### 16. Slide push (panel shove)
- **Style:** Hard-edged slide: new clip shoves the old one across, no
  soft seam — graphic, panel-like.
- **Viral use:** Versus trades, ranking steps, fast-beat montage,
  list/countdown joins where each step must feel stamped in.
- **Duration:** 0.10–0.25 s.
- **Our equivalent:** xfade `slideleft/slideright` in
  `capcut-duo-versus` (0.14 s), `fast-beat`, `capcut-attitude-slow-walk`.
- **Gap / approx:** *real*. Hard edge + busy background = noise; needs
  clean frames or a border preset.

---

## C. Seamless / planned joins — the cut you don't see

### 17. Match cut (shape / motion / composition)
- **Style:** Two shots line up by shape, motion, or framing — a raised
  fist cuts to a raised fist, an eye to an eye — so the eye tracks
  across the join and never registers the cut [S6][S8].
- **Viral use:** Before/after transformation, young→old, human→demon
  form, pose-to-pose character swaps. The highest-taste join in the
  catalog; planned in clip choice, not added in post [S4].
- **Duration:** 0 s (hard cut at peak motion) to 0.15 s softened.
- **Our equivalent:** Clip selection + shortest joins
  (`fadefast` is valid/recommended, unused; or `smoothleft` 0.12 s in
  `capcut-beat-sync-shake`). `--clips-ordered` / `--duo` exist precisely
  so matched pairs land in order.
- **Gap / approx:** *gap in automation, real by hand* — the engine
  cannot find matched frames; a human (or a future matcher) must pick
  exit/entry frames with the same screen position and motion direction.
  Never claim the engine match-cut anything by itself.

### 18. Infinite / through-object zoom
- **Style:** Camera pushes into an object (eye, portal, screen, mouth)
  until it fills the frame; next shot begins inside a matching shape
  and keeps pushing — endless forward motion [S3].
- **Viral use:** Eye-power reveals (Sharingan-style), entering a
  domain/world, loopable zoom edits.
- **Duration:** 0.30–0.60 s across the seam *(folklore)*.
- **Our equivalent:** `zoomin` into a centred close-up, then
  `circleopen` out of it (`transformation-loop`,
  `capcut-guess-reveal` circleopen 0.28 s).
- **Gap / approx:** *approx* — needs a centred, frame-filling detail in
  both clips; without matched shapes it is just two zooms. Clip choice
  does the work.

### 19. Foreground object wipe (pass-by)
- **Style:** Something crosses the lens — hand, pillar, passing
  character, slash effect — and the scene has changed behind it [S6][S8].
- **Viral use:** Seamless location/era change, outfit swap behind a
  passing figure, "walk through the door, new world" edits.
- **Duration:** 0.20–0.50 s, set by the passing object *(folklore)*.
- **Our equivalent:** Directional `wipeleft/wiperight` or `coverleft/
  coverright` (valid ffmpeg, recommended in TRANSITIONS.md, not yet in
  presets) timed to a clip whose foreground already crosses frame.
- **Gap / approx:** *approx* — no tracked masking; the wipe edge is a
  straight line, not the object's silhouette. Works only when the
  clip's own motion sells it.

### 20. Mask wipe (shape aperture reveal)
- **Style:** A shape — circle, rectangle, doorway, silhouette — animates
  across/expands and clip B is revealed inside it, like a portal [S3][S6].
- **Viral use:** Guess-reveal, character introduction, manga-panel
  opening, before/after split reveal.
- **Duration:** 0.20–0.40 s.
- **Our equivalent:** xfade `rectcrop` + `vertopen/horzopen` in
  `capcut-manga-panel` (0.22 s); `circleopen` in `capcut-guess-reveal`
  and `outfit-change`.
- **Gap / approx:** *real for fixed shapes* (centre-out rectangle/
  curtain/circle); *gap* for custom/tracked shapes (silhouette,
  doorway outline) — no mask-tracking in the engine.

### 21. Slash wipe (diagonal cut)
- **Style:** Diagonal wipe following a sword/beam angle, as if the
  slash itself cuts the scene in two.
- **Viral use:** Swordsman edits, slash-attack punctuation, manga
  page-turn with an edge.
- **Duration:** 0.08–0.18 s glitch context; 0.12–0.25 s panel context.
- **Our equivalent:** xfade `diagtl/diagbr` in `capcut-glitch-rgb`
  (0.08 s) and `capcut-manga-panel` (0.22 s); `diagtr/diagbl` valid,
  unused. Corner wipes `wipetl/wipetr/wipebl/wipebr` also valid, unused.
- **Gap / approx:** *real*. Diagonal must follow the in-frame slash
  angle or it looks like a rendering error; one diagonal direction per
  reel unless mirroring a slash pair.

### 22. Morph cut (liquid / AI morph)
- **Style:** One subject flows into another through continuous
  transformation — face into mask, young form into demon form —
  retaining structure while everything changes [S8].
- **Viral use:** Transformation reveals, era/age morphs, AI-art reveal
  templates [S1]. Highest-impact join when it works because it carries
  meaning, not just motion.
- **Duration:** 0.40–1.00 s *(folklore; longer than any other join here)*.
- **Our equivalent:** Nearest illusions: `dissolve`/`distance` blends
  (`capcut-dark-villain-aura` distance 0.32 s; `capcut-slowed-aura`
  dissolve) over matched framing.
- **Gap / approx:** *gap* — no morphing/interpolation in the engine.
  A dissolve over matched poses is an approximation; do not call it a
  morph. True morph needs generated intermediate frames (separate,
  user-approved route).

### 23. Seamless loop reset
- **Style:** Last frame matches first frame so the reel restarts
  invisibly; the transition is end→beginning, and rewatch rate is the
  payoff [S8].
- **Viral use:** Transformation loops, outfit cycles, aura pulses,
  any short edit designed to be watched 3–4 times before the viewer
  notices.
- **Duration:** 0.25–0.45 s on the seam join.
- **Our equivalent:** `transformation-loop` grammar: `circleopen` …
  `circleclose` symmetric pair (0.28 s), or `fade`/`fadeblack` both
  ways. Never `fadewhite` on the seam — it marks the restart.
- **Gap / approx:** *real if clip choice matches the seam* (same pose/
  composition, ideally same clip); no transition hides a mismatched
  seam on repeat viewing.

---

## D. Glitch / digital — corrupted power

### 24. Glitch slice cut
- **Style:** Frame breaks into horizontal/vertical slices that shear
  sideways and resolve as the next clip — system error, corrupted
  signal [S3].
- **Viral use:** Cyber/cursed characters, villain "system" edits,
  ultrafunk/glitch phonk, plot-twist punctuation [S4].
- **Duration:** 0.06–0.15 s.
- **Our equivalent:** xfade `hlslice/vuslice` (+ `diagtl`, `pixelize`)
  in `capcut-glitch-rgb` at 0.08 s; `hrslice/vdslice` valid, unused.
- **Gap / approx:** *real*. Slices shred faces mid-frame — use on
  action frames, not expressions that must be read. Glitch is a
  character trait, not a general energy button.

### 25. RGB split / chromatic aberration hit
- **Style:** Colour channels pull apart into red/blue fringes on the
  hit, then snap back into register.
- **Viral use:** Drop impact, VHS/retro edits, cursed-energy flare,
  glitch-phonk accent stacked on entry 24.
- **Duration:** 0.10–0.30 s per hit *(folklore)*.
- **Our equivalent:** `capcut-glitch-rgb` — slice/pixelize joins +
  hue-shift grade + band-slice/RGB-split heroes (`glitch{}` →
  `slice=true` fixed 8 horizontal bands, even +dx / odd -dx,
  before time-gated `rgbashift` centred on the incoming beat,
  3 heroes/0.5 beat/8px; RGB also preset-real in
  `fast-beat`/`montagem-phonk` with `slice=false`, true RGB 3 of 49;
  `glitch{}` 4 of 49, `slice=true` 2 of 49 incl. slice-only
  `capcut-alt-double-exposure-dissolve`).
- **Gap / approx:** *real, hero-limited* for the fringe and the
  fixed-8-band horizontal slice (smear edges, slice-only
  `rgb_shift=0` works, pure-edit only); *approx/gap* only for
  datamosh, not implemented.

### 26. Pixelize / mosaic break
- **Style:** Frame breaks into big blocks and resolves as the next
  clip — digital censor/identity-hide turned into a join.
- **Viral use:** Identity reveal (masked→unmasked), game/8-bit edits,
  glitch accent (max ~1 in 4 joins).
- **Duration:** 0.06–0.15 s. At ≥0.25 s viewers read "low quality",
  not "glitch".
- **Our equivalent:** xfade `pixelize` in `capcut-glitch-rgb` (0.08 s).
- **Gap / approx:** *real*. Centre subject survives best.

### 27. Datamosh / melt smear
- **Style:** Pixels from clip A smear and melt into clip B, motion
  vectors dragging colour across the join — psychedelic, broken-codec
  look.
- **Viral use:** Dream/hallucination sequences, cursed-domain
  transitions, experimental AMV texture.
- **Duration:** 0.30–0.70 s *(folklore)*.
- **Our equivalent:** `dissolve` (grainy blend) or `distance` (uneven
  resolve) at slow durations — `capcut-sad-piano-memories` dissolve
  0.8 s is the texture end of the range.
- **Gap / approx:** *gap* — no datamoshing in the engine; dissolve is a
  soft approximation with none of the smear. Do not promise the melt.

---

## E. Graphic / print — manga and poster joins

### 28. Halftone / manga-dot flash
- **Style:** Frame flashes into black-and-white halftone dots (print
  texture) for a few frames and resolves into the next, coloured shot.
  Anime tutorials overlay a halftone plate with splice joins for
  exactly this beat [S7].
- **Viral use:** Colour↔manga-panel swaps, Blue-Lock-style panel edits,
  print-to-anime reveals.
- **Duration:** 0.10–0.25 s *(folklore)*.
- **Our equivalent:** `fadegrays` (colour drains through grey) in
  `capcut-sad-piano-memories` (0.8 s — would need a short-duration
  variant) + `capcut-manga-panel` joins for the panel half.
- **Gap / approx:** *approx* — grey drain, no dot screen. The halftone
  texture itself is a gap (no overlay assets are copied or shipped).

### 29. Manga panel open / curtain reveal
- **Style:** New clip opens as an expanding panel or parting curtain —
  a page coming alive; wants borders and flat colour.
- **Viral use:** Manga-panel edits, chapter breaks, stage/character
  reveals, quote/poster joins.
- **Duration:** 0.18–0.35 s.
- **Our equivalent:** xfade `rectcrop`, `vertopen`, `horzopen`,
  `diagbr` in `capcut-manga-panel` (0.22 s); `vertclose/horzclose`
  valid for panel-close/cliffhanger endings, unused.
- **Gap / approx:** *real*. Needs the border/frame to sell it; without
  one it reads as a crop glitch. Theatrical — breaks villain menace.

### 30. Iris open / close (circle reveal)
- **Style:** Expanding circle reveals the next clip (open) or closes
  down on eyes/face/symbol (close) — retro anime iris.
- **Viral use:** Transformation open, outfit reveal, guess-reveal,
  cliffhanger tunnel-close, loop framing pair (entry 23).
- **Duration:** 0.20–0.40 s open; 0.25–0.45 s close.
- **Our equivalent:** xfade `circleopen` (`capcut-guess-reveal`,
  `outfit-change`, `transformation-loop`) / `circleclose`
  (`capcut-dark-villain-aura`, `story-cliffhanger`).
  `circlecrop` valid, unused.
- **Gap / approx:** *real*. Centre-composed subjects only; charming
  once, costume-y in a cycle. A closing iris ends a thought — reserve
  for last join or loop partner.

### 31. 3D flip / page turn
- **Style:** Frame flips like a card/page (or cube face) to reveal the
  next shot on its back.
- **Viral use:** Photo-dump/recap edits, ranking cards, manga page
  turns, before/after flips.
- **Duration:** 0.25–0.45 s *(folklore)*.
- **Our equivalent:** `coverleft/coverright` or `revealleft/revealright`
  (valid ffmpeg, recommended in TRANSITIONS.md, not yet in presets)
  give the sliding-card half; `capcut-recap-photo-dump` currently uses
  `zoomin` cycles (0.18 s) instead.
- **Gap / approx:** *approx* — flat slide, no 3D rotation/perspective.
  Do not mix `cover*` and `reveal*` in one cycle.

---

## F. Time and light — feeling joins

### 32. Freeze-frame hit (freeze → release)
- **Style:** Motion freezes on a peak pose (often with flash, cutout,
  or a label), holds a beat, then snaps back into motion or cuts out
  of the freeze [S2][S8].
- **Viral use:** Phonk freeze edits, "cold" pose punctuation, ranking/
  intro name-card moment, cliffhanger hold.
- **Duration:** Hold 0.5–2 beats; release on the next downbeat
  *(folklore for exact holds)*.
- **Our equivalent:** Engine `freeze` heroes (hold the action frame,
  half-beat grid, min-gap rules), **preset-real in 7 of 49**
  (`capcut-beat-sync-shake`, `capcut-dark-villain-aura`,
  `capcut-food-warm-pop`, `capcut-travel-landscape`,
  `capcut-velocity-ramp`, `montagem-phonk`, `transformation-loop`)
  and opt-in elsewhere via `--freeze-slots` / `--freeze-beats`.
  Pair with `fadewhite` or `zoomin` on release.
- **Gap / approx:** *real for the hold*; *gap* for subject cutout/
  outline/label-pop treatment — no segmentation in the engine.

### 33. Focus pull / blur snap (vertical-blur anime join)
- **Style:** Shot starts soft/blurred and snaps sharp on the beat —
  or blurs out into the next shot. Anime edits stack a vertical-blur
  join with shake and a slight zoom/rotate for the manga↔colour swap.
- **Viral use:** Eye-open reveal, memory→present, dream exit, soft
  lyrics joins that still land on a beat.
- **Duration:** 0.20–0.40 s, sharp frame exactly on the beat.
- **Our equivalent:** `hblur` joins (`montagem-phonk`, `fast-beat`,
  `voice-cold-monologue`) + blurred-open presets
  (`capcut-flash-glow-reveal` 0.8 s blur open, `capcut-dark-villain-aura`
  1.0 s) for the opener version.
- **Gap / approx:** *approx* — `hblur` is a horizontal smear blend, not
  a true defocus rack; no per-clip blur ramp in presets. Snap timing
  is real (beat-centred), the optics are not.

### 34. Light leak / film-burn sweep
- **Style:** Warm light streaks wash across the frame and burn through
  to the next shot — nostalgic, romantic, golden-hour join [S3].
- **Viral use:** Lyrics/romance edits, memory montage, couple edits,
  soft glow-up reveal where white flash is too harsh.
- **Duration:** 0.30–0.60 s *(folklore)*.
- **Our equivalent:** `fade`/`dissolve` at elegant durations with warm
  grade: `capcut-aesthetic-lofi` (0.5 s), `capcut-couple-love-story`
  (0.55 s), `slow-smooth-lyrics` (0.6 s); `fadeslow` for the peak line.
- **Gap / approx:** *approx* — warm dissolve, no leak streaks/burn
  texture (no overlay assets copied or shipped). Grade + duration
  carry the feeling; label it so.

---

## Choosing among the 34 (30-second version)

1. Name the join's job: hit (A), travel (B), hide (C), corrupt (D),
   print (E), or feel (F). One family per reel, one accent from another
   family at the phrase change/drop (TRANSITIONS rules 1–2).
2. Check the gap column before promising: entries 4, 17 (automation),
   22, and 27 are gaps; 1, 5, 9, 10, 15, 18, 19, 25, 28, 31, 33, 34 are
   approximations. Everything else is real in the engine today.
3. Set `transition_s` inside the intersection of the chosen entries'
   durations; if ranges don't intersect, they don't belong in one
   preset cycle.
4. Direction follows subject motion; flash/shake/squeeze budgets are
   spent once, on the drop.
5. Render, watch on loop twice. If you can name the transition you just
   saw, shorten it or cut its frequency — the character should be the
   memorable part.

## Sources (style research only, paraphrased; URLs verbatim)

- [S1] https://github.com/nguyenminhduc9988/cutforge-studio/blob/HEAD/research/viral-templates-research.md
- [S2] https://varg.ai/how-to/browse/skills/transitions
- [S3] https://capsapk.com/trending-capcut-transitions-2026/
- [S4] https://grow.uzitechnologies.com/how-to-add-transitions-in-capcut/
- [S5] https://alightmotionsapp.com/how-to-make-velocity-shake-edits-in-alight-motion/
- [S6] https://domer.io/blog/trending-reel-transitions-editing-tips
- [S7] https://www.instagram.com/reel/DY5O2LGCwob/
- [S8] http://orelon.ai/blog/best-video-transition-effects-tiktok-reels
- Also consulted: https://medium.com/@info.seoperson/10-advanced-capcut-transitions-to-make-your-tiktok-videos-go-viral-af114918d91d
- Also consulted: https://aifordigitalmarketing.com/blog/capcut-transitions-guide
- Also consulted: https://orelon.ai/blog/video-transitions-tiktok-instagram-reels
- Also consulted: https://alightmotionsapp.com/how-to-do-speed-ramping-velocity-curves-alight-motion/

Folklore flag: creator-guide numbers (shake curves, velocity percentages,
exact transition durations, "most-used" rankings) disagree across these
sources and none are platform measurements. Entries relying on them are
marked *(folklore)* above; unmarked durations and all xfade/preset facts
come from this workspace's `TRANSITIONS.md` and `presets/*.json`.
