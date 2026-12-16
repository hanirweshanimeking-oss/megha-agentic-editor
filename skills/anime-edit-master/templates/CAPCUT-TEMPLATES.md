# CapCut Template Taxonomy & Slot Recipes — Round 2

Structure lessons only, paraphrased from public trend guides (sources at the
end). **No CapCut template, asset, music, font, sticker, effect file, or Pro
item was downloaded or copied, and none should be.** What we borrow is the
*anatomy*: how many slots, how long each slot lives, where the text sits, and
which effect family carries the beat. Our clips and audio stay user-supplied
or authorized; our presets stay original JSON for `render_template.py`.

Companions, not repeats: `ROUTING.md` picks among our 49 presets by goal /
character / song pack; `HOOKS.md` owns hook wording; `TRANSITIONS.md` owns
xfade grammar. This file answers a different question: *what shape is a
trending template, slot by slot, and how do we fill that shape with our own
material without becoming a copy?*

## 1. What a "template" actually is, structurally

A CapCut template is a fixed timeline with empty slots: total duration, slot
count, per-slot length, transitions, effects, text layers, and usually a
sound are pre-decided; the user only swaps media and text. That is why two
templates of the same style can demand totally different footage — 12 slots
of 0.5s is a flash montage, 3 slots of 4s is a slow story. Before choosing
any shape, check three numbers: **slot count, seconds per slot, aspect
ratio** (9:16 for reels; many trending phonk/1v1 templates are 1:1 or 3:4 —
take the rhythm, not the crop).

Our engine centres every xfade on a measured beat and supports both slot
rhythms: uniform (`beats_per_clip × 60/BPM`) and unequal `beats_pattern`
(long build → burst of short slots at the drop, cycled; 14 of the 49 presets
ship a pattern, `--beats-pattern` overrides, `--beats-per-clip` forces
uniform). *History: unequal slots were the single biggest structural gap in
Round 2; `beats_pattern` closed it 2026-12-16 (§6).*

