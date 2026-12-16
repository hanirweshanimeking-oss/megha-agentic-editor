# Preset Routing — which template for which reel

Picker for the 49 presets in `presets/` (pure-edit 31 / lyrics 9 / voice 9; verify: `python3 render_template.py --list`).
Style/original only: presets borrow a *style* (cut rate, grade, caption place),
never a copied template, song, or asset. Audio/clips are user-supplied or
authorized only; nothing is downloaded. One character per reel (two only in
a `--duo` versus trading shot-for-shot, or 2–4 cells at once in the
split-layout presets), 9:16, measured beat grid, transition centre on a
beat, real moving clips.

## Style first, idea bank, canvas, freeze, flash, dark, split, overlays, speed curves, captions (2026-12-16)

- **Style before preset:** `../CAPCUT-STYLES.md` — 36 visual styles,
  **11 have / 25 approx / 0 gap** (`../GRADE.md`: 16 grade worlds =
  9 §4 + 2 §10 + 5 §11). Take one style row's layers
  together (grade world + motion + text); `approx` is usable with
  its gap named; no `gap` styles remain (0), and an approx must not be faked as `have` by renaming a preset below.
- **Idea bank:** `VIRAL-100-A-TRANSITIONS.md` (entries 1–34),
  `VIRAL-100-B-TEMPLATES.md` (35–67), `VIRAL-100-C-EFFECTS.md`
  (68–100) — **100 entries**; check there before inventing a
  transition/template/effect. Each entry gives our equivalent or
  the honest gap, so route to the preset that actually serves it.
- **Canvas:** `../CAPCUT-CANVAS.md` — 9:16 canvas is the project
  shape; per-clip cover-crop vs fit + background fill (blurred copy
  / solid colour / frame) for leftover space; safe zones decide
  where captions/faces may live. Decide canvas/fill before blaming
  a preset's grade or text place.
