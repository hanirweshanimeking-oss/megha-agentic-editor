# TRANSITIONS — xfade grammar catalog

What each ffmpeg `xfade` transition is *for*, how long it may run, which
direction it must travel, and when it becomes spam. Read this before adding
or changing a preset's `transitions` list. A transition is punctuation, not
decoration: if the viewer notices the join instead of the character, it is
too long, too often, or the wrong family.

## Audit (2026-12-16, B27-B recount)

- **49 presets, 189 transition slots, 31 distinct names** in the
  49-preset set (`presets/*.json` `transitions` arrays, counted with
  Python `json` 2026-12-16 after `capcut-food-warm-pop` +
  `capcut-alt-double-exposure-dissolve` landed; modes: pure-edit 31 /
  lyrics 9 / voice 9 incl. 6 tech-*). A slot is one list entry,
  including deliberate repeats inside a list — see the `zoomin` note
  under the inventory. Supersedes the earlier 27-preset / 120-slot /
  30-name audit; the one new name since then is `slideright`.
- Denominator sweep (B29-B, same day): the 45th preset,
  `tech-gaze-attention` (`fade`, `smoothup`), is folded into
  `EXPECTED` and every count below — 45 presets / 169 slots / still 31
  distinct names (`fade` 27 slots in 19 presets, `smoothup` 11 in 11;
  every other name's count unchanged).
- Denominator sweep (Batch 47, 2026-12-16): travel (6 slots:
  smoothleft/dissolve×2/smoothright/fade/smoothup) + nature (4:
  fade/dissolve/fadeslow/smoothup) take the library 45→47 presets /
  169→179 slots / still 31 distinct names; inventory below recomputed
  from the preset JSONs at that check.
- Denominator sweep (Batch 49, 2026-12-16): food (6 slots:
  zoomin×3/circleopen×2/fade) + alt (4: dissolve×2/distance/fade)
  take the library 47→49 presets / 179→189 slots / still 31 distinct
  names; inventory below recomputed from the 49 preset JSONs
  (overlay 13, freeze 7, flash 3, dark 3, `glitch{}` 4 / true RGB 3 /
  slice 2; styles 11 have / 25 approx / 0 gap).
- Checked against this machine's `ffmpeg -h filter=xfade`
  (**ffmpeg 8.1.2**, 58 named transitions + `custom`).
- **Invalid names: none.** Every preset transition exists in that list, so
  there are no preset bugs to fix on this point.
- Portability warning: some names (e.g. the `*wind`, `squeeze*`,
  `fadegrays`, `cover*`/`reveal*` families) are absent from older ffmpeg
  builds. On any other render machine, re-run `ffmpeg -h filter=xfade`
  first; a missing name fails the whole filter graph, not just one join.
- Engine facts that shape taste (`render_template.py`): the preset's
  `transitions` list is **cycled** join after join
  (`transitions[(i-1) % len(...)]`), every join shares the preset's single
  `transition_s` (validated 0.05–1.0 s), and each transition is **centred
  on a beat** (`offset = center - trans/2`). Consequences:
  - A list is a repeating rhythm, not a one-off effect. If an effect would
    annoy on its 4th appearance, it does not belong in the list.
  - One duration must suit every name in the list. Mixing a 0.08 s glitch
    with a 0.5 s dissolve in one preset forces one of them wrong.
  - There is no per-join "only on the drop" switch in a preset. Drop-only
    effects (flash, squeeze) must be timed by clip choice/order, or the
    preset must be short enough that the cycle lands them on drops.

### Inventory — every name actually used

| Name | Slots | Presets | | Name | Slots | Presets |
|---|---|---|---|---|---|---|
| `zoomin` | 36 | 16 | | `circleopen` | 5 | 4 |
| `fade` | 31 | 23 | | `smoothdown` | 3 | 3 |
| `smoothleft` | 20 | 17 | | `fadeslow` | 4 | 3 |
| `hblur` | 11 | 11 | | `rectcrop` | 2 | 2 |
| `smoothup` | 13 | 13 | | `vertopen` | 2 | 2 |
| `slideleft` | 8 | 4 | | `horzopen` | 2 | 2 |
| `smoothright` | 7 | 7 | | `diagbr` | 2 | 2 |
| `fadewhite` | 6 | 5 | | `squeezeh` | 1 | 1 |
| `dissolve` | 10 | 7 | | `distance` | 2 | 2 |
| `radial` | 5 | 5 | | `pixelize` | 1 | 1 |
| `slideright` | 4 | 2 | | `hlslice` | 1 | 1 |
| `fadeblack` | 3 | 2 | | `diagtl` | 1 | 1 |
| `circleclose` | 3 | 3 | | `vuslice` | 1 | 1 |
| | | | | `fadegrays` | 1 | 1 |
| | | | | `hlwind` / `hrwind` / `vuwind` / `vdwind` | 1 each | 1 |

Reading the counts: `zoomin` leads on slots only because photo/food
presets repeat it inside their lists (`capcut-recap-photo-dump` 11 of
its 12 entries, `capcut-birthday-celebration` 5 of 6, each ending on
`fadewhite`, `capcut-food-warm-pop` 3 of 6) — 19 of its 36 slots. By preset spread the workhorse is
still `fade` (23 of 49), then `smoothleft` (17) and `zoomin` (16).
List lengths: 32 presets carry 4 entries, 3 carry 3, 4 carry 2, 4
carry 1, and only `story-cliffhanger` / `transformation-loop` (5),
`capcut-birthday-celebration` / `capcut-travel-landscape` /
`capcut-food-warm-pop` (6) and
`capcut-recap-photo-dump` (12,
mostly repeats) run longer.

Preset `transition_s` today spans 0.08 s (`capcut-glitch-rgb`) to 0.85 s
(`capcut-alt-double-exposure-dissolve`; next `capcut-sad-piano-memories` 0.8 s) — that spread is correct: duration follows
the job, not habit.

## The five rules

1. **One transition family per reel.** Pick one group below (plus at most
   one accent from another group, used once). Whip + glitch + circle +
   dissolve in one cycle reads as a template demo, not an edit. The
   library now mostly obeys this: 32 of 49 presets cycle exactly 4
   entries (e.g. `lyrics-pop`, `outfit-change`, `fast-beat`,
   `montagem-phonk`, all trimmed from the old 6–8-name variety lists),
   and `pixelize` survives in only one preset (`capcut-glitch-rgb`,
   0.08 s, inside its taste range below). The remaining variety lists
   are `story-cliffhanger` and `transformation-loop` (5 entries each)
   — treat those as per-song starting points to trim, not the model.
2. **Change family only at a phrase or the drop.** Inside a phrase, repeat
   the same join so the rhythm disappears. A new family = "new section";
   spend it where the music actually turns (verse→drop, build→payoff,
   before→after).
3. **Centre on the beat.** The engine already centres the transition on a
   measured beat — never fight it with clip lengths that put the *start*
   of a long dissolve on the beat. For durations over ~0.4 s, the beat
   should land mid-blend on the strongest frame of the incoming clip.
4. **Direction follows subject motion.** If the character runs/punches/
   looks left, the join travels left; a rising character gets `*up`, a
   falling/defeated one `*down`. Alternating L/R for no reason (pure
   metronome) is allowed only in shake/beat-sync presets where the
   alternation *is* the rhythm — and even there, match the clip's own
   camera move when it has one. When in doubt, render 2 joins and check
   which way the named direction actually travels on screen before
   committing a whole preset to it.
5. **Flash only on the drop.** `fadewhite` (and white-flash thinking in
   general) is a payoff marker: at most the drop join and the final money
   shot. Flashing every 2 beats destroys the drop and hurts to watch on
   loop. Same budget for `squeeze*`, `pixelize`, and circle closes.

Modes shorthand below: **P** = pure-edit, **L** = lyrics, **V** = voice.
"Used" = in presets today; "Rec." = valid in ffmpeg, recommended, not yet
in any preset.

---

## 1. Hard impact — punch, flash, drop

The join *is* the hit. Shortest durations in the catalog; if it reads as a
blend instead of a hit, it is too long.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `fadewhite` (used ×6 slots, 5 presets) | Both clips blow out through white — a camera-flash / power-flash | 0.08–0.20 s | None (centre flash); incoming clip should be the brightest/strongest frame | P: drop, reveal, countdown payoff. L: only on a shouted lyric hit. V: avoid — steals the line | Rule 5. >2 per reel = strobe spam; never in a cycle that repeats every clip unless the preset is ≤4 joins |
| `squeezeh` (used ×1) | Frame squeezes horizontally, next clip unsqueezes — a comic/anime squash hit | 0.08–0.18 s | Horizontal only; pair with a horizontal punch/dash | P: countdown/drop accent, mass-entry. L/V: avoid | Cartoonish; once per reel. In a cycle it becomes a gimmick |
| `squeezev` (Rec.) | Vertical version of `squeezeh` | 0.08–0.18 s | Vertical; pair with a slam-down / landing | P: landing/drop accent. L/V: avoid | Same as `squeezeh`; never use both in one reel |
| `fadefast` (Rec.) | Fade with a fast, snappy curve — near-cut with softened edge | 0.06–0.15 s | None | P: when a hard cut feels broken but a dissolve feels sleepy. L: lyric-line joins. V: pause joins | The safe impact; overuse just looks like indecisive cutting — if every join is `fadefast`, use real cuts |

## 2. Whip / motion — travel with the subject

The camera-feel joins. Direction is the whole point (Rule 4): the join
continues the motion the clip started, so the eye never has to re-find
the subject.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `smoothleft` (used ×20) / `smoothright` (×7) | Soft-edged push: new clip slides in as old slides out, slight blur at the seam | 0.12–0.30 s fast; 0.40–0.60 s elegant | Travel = subject/camera direction; L/R alternation only as deliberate shake rhythm | P/L/V: the default workhorse in all modes | Second-most-spread name (17 of 49 presets) — fine, but a reel of *only* smooth pushes with no accent has no drop. One accent (Rule 1) |
| `smoothup` (used ×13) / `smoothdown` (×3) | Vertical version of the smooth push | 0.15–0.35 s; 0.4 s+ only slow/voice | Up = rising, powering up, hope; down = falling, defeat, calm settle. Match gaze/eyeline moves | P: aura/velocity. L: rising chorus lines. V: cold monologue drift (`voice-cold-monologue` uses both) | Vertical pushes fight portrait framing if the subject is centred — keep the face out of the seam path |
| `slideleft` (used ×8, 4 presets) / `slideright` (×4, 2 presets); `slideup`, `slidedown` (Rec.) | Hard-edged slide, no soft seam — a panel shoved across | 0.10–0.25 s | Same as smooth, but reads more aggressive/graphic | P: fast-beat, mass, dance. L: hook-word joins. V: avoid | Hard edge + busy backgrounds = visual noise; needs clean frames or a border/frame preset |
| `hlwind` / `hrwind` / `vuwind` / `vdwind` (used ×1 each) | Wind/speed-line streak wipe in the named direction (hl = horizontal-left, vu = vertical-up, …) | 0.10–0.20 s | Streaks must point along the attack/dash direction; four-direction cycling only in speed-lines presets | P: speed-lines, dash attacks, shonen rush. L/V: avoid | Instantly reads "anime effect"; in a non-action reel it looks like a filter ad. All four directions in one cycle (`capcut-speed-lines-anime`) is the ceiling, not a starting point |
| `hblur` (used ×11) | Horizontal motion-blur blend — a whip-pan smear between clips | 0.12–0.30 s | Implies fast horizontal camera whip; incoming clip should start already moving | P: phonk/velocity/beat-sync staple. L: outfit/look changes. V: sparingly, at pauses only | At ≥0.35 s it stops being a whip and becomes a smudge (current presets keep it at ≤0.28 s, e.g. `lyrics-pop` 0.28 s, `outfit-change` 0.26 s). Never on a still portrait you want read clearly |

## 3. Zoom reveal — punch into the money shot

Scale does the storytelling: closer = stronger. Note ffmpeg xfade has
**no zoom-out** transition; a pull-back must be faked with clip push-in
in reverse or a `circleclose`/`fadeblack`.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `zoomin` (used ×36 slots, 16 presets) | Incoming clip zooms in from centre over the outgoing — a punch-in reveal | 0.12–0.30 s | Centre-weighted: subject's face/eyes must be near centre in *both* clips or the zoom lands on empty frame | P: drop, transformation, slideshow, mass entry. L: chorus hit only. V: avoid (fights the voice) | Most slots in the library, but 19 of 36 are deliberate repeats in photo/food presets (see inventory note) — do not copy that density into clip edits. Every-join zoomin on moving clips = seasickness; alternate with a whip or hold zoomin for phrase starts (Rule 2) |
| `circleopen` (used ×5, 4 presets) | New clip revealed through an expanding circle (iris open) | 0.20–0.40 s | Circle centres on frame centre — compose the reveal subject centrally | P: transformation, outfit change, loop open. L: look-change reveal. V: avoid | Retro/anime-iris feel; charming once, costume-y in a cycle. Pair with one `circleclose` at the end (see Loop) |
| `radial` (used ×5) | Radial sweep wipe, like a clock hand / aura swirl revealing the next clip | 0.18–0.40 s | Sweep direction is fixed; use where a swirl/aura/energy rotation is already in the clip | P: villain aura, phonk, glow reveal. L: rare accent. V: avoid | Strong signature — viewers learn it in 2 joins. Signature ≠ spam only if the reel is *about* aura/energy |
| `circlecrop` (Rec.) | Outgoing clip crops into a shrinking circle over the incoming | 0.20–0.40 s | Centre subject in outgoing clip | P: playful/manga accent. L/V: avoid | Similar budget to `circleopen`; don't run both iris directions in one cycle except open…close loop framing |

## 4. Dissolve / elegant — time passing, feeling

Long, quiet joins. These need clip length to breathe: beats-per-clip ≥4,
or the reel is all blend and no picture.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `fade` (used ×31 slots, 23 presets) | Plain crossfade | 0.35–0.80 s elegant; 0.25–0.35 s neutral | None; match brightness/colour of both sides or the midpoint goes muddy | P/L/V: montage, lo-fi, slow lyrics, voice — the default when nothing else is meant | Widest-spread name overall (23 of 49 presets), correctly. Under 0.2 s it reads as a mistake, not a style — use `fadefast` or a cut instead |
| `dissolve` (used ×10, 7 presets) | Grainy/noisy dissolve — memory, film, dream texture | 0.40–0.80 s | None | L: sad piano, karaoke calm joins, slowed aura. P: memory montage. V: flashback only | Texture is the point; on clean sharp clips at short duration it just looks like compression damage |
| `fadeslow` (used ×4) | Fade with a slow ease curve — lingers, then resolves | 0.50–0.90 s | None | L: sad/romantic peak line. P: final join into ending text. V: closing line | One or two per reel, at emotional peaks. Cycled, it makes the whole reel feel underwater |
| `fadegrays` (used ×1) | Fade through grey — colour drains out and back | 0.45–0.80 s | None; works best colour→memory→colour | L: sad piano/memories. P: B/W-to-colour story beat. V: regret/flashback line | Grey midpoint on already-desaturated clips = flat mush; needs colour contrast across the join to read |

## 5. Glitch — system error, corrupted power

Short, broken, digital. Glitch is a *character trait* (cyber, cursed,
system-error villain), not a general energy button.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `pixelize` (used ×1, `capcut-glitch-rgb` only) | Frame breaks into big pixels, resolves as next clip | 0.06–0.15 s | None; centre subject survives best | P: glitch/phonk accent. L: avoid except techno tracks. V: never | At ≥0.25 s viewers read "low quality", not "glitch" — keep it violent and brief. Max ~1 in 4 joins |
| `hlslice` (used ×1) / `hrslice` (Rec.) | Horizontal slices shear in from left/right | 0.06–0.15 s | Slice travel should match a horizontal slash/dash | P: glitch-rgb, slash hits. L/V: avoid | Slice joins shred faces mid-frame; use on action frames, not close-up expressions you need read |
| `vuslice` (used ×1) / `vdslice` (Rec.) | Vertical slices shear up/down | 0.06–0.15 s | Match vertical slash/fall | P: glitch variant. L/V: avoid | Same face-shredding warning; mixing h- and v-slices in one cycle is already the whole glitch vocabulary — add nothing else |
| `diagtl` (used ×1) / `diagtr`, `diagbl` (Rec.) | Diagonal wipe from the named corner (tl = top-left, …) | 0.08–0.18 s | Diagonal must follow the slash/sword/beam angle in frame | P: glitch or slash accent. L/V: avoid | A diagonal against the action angle looks like a rendering error. One diagonal direction per reel unless mirroring a slash pair |

## 6. Panel / manga — page turns and frames

Graphic, flat, print-feel joins. These want borders, near-monochrome or
bold flat colour, and centred compositions — they fight busy cinematic
clips.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `rectcrop` (used ×2) | New clip opens as an expanding rectangle — a manga panel opening | 0.18–0.35 s | Centre-out; subject centred | P: manga-panel. L: poster/quote reveal. V: avoid | Needs the panel frame (border) to sell it; without one it reads as a crop glitch |
| `vertopen` (used ×2) / `horzopen` (×2) | Curtain opens vertically / horizontally, revealing next clip | 0.18–0.35 s | Opening axis = panel axis; `horzopen` suits wide action, `vertopen` suits portrait reveals | P: manga-panel, stage reveal. L: rare. V: avoid | Curtain joins are theatrical; in a dark/villain reel they break menace. Pick one axis per reel |
| `vertclose` / `horzclose` (Rec.) | Curtain closes over outgoing clip | 0.18–0.35 s | Mirror the matching `*open` | P: panel close / cliffhanger end. L/V: avoid | Closing joins end energy — reserve for the final join or a chapter break |
| `diagbr` (used ×2) | Diagonal wipe from bottom-right (see §5 diagonals) | 0.12–0.25 s in panel context | Follow panel/slash diagonal | P: manga-panel accent. L/V: avoid | In `capcut-manga-panel` it is the one non-panel join in the cycle — that contrast is the accent; a second diagonal family would dilute it |
| `wipeleft` / `wiperight` / `wipeup` / `wipedown` (Rec.) | Hard straight wipe, classic film/comic page edge | 0.15–0.30 s | Wipe direction = reading/page direction; consistent direction = time moving forward | P: manga/story chapter joins. L: verse change. V: scene change at a pause | The most "edited" looking join; reversing wipe direction mid-reel reads as time reversing — only do it on purpose |
| `wipetl` / `wipetr` / `wipebl` / `wipebr` (Rec.) | Diagonal corner wipes | 0.15–0.30 s | From the corner the action enters | P: manga slash page-turn. L/V: avoid | Corner wipes + slice glitch in one reel = two graphic languages fighting |
| `coverleft` / `coverright` / `coverup` / `coverdown` (Rec.) | New clip covers the old like a sliding card | 0.15–0.30 s | Card travel = subject direction | P: slideshow, outfit, panel push. L: look-change. V: avoid | Card feel needs clean edges/backgrounds; over busy clips it looks like a UI bug |
| `revealleft` / `revealright` / `revealup` / `revealdown` (Rec.) | Old clip slides away, revealing new clip beneath | 0.15–0.30 s | Reveal direction opposite the outgoing subject's exit | P: slideshow/manga reveal. L: rare. V: avoid | Don't mix `cover*` and `reveal*` in one cycle — viewers can't tell which layer is "real" |

## 7. Dark / villain — menace, aura, dread

Slow, heavy, light-eating joins. Bass and grade do half the work; the
transition's job is to *withhold* the next frame, then deliver it.

| Name | Looks like | Duration | Direction rule | Use / avoid | Taste warning |
|---|---|---|---|---|---|
| `fadeblack` (used ×3) | Fade down through black, up into next clip — a blink of darkness | 0.30–0.60 s | None; incoming frame should emerge from shadow (dark clip first) | P: villain aura, slowed aura. L: dark lyric turn. V: cold monologue threat line (sparingly) | Through-black every join = slideshow of posters. Build with it, then break it with one `radial`/`zoomin` at the reveal |
| `distance` (used ×2, 2 presets) | Soft distance-based blend — edges/centre resolve at different rates, dreamy-uneasy | 0.30–0.55 s | Centre-weighted; keep the villain's face/eyes central | P: villain aura accent. L/V: avoid until tested on the actual clips | The least predictable look in the catalog — always test-render one join before putting it in a cycle; on bright clips it can look like a smear fault |
| `circleclose` (used ×3) | Iris closes down on the outgoing clip — tunnel/vignette swallow | 0.25–0.45 s | Centre subject; the last thing visible should be eyes/face/symbol | P: villain, transformation, cliffhanger end. L: outfit-cycle close. V: final line only | A closing iris ends a thought — cycled mid-reel it keeps "ending" the reel (current uses are `transformation-loop`, `story-cliffhanger` and one more, all end-weighted: last entry in `story-cliffhanger`/`transformation-loop`, third of four in `capcut-dark-villain-aura`). Best as last join or loop partner |
| `radial` (see §3) | Aura swirl sweep | 0.25–0.45 s in dark context | Follow aura/energy rotation | P: villain/slowed aura signature | In dark presets it is the energy accent against `fadeblack`'s stillness — that contrast is the grammar; don't add a third family |

## 8. Loop — last join = first join

A loop is not a transition name; it is a promise that the final join
lands exactly where the first frame began. The xfade only sells it if
clip choice does the work.

- **Match the seam:** last clip's end frame and first clip's start frame
  should be the same composition (same character pose/frame, ideally the
  same clip). No transition hides a mismatched seam on repeat viewing.
- **Use a symmetric pair:** `circleopen` at the start … `circleclose` at
  the end (transformation-loop's grammar), or `fade`/`fadeblack` both
  ways, or one consistent `smoothleft` direction wrapping around. Never
  flash (`fadewhite`) on the loop seam — it marks the restart point.
- **Duration 0.25–0.45 s** on the seam join: long enough to feel
  continuous, short enough not to feel like a dissolve *ending*.
- **No zoom-out exists** (see §3): a zoom-in loop must return via
  `circleclose`/`fadeblack`, or the first clip must start wide enough
  that `zoomin` into clip 2 reads as the loop's reset.
- Modes: P mainly (transformation, outfit, slideshow). L: only if the
  lyric hook repeats. V: avoid — voice lines don't loop cleanly.
- Taste warning: if a viewer can point at the restart moment, it is not
  a loop yet — fix the seam frames before changing the transition name.

---

## Choosing for a new preset (30-second version)

1. Name the reel's one job → pick its group above.
2. Pick 2–4 names from that group (one may be the accent). Order the list
   so the accent lands on phrase starts given the cycle and
   beats-per-clip — remember the list repeats.
3. Set `transition_s` inside the *intersection* of their duration ranges.
   If the ranges don't intersect, the names don't belong in one preset.
4. Check direction against the actual clips' motion (Rule 4), and the
   flash budget (Rule 5).
5. Render, watch on loop twice. If you can name the transition you just
   saw, shorten it or cut its frequency — the character should be the
   memorable part.

---

## CapCut category → xfade mapping (2026-12-16, B20-B)

Style research only, paraphrased. CapCut's panel labels shift between
app versions and surfaces (mobile / desktop / web); the recurring
official-style families are Trending, Basic, Camera, Overlay, Light
Effect, Split, Distortion, Glitch, Blur, Social Media, Slide, MG
(motion graphics) and Mask, with Hit / Pro appearing in some desktop
groupings. Treat any label list as a snapshot, not a spec. The point
of the mapping is the reverse: when a reference reel was cut in
CapCut, name its category first, then pick the xfade family that does
the same *job* — never chase the exact CapCut effect name, because
several categories have no xfade equivalent and faking them badly
reads cheaper than a clean cut.

| CapCut category | What it signals in a reference | Closest xfade family here | Gap / fake-it note | Taste for anime reels |
|---|---|---|---|---|
| Basic (fade, dissolve, wipe) | Time passing, tone shift, calm pacing | §4 `fade` / `dissolve` / `fadeslow`; `wipe*` in §6 for a page edge | None — this is xfade's home turf | The invisible default. If a reference uses Basic everywhere, copy that restraint; do not "upgrade" it to flash |
| Camera (push, zoom, slide-as-lens) | Lens keeps moving across the join | §2 `smooth*` + `hblur`; §3 `zoomin` | No zoom-*out* in xfade (§3); pull-back must come from clip scale, `circleclose` or `fadeblack` | Only works when both clips already move (Rule 4). Inventing camera motion on still portraits = seasick slideshow |
| Slide | Graphic panel push, new section / list item | §2 `slide*` (hard edge) or `smooth*` (soft edge); §6 `cover*` / `reveal*` for card feel | `cover*` vs `reveal*` layer logic is easy to reverse — test one join | One direction per phrase. Alternating slide directions with no subject reason reads as a template, not energy |
| Blur (motion / radial / dreamy) | Hide the cut, dream / memory, speed smear | §2 `hblur` for horizontal whip; §4 `dissolve` / `distance` (§7) for dreamy | No true radial/zoom blur or gaussian rack-focus in xfade; `hblur` is horizontal only | Whip-blur is a phonk/velocity staple at 0.12–0.30 s; past ~0.35 s it is a smudge. Dreamy blur needs long clips or the reel is all haze |
| Light Effect / Hit (flash, leak, rays, strobe) | Drop hit, reveal, energy spike | §1 `fadewhite`; §7 `fadeblack` for the black-flash twin | No light leak, flare or rays in xfade — those are overlay/grade work, not a join. Do not fake a leak with a long `fadewhite` | Rule 5 budget: drop + final money shot only. A reference flashing every beat is a strobe edit — copy it only if the song truly is that |
| Glitch (RGB split, digital noise, static) | System error, cursed / tech character trait | §5 `pixelize`, `hlslice` / `hrslice`, `vuslice` / `vdslice`, `diag*` | No RGB channel split or TV static in xfade; slice/pixel joins suggest glitch, they do not reproduce it | Character trait, not an energy button (§5). 0.06–0.15 s, max ~1 in 4 joins, never over a face you need read, never in voice mode |
| Distortion (stretch, squeeze, whirl, warp) | Comic squash, warped power, experimental | §1 `squeezeh` / `squeezev` only | No whirl, ripple, liquid or elastic warp in xfade | Squeeze is a once-per-reel accent. If the reference's whole identity is warp, xfade cannot carry it — say so, use impact cuts instead of a gimmick cycle |
| Split (slice, split-screen reveal) | Two worlds / before-after / versus | §5 slices for shear; §6 `vertopen` / `horzopen` for a centre split opening | No true split-screen hold (both clips coexisting) in a join — that is compositing, not transition | Split-open suits versus / transformation reveals. Cycled, it keeps "starting" the reel; reserve for the reveal join |
| Mask (circle, shape, doorway reveals) | Cut happens *inside* the frame; playful or poster-like | §3 `circleopen` / `circlecrop`, §7 `circleclose`; §6 `rectcrop`, `vertopen` / `horzopen` | No heart/star/door shapes, no off-centre or subject-shaped masks in xfade — iris is centre-frame only, so compose centrally or skip it | Charming once (open…close loop pair, §8); in a cycle it turns costume-y and fights dark/villain menace |
| Overlay (layered blends, foreground pass) | Seamless / velocity blend, object wipes the cut | No direct family; nearest job-match is §2 `smooth*` / `hblur` or §4 `fade` at short duration | Foreground-occlusion and overlay-asset joins need actual layers/masks in the render, not an xfade name | Judge by result: if the reference join is invisible, a short `fadefast` (§1) or a hard cut on the beat is closer in spirit than any visible effect |
| MG (motion graphics) | Animated graphic shapes carry the join | §6 panel family (`rectcrop`, `wipe*`, `cover*`) is the closest graphic language | No animated shapes, text wipes or logo builds in xfade | Only with border/poster presets. MG grammar over busy cinematic clips = two visual languages fighting |
| Trending / Social Media | Whatever is viral this month; format signal, not a look | No mapping — decode the actual join underneath (usually flash, zoom punch, whip or mask) and map that | Chasing the label dates the reel instantly; the underlying family is what transfers | Copy the *rhythm* (where the accent lands), not the trend skin. If you cannot name the family, it is probably a hard cut with shake/zoom on the clip itself |
| Pro (polished / premium groupings) | Smooth, refined, often longer eased joins | §4 elegant dissolves + §2 long `smooth*` (0.40–0.60 s) | "Pro" is a paywall label, not a technique | Length is the tell: pro-feel = fewer, longer, eased joins. In fast phonk it reads as sleepy — match duration to the song, not the label |

### Reading a CapCut-cut reference (30-second version)

1. Watch the joins only, sound off: is each join invisible (Basic /
   Overlay), directional (Camera / Slide / Blur), a hit (Light / Hit /
   Glitch / Distortion), or graphic (Mask / Split / MG)?
2. One category should dominate; note the single accent category and
   where it lands (drop, reveal, final shot). That accent placement
   is the taste worth copying.
3. Map dominant + accent through the table to two xfade families at
   most (Rule 1), set `transition_s` in the intersection of their
   ranges, and keep the flash/glitch budgets (Rule 5, §5).
4. Where the table says "no equivalent" (zoom-out, RGB split, light
   leak, shape mask, overlay occlusion, warp), do not stack xfades to
   imitate it. Use the nearest job-match join or a beat-centred hard
   cut, and let clip choice, grade and captions carry the reference's
   feel — a clean approximation beats a noisy imitation every loop.