Honesty labels used below: **real** = engine truly does it; **approx** =
preset name evokes the style but part of the mechanism differs or is missing
(e.g. karaoke has no highlight sweep/3D text, glitch datamosh is still missing — true RGB split and fixed-8-band horizontal band-slice are now preset-real in `capcut-glitch-rgb`, below);
**gap** = no preset, or engine cannot do it yet. Velocity and shake are
**real but hero-limited** (closed 2026-12-16; they were approx xfade +
push-in illusions in Round 2): a true piecewise `setpts` speed curve
(rush → brake → slow floor centred on a beat → snap) and a true decaying
cosine crop-shake (peak on the beat) now run live in 6 presets
(`capcut-velocity-ramp`, `capcut-beat-sync-shake`, `montagem-phonk`,
`fast-beat`, `capcut-speed-lines-anime`, `capcut-dark-villain-aura`), but
only on selected hero slots — never every slot, never stills, and gated by
mode (lyrics: shake amp ≤8, no velocity; voice: neither). Freeze accents
are likewise engine-real (`freeze{}` / `--freeze-beats` / `--freeze-slots`,
closed 2026-12-16) and **preset-real in 7 of 49** (`capcut-beat-sync-shake`,
`capcut-dark-villain-aura`, `capcut-food-warm-pop`,
`capcut-travel-landscape`, `capcut-velocity-ramp`, `montagem-phonk`,
`transformation-loop`); opt-in elsewhere. True RGB glitch is engine-real
(`glitch{heroes,beats,rgb_shift,slice}` → time-gated `rgbashift`
centred on the incoming beat, pure-edit only) and **preset-real in
3 of 49** (`capcut-glitch-rgb`, `fast-beat`, `montagem-phonk`;
`glitch{}` total 4 of 49 incl. slice-only
`capcut-alt-double-exposure-dissolve`).
Band-slice `slice=true` is engine-real (fixed 8 horizontal bands,
even +dx / odd -dx, dx = `2*max(rgb_shift,8)`px at 1080w scaled,
same beat-centred window before `rgbashift`, smear-clamped edges,
slice-only `rgb_shift=0` works, `slice` absent/false legacy
bit-identical) and enabled in 2 of 49 (`capcut-glitch-rgb` +
slice-only `capcut-alt-double-exposure-dissolve`;
`fast-beat`/`montagem-phonk` keep `slice=false`); horizontal/
fixed-band only, no datamosh. White-flash heroes are likewise
engine-real (`flash{heroes,beats,strength,min_gap_beats}` →
raised-cosine `eq` brightness envelope centred on the incoming
beat, peak `strength` ≤0.6) and **preset-real in 3 of 49**
(`capcut-countdown-drop` 2 heroes/0.5 beat/0.45/min-gap 6,
`transformation-loop` 2/0.5/0.4/min-gap 8,
`capcut-food-warm-pop` 1/0.5/0.35/min-gap 8); opt-in elsewhere via
preset copy (no `--flash` CLI), still-photo slots may be heroes,
no active flash in voice mode, lyrics strength ≤0.35.
`capcut-flash-glow-reveal` ships no `flash{}` (fadewhite joins +
grade only). Dark-beat heroes are likewise engine-real
(`dark{heroes,beats,strength,min_gap_beats}`, defaults 3/0.5/0.5/4
→ factor `1-strength*raised-cosine` centred on the incoming beat,
minimum `(1-strength)` on the beat frame, gated `geq` dimming
toward black/neutral, no hue shift) and **preset-real in 3 of 49
checked 2026-12-16** (`capcut-dark-villain-aura` 2 heroes/0.5
beat/0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap
8, `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8);
opt-in elsewhere via preset copy, still-photo slots may be
heroes, voice banned, layout excluded, lyrics strength ≤0.35,
strength 0–1 hard with taste warning >0.85; flash+dark compose
multiplicatively with a per-slot warning; absent = legacy
bit-identical; report `dark_slots`; gated `geq` expensive at
1080×1920 (~4s/5 frames measured).
Ordered clips (`--clips-ordered`), duo alternation (`--duo`), and
still-photo slots (`.jpg/.jpeg/.png/.webp`, push-in, mixed with clips) are
also real (closed 2026-12-16). Split panels / grid / tier4 rows are shipped
(4 of 49, tier4 position only — no labels). Remaining structural
gaps: labelled tier board, carousel slide export, and mask
tracking / cut-out subject (§6 C, §7).

## 2. Taxonomy

Slot counts/durations are typical ranges paraphrased from the sources, not
any one template's exact recipe. "Beat pattern" = how cuts relate to the
measured grid. Text slots = title / subtitle / timed lines / ending in our
engine's terms.

| # | Template type | Slots | Duration | Beat pattern | Text slots | Effect family | Our equivalent |
|---|---|---|---|---|---|---|---|
| 1 | Velocity / speed-ramp | 1 hero clip re-cut, or 6–16 | 10–17s | Speed dips slow on the hit, races between hits; cut on beat | 0–1 hook word | Speed curve (≈2x → ≈0.3x → back), flash, shake on hit, motion blur | `capcut-velocity-ramp` — **real, hero-limited** (`beats_pattern` 4,4,2,2,1,1,1,2; true rush→slow-floor→snap curve on up to 3 hero slots; non-hero slots unretimed, joins still xfades) |
| 2 | Shake beat-sync | 12–21 | 10–17s | 1 slot per beat, slide L/R alternating | 0–1 | Shake decaying per slot, slide joins, optional cut-out subject sliding over | `capcut-beat-sync-shake` — **real, hero-limited** (pattern with 2-beat drop hold + half-beat burst; true decaying shake on up to 3 heroes; cut-out overlay = gap) |
| 3 | Phonk / Montagem hard edit | 12–27 | 10–20s | 1–2 beats/slot, hardest hits get flash/zoom | Sparse menace/hook words | Dark grade, bass emphasis, flash-zoom, freeze accents | `montagem-phonk`, `fast-beat` — real (shake heroes in both, velocity heroes in montagem; freeze accent preset-default in `montagem-phonk` (1 beat; 7 of 49 presets ship freeze), opt-in via `--freeze-beats`/`--freeze-slots` in `fast-beat`; true RGB glitch heroes preset-default in both (3 of 49) — was gap, closed 2026-12-16) |
| 4 | Flash-photo beat | 15+ stills | 7–15s | 1 still per beat, sometimes 2 per beat at outro | Title only | White flash between stills, punch zoom | `capcut-photo-slideshow-beat` — **real** (still-photo slots with push-in, mixed stills+clips; pattern 2,2,1,1,0.5×4 accelerates into the outro — was gap, closed 2026-12-16) |
| 5 | Beat-sync photo slideshow | 6–10 | 10–15s | 1 slot per beat/bar, best photo first | Title + optional date | Push-in per slot, soft flash | `capcut-photo-slideshow-beat` — real (stills real; force uniform 2 bpc via `--beats-per-clip` for the slow slideshow form) |
| 6 | Photo dump / recap | 15–25 | 20–33s | Fast even slots, one slower hero slot mid-way | Title ("my year so far" style, own words), date lines | Warm grade, zoom/fade joins | `capcut-recap-photo-dump` — real (pattern with slower hero slot, stills real; was gap, closed 2026-12-16; retro@0.35 overlay under text, sepia+grain+vignette+contrast, not VHS) |
| 7 | Collage / grid reveal | 4–12 tiles | 8–15s | Tiles land one per beat, grid completes on drop | Title after grid completes | Split-screen tiles, layered collage | **Gap (remaining)** — engine has no grid/split-panel layout |
| 8 | Lyrics on screen (word-pop) | 5–9 clips | 15–30s | Cuts every 3–4 beats; words timed to sung phrase, not cuts | Real lyric lines, low-centre pop | Warm grade, smooth joins, text is the effect | `lyrics-pop`, `capcut-text-hook` — real |
| 9 | Karaoke / 3D lyrics | 8–15 | 20–30s | Line changes on phrase; highlight sweeps with voice | Real lyric lines, big centre, colour-cycling | Bold text animation, glow/3D text in originals | `capcut-karaoke-highlight` — approx (line-by-line colour cycle; no sweep, no 3D text) |
| 10 | Text-hook / storytime / POV | 3–6 | 10–20s | Slow slots; text beats matter more than music beats | Big hook frame 1 + 2–4 short lines | Minimal effects, readable without sound | `capcut-text-hook`, `story-cliffhanger` — real |
| 11 | Sad / memories / shayari | 1–5 | 15–30s | 6–8+ beats/slot, fades not cuts; shayari ≈1s per 3–4 words + pause | One quiet line, or a two-line couplet, small centre | Drained/B-W colour, slow push-in, rain/film mood in originals | `capcut-sad-piano-memories`, `quote-portrait`, `capcut-shayari-two-line` — real (rain overlay = gap, and not needed; shayari preset was gap, closed 2026-12-16) |
| 12 | Couple / love story | 5–11 | 15–28s | Slow even slots, soft joins; names/date text early | Names + date + one sweet line (own words) | Warm grade, glow, heart motifs in originals | `capcut-couple-love-story` — real (names+date slots; `--duo` alternating real; heart/glow overlay and per-side grade = gap; was partial gap, closed 2026-12-16) |
| 13 | Birthday / celebration | 8–15 (fast) or 3–5 (elegant) | 10–33s | Fast dump on beat, or slow candle-moment slots | Name + age/date + wish line | Bright warm grade, confetti/balloon motifs in originals, pop text | `capcut-birthday-celebration` — real (stills real, fast/elegant via `--beats-per-clip`; confetti@0.35 overlay under text — procedural falling coloured rectangles, face-thinned not face-clear, screen blend washes on white, no balloon shapes/paper physics, checked 2026-12-16; was gap, closed 2026-12-16) |
| 14 | Transformation / before-after / glow-up | 2 matched + payoff repeats | 7–15s | Before held short → snap exactly on drop → after held longest | Question hook + one payoff word | Flash/spin/swipe reveal, B/W→colour | `transformation-loop`, `capcut-flash-glow-reveal`, `outfit-change` — real (matched-framing is a clip-choice job, not an effect) |
| 15 | Countdown → drop | 4–8 | 10–15s | Numbered build slots on beats, drop slot = money shot, held longest | Huge centre 3-2-1 timed lines, then none | Zoom/flash joins, high contrast | `capcut-countdown-drop` — real via timed lines file |
| 16 | Manga-panel edit | 6–14 panels | 10–20s | 2 beats/panel, panel-open joins | Sparse impact words | Mono high-contrast, thick panel frame, page-turn joins | `capcut-manga-panel` (full-screen frame + mono) / `capcut-manga-panels` (shipped `manga3` hero+2 page) — approx (no speech bubbles/halftone/page-turn) |
| 17 | Slowed aura / slow-motion moment | 3–7 | 12–20s | Long slots (slowed tempo ⇒ few beats = long clip), one hero moment | 0–1 quiet word | Blur-dark open resolving to stare, cold grade, vignette | `capcut-slowed-aura`, `capcut-dark-villain-aura` — real |
| 18 | Attitude slow-walk | 1–4 | 10–15s | One continuous walk/entry, cuts only on phrase | Bold hook line, name title | Push-in, sharpen, dark or hot grade, dark-beat dip | `capcut-attitude-slow-walk` — real (was partial gap, closed 2026-12-16; dark-beat heroes `dark{}` 2/0.5/0.5/min-gap 8 checked 2026-12-16) |
| 19 | Glitch / RGB / ultrafunk | 12–20 | 10–15s | 1 beat/slot, slice joins | Cyan/magenta pop words | Slice/pixelize joins, hue-shift neon, band-slice + true RGB-split heroes | `capcut-glitch-rgb` — **real, hero-limited** (xfade slices + hue + `glitch{}` band-slice `slice=true` fixed 8 horizontal bands before true RGB split, 3 heroes/0.5 beat/8px; RGB also in `fast-beat`/`montagem-phonk` with `slice=false`, true RGB 3 of 49, `glitch{}` 4 of 49, `slice=true` 2 of 49 incl. slice-only alt; approx only for datamosh, not implemented) |
| 20 | Cinematic slow-zoom | 3–6 | 15–30s | 6+ beats/slot, long smooth joins | Title only, small | Push-in, muted film grade, letterbox in some originals | `capcut-cinematic-slow-zoom`, `best-moments-montage` — real (letterbox = border preset variant) |
| 21 | Aesthetic lo-fi / retro film | 4–8 | 15–30s | 5–6 beats/slot, dissolves | Small elegant lyric/quote lines | Soft warm grade, grain/light-leak/date-stamp in originals | `capcut-aesthetic-lofi` — approx (vhs@0.35 overlay shipped, switched from grain@0.2; no light-leak/date-stamp in this preset); `retro` overlay type now engine-real (sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49) — faded film, **not VHS**; tape look = `vhs` overlay preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (tracking band/scanlines/fringe/0.7Hz flicker, cap 0.5 warning, no date stamp/head-switch, checked 2026-12-16) |
| 22 | 1v1 versus / duo | 20–40 alternating (long) or 12–16 (short) | 15–31s | Sides trade shot-for-shot, ≈0.5–0.8s/slot, faster at climax | "VS" hook + two names | Flash/blur joins, warm-vs-cool side grades, split-screen in some | `capcut-duo-versus` + `--duo` — **real** (A,B,A,B alternation, each side cycles in order, paired `beats_pattern`; `--clips-ordered` also real; was gap, closed 2026-12-16). Approx/gap: one grade for all slots (no per-side warm/cool), no split-screen, no VS badge |
| 23 | Speed-lines anime action | 10–18 | 10–15s | 1 beat/slot, wind joins follow motion direction | Impact words | Wind/speed-line joins, hot saturation, push-in, speedlines@0.35 static radial-ray overlay (face-clear centre) | `capcut-speed-lines-anime` — real (xfade wind family + speedlines overlay; not animated/hand-drawn lines) |
| 24 | Mass entry / festival dance | 6–12 | 12–18s | 2 beats/slot, entry pose first and last | Big pop hook, own ending line | Hot warm grade, gold frame, zoom joins | `mass-dance-festival` — real |
| 25 | Voice monologue / quote (our extension) | 4–8 | Voice length | Slots follow voice pauses, music ducked | Lines timed to voice, low pop | Dark/soft grade, centre portrait variant | `voice-cold-monologue`, `voice-motivational`, `story-cliffhanger` — real; rarer as CapCut templates, core for us |
| 26 | Ranking / Top 5 | 5 ordered | One pattern cycle (24 beats) | Weakest-first #5→#1, #1 held longest | Title + rank line per slot + ending question | Sequential full-screen reveal, zoom joins | `capcut-ranking-top5` — real (ordered slots, pattern 4,4,4,4,8; was partial gap in §7, closed 2026-12-16). Gap: no persistent rank badge/list (simultaneous tier rows = `capcut-tier-list` tier4, position only — no labels) |
| 27 | Guess / quiz reveal | 3 ordered | One pattern cycle (20 beats) | Two tease/thinking slots → reveal held longest | Question title + hint/count lines + answer line | Blur-open tease, iris reveal joins | `capcut-guess-reveal` — real (pattern 6,6,8, still tease slot allowed; closed 2026-12-16). Approx/gap: no timer bar, no A–D options grid, no true silhouette/mask — concealment is clip choice |

Patterns across the whole taxonomy:

- **Slot count is the style.** ≤5 slots = mood/story (sad, couple, cinematic);
  6–12 = balanced edit (lyrics, transformation, mass); 13+ = energy dump
  (phonk, shake, flash-photo, 1v1). Picking a 20-slot shape with 3 verified
  clips guarantees visible repeats — slot count must fit verified footage.
- **Text is a slot too.** Every family reserves 1–3 text slots (hook,
  name/date, lyric lines, payoff word). Unchanged placeholder text is the
  fastest "copy" tell; ours are always written fresh (`HOOKS.md`).
- **The drop slot is protected.** In countdown, transformation, velocity and
  phonk shapes, one slot (the money shot) is longer/cleaner than the rest.
  Our `beats_pattern` presets can now literally lengthen the drop/#1/reveal
  slot (ranking, guess, countdown, duo); on uniform presets, still save the
  best clip for last and let the ending text hold over it.
- **Aspect and song are the trend's fingerprint.** Same rhythm in 9:16 with a
  different audio window already reads as a different reel.

## 3. Slot-filling recipes (hook / build / drop / payoff / loop)

Universal anatomy, whatever the family. Percentages of total duration:

| Phase | Share | Job | Clip choice rule |
|---|---|---|---|
| Hook | 0–10% (slot 1) | Stop the scroll; state the promise | Best face/eyes/pose frame, already moving; never a logo, never a dark/empty segment |
| Build | 10–45% | Raise energy or feeling in steps | Each slot one step stronger/closer than the last; alternate wide ↔ close-up so cuts read |
| Drop | ≈45–60% (one slot) | The beat/lyric/number everything aimed at | Money shot: power-up, stare, entry pose, after-form; cleanest clip, centred subject |
| Payoff | 60–90% | Cash the hook's promise repeatedly | Variations of the drop idea — new angles/outfits/moments, same colour world |
| Loop | Last slot | Make replay invisible | Echo slot 1's pose/colour/framing; ending text only if it earns a comment/part-2 |

Worked slot maps (adapt counts to verified clips; `H`=hook, `B`=build,
`D`=drop, `P`=payoff, `L`=loop):

- **7 slots — lyrics / couple / transformation (15–20s):**
  `H B B D P P L` — hook face, two story/lyric slots, drop on the phrase or
  after-form, two payoff variations, loop pose. Text: title on H, real lyric
  lines across B–P, payoff word on D only.
- **12 slots — phonk / shake / velocity / mass (12–16s):**
  `H B B B D P P P P P P L` — hook already at full energy, three build hits,
  drop = strongest impact, payoff = rapid variations (this is where 1-beat
  slots belong), loop echoes H. Text: hook words on H/D, silence elsewhere.
- **20 slots — flash-photo / 1v1 / photo dump (15–25s):**
  `H B×6 D P×10 L` with sides alternating `A B A B…` for 1v1 and the two
  best shots saved for D and L. Needs 15+ distinct verified clips/stills or
  it visibly cycles — shorten instead of repeating.
- **4 slots — sad / shayari / cinematic (18–30s):**
  `H B D L` where D is not a drop but the emotional peak (teary close-up,
  colour returning, walk-away). Text ≤2 lines total; let the song carry it.
- **Countdown special case:** `B(3) B(2) B(1) D P L` — numbers are timed
  lines centred on beats, D lands exactly on the musical drop; if the drop
  timing can't be verified, don't fake numbers — use flash-reveal instead.

Filling rules that prevent the common template failures:

1. **Strongest first, second-strongest last.** Slot 1 decides the stop;
   the last slot decides the loop. The middle can be merely good.
2. **Match media type to slot type.** Moving clip in a still-photo shape
   looks chaotic; still in a velocity shape looks dead (stills are never
   shake/velocity/freeze heroes — demoted and reported). Still slots are
   real now (push-in, mixed with clips); choose stills for photo shapes and
   clips with a clear single action for hero shapes.
3. **One colour world across all slots** (ROUTING non-negotiable). In 1v1,
   the *exception* is deliberate: warm side vs cool side, consistent per side.
4. **Centre the subject** in zoom/flash/shake shapes — punch-ins crop edges.
5. **Action must finish inside its slot.** A 0.5s slot needs a pose/impact,
   not a developing move; trim start points (`verified/*.json`) so the peak
   lands mid-slot.
6. **Never repeat a clip within 3 slots**; if the verified list is short,
   cut duration/slots before cycling (ROUTING: ≤3 clips ⇒ 10–14s).

## 4. Make it ours, not a copy — change at least 3

ROUTING already requires ≥3 changes per render; against a *specific trending
template* the bar is stricter. Never reuse the same combination of
**song + slot timings + text + effect order** — that combination is the
template. Change at least three of these, including at least one from the
first group:

- **Structure (pick ≥1):** slot count (±30% or more), duration, beats-per-clip,
  where the drop slot sits, hook-first vs build-first opening, loop ending
  vs cliffhanger ending.
- **Audio:** different song, or a different window/phrase of the same song
  (`--audio-start` on another downbeat); our own voice/lyrics timing.
- **Text:** hook wording in our words, caption position/colour, name/date
  slots filled with our character's identity, ending line or none.
- **Look:** grade world (dark-cool ↔ warm-gold ↔ mono), border/frame,
  transition family (wind vs zoom vs dissolve — see TRANSITIONS.md),
  one signature element per character reused across *their* reels.
- **Casting/order:** different character, clip order/`--seed`, which clip is
  saved for the drop, payoff variations the template didn't have.

Red lines: no template file/link import, no copied sticker/font/music/Pro
effect, no tracing a named template's exact per-slot durations, no leaving
placeholder text. If a shape only works with its original song and text, it
is not a shape we use.

## 5. Selecting by song energy × character

Energy 1–5 as in ROUTING (5 = aggressive phonk/drop, 1 = sad/cinematic).
First filter by energy + vocal type, then break ties by character, then
check slot count against verified clips.

| Song energy / type | Template shapes that fit | Avoid |
|---|---|---|
| 5, instrumental phonk/EDM drop | Phonk hard edit, shake, velocity, countdown, glitch, 1v1, speed-lines | Lyrics shapes (nothing to caption), sad/couple |
| 4, mass/dance/folk vocal | Mass entry, beat-sync slideshow, transformation, flash-photo | Dark villain grade on a bright track |
| 3, romantic pop / dark pop vocal | Lyrics word-pop, karaoke, outfit/glow-up, couple, text-hook | 1-beat flash shapes (words unreadable) |
| 3, slowed+reverb instrumental | Slowed aura, attitude slow-walk, manga-panel | Sad-piano grey (kills the bass point) |
| 2, soft romantic / lo-fi vocal | Slow lyrics, aesthetic lo-fi, couple, birthday-elegant | Shake/glitch (breaks the mood) |
| 1, sad/slowed vocal or piano | Sad memories, shayari, quote portrait, cinematic | Any 1-beat shape, countdown |
| Voice track over a bed | Voice monologue, storytime/text-hook, quote | Full-volume phonk under voice |

| Character type | Shapes that flatter them | Shapes that fight them |
|---|---|---|
| Cold genius / manipulator | Slowed aura, text-hook, quote, manga-panel | Birthday, couple-cute, mass dance |
| Villain / menace | Phonk, glitch, countdown, 1v1 (as the dark side) | Lo-fi, couple, birthday |
| Shonen hero / power-up | Transformation, velocity, speed-lines, mass, 1v1 | Sad (unless backstory reel) |
| Elegant / romantic lead | Lyrics, karaoke, couple, outfit, birthday-elegant | Shake, glitch |
| Cute / slice-of-life | Photo slideshow/dump, lo-fi, birthday-fast | Villain aura, phonk |
| Sad backstory | Sad/shayari, cinematic, quote | Flash-photo, countdown |
| Duo / rivals (two verified chars) | 1v1 alternating, duo payoff, transformation pair | Single-portrait quote |
| Iconic / manga audience | Manga-panel, quote, slowed aura | Neon glitch over mono panels |

## 6. Gaps — closed history and what remains (list only, do not create here)

*Honesty update 2026-12-16: everything Round 2 listed in §6 A/B has since
been built. It is kept below as closed history so old labels are not
re-quoted as current; §6 C is the live gap list.*

### A. JSON-only candidates — all closed 2026-12-16

1. **`capcut-birthday-celebration`** — shipped (warm gold border, name +
   date/age slots, wish lines, stills real; fast/elegant via
   `--beats-per-clip`; originally particles@0.25 warm rising spark
   dots, now confetti@0.35 under the text — procedural axis-aligned
   coloured rectangles, quarter-res hash grid, fall + sway,
   face-thinned not face-clear, screen blend washes on white, >0.4
   taste warning not error, ~1.7× particles cost; preset JSON checked
   2026-12-16). Still no balloon shapes or paper physics
   (rotation/flutter/depth); grade + pop text carry bright frames.
   The switch kept whole-canvas overlays preset-real in 7 of 49 then
   (recap retro@0.35 later took them to 8 of 49, checked 2026-12-16),
   with the particles preset count dropping 1 → 0 (type still
   engine-real, opt-in via preset copy).
2. **`capcut-couple-love-story`** — shipped (names + date, soft joins,
   push-in; alternating duo is real via `--duo`, see B2).
3. **`capcut-shayari-two-line`** — shipped (8 bpc, exactly two timed lines).
4. **`capcut-recap-photo-dump`** — shipped (`beats_pattern` with slower hero
   slot, stills real; distinct from the short accelerating slideshow; retro@0.35 overlay under text — sepia+grain+vignette+contrast faded film, no VHS lines/scratches/date stamp).
5. **`capcut-attitude-slow-walk`** — shipped (4 bpc, push-in, sharpen +
   vignette, no blur-open).
6. Also shipped since Round 2, from §7's candidate list:
   **`capcut-ranking-top5`**, **`capcut-guess-reveal`**, and
   **`capcut-duo-versus`** — taking the library from 27 → 33 → 35,
   then the 4 split-layout presets (`capcut-split-duo`,
   `capcut-manga-panels`, `capcut-grid4-recap`, `capcut-tier-list`)
   → 39, then the 6 tech-* voice presets (`tech-5-skills-list`,
   `tech-capcut-alternative`, `tech-gaze-attention`, `tech-model-demo`,
   `tech-skill-pipeline`, `tech-tool-repo`) → 45, then `capcut-travel-landscape` + `capcut-nature-scenery-green` (Batch 47, preset JSONs checked 2026-12-16) → 47, then `capcut-food-warm-pop` + `capcut-alt-double-exposure-dissolve` (Batch 49, preset JSONs checked 2026-12-16) → **49 presets** (pure-edit 31 / lyrics 9 / voice 9).

### B. Engine changes — all closed 2026-12-16

1. **Variable slot pattern** — closed: `beats_pattern` (0.5–16 beats/slot,
   half-beat steps, transitions still centred on the measured grid) ships
   in 14 presets; `--beats-pattern` overrides, `--beats-per-clip` forces
   uniform.
2. **Ordered two-character alternating (1v1/duo)** — closed:
   `--clips-ordered` preserves order exactly and `--duo "a1,a2|b1,b2"`
   alternates A,B,A,B with each side cycling independently; neither ever
   silently substitutes/skips. Remaining limit: one grade for every slot —
   no per-side warm/cool tint.
3. **True velocity + shake** — closed: piecewise `setpts` velocity curve
   (slow floor centred on a beat) and decaying cosine crop-shake (peak on
   the beat), live in 6 presets (`capcut-velocity-ramp`,
   `capcut-beat-sync-shake`, `montagem-phonk`, `fast-beat`,
   `capcut-speed-lines-anime`, `capcut-dark-villain-aura`). Honest limits:
   hero slots only (never every slot, never stills), overlap resolved by
   `hero_priority`, mode gates (lyrics shake amp ≤8 / no velocity; voice
   neither). It is now fair to promise the mechanism; still do not promise
   an exact CapCut/Alight feel or per-slot keyframe control.
4. **Still-photo slots** — closed: `.jpg/.jpeg/.png/.webp` anywhere a clip
   is accepted, push-in over the slot, mixed stills + clips allowed,
   reported as `still_slots`. Reusing a still repeats the same push-in.
5. **Freeze-frame accent** — closed in the engine: `freeze{heroes,beats}`
   preset field plus `--freeze-beats` / `--freeze-slots` CLI; hold stays on
   the beat grid, never shares a slot with velocity or an overlapping
   shake, stills are never freeze heroes, no active freeze in voice mode.
   Honest limit: hero-limited and **preset-real in 7 of 49**
   (`capcut-beat-sync-shake` 1 hero/0.5 beat, `capcut-dark-villain-aura`
   2/1, `capcut-food-warm-pop` 1/0.5, `capcut-travel-landscape` 1/1,
   `capcut-velocity-ramp` 1/1, `montagem-phonk` 2/1,
   `transformation-loop` 2/1); any other preset must ask for it
   explicitly via CLI/preset copy.
6. **True RGB glitch + band-slice accent** — closed in the engine:
   `glitch{heroes,beats,rgb_shift,slice}` preset field → time-gated
   `rgbashift` window centred on the hero slot's incoming beat,
   pure-edit only (no lyrics/voice), stills eligible, may share a
   slot with shake/velocity but not a freeze hold. **Preset-real in
   3 of 49** (`capcut-glitch-rgb` 3 heroes/0.5 beat/8px with
   `slice=true`, `fast-beat` and `montagem-phonk` 2/0.5/6px with
   `slice=false`; `glitch{}` total 4 of 49 incl. slice-only
   `capcut-alt-double-exposure-dissolve` 1/0.5/`rgb_shift=0`,
   so `slice=true` in 2 of 49). Band-slice: fixed 8 horizontal bands, even +dx /
   odd -dx, dx = `2*max(rgb_shift,8)`px at 1080w scaled, same
   beat-centred window before `rgbashift`, smear-clamped edges;
   slice-only (`rgb_shift=0`) works and `slice` absent/false is
   the legacy chain bit-identical. Honest limits: fixed 8 bands,
   horizontal only, smear edges, and there is no datamosh
   (hlslice/vuslice joins remain the slice-feel transition).
7. **Dark-beat envelope accent** — closed in the engine:
   `dark{heroes,beats,strength,min_gap_beats}` preset field
   (defaults 3/0.5/0.5/4) → factor `1-strength*raised-cosine`
   centred on the hero slot's incoming beat, minimum
   `(1-strength)` on the beat frame, gated `geq` dimming toward
   black/neutral (no hue shift). **Preset-real in 3 of 49 checked
   2026-12-16** (`capcut-dark-villain-aura` 2 heroes/0.5 beat/
   0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap 8,
   `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8);
   opt-in elsewhere via preset copy. Strength 0–1 hard, taste
   warning >0.85, lyrics ≤0.35, voice banned, layout excluded,
   stills eligible; flash+dark on one slot compose
   multiplicatively with a per-slot warning; absent = legacy
   bit-identical; report `dark_slots`. Honest cost: gated `geq`
   frames are expensive at 1080×1920 (~4s/5 frames measured).

### C. Remaining gaps — do not fake

- **Split panels / grid / tier rows — shipped** (4 of 49:
  `capcut-split-duo`, `capcut-manga-panels`, `capcut-grid4-recap`,
  `capcut-tier-list` tier4; `../CAPCUT-SPLIT.md`). Remaining gap:
  free collage / split-diary shapes beyond the fixed layouts.
- **Labelled tier board (S/A/B)** — tier4 rows ship position-only
  (no letters, header/label column, rank badges or per-row names);
  per-item label placement is still missing. `capcut-ranking-top5`
  is the sequential-reveal alternative.
- **Carousel slide export** — engine renders one 9:16 video; no 10–20
  slide feed carousel. Recap-photo-dump is the reel analogue only.
- **Mask tracking / cut-out subject / true silhouette** — no segmentation,
  mask, or tracking; guess-reveal concealment and shake cut-outs remain
  clip-choice jobs, not effects.
- Smaller approx/gaps that remain: per-side duo grade, VS/rank badges,
  quiz timer/options grid, karaoke sweep/3D text, datamosh glitch (true RGB split preset-real in 3 of 49, `glitch{}` 4 of 49, band-slice `slice=true` enabled in 2 of 49 — `capcut-glitch-rgb` + slice-only `capcut-alt-double-exposure-dissolve`, §6 B6),
  rain/heart overlays, balloon shapes, confetti paper physics
  (confetti rectangles themselves are engine-real, below), tracked
  aura rim/matte (fixed-violet aura wash itself now preset-real in
  `capcut-slowed-aura` aura@0.35, face-clear, cap 0.5 warning, not
  a matte — `../CAPCUT-MASK.md` B44-C; threshold-bloom glow
  preset-real in `capcut-dark-villain-aura` glow@0.6 +
  `capcut-alt-double-exposure-dissolve` glow@0.35),
  animated/hand-drawn speed
  lines (vhs/grain/lightleak/confetti/speedlines/glow/retro/aura overlays now
  preset-real in 13 of 49 — total checked 2026-12-16, changing,
  recheck; retro = sepia+grain+vignette+contrast in
  `capcut-recap-photo-dump` retro@0.35, >0.5 taste warning, not VHS;
  `vhs` type engine-real opt-in (tracking band/scanlines/fringe/
  0.7Hz flicker, cap 0.5 warning, no date stamp/head-switch) in
  preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1) — incl.
  birthday confetti@0.35, particles preset count
  now 2 (nature@0.12 + food@0.15), and speed-lines-anime speedlines@0.35 static radial rays),
  general keyframe-graph editing. Each needs layout, segmentation, or
  asset work the engine doesn't have; revisit only if the user asks for
  that exact shape.

## Sources (structure paraphrased; URLs verbatim)

- https://capcutproapps.com/best-capcut-templates-for-reels/
- https://knowledge-arrow.com/10-trending-capcut-templates-for-viral-instagram-reels/
- https://ccutapk.net/capcut-templates/
- https://ccutapk.net/new-best-free-1v1-capuchkin-capcut-template/
- https://ccutapk.net/1-v-1-battle-capcut-template/
- https://capcuttemplatess.com/
- https://capcuttemplatess.com/sad/
- https://ccapcuttemplates.com/shayari/
- https://www.templatecut.pro/blog/happy-birthday-capcut-template
- https://forkfree.dev/capcut/styles/velocity
- https://musicpromoclippers.com/blog/edit-culture-explained/
- https://www.capcut.com/en/explore/template-capcut-phonk/7497649642081273873?page=2

---

## 7. Round 3 — trending template formats (2026-12-16)

Style/structure only, paraphrased. **No CapCut template, asset, music, font,
sticker, effect file, or Pro item was downloaded, copied, or installed, and
none should be.** This round re-checks the 2026 format families named in the
brief against the current engine. *Honesty update 2026-12-16 (supersedes the
33-preset snapshot this section was first written against):* **49 presets**
(incl. 6 tech-* voice presets),
`beats_pattern` (unequal slots, transitions still centred on measured
beats), ordered/`--duo` alternating slots, still-photo slots
(`.jpg/.jpeg/.png/.webp` anywhere a clip is accepted, push-in over the slot;
mixed stills + clips allowed), true velocity speed-curve + decaying shake
heroes live in 6 presets, freeze accents are preset-real in 7 of 49,
true RGB glitch heroes in 3 of 49, white-flash heroes
(`flash{}`, brightness envelope on the incoming beat) in 3 of 49
(`capcut-countdown-drop`, `transformation-loop`,
`capcut-food-warm-pop`), and dark-beat
heroes (`dark{}`, dimming envelope on the incoming beat) in 3 of
49 checked 2026-12-16 (`capcut-dark-villain-aura`,
`capcut-attitude-slow-walk`, `capcut-alt-double-exposure-dissolve`);
`glitch{}` 4 of 49, `slice=true` 2 of 49; modes pure-edit 31 /
lyrics 9 / voice 9; styles 11 have / 25 approx / 0 gap. Round-2/3 gaps closed 2026-12-16:
recap/photo-dump, couple, birthday, shayari, attitude-slow-walk, ranking,
guess-reveal and duo-versus presets now exist; variable slots, duo
ordering, stills, velocity, shake, and freeze are engine features, not
gaps. Split panels/grid/tier shipped as 4 presets (`capcut-split-duo`,
`capcut-manga-panels`, `capcut-grid4-recap`, `capcut-tier-list`
tier4 position-only; `layout{}` in `../CAPCUT-SPLIT.md`).
Remaining gaps: labelled tier board, carousel export,
and mask tracking / cut-out overlay, as labelled in §2/§6 C.

### Source quality — folklore vs official

Almost everything public about "trending CapCut templates" is **folklore**:
third-party template farms, SEO listicles, and creator blogs paraphrasing
each other, often with inflated use-counts and weekly "updated" stamps that
are not evidence. Treat slot counts/durations below as typical ranges, not
measured platform data. The only near-official anchors found this round are
(i) CapCut's own template library / ranking-template page existence
(reported second-hand; not opened as a template, nothing imported), and
(ii) Instagram-side reporting that carousels can hold up to 20 slides and
mix images/video, attributed to Instagram's head in trade press. No source
here is a CapCut/Instagram trend report with methodology; completion-rate
and "viral" claims in the blogs are unverified and are **not** repeated as
facts below. Dates are the pages' stated update/publish dates as returned
2026-12-16.

### New / refreshed formats mapped to our engine

| Format (2026 shape) | Typical structure (paraphrased) | Our mapping (49 presets / engine) | Fit for anime character reels? |
|---|---|---|---|
| Photo dump (reel) | 5–10 stills smooth-zoom soft joins (India-2026 guides) up to 15–25 rapid stills / 20–33s recap; hook photo + bold title, snaps on beats, final hold. Live-Photo/motion-still variant reported late 2026. | `capcut-photo-slideshow-beat` (short, `beats_pattern` burst outro now possible), `capcut-recap-photo-dump` (long); **stills slots real** — posters/key frames with push-in, mixed with clips. Approx only for Live-Photo motion. | **Yes** — character poster/key-frame dump, arc recap, birthday dump (`capcut-birthday-celebration`). Needs 8+ distinct stills or it visibly cycles. |
| Dump carousel (feed, not reel) | 10–20 slides, unedited sequential photos, slide 1 = take/hook, last = payoff/CTA; saves/shares format, music optional. | **Gap — not a reel.** Engine renders one 9:16 video, no slide export. Closest reel analogue: recap-photo-dump with title/date lines. Do not fake a carousel as a video and call it one. | Partial — good idea source (hook slide → evidence → payoff) for story/quote reels; deliverable itself is out of engine scope unless user asks for stills pack. |
| GRWM (get ready with me) | Hook = occasion in 1s (often finished look flashed first), 6–12 step clips one step/beat, reveal held, end frame = opening frame for loop; text-led 15–30s, storytime voice 45–90s with mini-cliffhanger ~every 10s. | `outfit-change` / `transformation-loop` (before→steps→reveal, loop echo), `capcut-text-hook` for occasion line, voice presets for storytime variant. Ordered clips needed — use ordered/`--duo`-style ordering discipline, not shuffle. | **Yes, translated** — "get ready for battle/entry": base form → gear/eye/power steps → final form reveal. No beauty-product steps, no talking-head assumption. |
| POV | Big POV hook line frame 1, 3–6 slow slots, text beats > music beats, readable muted; direct-to-camera value-dump variant is creator-led. | `capcut-text-hook`, `story-cliffhanger`, `quote-portrait`; duo POV (rival's view) via `--duo` alternating. Real. | **Yes** — POV: you challenged him / POV: the villain noticed you. One line, own words; avoid copying a trending POV sentence verbatim. |
| Day-in-life / timestamps | 6–8 cuts labelled with clock times, first cuts quicker (~0.7–0.8s), middle slower (~1.2s), final payoff jump; diary variants 5–15 clips, 0.8–2.5s holds by mood (slow morning vs weekend recap). | `capcut-recap-photo-dump` / `capcut-aesthetic-lofi` / `capcut-cinematic-slow-zoom` + timed lines for timestamps; `beats_pattern` now gives fast-open/slow-middle honestly. Real-ish (timestamp text is ours). | **Yes, selective** — a character's day (training → school → night entry) if clips truly read as times of day; otherwise it becomes a labelled montage with fake times — don't invent a diary the footage doesn't show. |
| Ranking / Top 5–10 | Rank order revealed weakest-first (#5 → #1), one clip + number/name line each, #1 held longest; CapCut ranking templates reported free/customisable (second-hand). | `capcut-ranking-top5` — **real** (was partial gap, closed 2026-12-16): ordered #5→#1 slots, `beats_pattern` 4,4,4,4,8 holds #1 longest, rank lines timed per slot. Gap: no persistent rank badge/list (simultaneous tier rows = `capcut-tier-list` tier4, position only — no labels). | **Yes, strong** — top forms/entries/aura moments of one character, or duo ranking. Opinion must be ours; numbers are timed lines, not a copied template layout. |
| Tier list (S/A/B…) | Items grouped into labelled rows, one-line reasoning each, ~60s playful voice in guides; grid layout is the point. | `capcut-tier-list` — **real, position-only** (`tier4` S/A/B/C rows, covers lift C→B→A→S; no tier letters, header/label column, rank badges or per-row names/reasoning). Sequential alternative: `capcut-ranking-top5`. | **Yes** — anime tier talk (forms/characters) with the title carrying the promise; do not promise labels the engine does not render. |
| Guess / quiz reveal | Question top, options pop in, ~5s thinking timer, answer reveal held; one question per short clip (~8s default in one generator guide). Silhouette/blurred-character variant is the anime-native form. | `capcut-guess-reveal` — **real** (closed 2026-12-16): ordered tease,tease,reveal slots (`beats_pattern` 6,6,8), question/hint/answer timed lines, still tease slot allowed. Approx/gap: no timer bar, no A–D grid, no true silhouette/mask tracking — concealment is clip choice. | **Yes** — guess the character/form/eye, reveal on drop, comment bait in own words. Don't copy a quiz show's timer/options layout. |
| Seamless loop / micro-loop | Last frame/line leads into first; micro variant 3–7s aesthetic clip + bold hook sending viewer to caption, loops while they read. | `transformation-loop` (echo pose), any preset with last slot = slot-1 echo; `beats_pattern` short cycle. Real as clip-choice discipline; caption-reading loop is a posting tactic, not an engine feature. | **Yes** — aura stare / walk / transformation loop. Micro-loop + long caption only if user wants caption-led post; pure edits usually want the reel itself to carry it. |
| Split diary / split-screen vlog | 2–3 stacked horizontal panels playing at once, timestamp centred per panel, ~2s panels, wide+medium+close mix; or 50/50 top-bottom, PiP corner variant. | **Approx** — fixed split layouts shipped (`capcut-split-duo` duo-stack, `capcut-manga-panels` manga3, `capcut-grid4-recap` grid4, `capcut-tier-list` tier4; 4 of 49), but no per-panel timestamps/labels and no free diary geometry. Sequential diary (day-in-life row) is the labelled substitute. | Partial — duo/rival split flatters anime via `capcut-split-duo`; do not promise per-panel timestamps the engine does not render. |
| Film diary / aesthetic diary | Slow mornings, city-lights diary, December diaries etc.: 5–15 clips, warm/teal grade, grain/date-stamp in originals, small elegant text. | `capcut-aesthetic-lofi`, `capcut-cinematic-slow-zoom`, `slow-smooth-lyrics`; stills for diary photos. Approx: vhs/lightleak overlays now preset-real (`capcut-aesthetic-lofi` vhs@0.35, `capcut-cinematic-slow-zoom` lightleak@0.3); no date-stamp overlay. | Selective — slice-of-life / romantic / sad-backstory characters yes; menace/phonk characters no (grade fights the song). |
| Aura farming edit | Confidence-presence edit: slow-motion walk/entry, speed ramp into the moment, motion blur, zoom punch + flash/shake only on selected beats, dark cinematic grade; walking/portrait/entry variants. Term peaked in tier-list data Mar 2025 and is fading there, while 2026 edit blogs still push it — folklore vs data disagree, so treat as a durable style, not a fresh trend. | `capcut-slowed-aura`, `capcut-dark-villain-aura`, `capcut-attitude-slow-walk`, `capcut-velocity-ramp` (true velocity heroes, hero-limited), `montagem-phonk` (shake + velocity heroes) for hard version. Threshold-bloom glow overlay preset-real in `capcut-dark-villain-aura` (glow@0.6, highlights bleed, dark stays dark) + `capcut-alt-double-exposure-dissolve` (glow@0.35) and dark-beat heroes preset-real in `capcut-dark-villain-aura`/`capcut-attitude-slow-walk`/`capcut-alt-double-exposure-dissolve` (`dark{}` 2/0.5/0.6, 2/0.5/0.5 and 1/0.5/0.45, min-gap 8, checked 2026-12-16); fixed-violet aura wash preset-real in `capcut-slowed-aura` aura@0.35 (face-clear, cap 0.5, not a matte/rim — tracked rim = gap, `../CAPCUT-MASK.md` B44-C); confetti preset-real only in `capcut-birthday-celebration` confetti@0.35 checked 2026-12-16, particles now 2/49 presets (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15); neither is an aura). | **Yes, core** — this is our slowed-aura/attitude family with a trend name. One hero moment protected, shake/flash sparse; constant effects kill the aura point. |
| Anime velocity / shake (2026 refresh) | Velocity: speed dips on hit, races between; shake: decaying position/rotation keyframes ~0.2s steps, total shake <1s, settle clean; hard phonk shake faster/larger than smooth AMV bounce (guide numbers vary — folklore). | `capcut-velocity-ramp`, `capcut-beat-sync-shake`, `capcut-speed-lines-anime`, `fast-beat`, `montagem-phonk`, `capcut-dark-villain-aura`; `beats_pattern` improves slot rhythm. **Real, hero-limited** (was approx, closed 2026-12-16): true speed curve + decaying shake on selected hero slots only, never stills, mode-gated. | **Yes** — shonen action/power-up. Promise the mechanism, not an exact CapCut/Alight feel or per-slot keyframe control (§6 B3). |
| Year-end / wrapped recap (seasonal, Dec 2026) | "2026 recap / wrapped" templates surge in December guides: month-by-month or stat-card sequence, best moment last. | `capcut-recap-photo-dump` + date/month timed lines, stills+clips mix. Stat-card UI = gap/copy-risk, skip. | Yes in December — character's year / channel's best reels recap, own numbers only, no copied wrapped UI. |
| What-makes-you-happy / gratitude recap | Question hook, then warm life-recap slots answering it, couple/friendship/life moments; reported as a high-use template family in Dec 2026 farm guides (use-count unverified). | `capcut-couple-love-story`, `capcut-recap-photo-dump`, `slow-smooth-lyrics` with own question line. | Selective — romantic/duo/friendship anime yes; cold/villain characters no. Question wording must be ours, not the template's title as text. |

### Gaps after Round 3 (list only, do not create here)

1. **Closed 2026-12-16:** `capcut-ranking-top5` and `capcut-guess-reveal`
   shipped; split-layout presets `capcut-split-duo` /
   `capcut-manga-panels` / `capcut-grid4-recap` /
   `capcut-tier-list` shipped too (library now 49 presets total, incl. the 6 tech-* voice
   presets); true velocity
   curve, decaying shake, freeze accents (preset-real in 7 of 49),
   true RGB glitch heroes (preset-real in 3 of 49), white-flash
   heroes (preset-real in 3 of 49), and dark-beat heroes
   (preset-real in 3 of 49 checked 2026-12-16) are engine-real. **Still JSON-only candidates:**
   `capcut-grwm-entry` (occasion hook + step slots + reveal hold; may just
   be an `outfit-change` routing note instead of a new preset — check
   overlap first), `capcut-day-diary` (timestamp lines + fast/slow
   `beats_pattern`; may be a recap-dump variant, same overlap check).
2. **Engine/layout gaps remaining, do not fake:** labelled tier board
   (tier4 rows ship position-only, no labels),
   dump-carousel slide export, mask tracking / cut-out subject /
   true silhouette, quiz timer/options grid, aura glow
   overlay in presets (confetti shipped in birthday confetti@0.35
   checked 2026-12-16, particles now 2/49 presets (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15); recipes:
   `../CAPCUT-OVERLAYS.md`). Split-screen
   panels shipped (`capcut-split-duo`/`capcut-manga-panels`/
   `capcut-grid4-recap`, `capcut-tier-list`, 4/49).
3. **Not worth it:** copying wrapped/stat-card UI, music-player cards,
   sticker-library/balloon/paper-physics overlays (confetti
   rectangles are shipped; copying a sticker pack is still a tell),
   named-template exact slot timings — copy
   tells with no anime-reel payoff (extends §6 C).

### Anti-copy rule (Round 3 restatement)

Borrow the **anatomy** — slot count range, phase order
(hook/build/drop/payoff/loop), text-slot jobs, effect family. Never borrow
the **identity**: no template import/link/code, no CapCut asset/music/font/
sticker/Pro effect, no tracing a named template's exact per-slot durations,
no trending hook sentence, POV line, question, or placeholder text copied
verbatim, no wrapped/quiz/tier UI recreation. Per §4, change at least three
of structure/audio/text/look/casting against any specific trending example,
including at least one structural change; if a format only works with its
original song + text + layout, we do not use that format. Audio stays
user-supplied/authorized or Instagram-library; clips/stills stay ours or
user-supplied; presets stay original JSON.

### Round 3 sources (structure paraphrased; URLs verbatim)

Folklore = third-party guides/farms/blogs, unverified trend claims.
Trade/official-adjacent = attributed platform statements in trade press.

- https://ccutapk.net/capcut-templates/ — folklore template farm, stated updated 2026-12-16; photo-dump/velocity categories, weekly-template claims unverified.
- https://techlokesh.org/best-capcut-templates-instagram-reels-india-2026/ — folklore/SEO guide, 2026; photo dump 5–10 stills, beat-sync/cinematic/glow-up families.
- https://www.heyorca.com/blog/capcut-trends-and-templates — creator-marketing blog, updated ~14 days before 2026-12-16; weekly trend list incl. 2026 recap formats, no methodology.
- https://medium.com/@ajirich07/7-best-capcut-aesthetic-templates-film-luts-for-viral-reels-in-2026-c75812dde215 — folklore, Dec 2026; film-diary styles with clip counts/holds.
- https://promptseen.io.in/trending-capcut-templates/ — folklore, published 2026-11-24; photo-count table for couple/birthday/travel shapes.
- https://ovideo.io/resources/ranking-video-template — folklore/tool blog, checked 2026-12-16; ranking/tier template existence reported second-hand from CapCut pages.
- https://www.nemovideo.com/blog/tiktok-trending-templates — folklore, undated; day-in-life timestamps, velocity montage structure.
- https://www.nemovideo.com/blog/capcut-viral-templates — folklore, undated, self-described personal observation; photo-dump beat-snap, listicle-loop structures.
- https://prompts-seen.com/trending-aura-farming-video-editing/ — folklore, published 2026-12-08; aura-farming variants and effect families.
- https://harishedit.com/aura-farming-edit-tutorial-create-the-viral-look-with-capcut/ — folklore tutorial, published 2026-12-08, updated 2026-12-15; aura structure.
- https://howtos.video/how-to/make-a-trending-shake-effect-in-capcut-mobile — folklore tutorial, published 2026-11-20; shake keyframe anatomy.
- https://alightmotionsapp.com/how-to-make-velocity-shake-edits-in-alight-motion/ — folklore/vendor guide, updated 2026-12-03; velocity-shake anatomy, numbers unverified, preset pack not downloaded.
- https://scripthooks.ai/blog/weekly-trends-september-20-2026 — trend-scrape blog, Sep 2026; aura edit, split-screen mini-vlog, Live-Photo dump; TikTok-only sample stated.
- https://trends.tiermaker.com/t/aura+farmer — data-ish (template-title counts); aura-farmer term peaked Mar 2025, fading — counterweight to blog hype.
- https://tejomdigital.com/viral-reel-techniques-2026/ — folklore/agency, ~13 days before 2026-12-16; loop, split-screen, karaoke captions.
- https://contentstudio.io/blog/instagram-trends — marketing blog, ~12 days before 2026-12-16; extended carousels/photo dumps, algorithm claims unverified.
- https://conceptsstudio.app/report/general/2026-08-24 — trend report, week of 2026-08-24; micro-loop caption format, carousel storyboard, POV value dump.
- https://conceptsstudio.app/report/general/2026-10-12 — trend report, week of 2026-10-12; 3-second micro-loop, swipe-reveal carousel.
- https://podcasts.whipscribe.com/build-your-tribe-grow-your-business-with-social-media/11-genius-instagram-reel-ideas-to-go-viral-in-2027-937 — podcast transcript, ~8 days before 2026-12-16; wrapped, triple split-screen formats.
- https://www.socialmediaexaminer.com/instagram-content-in-2027-whats-worth-your-time-and-what-isnt/ — trade press, ~6 days before 2026-12-16; carousel 20-slide/music statements attributed to Instagram.
- https://www.flowcree.com/en/blog/grwm-tiktok-script-templates-2026 — folklore, ~11 days before 2026-12-16; GRWM phase structure, completion claims unverified.
- https://larphouse.app/winning/grwm — folklore format card, undated; GRWM 5-beat/~56s anatomy.
- https://ugcfast.ai/en/scripts/beauty — folklore/vendor scripts, undated; short GRWM step anatomy.
- https://cleotalent.com/blog/get-ready-with-me-reel-shot-list — folklore, 2026-11-19; GRWM seven-shot loop structure.
- https://www.reelxo.tech/blog/grwm-reel-ideas — folklore/vendor, 2026-12-14; GRWM lengths by occasion, step/reveal structure.
- https://dropmotion.io/g/quiz-reveal/ — vendor generator page, undated; quiz question/timer/reveal anatomy, nothing downloaded.
- https://cococut.app/en/blog/how-to-make-a-split-screen-vlog — vendor blog, Oct–Dec 2026; split-diary 3-panel timestamp anatomy.
- https://www.revid.ai/blog/split-screen-video-editing — vendor guide, ~39 days before 2026-12-16; split layouts for 9:16.
- https://makemoonshot.co/blog/split-screen-reels — vendor guide, published 2026-11-17; split ratios, CapCut overlay anatomy.

---

## 8. Batch 7C — Desktop/web + template-creator workflow (2026-12-16)

Style/workflow lessons only, paraphrased. **No CapCut app, template, asset,
music, font, sticker, effect, Pro item, APK/mod, or account was downloaded,
installed, bought, or used, and none should be on the back of this section.**
The point is the opposite of joining CapCut: learn how its three surfaces and
its template creators *structure* reusable edits, then keep our 35 original
JSON presets + `render_template.py` honest, replaceable, and easy to refill.

Source quality warning, stronger than usual: CapCut's own pages disagree with
each other in 2026 (cloud quota and Pro storage especially — §8.2), several
"official-looking" resource pages are marketing/SEO copy, and most creator-
program detail is third-party guides paraphrasing help articles. Below,
**official-help** = a CapCut help page; **official-resource** = CapCut
marketing/resource copy (treat numbers as possibly stale); **guide** =
third-party synthesis citing CapCut help; **folklore** = unverified blog/mod
site, used only where a guide corroborates the workflow shape. Prices,
quotas, and eligibility are **region/account/version-dependent** throughout.

### 8.1 Desktop vs mobile vs web — one name, three different editors

Paraphrased consensus of the comparison guides checked 2026-12-16: the three
surfaces share an account and a brand, not a feature set, template library,
or paid-plan coverage. Features also move between surfaces with updates and
regional rollouts, so any row below is a snapshot, not a promise.

| Axis | Mobile (iOS/Android) | Desktop (Windows/macOS) | Web (browser) |
|---|---|---|---|
| Job it is built for | Short vertical clips shot, captioned, templated, and posted in one session | Long/layered timelines, precise cuts/keyframes, heavier footage | Quick edits on a borrowed/managed computer or Chromebook, nothing installed |
| Timeline | Multi-track, touch-simplified controls | Deepest: most tracks visible, finest keyframe/graph control, keyboard shortcuts, proxy preview for weak machines | Most limited; fine for simple cuts, strained by complex projects; approximate preview, cloud rendering |
| Templates | Fullest flow: search, trending/social and creator templates, template *publishing* (§8.3) | Smaller built-in set, no full social template search; template publishing limited/absent per guides citing CapCut help | Curated gallery; no TikTok template flow; publishing limited/absent |
| Exclusive-ish tools | Teleprompter and direct TikTok posting reported mobile-only | Colour wheel, custom bitrate/codec export, GIF export, local projects while signed out | Real-time-ish team Space collaboration, share-for-review/presentation links (§8.2) |
| Export ceiling | Device-dependent; supported phones reach 2K/4K, many mid-range Androids stop at 1080p; a 9:16 template layout can lock 1080p | Up to 4K/60fps when footage supports it — **Pro-gated** in current guides | 2K/4K only if set at project creation and browser supports it; otherwise 1080p cap; needs a stable connection (guides cite ≥5 Mbps, more for template exports) |
| Offline | Local projects stay on phone; templates/cloud AI/sync need connection | Best offline: signed-out local projects; online templates/AI/sync still need connection | Not usable offline |
| Sign-in trap | Login method varies by build | Can start signed out | Sign-in required |
| Paid plan covering it | Standard (selected regions) **or** Pro | **Pro only** — Standard benefits are mobile-only | **Pro only** |

Cross-surface traps worth copying as *warnings*, not features:

- **Same email ≠ same account.** Guides citing CapCut help warn that Google
  vs email vs TikTok vs Facebook vs Apple sign-in can create separate
  accounts even with the same address. Lesson for us: identity of a render
  must be explicit in the command/JSON (preset + seed + clips file), never
  implied by "the account I'm logged into."
- **Signing in does not move a local draft.** A project must be uploaded to
  a Space for cross-platform use, and effects/templates present on one
  surface may be missing on another — guides advise duplicating before
  switching and checking the timeline on arrival. Our analogue: a preset
  must declare its engine requirements (pattern/duo/stills/lines) up front,
  and a dry-run/verify report is the "check on arrival," not an afterthought.
- **Paid ≠ unlimited, and paid ≠ everywhere.** **Pro/paid flags:** Pro items
  (templates/effects/fonts/music/AI) can watermark or lock export on free
  plans; 4K/60fps and watermark-free export are reported Pro benefits on
  desktop/web; AI actions spend monthly credits. **Region flag:** multiple
  2026 reviews report CapCut blocked/unavailable in India since 2020 with no
  INR plan or local store listing, Standard sold only in selected regions,
  and Pro prices varying by country/device/tax (US figures around
  $19.99/month are reported, not universal). Template-creator eligibility is
  likewise regional (§8.3). Conclusion for this workspace: CapCut is a style
  reference only; nothing in our pipeline may depend on a CapCut account,
  cloud Space, Pro asset, or creator-program acceptance.

### 8.2 Draft sharing and cloud Space — collaboration is a permission model

What the official-resource collaboration page and guides describe, in
paraphrase:

- **Spaces** are shared cloud workspaces holding drafts/projects/materials.
  Members are invited by link or email and given roles — roughly, admins can
  edit/manage everything in the Space, collaborators mainly manage their own
  files. Member/space caps are reported inconsistently across pages and
  years (treat any exact cap as stale until seen in-account).
- **One editor at a time.** Editing permission is a lock that is explicitly
  transferred to the next member; everyone else is view-only meanwhile. This
  is a hand-off model, not simultaneous co-editing.
- **Two different share links.** *Share for review*: link/email for comments
  (time-stamped notes), visibility set to everyone-with-link or Space-only.
  *Share as presentation*: link/embed/email for watching, with a download
  allow/deny choice; private videos cannot be shared externally this way.
  Review ≠ edit access ≠ presentation — three separate permissions.
- **Cloud quota conflict — flag, do not quote as fact.** CapCut's official
  help notice dated 2026-03-25 says newly created cloud Spaces get **0 GB**
  free upload quota (existing files remain viewable/downloadable; over-quota
  accounts cannot upload more without upgrading/clearing). Yet other CapCut
  resource pages still describe per-Space starting capacity, enterprise
  free space, or a smaller Pro storage figure, while 2026 plan reviews
  report Pro at up to 1 TB. These cannot all be current. The only safe
  lesson: free cloud backup cannot be assumed, paid storage figures must be
  checked in the actual account/region, and local-only drafts die with the
  device/app data.
- **No editable-project exit.** Reviews note there is no XML/EDL-style
  project export to other editors; leaving means a finished MP4 (a single
  clip elsewhere), with timeline/effects/templates staying behind.

Lessons for our preset/draft workflow (no cloud needed):

1. **Separate the three share intents in our own hand-offs:** review copy
   (small playable MP4 + contact sheet, comments by timestamp), presentation
   copy (final MP4 + cover + caption pack), and editable source (preset
   JSON + command + clips/lines files). Never send one and imply the others.
2. **One-editor lock, translated:** one render = one preset + one seed + one
   clips list at a time; parallel batch renders must write to separate
   outputs/reports so versions never overwrite each other (the same reason
   CapCut locks the timeline).
3. **Our "Space" is the workspace folder + verify JSON.** Because it is plain
   files, it beats cloud Space on exit/portability (preset JSON is readable
   and re-runnable anywhere) and loses on one-tap invite/comment links —
   acceptable; do not rebuild collaboration, just name files so a reviewer
   can cite `preset / seed / timestamp`.
4. **Quota honesty:** renders, covers, and contact sheets accumulate locally;
   a preset's description should state its typical duration/slot count so
   batch size and disk cost are predictable before running 10–100 variants.

### 8.3 Template-creator program and structure — designing for strangers' footage

Program shape (guides citing CapCut help; eligibility details partly
folklore): public templates are not open to every account. Guides say only
verified creators with **Creator Center** access in the **mobile** app can
publish, via roughly Post → Publish as Template (labels vary by version);
desktop/web template publishing is limited or unsupported. Reported
requirements in some guides include adult age, a registered account, and a
supported region (US/UK often named) — **region flag:** treat these as
reported, not an official checklist; no fixed approval criteria/timeline
was found, and creator recognition alone does not guarantee publishing
privileges. A private/self template needs none of this: build one good
project, duplicate it, and Replace clips in the copy — which is exactly our
preset model, minus the account.

What a template creator actually designs, beyond "a nice edit":

- **Slot timing as a contract.** Placeholder clips are chosen close in length
  to what will replace them; clip order/timing must make sense with
  *different* footage, not only the creator's. Transitions are picked so
  they do not depend on one exact camera move. Slot count is therefore a
  demand on the user ("bring N clips/photos") — a creator who hides that
  demand gets abandoned templates. (Extends §1–§3: slot count is the style.)
- **Replaceable vs fixed, decided clip by clip.** On a confirm-editable-clips
  step the creator marks each clip viewers may replace and leaves identity
  elements fixed (logo/closing card/brand sting). Forgetting to mark a clip
  bakes the creator's footage in permanently. The test per clip: would a
  viewer expect to replace this? Placeholders must *show* what belongs in
  the slot (subject, framing, energy) and must not be blurry/dark, because
  viewers judge the template by its sample.
- **Text replaceability.** Headline/name/date/price-style lines are editable;
  brand/fixed lines are not. Editable text must stay readable when a longer
  name or different date replaces the sample — font size, position, and
  line length are designed for the *longest plausible* replacement, not the
  prettiest sample. Placeholder text left unchanged is the fastest copy tell
  (§2) — creators write generic-but-clear sample text; users must overwrite.
- **Cover and title as the shopfront.** Publishing asks for a title, cover,
  and (per guides) description/category/tags. Good practice paraphrased:
  title in plain searchable words naming format + subject (not an inside
  joke), cover showing the best/money moment, description stating what to
  bring and what the result is. The preview is then tested: does it ask the
  viewer to replace the intended clips, in the intended order?
- **Rights/private-material review before posting.** Guides stress checking
  soundtrack copyright, fixed footage, cover, and titles for private or
  uncleared material before publishing — because a template redistributes
  whatever is baked in. **Paid/Pro flag:** baking in Pro assets also exports
  the paywall to every user of the template.
- **Test with replacement footage, not the sample.** The creator form's test
  step exists because a template that only works with its own clips is a
  video, not a template. (Same rule as §4: if it only works with the
  original song + text + footage, we do not use the shape.)

### 8.4 Lessons for our preset design — naming, defaults, description honesty

Our presets are private templates in the §8.3 sense (duplicate-and-replace),
so creator discipline applies without any CapCut account. Concrete rules to
apply when presets/README rows are next touched (list only — no preset was
edited in this batch):

1. **Parameter naming = replaceable/fixed made visible.** Keep the current
   clear split and extend it: user-replaceable inputs (`--clips`,
   `--clips-file`, `--duo`, `--audio`, `--voice`, `--title`, `--subtitle`,
   `--lines-file`, `--ending-text`, `--duration`, `--audio-start`,
   `--clips-ordered`, `--beats-pattern`, `--freeze-beats`/`--freeze-slots`)
   vs preset-fixed identity (`transitions`, `grade`, `text`
   sizes/positions, `beats_pattern`/`beats_per_clip`, `transition_s`,
   `push_in`, `shake`/`velocity`/`freeze`/`glitch`/`flash`/`dark` hero fields, `hero_priority`).
   New preset
   fields should say which side they are on by name — e.g. a future manifest
   field should be `slot_roles` / `required_clips_min` /
   `recommended_clips` / `text_slots_max_chars`, not vague `style`/`extra`.
   Never reuse one name for two meanings across presets.
2. **Declare the slot contract in the description.** Every preset
   description/README row should state, in plain words: slot rhythm
   (beats per clip or pattern), typical duration, how many distinct clips it
   wants, what text it expects (title only / names+date / timed lyric lines /
   exactly two lines), and audio type (instrumental drop / vocal / voice
   bed). Several current rows already do this well (birthday, couple,
   shayari, recap, duo); the rule is to make it universal, because that is
   the template-creator "what to bring" contract from §8.3.
3. **Defaults must be safe when the user changes nothing.** A default is a
   placeholder that will sometimes ship. Therefore: default duration/aspect
   should suit a reel (current 18s, 1080×1920 — good); default title empty
   is honest (no fake hook baked in); a preset `ending_text` default is a
   fixed identity element and must be either genuinely wanted on every
   render or easy to override/blank with `--ending-text` — never a leftover
   placeholder. Sample/hook text in docs must read as *replace me*, in our
   own words (HOOKS.md), never as a trending template's line.
4. **Design text slots for the longest replacement.** Title/line sizes and
   Y positions should be tested with a long character name, a two-name
   couple title, and a full lyric line — not only a short sample. If a preset
   only looks right with ≤2-word titles, its description must say so.
5. **Description honesty — real / approx / gap, in the preset itself.**
   §1's labels should not live only in this file. Where a preset name evokes
   a CapCut mechanism the engine does not have — karaoke (no sweep/3D text),
   glitch (true RGB split now preset-real in 3 of 49, `glitch{}`
   4 of 49, and band-slice `slice=true` enabled in 2 of 49 —
   `capcut-glitch-rgb` + slice-only alt — state
   the hero limit and fixed-8-band horizontal limit; datamosh
   still missing), lo-fi (vhs@0.35
   shipped, no date stamp), manga-panel (no
   multi-panel/split layout), birthday (confetti@0.35 procedural
   rectangles, face-thinned/washes on white, no balloon shapes or
   paper physics), duo (no per-side
   grade/split-screen), ranking (no persistent badge; tier rows =
   `capcut-tier-list` position-only), guess (no timer/mask) — the
   JSON `description` and README row should carry the approx/gap note in
   the same breath as the style claim (some rows already do: birthday/duo).
   Velocity/shake descriptions must state the hero limit instead (true
   curve/shake, selected slots only, never stills — closed 2026-12-16, no
   longer "no speed curve / no shake transform"), and
   freeze/glitch/flash/dark must be described with their real preset
   counts (freeze 7 of 49, `glitch{}` 4 of 49 / true RGB 3 /
   slice 2, white-flash heroes 3 of 49 —
   `capcut-countdown-drop`/`transformation-loop`/`capcut-food-warm-pop`,
   not `capcut-flash-glow-reveal` — dark-beat heroes 3 of 49 checked
   2026-12-16, `capcut-dark-villain-aura`/`capcut-attitude-slow-walk`/
   `capcut-alt-double-exposure-dissolve` only; opt-in only where the preset does
   not ship them). A description must never
   promise the exact CapCut feel, a Pro effect, or an asset we do not ship.
6. **Cover/title discipline, internal version.** Preset name = format +
   energy/mood in plain words (current `capcut-*` names do this; keep the
   prefix meaning "style family," never "imported from CapCut"). The
   generated cover + contact sheet are our template preview: cover must show
   the money moment/face, contact sheet must prove slot variety — if the
   preview would not tell a stranger what clips to bring, the preset is not
   ready, however good one sample render looks.
7. **Test by replacement.** Before a preset is called done, render it with a
   second character/song/seed and with the minimum clip count. That is the
   creator-form test from §8.3 and the §4 anti-copy test in one: structure
   survives, identity changes, repeats stay invisible.

### 8.5 Desktop features — what we already match/exceed, and the real gaps

Match/exceed (workflow level; our engine is a scriptable renderer, not a GUI):

- **Beat grid — exceed in repeatability, match in intent.** CapCut desktop
  offers auto beat markers on the waveform plus manual markers, then the
  editor aligns clip edges by hand (guides also describe sensitivity/density
  choices and deleting weak markers). Our engine measures the grid once and
  centres every transition on a beat automatically, with `beats_pattern`
  for unequal build→burst slots — same musical contract, no per-cut dragging,
  identical result on re-run. Marker discipline is
  `../CAPCUT-AUDIO.md` B42-C (2026-12-16): name every marker
  (grid beat / downbeat / accent / vocal onset / intent), anchor →
  grid → accents → prune, diagnose constant-offset vs drift vs
  bar-phase before nudging, and treat guide claims (exact-ms markers,
  density labels, colour meaning) as folklore, not measurement. Gap
  inside the win: no visual waveform to audition/correct a wrong
  grid, so `--bpm`/`--audio-start` overrides and the verify report
  carry that responsibility.
- **Batch / variants — exceed.** Desktop batch is an export queue for
  projects a human already built (reported in guides; exact queue behaviour
  unverified). Our presets are data: the same JSON can be rendered across
  characters, songs, seeds, durations, and patterns from the command line,
  in parallel, each with cover + contact sheet + JSON verify report. That
  is template-creator thinking at batch scale — provided outputs are named
  per variant (§8.2 lock lesson) and slot contracts are respected (§8.4.2),
  or batch just multiplies repeats faster.
- **Replaceable-slot refill — match, with better provenance.** Duplicate-and-
  Replace (private template) ≈ re-run preset with new `--clips`/`--title`/
  `--lines-file`. Ours additionally records exactly what was used (command,
  seed, verified clips file), where a duplicated CapCut draft records only
  its current state.
- **Export discipline — match for reels.** Fixed 9:16 output, loudnorm,
  cover, and verify report cover the reel case without Pro gates, watermarks,
  cloud quota, or region availability. We do not match desktop's flexible
  codec/bitrate/GIF/4K60 export menu — and for 1080×1920 reels, do not need
  to; claiming a 4K pipeline would be description dishonesty (§8.4.5).
- **Portability/exit — exceed.** Preset JSON + Python + ffmpeg inputs are
  plain files that outlive any account; CapCut drafts have no editable-
  project export (§8.2) and free cloud backup cannot be assumed.

Gaps (do not fake; extends §6/§7):

1. **Visual timeline editing:** waveform scrubbing, manual beat-marker
   correction, general keyframe graphs/easing, masks, mask tracking,
   adjustment layers, multi-track overlays/PiP, labelled tier boards,
   carousel export. Desktop's core strength; our engine is
   slot-sequential plus fixed split-layout presets (4/49). *Closed 2026-12-16:* the highest-value
   subset for anime edits — true velocity speed curve, decaying shake,
   freeze accents, true RGB glitch heroes, white-flash heroes, and dark-beat heroes — is now engine-real on hero slots (§6 B3/B5/B6/B7; freeze preset-real in 7 of 49, `glitch{}` in 4 of 49 (true RGB 3, slice 2), flash in 3 of 49, dark in 3 of 49 checked 2026-12-16); layout and
   split/grid/tier layouts shipped in 4/49 presets (tier4 position
   only — no labels); labelled-tier/mask-tracking work remains the gap, ahead of nothing else.
2. **Live preview and per-clip judgement:** proxy preview, colour wheel,
   per-slot grade/transform tweaks. Our loop is render → contact sheet →
   adjust parameters → re-render; slower per decision, stronger per batch.
3. **Caption/AI conveniences:** auto captions, text-to-speech, background
   removal, teleprompter, direct posting — several **Pro/credit/region-
   gated** in CapCut, and out of scope here; our captions stay real supplied
   lyrics/lines timed deliberately, voice stays supplied/authorized.
4. **Collaboration surface:** invite links, time-stamped review comments,
   presentation links (§8.2). We substitute named files + timestamps in
   chat; building a review service is not worth it for this workflow.
5. **Template discovery/publishing:** no gallery, search, tags, or creator
   program — by design. ROUTING.md is our private gallery; its picker
   tables must therefore carry the title/description/contract honesty that
   a public gallery would force (§8.4.2/8.4.6).

### Batch 7C sources (paraphrased; URLs verbatim)

Official-help / official-resource (CapCut; marketing numbers may be stale):

- https://www.capcut.com/help/free-quota-for-cloud-storage — official-help, published 2026-03-25; new Spaces 0 GB free quota, existing files retained.
- https://www.capcut.com/resource/collaborate-on-capcut-online — official-resource, published 2026-12-02; Spaces, invite link/email, admin/collaborator, one-editor transfer, share for review/presentation; its capacity/Pro-storage figures conflict with the help notice above — flagged stale/inconsistent.
- https://www.capcut.com/tools/share-video-online — official-resource; review vs presentation sharing, time-stamped comments, visibility/download choices.
- https://www.capcut.com/resource/how-to-make-a-capcut-template — official-resource, SEO-style; replaceable placeholders, template name/description, desktop/web template customisation claims — weaker than help-citing guides on publishing eligibility.
- https://www.capcut.com/resource/enterprise-file-transfer — official-resource, older; enterprise Space/storage claims conflict with 2026 quota notice — cited only as evidence of inconsistency.
- https://www.capcut.com/tools/video-editor-download — official-resource; web editor, cloud-draft continuation on desktop claims.
- https://www.capcut.com/ideas/seedance-2-0/seedance-2-0-for-beat-markers-and-timing-cues — official-resource; beat markers, auto beat sync, speed-curve-to-marker workflow shape. AI-generation parts not used.

Guides citing CapCut help / plan pages (third-party synthesis):

- https://capcutguide.com/capcut-mobile-vs-desktop/ — guide, updated 2026-12-15 era; three-surface table, Standard mobile-only vs Pro everywhere, 0 GB new Spaces, login-method and duplicate-before-switch warnings.
- https://capcutguide.com/make-capcut-template/ — guide, published 2026-09-30, updated 2026-12-15; Creator Center gate, mobile-only publishing, confirm-editable-clips, title/cover, replacement test, soundtrack-rights check.
- https://editlogic.io/capcut-desktop-vs-mobile-vs-web/ — guide; surface roles, template-library and teleprompter/posting differences, regional-rollout warning.
- https://vidbelow.com/capcut-desktop-vs-mobile-which-to-use — guide; desktop keyframes/colour/shortcuts vs mobile templates/captions, Pro/cloud claims.
- https://professionalstoolkit.com/articles/how-to-use-capcut — guide; surfaces, web bandwidth/render limits, login-method split, 0 GB free Spaces.
- https://editlogic.io/how-to-automatically-sync-video-clips-to-a-music-beat-in-capcut/ — guide, updated 2026-10-24; auto beat markers, sensitivity, manual cut adjustment.
- https://editatease.com/blogs/how-to-do-beat-sync-edit-in-capcut — guide, Nov 2026; beat-marker workflow and India-availability note.

Plan/region reviews (prices/quotas region-dependent; US figures reported):

- https://devmixa.com/software/capcut/ — review, checked Oct 2026; Pro pricing/credits/storage, India blocked/no INR plan.
- https://www.thetoollib.com/reviews/capcut/ — review, updated 2026-09-25; Standard vs Pro split, Pro across surfaces, free Spaces 0 GB, India unavailable.
- https://askcappy.com/tool/capcut/ — review, Nov 2026; Standard/Pro prices, Pro-asset watermark/lock, regional price variation, India unavailable.
- https://www.storycut.com/compare/capcut-pricing — pricing comparison, checked Oct 2026; per-country prices, 4K/60fps Pro gate, India not available.
- https://fluno.arclair.com/guides/capcut-alternatives/ — comparison, checked 2026-11-25; Pro feature list, watermark conditions, India store absence.
- https://alternativekits.com/should-you-stay-on-capcut/ — review, checked 2026-11-11; 0 GB free cloud, no editable-project export, plan/storage figures.

Folklore (workflow shape only, corroborated above; nothing downloaded):

- https://capcutproapkdl.com/how-to-create-your-own-capcut-template/ — unofficial/mod-adjacent site; private duplicate-and-replace vs public creator route, editable-clip and title/cover advice. Do not use for downloads.
- http://socialblaze.ai/capcut-create-template/ — vendor blog; replaceable vs fixed clips/text, region/account/version availability of template creation.
- https://capeprocut.online/create-your-own-capcut-template/ — folklore guide; fixed vs swappable elements, clip-requirement/title/cover steps.