- **Freeze + glitch + flash + dark accents:** engine-real in `render_template.py`.
  Freeze (`freeze{heroes,beats}` preset field, `--freeze-beats` /
  `--freeze-slots`) is **preset-real in 7 of 49**
  (`capcut-beat-sync-shake`, `capcut-dark-villain-aura`,
  `capcut-food-warm-pop`, `capcut-travel-landscape`,
  `capcut-velocity-ramp`, `montagem-phonk`, `transformation-loop`)
  and opt-in elsewhere; never still-photo slots, no active freeze
  in voice mode, never shares a slot with velocity/overlapping
  shake. True RGB glitch (`glitch{heroes,beats,rgb_shift,slice}` →
  time-gated `rgbashift`, pure-edit only) is **preset-real in 3 of
  49** (`capcut-glitch-rgb`, `fast-beat`, `montagem-phonk`;
  `glitch{}` total 4 of 49 incl. slice-only alt below).
  Band-slice `slice=true` is engine-real (fixed 8 horizontal
  bands, even +dx / odd -dx, dx = `2*max(rgb_shift,8)`px at 1080w
  scaled, same beat-centred window before `rgbashift`, smear
  edges, slice-only `rgb_shift=0` works) and enabled in
  `capcut-glitch-rgb` and slice-only `capcut-alt-double-exposure-dissolve`
  (`rgb_shift=0`, 1 hero/0.5 beat; `slice=true` in 2 of 49) — route a band-slice hit there, not to
  `fast-beat`/`montagem-phonk` (`slice=false`); no datamosh.
  White-flash heroes
  (`flash{heroes,beats,strength,min_gap_beats}` → raised-cosine
  brightness envelope centred on the incoming beat) are
  **preset-real in 3 of 49** (`capcut-countdown-drop` 2/0.5
  beat/0.45, `transformation-loop` 2/0.5/0.4,
  `capcut-food-warm-pop` 1/0.5/0.35; opt-in via preset
  copy, no `--flash` CLI; stills eligible, no voice mode, lyrics
  ≤0.35) — route a true flash-on-the-drop to those three, not to
  `capcut-flash-glow-reveal` (fadewhite joins + grade only, no
  `flash{}`). Dark-beat heroes
  (`dark{heroes,beats,strength,min_gap_beats}`, defaults
  3/0.5/0.5/4 → factor `1-strength*raised-cosine` centred on the
  incoming beat, minimum `(1-strength)` on the beat frame, gated
  `geq` toward black/neutral, no hue shift) are **preset-real in
  3 of 49 checked 2026-12-16** (`capcut-dark-villain-aura`
  2/0.5/0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap
  8, `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8;
  opt-in via preset copy; strength 0–1 hard, taste warning
  >0.85, lyrics ≤0.35, voice banned, layout excluded, stills
  eligible; flash+dark compose multiplicatively with a per-slot
  warning; absent = legacy bit-identical; report `dark_slots`;
  gated `geq` expensive at 1080×1920, ~4s/5 frames measured) —
  route a dip-to-dark before the payoff there, not to a `fadeblack`
  join alone. Speed curves:
  speed-curve categories (Montage/Hero/Bullet/Jump Cut/Flash In/Flash Out/Custom) mapped to `velocity` in `../CAPCUT-SHAKE-VELOCITY.md` §8 — Hero/Bullet expressible today, Jump Cut partly (stepped), Montage/Flash In/Flash Out/Custom design-only;
  route Hero/Bullet shapes to the velocity presets, name the rest
  as design-only instead of faking them with cuts/shake.
- **Split layouts:** `layout{type,gutter,gutter_color}` is preset-real
  in 4 of 49 — `capcut-split-duo` (`duo-stack`), `capcut-manga-panels`
  (`manga3`), `capcut-grid4-recap` (`grid4`), `capcut-tier-list`
  (`tier4` S/A/B/C rows, position only — no tier letters, header
  column, rank badges or per-row labels are rendered). One
  composition for the whole beat-rounded duration (first N `--clips` = cells, black covers
  lift one per beat), not slots: no transitions/heroes, one grade for
  every cell, clips play unseen under their cover until revealed.
  Design + honest gaps: `../CAPCUT-SPLIT.md`.
- **Overlays:** whole-canvas `overlay{type,opacity}`
  (grain/vignette/lightleak/particles/speedlines/glow/confetti/retro/vhs/aura, once
  under the text) is **shipped, preset-real in 13 of 49** (total checked
  2026-12-16, changing — recheck) — `capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories` grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3, `capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration` confetti@0.35 (procedural axis-aligned coloured rectangles, quarter-res hash grid, fall + sway, face-thinned not face-clear, screen blend washes on white, >0.4 taste warning not error, ~1.7× particles cost; no rotation/flutter/paper physics or balloon shapes — checked 2026-12-16; switch from particles@0.25 kept 7/49 at that switch, particles preset count 1→0 at that switch (nature+food later 0→2), type still engine-real opt-in), `capcut-speed-lines-anime` speedlines@0.35 (static white radial manga rays, face-clear centre), `capcut-dark-villain-aura` glow@0.6 (threshold bloom, glow itself not a coloured wash), `capcut-slowed-aura` aura@0.35 (fixed-violet radial wash, face-clear centre, strongest edges/bottom, cap 0.5 engine+taste_check warning, checked 2026-12-16 taking overlays 8→9/49, then travel+nature 9→11, then food+alt 11→13/49; **not a subject matte/rim** — route a true rim/matte job to `../CAPCUT-MASK.md` B44-C lessons, not the wash), `capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green` particles@0.12 (Batch 47, JSONs checked 2026-12-16, taking overlays 9→11, then food+alt 11→13/49), `capcut-food-warm-pop` particles@0.15, `capcut-alt-double-exposure-dissolve` glow@0.35 (Batch 49). `retro` is engine-real (sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning not error; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49) — route memory/recap/flashback warmth there at 0.25–0.5, never as VHS. `vhs` is engine-real opt-in (tracking band + scanlines + chroma fringe + 0.7Hz flicker, opacity taste cap 0.5 warning, no date stamp/head-switch) preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1), so overlays stayed preset-real 8/49 at that switch, then 9/49 with slowed-aura aura, then 11/49 with travel+nature, then 13/49 with food+alt (total changing, recheck) — route an explicit tape-look request there by preset copy at 0.25–0.5, one damage recipe per reel.
  Route to those presets when that film look is the point; opt-in
  elsewhere via preset copy, seasoning only. `../CAPCUT-OVERLAYS.md`
  holds the wider procedural recipes/opacity ceilings and honest
  gaps (heart/rain/sticker-library/balloon/paper-physics not in
  engine — confetti rectangles narrow the sticker/celebration gap,
  they do not close it; animated/hand-drawn speed lines remain a
  gap — shipped speedlines are static procedural rays);
  never copied CapCut packs.
- **Caption look:** caption/text style taxonomy in
  `../CAPCUT-TEXT.md`, mapped to the 7 `../CAPTIONS.md` styles +
  7 generator styles = **14 generator styles** (`../captions_ass.py`,
  65 tests pass; incl. `Handwritten` Caveat −2°, `MinimalSans`
  Inter fade-only — neither font installed here, `fc-match`
  verify — and `HollowOutline`/`--hollow` transparent fill plus
  `--box` BorderStyle 3 rectangle not pill, box+hollow refused,
  CAPTIONS §3.14);
  pick the caption family with the style row, not after rendering.
- **Beat markers:** `../CAPCUT-AUDIO.md` B42-C (2026-12-16) owns the
  marker workflow — taxonomy (grid/downbeat/accent/vocal/intent),
  anchor → grid → accents → prune, offset-vs-drift-vs-bar-phase
  diagnosis, marker→cut/hero/caption rules; guide folklore (exact-ms
  auto markers, density labels) is flagged there, never routed on.

## Non-negotiables before routing

1. **Lyrics = real lyrics, timed to the sung words**, with `--audio-start`
   set to that exact phrase. If you cannot verify a line, shorten the window
   to a phrase you can verify, or use a pure-edit preset with hook words only.
   Never invent or approximate lyric captions.
2. **Voice sits clear above music.** Voice presets duck the music; still
   listen once — if a word is buried, lower the bed, don't raise captions.
3. **One colour world per reel**, matched to the song (dark-cool phonk,
   warm-gold mass/romantic, grey sad, neon glitch, mono manga). A bright
   Telugu mass track in a dark villain grade is a routing error, not taste.
   Sole exception: duo/1v1 and the split-layout presets, where two
   opposite worlds clash clip-to-clip or cell-to-cell as the payoff —
   but the engine applies one neutral grade to all slots/cells, so the
   clash must already be in the clips you pick (no per-side or per-cell
   warm/cool grading).
4. **Frame-check the contact sheet** (`<out>-sheet.jpg`) before sending:
   right character, not rotated, not a dark/empty segment. Upload only on
   the user's yes.

## 30-second picker

Ask three questions, in order:

1. **Is there a voice track?** Yes → voice table below. No → 2.
2. **Must captions carry real sung lyrics?** Yes → lyrics presets
   (`lyrics-pop`, `capcut-karaoke-highlight`, `slow-smooth-lyrics`,
   `capcut-aesthetic-lofi`, `capcut-sad-piano-memories`, `outfit-change`,
   `capcut-text-hook`, `capcut-couple-love-story`,
   `capcut-shayari-two-line`). No → pure-edit presets.
3. **Energy 1–5?** 5 = aggressive phonk/drop, 4 = mass/dance/fast action,
   3 = aura/romantic-pop, 2 = elegant/slowed, 1 = sad/cinematic.
   Then pick from the goal table; character type breaks ties.
4. **Must 2–4 clips be on screen at once?** Yes → a split-layout preset
   (`capcut-split-duo` pair, `capcut-manga-panels` page,
   `capcut-grid4-recap` four, `capcut-tier-list` ranked rows)
   instead of a slot preset: short duration
   (8–14s), every cell clip must outlast the whole reel, and there are
   no slot transitions/heroes — the beat reveal is the motion event.

### Beats-per-clip sanity (override with `--beats-per-clip`)

Clip length ≈ `beats × 60 / BPM`. Aim: fast pure-edit 0.7–1.2s per clip,
aura/mass 1.2–2.5s, lyrics 2–4s, sad/cinematic 4s+. Presets assume a
typical tempo for their style — if the measured BPM is far off, override:
e.g. a 160 BPM phonk at 1 beat/clip = 0.38s (too fast to read a face) →
use 2. A slowed track at ~90 BPM needs only 2 beats for a long 1.3s clip;
don't copy the 6–8 beats of sad/cinematic presets onto it.

Variable slots: when the song builds then bursts, use `beats_pattern`
(preset field or `--beats-pattern "4,4,2,2,1,1,1,2"`) instead of one
uniform rate — long slots on the build, 1-beat slots on the drop, cycled
until `--duration` fills (schema/limits in `README.md`). `--beats-per-clip`
forces uniform and overrides any pattern. Reach for a pattern for
countdown/drop, velocity-ramp and aura builds; keep uniform for lyrics
(lines need predictable phrase-length slots) and sad/cinematic.

## Goal table

| Goal | First pick | Also fits | Beats/clip | Captions | Grade world | Hook (frame 1) | Ending / loop |
|---|---|---|---|---|---|---|---|
| Viral hook (stop the scroll) | `fast-beat` | `capcut-beat-sync-shake`, `capcut-text-hook`, `capcut-photo-slideshow-beat` | 1 | 1–3 word pop hits, low-centre | hot, sharpened, vignette | Best face/eyes frame, already moving, 2–4 word title | Last clip echoes first pose/colour so it loops; no ending text |
| Aura / villain | `capcut-dark-villain-aura` | `montagem-phonk`, `capcut-slowed-aura`, `capcut-glitch-rgb` | 2–3 | Sparse menace words, red/violet pop | cold, dark, desaturated | Blurred/dark open resolving to stare | Money shot last; override ending text per character |
| Lyrics (energetic) | `lyrics-pop` | `capcut-karaoke-highlight`, `outfit-change` | 3–4 | Real lyrics, word-pop low-centre, timed | warm, saturated | Singer's phrase starts ≤1s in; title = song/character | End on lyric phrase end, not mid-word |
| Lyrics (elegant / romantic) | `slow-smooth-lyrics` | `capcut-aesthetic-lofi`, `capcut-cinematic-slow-zoom` | 5–6 | Small, centred, no pop, real lyrics | soft warm / lo-fi | Gentle close-up, small title top | Dissolve out on last line; no CTA text |
| Sad / memories | `capcut-sad-piano-memories` | `quote-portrait`, `best-moments-montage` | 8 (4 for quote) | Quiet lines or none; real lyrics if used | grey, muted cool, B/W→colour | B/W memory frame | Colour returns only at the end; silence-friendly |
| Transformation / power-up | `transformation-loop` | `capcut-flash-glow-reveal`, `capcut-countdown-drop` | 2–3 | Hook + one payoff word | B/W first half → full colour | Weak/before form, title asks the question | After-form last, cut back to before-form pose = loop |
| Drop / reveal moment | `capcut-countdown-drop` | `capcut-flash-glow-reveal`, `capcut-velocity-ramp` | 2 | Huge centre 3-2-1 timed lines, then none | cool, high contrast | Build clip, number lands on beat | Drop clip is the money shot; hold it longest |
| Mass entry / festival dance | `mass-dance-festival` | `capcut-speed-lines-anime`, `fast-beat` | 2 | Big pop hook words, gold/white/orange | hot warm, gold frame | Entry walk/pose, biggest title | End on pose + override `MASS ENTRY` with your own line |
| Voice (cold / genius / villain) | `voice-cold-monologue` | `capcut-dark-villain-aura` (no voice) | 4 | Lines timed to voice pauses, low pop | dark cool, vignette | Stare close-up, short cold title | Last line lands, hold stare; no PART 2 text |
| Voice (motivational) | `voice-motivational` | `quote-portrait` | 6 | Caption lines under centre portrait | cool, soft | Portrait + promise title | `PART 2 ?` only if a part 2 will exist |
| Voice (story) | `story-cliffhanger` | `capcut-text-hook` | 5 | Story caption lines | dark | Hook title states the twist | Cliffhanger frame + `PART 2 ?` |
| Voice (tech tool / repo) | `tech-tool-repo` | `tech-capcut-alternative` (free-tool angle), `tech-skill-pipeline` (<20s skill), `tech-model-demo` (demo-first, 8 beats) | 6 | Hand-timed whole lines, keep 2–4 words each, muted-readable | cool, cyan title | Pain question frame 1, tool name by 3s over supplied proof clip | Proof number + `FOLLOW FOR DAILY TOOLS`; no generated screen/star overlay |
| Voice (tech listicle) | `tech-5-skills-list` | `capcut-ranking-top5` (anime ranking, no voice) | 8 | Timed `01/05` + name lines, one benefit each | cool, cyan title | List hook + curiosity gap frame 1 | Comment-keyword CTA; no avatar/proof split or item cards in engine |
| Voice (tech gaze / attention model) | `tech-gaze-attention` | `tech-model-demo` (demo-first model proof), `tech-tool-repo` (tool/repo proof) | 8 | Hand-timed 2–5-word lines, muted-readable, clear of face | cool, cyan title | Impossible-sounding capability in plain words frame 1, model name in same breath | Exactly 2 proof numbers + audience pivot, comment-keyword DM CTA; no split face/proof layout or heatmap generation in engine, Orion paid/API not integrated without user approval |
| Best moments / calm montage | `best-moments-montage` | `capcut-cinematic-slow-zoom`, `capcut-manga-panel` | 6–8 (2 manga) | Title only | natural / muted film / mono panel | Iconic wide shot | Slowest, prettiest clip last |
| Attitude slow-walk entry | `capcut-attitude-slow-walk` | `mass-dance-festival`, `capcut-dark-villain-aura` | 4 | Sparse bold hook only | hot warm, sharpen + vignette | Walking/entry pose already moving, no blur open | End on pose, same-direction joins throughout |
| Birthday / celebration | `capcut-birthday-celebration` | `capcut-photo-slideshow-beat`, `mass-dance-festival` | 2 | Pop name title + date/age subtitle, wish lines | bright warm, gold border | Name frame 1 | Wish line last; confetti@0.35 rectangle overlay (face-thinned, washes on white; checked 2026-12-16), no balloon shapes/paper physics in engine |
| Couple / love story | `capcut-couple-love-story` | `slow-smooth-lyrics`, `outfit-change` | 5 | Two-names title + date subtitle, one payoff line, real lyrics if captioned | soft warm, thin pink border | Both faces / names frame 1 | Payoff line on last clip |
| Shayari (two lines carry it) | `capcut-shayari-two-line` | `quote-portrait`, `capcut-sad-piano-memories` | 8 | Exactly two timed lines, small centred | grey-cool | First line over stillest strong frame | Second line = payoff, long fade out |
| Recap / photo dump | `capcut-recap-photo-dump` | `capcut-grid4-recap` (four at once), `capcut-photo-slideshow-beat`, `best-moments-montage` | 2 (24–33s) | Title + date-range subtitle + date lines | warm + retro@0.35 overlay (sepia+grain+vignette, not VHS) | Title + strongest frame 1 | Last date line closes the range |
| Duo / 1v1 versus (rivals trade shots) | `capcut-duo-versus` with `--duo "a1,a2\|b1,b2"` | `montagem-phonk` / `fast-beat` with `--clips-ordered` (manual alternation) | paired pattern 4,4,2,2,2,2,1,1,1,1,2,2 | `A VS B` title frame 1 + optional round subtitle, sparse pop hook words (cyan/red), no lyrics | neutral high-contrast, no warm/cool tint — two colour worlds clash from the clips themselves (one engine grade; no per-side grade — for both on screen at once use `capcut-split-duo`) | Both names + A's strongest face frame 1, B answers in slot 2 | Each side's money shot in the 1-beat burst or last pair, `WHO WINS?` ending invites comments; pick `--duration` for an even slot count if the finish must be a full pair (pattern can end mid-cycle on A); frame-check both sides, not just A |
| Ranking / Top 5 (opinion reveal) | `capcut-ranking-top5` with `--clips a,b,c,d,e --clips-ordered` (#5→#1) | `capcut-tier-list` (simultaneous S/A/B/C rows, no labels), `best-moments-montage` (no ranks), `capcut-countdown-drop` (numbers, no ranking) | pattern 4,4,4,4,8 (one cycle = 24 beats) | Ranking promise title in own words + optional subtitle, timed `#5`…`#1` lines on slot starts, no lyrics | neutral high-contrast + gold frame, no warm/cool tint — any character world survives | Promise title over #5 slot; never spoil #1 in frame 1 | Money shot in the 8-beat #1 slot, `AGREE?` ending invites comments; pick `--duration` for one cycle so it does not re-rank; sequential reveal only, no persistent rank badge — for simultaneous tier rows use `capcut-tier-list`, and do not promise S/A/B/C labels (position only) |
| Guess / quiz reveal (comment bait) | `capcut-guess-reveal` with `--clips tease1,tease2,reveal --clips-ordered` | `capcut-countdown-drop` (count to drop), `capcut-dark-villain-aura` (menace, no question) | pattern 6,6,8 (one cycle = 20 beats) | Question title in own words + optional hint subtitle, timed hint/count lines on tease slots, answer line on reveal | cold, dark, vignette, blur-open | Question frame 1 over a tease clip that does not give the answer away (back/eyes/detail/shadow already in the footage) | Reveal = money shot held 8 beats, ideally on the drop, `DID YOU GUESS?` ending; no quiz UI in engine — no timer bar, A–D options grid, or true silhouette mask (blur-open clears after ~1s, concealment is clip choice) |
| Split duo (both rivals on screen at once) | `capcut-split-duo` with `--clips top,bottom` | `capcut-duo-versus` (alternating slots, more clips per side) | whole duration, no slots (8–12s); bottom reveals beat 1 | `A VS B` title + sparse pop lines on the centre seam, no lyrics | neutral high-contrast, 12px black gutter — clash from the clips (one grade both cells, no per-side grade, no VS badge/per-cell labels) | Top cell + seam title frame 1; bottom answers on beat 1 | Both held to the end, `WHO WINS?` on the seam; clips start at 0 and play under covers, so peaks must land after each reveal; match eye-lines across the seam |
| Manga page (hero + 2 panels) | `capcut-manga-panels` with `--clips hero,left,right` | `capcut-manga-panel` (full-screen framed slots), `quote-portrait` | whole duration, no slots (8–12s); BL t=0, BR beat 1, hero beat 2 | Title over hero cell, short pop lines on the seam, no lyrics | near-mono contrast, 16px white gutter + black page border | Bottom-left build panel frame 1; hero still covered (title readable over black) | Hero money shot revealed last and held, `NEXT PAGE ?` on the seam; no speech bubbles/halftone/page-turn — page feel is gutter + grade + reveal order |
| Grid4 recap (four moments at once) | `capcut-grid4-recap` with `--clips a,b,c,d` (TL,TR,BL,BR) | `capcut-recap-photo-dump` (many sequential), `capcut-photo-slideshow-beat` | whole duration, no slots (10–14s); covers lift Z-order, full grid by beat 3 | Title + date-range subtitle + date lines on the seam, no lyrics, no ending text | warm, 12px black gutter + gold frame, one grade all four cells | TL moment + seam title frame 1 | Completed grid held to the end (no collapse to full-screen, no cycling in more moments); four simple big-subject cells only — busy action is unreadable quarter-panel; stills/mixed cells OK |
| Tier list (ranked rows, comment bait) | `capcut-tier-list` with `--clips s,a,b,c` (S→C top-to-bottom) | `capcut-ranking-top5` (sequential #5→#1, rank lines), `capcut-grid4-recap` (four equal, no hierarchy) | whole duration, no slots (10–14s); covers lift C→B→A→S last on beat 3 | Tier-promise title in own words over the covered S row + optional subtitle, sparse pop lines on the middle seam, no lyrics | neutral high-contrast, 12px black gutter + red frame, one grade all four rows | Title + C row frame 1; S row still covered, never spoil it in the title frame | Completed list held to the end, `YOUR TIER?` on the seam invites argument; **no labels** — no S/A/B/C letters, header column, rank badges or per-row names, tier is position only (top = best), one clip per tier, wide rows crop top/bottom hard so centred big subjects only; stills/mixed rows OK |

## Character-type tie-breakers

| Character type | Reach for | Avoid |
|---|---|---|
| Cold genius / manipulator | `voice-cold-monologue`, `capcut-dark-villain-aura`, `quote-portrait` | `mass-dance-festival`, `outfit-change` (breaks the cold world) |
| Villain / menace | `capcut-dark-villain-aura`, `capcut-glitch-rgb`, `montagem-phonk` | `capcut-aesthetic-lofi`, `slow-smooth-lyrics` |
| Shonen hero / power-up | `transformation-loop`, `capcut-speed-lines-anime`, `capcut-flash-glow-reveal`, `mass-dance-festival` | `capcut-sad-piano-memories` unless backstory reel |
| Elegant / romantic lead | `lyrics-pop`, `outfit-change`, `slow-smooth-lyrics`, `capcut-karaoke-highlight` | `capcut-beat-sync-shake`, `capcut-glitch-rgb` |
| Cute / slice-of-life | `capcut-aesthetic-lofi`, `capcut-photo-slideshow-beat`, `outfit-change` | `capcut-dark-villain-aura` |
| Sad backstory | `capcut-sad-piano-memories`, `quote-portrait`, `best-moments-montage` | `fast-beat`, `capcut-countdown-drop` |
| Speed / fight action | `capcut-speed-lines-anime`, `capcut-velocity-ramp`, `fast-beat` | 6–8 beat presets (kills the motion) |
| Iconic / manga-reader audience | `capcut-manga-panels` (page), `capcut-manga-panel` (slots), `quote-portrait` | neon glitch grade over mono panels |
| Rivals / duo (two verified characters, opposite worlds) | `capcut-duo-versus` (`--duo`, A cold vs B hot or similar), `capcut-split-duo` (both on screen at once) | single-portrait `quote-portrait`; a duo where both sides share one colour world (no clash = no payoff) |

Verified clip lists on file (`../verified/`): gojo (15), makima (6),
marin (5), naruto (5), sasuke (5), rengoku (3), tanjiro (3), yuji (2),
luffy (2). With ≤3 verified clips, keep the reel short (10–14s) or verify
more clips first — 1-beat presets cycle the same clips fast and it shows.

## Music-pack routing (the user's 50 songs)

Source: `~/workspace/user/music-pack/SONGS.md`. Route by category, then
confirm by listening/measuring the actual window — filenames lie, and
compilations contain many tempos. **Compilations/playlists** (1-hour
aggressive phonk, 20-min aura, Top 10 aura, fav_phonk, Toji playlist):
pick one 12–20s window, set `--audio-start` on a downbeat just before a
drop, and let BPM be measured on that window. Skip windows with voice
tags/watermarks. Duplicates in the pack: Chuttamalle appears twice and
S.X.N.D N.X.D.E.S. appears normal + slowed — never use both copies in one
batch. Unknowns (`Through Time.flac`, the `.m4a` recording, `AVOID_ME`,
`INCOMING`, the crying-lyrics status track): listen first, route after;
if the `.m4a` is the user's own voice, it belongs in a voice preset.

| Pack category (examples) | Energy | First pick | Also fits | Avoid | Notes |
|---|---|---|---|---|---|
| Aggressive / aura phonk singles + compilations (MURDER IN MY MIND, Close Eyes, Override, MIDNIGHT, PRINCE OF DARKNESS, Phonky Town, Scary Garry, WAKE UP!, Live Another Day) | 5 | `montagem-phonk` | `fast-beat`, `capcut-beat-sync-shake`, `capcut-velocity-ramp` | lyrics presets (no sung line to caption) | Hook words only; 2 beats/clip, drop to 1 only for a short burst section |
| Ultrafunk / dance-phonk (Matushka Ultrafunk) | 5 | `capcut-glitch-rgb` | `fast-beat`, `capcut-photo-slideshow-beat` | `capcut-cinematic-slow-zoom` | Neon world; short 10–15s, it fatigues fast |
| Slowed + reverb phonk (REVENGE super slowed, S.X.N.D slowed) | 3 | `capcut-slowed-aura` | `capcut-dark-villain-aura` (beats→2) | `capcut-sad-piano-memories` (too grey/quiet for a drop) | Tempo already slow: 2 beats = long clip; heavy bass is the point |
| Telugu mass / dance / folk (Boom Boom, Ayudha Pooja, Blockbuster Pongal, Kollagottinadhiro, O Pilaga Venkati, Ranu Bombai, Vanneladi) | 4 | `mass-dance-festival` | `capcut-speed-lines-anime`, `lyrics-pop` if captioning real lines | dark villain/phonk grades | Bright warm world; hook = entry pose; folk tracks suit hero/comedy-mass characters |
| Telugu romantic lyrical (Chuttamalle, Prema Velluva, Premalo, Nuvvunte Chaley, Hridayam Lopala, Taara Taara, Chikiri Chikiri, Godari Gattu) | 2–3 | `lyrics-pop` (upbeat) / `slow-smooth-lyrics` (soft) | `outfit-change`, `capcut-karaoke-highlight` | `fast-beat` | Real Telugu lines timed to the phrase; check caption glyphs render — if the font breaks, use consistent transliteration, never mixed |
| Hindi / Coke Studio romantic (Pasoori, Arz Kiya Hai, Sahiba, Finding Her, Barsaat) | 2–3 | `capcut-karaoke-highlight` | `slow-smooth-lyrics`, `capcut-aesthetic-lofi`, `capcut-text-hook` | `montagem-phonk` | Elegant world; Pasoori's build suits karaoke line-by-line; Arz Kiya Hai suits lo-fi |
| Slowed Hindi lo-fi (Mann mera slowed, Tera Sang Yaara slowed) | 1–2 | `capcut-sad-piano-memories` | `capcut-aesthetic-lofi`, `quote-portrait` | any 1-beat preset | Sad/memory characters only; quiet or no captions |
| Kalyani (named single) | 3 | `lyrics-pop` | `outfit-change`, `capcut-karaoke-highlight` | pure-edit with fake lyric words | The reference style: real lyrics word-pop, warm grade, elegant character |
| Magenta Riddim (EDM drop, instrumental) | 5 | `capcut-countdown-drop` | `capcut-flash-glow-reveal`, `capcut-velocity-ramp` | lyrics presets | Build → drop structure; money shot exactly on the drop |
| Darkside — NEONI (dark pop vocal) | 3–4 | `capcut-dark-villain-aura` | `lyrics-pop` with real lines, `capcut-text-hook` | `mass-dance-festival` | Dark world even when captioning; villain/cold characters |
| Voice bed (any slowed phonk / cinematic track, low) | — | `voice-cold-monologue` / `voice-motivational` / `story-cliffhanger` | — | full-volume phonk under voice | Music is a bed here (ducked); pick by voice emotion, not song fame |

## Make it yours, not a template copy

A preset is a starting grid, not the reel. Change **at least three** of
these every time, and never repeat the same song + character + hook combo:

- Hook wording and frame-1 clip (your title, your money shot placement).
- Audio window (`--audio-start`) — a different phrase/drop of the song.
- Clip order / `--seed`, and which clip is saved for the payoff.
- Ending text (`--ending-text`) or none; loop pose matching frame 1.
- Duration and `--beats-per-clip` / `--beats-pattern` / `--transition`
  for this song's tempo and build→burst shape.
- Caption colours/place: copy the preset JSON, rename it, tweak
  `text.colors` / `line_y` / `grade` (schema in `README.md`), add a README
  row + test EXPECTED entry if you keep it.
- One signature element per character (accent colour, border, title style)
  reused across *that character's* reels — consistency reads as a channel,
  not a copy.

## 10-reel test batch (no preset, song, or character repeats)

Render #1–2 first as the taste gate, show the user, then continue.
Each: frame-check sheet, check beat offset in `<out>.json`, listen for
lyric/voice sync, upload only on the user's yes. Durations are starting
points; end on a phrase/drop boundary, not the clock.

| # | Character (verified) | Song (pack) | Preset | Dur. | Hook / captions / ending |
|---|---|---|---|---|---|
| 1 | Gojo | MURDER IN MY MIND | `montagem-phonk` | 15s | Eyes frame 1, hook words only, loop pose ending |
| 2 | Makima | Kalyani | `lyrics-pop` | 18s | Real lyric lines timed to phrase, warm world, end on phrase |
| 3 | Sasuke | REVENGE (super slowed) | `capcut-slowed-aura` | 15s | Blurred dark open → stare, quiet text, heavy bass |
| 4 | Marin | Chuttamalle (one copy only) | `outfit-change` | 15s | Pink frame, real Telugu lines or hook only if unverified |
| 5 | Naruto | Boom Boom (Dude) | `mass-dance-festival` | 15s | Entry pose, gold frame, own ending line via `--ending-text` |
| 6 | Tanjiro | Mann mera (slowed) | `capcut-sad-piano-memories` | 20s | B/W memory open, quiet real lines or none |
| 7 | Rengoku | Magenta Riddim | `capcut-countdown-drop` | 15s | Timed 3-2-1 lines on beats, flame money shot on drop |
| 8 | Yuji | WAKE UP! | `capcut-speed-lines-anime` | 12s | Impact words; only 2 verified clips — verify more or stay short |
| 9 | Luffy | Top 10 Viral AURA phonk (one window) | `transformation-loop` | 15s | Before form hook, colour payoff, loop back to hook pose |
| 10 | Cold-genius slot* | S.X.N.D N.X.D.E.S. slowed (bed) + user voice | `voice-cold-monologue` | voice length | Lines timed to voice pauses; voice clear above bed |

\* #10 character: pick from `your_files/reels-separated/`, frame-check the
sheet and write a `../verified/<name>.json` before rendering — do not
render an unverified character folder blind.

Batch-2 queue (keeps the no-repeat rule): `capcut-dark-villain-aura` +
PRINCE OF DARKNESS, `capcut-karaoke-highlight` + Pasoori,
`capcut-glitch-rgb` + Matushka Ultrafunk, `slow-smooth-lyrics` +
Prema Velluva, `capcut-text-hook` + Darkside, `fast-beat` + Phonky Town,
`capcut-velocity-ramp` + Close Eyes, `capcut-beat-sync-shake` + Override,
`capcut-manga-panel` + Scary Garry, `capcut-flash-glow-reveal` +
Ayudha Pooja, `capcut-cinematic-slow-zoom` + Arz Kiya Hai,
`capcut-aesthetic-lofi` + Sahiba, `quote-portrait` + Tera Sang Yaara
slowed, `best-moments-montage` + Godari Gattu, `story-cliffhanger` /
`voice-motivational` + a slowed bed, `capcut-photo-slideshow-beat` +
Vanneladi.

## Preset index (all 49, one-line use)

Pure-edit: `montagem-phonk` heavy phonk · `fast-beat` max energy ·
`capcut-beat-sync-shake` shake on drops · `capcut-velocity-ramp` slow→snap (Hero/Bullet speed-curve shapes, `../CAPCUT-SHAKE-VELOCITY.md` §8) ·
`capcut-speed-lines-anime` wind joins · `capcut-glitch-rgb` neon glitch ·
`capcut-dark-villain-aura` menace · `capcut-slowed-aura` slowed reverb ·
`capcut-countdown-drop` 3-2-1 drop · `capcut-flash-glow-reveal` flash payoff ·
`transformation-loop` B/W→colour loop · `mass-dance-festival` bright mass ·
`capcut-photo-slideshow-beat` 1-beat slots · `capcut-manga-panel` mono panel + vignette@0.3 overlay ·
`quote-portrait` B/W quote · `capcut-cinematic-slow-zoom` film push-in + lightleak@0.3 overlay ·
`best-moments-montage` calm long clips · `capcut-attitude-slow-walk`
4-beat attitude entry · `capcut-birthday-celebration` name/date wishes + confetti@0.35 overlay ·
`capcut-recap-photo-dump` dated many-clip recap ·
`capcut-duo-versus` 1v1 A/B trade (`--duo`) ·
`capcut-ranking-top5` #5→#1 ordered reveal ·
`capcut-guess-reveal` tease→answer reveal ·
`capcut-split-duo` 2 cells at once (`duo-stack`) ·
`capcut-manga-panels` hero+2 page (`manga3`) ·
`capcut-grid4-recap` 4 cells at once (`grid4`) ·
`capcut-tier-list` S/A/B/C rows at once (`tier4`, no labels) ·
`capcut-travel-landscape` vista journey + lightleak@0.18 + freeze postcard ·
`capcut-nature-scenery-green` one-place green holds + particles@0.12 ·
`capcut-food-warm-pop` dish pops + particles@0.15 + freeze/flash bite ·
`capcut-alt-double-exposure-dissolve` long-dissolve experimental (approx, no true double exposure) + glow@0.35 + slice-only glitch/dark dip.
Lyrics: `lyrics-pop` word-pop · `capcut-karaoke-highlight` line highlight ·
`outfit-change` pink frame · `capcut-text-hook` big hook text ·
`slow-smooth-lyrics` romantic slow · `capcut-aesthetic-lofi` soft lo-fi + vhs@0.35 overlay ·
`capcut-sad-piano-memories` grey memories + grain@0.1 overlay · `capcut-couple-love-story`
two-names/date payoff · `capcut-shayari-two-line` two timed lines.
Voice: `voice-cold-monologue` cold/dark · `voice-motivational` centre
portrait · `story-cliffhanger` story + PART 2 · `tech-tool-repo` tool/repo
proof · `tech-skill-pipeline` <20s skill · `tech-capcut-alternative`
free-tool angle · `tech-5-skills-list` numbered listicle · `tech-model-demo` demo-first model proof · `tech-gaze-attention` gaze/attention model proof (all tech:
supplied proof clips + hand-timed lines, no generated screen/avatar split).

Batch51 routing: sports/tournament→capcut-sports-action-hype; night-cyber→capcut-neon-cyber-glow; cute/slice→capcut-pastel-cute-pop; horror explicit→capcut-horror-withheld-reveal (else dark-villain).
Batch52-55 routing: wedding→capcut-wedding-invite; festival→capcut-festival-celebration; family→capcut-family-memory; pet→capcut-pet-cute; gym→capcut-gym-fitness; study→capcut-study-motivation; business→capcut-business-money; result→capcut-exam-result; fashion→capcut-fashion-runway; car/bike→capcut-car-bike; product→capcut-product-ad; property→capcut-real-estate; comedy→capcut-comedy-meme; gaming→capcut-gaming-clutch; devotional→capcut-devotional-calm; patriotic→capcut-patriotic-pride.

Batch56-60 routing (100 templates total, validated 2026-12-16): anime power/eye/rivalry/backstory/training/final-form/heroine/boss; hostel/college/cricket/monsoon/diwali/holi/road-trip/trek/beach/night-drive/coffee/book; coding/AI-tools/phone/money/interview; morning/night routine, glowup, polaroid, Telugu-mass, Hindi-sad lyrics. Pick by song energy + category, hook frame1, transitions centred on beat.

## Batch61+ (140 presets, 2026-12-16)
Added 40: anime sword/demon/sensei/friendship/tournament/villain/chibi/mecha; school/hostel-maggi/bus/chai/family/old-photo/birthday-surprise/farewell; ai-agent/github/app-review/unboxing/cyber/excel/english/exam-night; street-food/biryani/dessert/cafe/saree/sneaker/jewellery/salon; kabaddi/football/yoga/dance/music-cover/poetry/temple/harvest. All validated 140/140. Style only, user clips/music, hook frame1, beat-centred, loop/CTA.

## Batch66+ (180 presets, 2026-12-16)
Added 40 beyond 140: anime katana/moonlit/rival/sensei/street-fighter/dragon/sakura/cyber-samurai; train/auto/hostel-allnighter/canteen/first-salary/mother/father/cycle; AI-prompt/python/editing-shortcuts/resume/english/UPSC/startup/freelance; chai/dosa/mango/sangeet/mehendi/perfume/watch/skincare; badminton/chess/marathon/skate/guitar/tabla/puddle/terrace. All validated 180/180. Style only, user clips/music, hook frame1, beat-centred, loop/CTA.

## Batch71 (200 presets, 2026-12-16)
Added 20 to reach 200: anime shadow-clone/healing/rooftop/space-captain; metro/village-fair/library/bus-stop; AI-voice/no-code/data-chart/cyberpunk; OOTD/bridal/coffee-workday/leg-day; cricket-nets/dance-grind/farm-sunrise/night-market. Validated 200/200.

## Batch72-81 (300 total)
Added 100 presets (anime 20, life 15, tech 15, food 10, sports 10, culture 10, commerce 10, travel 10); modes pure-edit 60 / lyrics 20 / voice 20 in this batch. All 300 presets validated with render_template.validate (pure-edit 172 / lyrics 64 / voice 64 total). Style only, user clips/music, hook frame 1, beat-centred transitions, loop/CTA ending.
