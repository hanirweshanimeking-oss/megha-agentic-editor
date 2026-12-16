# CAPCUT-SHAKE-VELOCITY — true shake/velocity engine design (style only)

CapCut batch 5C, 2026-12-16. Design doc + synthetic prototypes only.
**No CapCut assets/templates/fonts/music copied, nothing paid, nothing
installed, no engine/preset/doc edited.** Companions: `CAPCUT-EFFECTS.md`
§1 (shake/velocity rows, taste caps), `CAPCUT-KEYFRAMES.md` §3 (velocity
curves, slow point centred on beat), `BEAT-SYNC.md` §6, `TASTE.md` B2.5.

## 0. The gap this closes

Today the presets *describe* shake/velocity but the template engine cannot
*do* either transform:

- `capcut-beat-sync-shake.json` = `beats_pattern [1,1,1,1,2,0.5,0.5,1]` +
  slide/zoom/hblur xfade joins. No frame ever shakes.
- `capcut-velocity-ramp.json` = `beats_pattern [4,4,2,2,1,1,1,2]` +
  `push_in`. No clip is ever retimed; slot lengths fake the rhythm.
- `templates/render_template.py:segment_filter()` has no shake crop and no
  velocity `setpts`. (`fast_reel.py:velocity_expr()` does have a sinusoidal
  remap, but the template engine doesn't use it, and a sine couples fast and
  slow: v=0.35 → 1.54× fast / only 0.74× slow; reaching 0.45× slow would
  need v≈1.2, which breaks monotonicity. Piecewise decouples them.)

Design constraints inherited from the engine (non-negotiable):

1. **Slot output duration is invariant.** `plan_slots()` fixes slot durations
   and xfade centres on the measured beat grid; music timeline never moves.
   Shake is a pure spatial transform (duration-free). Velocity must consume
   *more or less source* to fill exactly the same output slot.
2. **Beat placement:** shake peak frame = beat frame; velocity slow-floor
   centre = a beat frame (KEYFRAMES §3, BEAT-SYNC §6). Report offsets in ms.
3. **Heroes only** (TASTE B2.5): ≤3 velocity heroes, shake on drops only,
   plain cuts between. Every clip treated = no contrast = no effect.
4. Absent preset fields = today's behaviour, bit-for-bit. New fields are
   opt-in per preset.

---

## 1. Decaying shake — crop expression with exp decay

### 1.1 Recipe

Content displacement (px, 1080×1920 canvas), `tau = t - t0` segment-local
seconds since the beat:

```
dx(tau) = Ax * exp(-decay*tau) * cos(2*PI*fx*tau)     for 0 <= tau <= D
dy(tau) = Ay * exp(-decay*tau) * cos(2*PI*fy*tau)     else 0
Ax = amp*cos(angle),  Ay = amp*sin(angle)              angle from horizontal
fy = fx - 2  (decorrelate axes; vertical reads heavier/slower)
D  = min(0.50, ln(amp)/decay)                          gate where amp < 1px
```

- **Cosine, not sine:** displacement is maximal *on* the beat frame (the
  jolt), then oscillates through zero and decays. Sine starts at 0 and peaks
  1–2 frames late — the hit feels late.
- **Hard gate at D:** below ~1px the crop offset only resamples the frame;
  gate to exactly 0 so the tail of the slot is pixel-clean. The step at the
  gate is <1px, invisible.
- **Crop sign:** moving the crop window +dx moves content −dx. Engine emits
  `crop x = (in_w-out_w)/2 - dx`. (Prototype §6 used the + form; measured
  content displacement was the exact negative — sign is a definition, the
  magnitude/timing/decay are what was verified.)
- **Overscan:** scale to `1.04×` (1124×1996) before crop. Margin is
  21.6px horizontally / 38px vertically, covering amp ≤16 + rounding.
  Minimum overscan for amp A is `1 + 2(A+2)/1080` (A=16 → 1.033); 1.04 is
  the one fixed value for all amps so framing doesn't change between
  presets. Do **not** use the 1.08× from EFFECTS chain 2 here: an 8%
  punch-in on shaken slots only reads as a scale jump against unshaken
  neighbours. 4% is the compromise; if `push_in` is already on (1.10×
  canvas), add shake into that crop's x/y instead of scaling twice.
- **`format=yuv444p` between scale and crop** (verified §6): on yuv420 the
  crop offset quantises to even pixels (2px steps, tail turns steppy);
  yuv444 gives true 1px steps. Convert back to yuv420p at chain end as
  today. Cost: one format conversion on hero slots only.

### 1.2 Parameters (1080-wide; halve px at 540 preview)

| Param | Default | Range | Meaning |
|---|---|---|---|
| `amp` | 14 | 4–16 px | Resultant peak displacement on beat frame. 6–8 subtle/lyric-adjacent, 10–12 standard drop, 14 hero drop, 16 hard cap (EFFECTS §1). |
| `decay` | 6.0 | 4–9 /s | exp decay rate. See table below. |
| `freq` (fx) | 12.5 | 8–14.5 Hz | Oscillation. 11–13.5 = jitter/impact; 8–10 = heavy wobble (sad/giant). Never ≥15: at 30fps, 15Hz aliases to full-amp sign-flip strobe; >15 aliases unpredictably. |
| `angle_deg` | 65 | −180–180 | Direction of first content displacement. Table §1.3. |

Decay → visible duration (amp 14):

| decay | 50% at | 10% at | <1px (gate D) | Feel |
|---|---|---|---|---|
| 4 | 0.17s / 5.2f | 0.58s / 17f | 0.66s (capped 0.50) | earthquake, too long for phonk |
| 5 | 0.14s / 4.2f | 0.46s / 14f | 0.53s (capped 0.50) | heavy drop |
| **6** | **0.12s / 3.5f** | **0.38s / 11.5f** | **0.44s / 13f** | **standard: ~12 visible frames** |
| 8 | 0.09s / 2.6f | 0.29s / 8.6f | 0.33s / 10f | tight snap |
| 9 | 0.08s / 2.3f | 0.26s / 7.7f | 0.29s / 9f | punch tick |

Note EFFECTS §1's `exp(-3t)` is slower than anything here (26% amp left at
0.45s); decay 5–8 supersedes it for beat work. At 150 BPM one beat is
0.40s, so a decay-6 shake lives ~1 beat and is gone before the next hit —
that spacing is the point. At 90 BPM it dies mid-beat, also correct:
shake belongs to the hit, not the bar.

### 1.3 Direction = motivation (TASTE §4)

| Beat type | angle | Ax/Ay @ amp14 | Why |
|---|---|---|---|
| Drop / bass hit / landing | 65–80° | 6/13 – 2/14 | Vertical-dominant: floor impact, gravity |
| Punch/kick from screen-left | 0–25° | 14/0 – 13/6 | Content pushed right, along blow direction |
| Whip arrival (slide L/R join) | 0° or 180° | 14/0 | Axis = transition axis; sign = travel direction |
| Diagonal action (dash, sword arc) | motion angle | varies | Follow subject vector; flip clip first if needed |
| Villain laugh / unhinged | 45° + rotate row | 10/10 | Rotational shake stays a separate treatment (EFFECTS skew row, ≤2°), not in schema v1 |

Random angle per slot = unmotivated. One angle family per reel section;
mirror it only when the clip motion mirrors.

### 1.4 Sync to beat (engine timing)

Segment-local `t0` is **not** 0 for incoming clips. In `render_template.py`
a middle segment is `slot + transition_s` long and its xfade centre (the
beat) sits at local `t = transition_s/2`. So:

- incoming hero slot: `t0 = transition_s/2` (shake starts exactly at xfade
  centre; during the first half of the dissolve tau<0 → no shake, outgoing
  clip stays clean — never shake both sides of a dissolve).
- first slot (hook on beat 0): `t0 = 0`.
- shake must end before slot end: `t0 + D <= slot_dur` or it bleeds into
  the next transition; plan-time check (§4.3). On a 0.5-beat catch-up slot
  at 150 BPM (0.20s) decay-6 shake does not fit — skip shake on slots
  shorter than D + transition_s/2 rather than truncating the decay.

Captions/text are added after segment filters today and stay unshaken.
Correct: text shaking with the frame reads as a rendering error; the frame
shakes *behind* stable text.

### 1.5 Chain (engine-generated form)

```bash
# amp=14 angle=65 (Ax=6,Ay=13) decay=6 fx=12.5 fy=10.5 t0=0.09 (=trans/2, trans=0.18)
scale=1124:1996:force_original_aspect_ratio=increase,crop=1124:1996,format=yuv444p,\
crop=1080:1920:\
x='(in_w-out_w)/2-if(lt(t-0.09\,0)\,0\,if(gt(t-0.09\,0.44)\,0\,6*exp(-6*(t-0.09))*cos(2*PI*12.5*(t-0.09))))':\
y='(in_h-out_h)/2-if(lt(t-0.09\,0)\,0\,if(gt(t-0.09\,0.44)\,0\,13*exp(-6*(t-0.09))*cos(2*PI*10.5*(t-0.09))))',\
fps=30,setsar=1,format=yuv420p
```

(For W≠1080 scale amp and overscan by W/1080, same as text sizing today.)

---

## 2. Velocity — piecewise setpts per slot

### 2.1 Shape: rush → brake → slow floor → exit → rush

Five output-time segments, symmetric around the slow-floor centre `c`:

```
output:  |--- wing ---|-- brake --|--- floor ---|-- brake --|--- wing ---|
speed:      fast         brake_v       slow         brake_v       fast
                              centre c = a beat frame
brake_v = sqrt(fast * slow)        geometric mean: equal ratio steps
```

Defaults: `fast=1.6`, `slow=0.45`, `brake_v=0.85`, floor = 25% of slot,
each brake = 18.75% of slot (capped 0.30s, TASTE brake 0.2–0.3s), wings
take the rest. Speed steps are ×1.88 / ×1.89 — large but *placed*: the
brake step lands mid-rush where motion is already fast. If a real-clip
test shows the step as a glitch, v2 splits each brake into two geometric
sub-steps (7 segments: 1.6 → 1.17 → 0.85 → 0.62 → 0.45 …); the
construction below is unchanged, only the segment list grows.

### 2.2 Construction (output-first, then invert)

This is the part that keeps the beat grid intact. Never build the curve in
source time and hope the slot still fits.

1. Fix output boundaries from slot duration L, centre c, floor/brake widths.
2. Source consumed per segment = `out_dur × speed`. Cumulative sums give
   input boundaries. Total `source_needed = Σ out_dur_i × speed_i`.
3. Emit `setpts` as piecewise-linear input→output mapping: segment i maps
   `T ∈ [in_i, in_{i+1})` to `out_i + (T − in_i)/speed_i` (slope = 1/speed).
4. Follow with `fps=30` (resample to reel grid), `trim=duration=L`,
   `setpts=PTS-STARTPTS` — same tail as today's chain.
5. Input side: `-t source_needed` (not `-t L`), and clip start offset so
   the action peak lands at input centre: `start = peak_t − source_needed/2`
   (symmetric curve ⇒ input centre = source_needed/2). No peak metadata →
   assume peak at the picked segment's centre and shift start by
   `(source_needed − L)/2` from today's pick. This is the one place
   `pick_clips()` must learn per-slot source lengths (§4.4).

Worked example — L=0.80s (2 beats @150 BPM), defaults:

| Segment | Output (s) | Speed | Source used | Input cum. |
|---|---|---|---|---|
| rush-in | 0.00–0.15 | 1.60 | 0.240 | 0.240 |
| brake | 0.15–0.30 | 0.85 | 0.128 | 0.368 |
| **floor (centre 0.40 = beat)** | 0.30–0.50 | **0.45** | 0.090 | 0.458 |
| brake | 0.50–0.65 | 0.85 | 0.128 | 0.585 |
| rush-out | 0.65–0.80 | 1.60 | 0.240 | **0.825** |

`source_needed = 0.825s`, ratio 1.031×L. Expression (tested §6):

```bash
setpts='(if(lt(T\,0.24)\,T/1.6\,if(lt(T\,0.3675)\,0.15+(T-0.24)/0.85\,if(lt(T\,0.4575)\,0.30+(T-0.3675)/0.45\,if(lt(T\,0.585)\,0.50+(T-0.4575)/0.85\,0.65+(T-0.585)/1.6)))))/TB',fps=30,trim=duration=0.8,setpts=PTS-STARTPTS
```

Source-ratio sensitivity (L=0.8): slow 0.35 → 0.97×L; slow 0.60 → 1.12×L;
floor 40% → 0.86×L; fast 2.0 → 1.22×L. Fast wings dominate source
consumption — a preset that raises `fast` must also expect longer source
clips, and `pick_clips` rejection ("not enough usable clips") must name
the velocity slot, not fail mysteriously.

### 2.3 Centre placement and slot eligibility

- **Centre c on an internal beat.** A 2-beat slot has a beat at its
  midpoint; 4-beat slot at ¼/½/¾. Default c = slot midpoint when
  `slot_beats` is even, else nearest internal beat to the action peak.
  In segment-local time add `transition_s/2` (same offset as shake §1.4),
  and extend both wings by `transition_s/2` of output (source +=
  `transition_s × fast`) so the dissolve heads/tails are rush-speed.
- **Minimum slot 2 beats.** A 1-beat slot has no internal beat; centring
  the floor on its boundary makes the slow point a transition centre,
  fighting the xfade. 1-beat slots get plain cuts (or shake). At 180 BPM
  a 2-beat slot is 0.67s: floor 0.17s, brake 0.13s — still workable;
  below that, skip velocity for that slot.
- **Hero selection (deterministic, reported):** eligible slots
  (≥2 beats) ranked by slot_beats descending, take up to `heroes`
  (default 3), minimum gap 4 beats between hero centres, prefer slots
  after a ≥2-beat hold (the drop). Same input → same heroes; dry-run
  lists them with beat timestamps.

### 2.4 Judder honesty

Slow 0.45× from a 30fps source = each source frame shown ~2.2 output
frames; `fps=30` duplicates unevenly (2,2,3,2…). Anime on twos tolerates
this better than live action, and the floor is only ~6 frames at L=0.8.
Rules: `slow ≥ 0.35` for 30fps source; 0.25–0.35 only with 60fps source
or approved interpolation (`minterpolate` on the floor segment only —
expensive, never default, never silent). `framerate` blending ghosts
faces (EFFECTS motion-blur row); do not use it to fake smoothness.
Velocity needs *moving* source (turn, dash, hair flip); on a near-static
face the floor is a freeze — hero eligibility should prefer high-motion
clips when that metadata exists, else the frame sheet decides.

Clip audio: muted under music as today; velocity never touches the music
timeline because output duration is invariant. Voice mode: no velocity
(dialogue timing is sacred) except the existing cold-line exception,
which stays manual, not preset-driven.

### 2.5 Shake × velocity interaction

Never shake the slow floor (TASTE B2.5 — it destroys the held moment).
With both fields in one preset they naturally separate: shake fires on the
slot-boundary beat (drop arrival), velocity floor centres on the internal
beat. If a hero slot is both, shake decay must finish before the brake
starts: `t0 + D <= c − floor/2 − brake`. At L=0.8 defaults: shake ends
0.09+0.44=0.53 local, brake starts 0.09+0.15=0.24 — **violates**. So on
short hero slots choose one: velocity hero *or* shake drop, not both.
Plan-time check enforces it; preset authors pick per preset which hero
type wins (`"hero_priority": "velocity"|"shake"`, default velocity).

Chain order when both exist in a reel (different slots): per segment,
`scale/crop-normalise → velocity setpts+fps → shake crop → grade → trim`.
Velocity first so shake `t` is output time; overscan canvas (§1.1) must
survive the velocity step (fps doesn't resize, so it does).

---

## 3. Combined hero timeline (illustrative, 150 BPM)

```
beat:      0        1        2        3        4        5
           |--------|--------|--------|--------|--------|
slots:     [ 1 beat ][ 2-beat velocity hero ][1][ 2-beat hold ][0.5][0.5]
shake:                              ^ peak on beat-3 drop arrival, decay 13f
velocity:              rush|brake|FLOOR|brake|rush   floor centre = beat 2
plain cuts elsewhere; one grade, one caption family throughout
```

---

## 4. Schema proposal (future engine change — NOT applied)

### 4.1 Fields

Optional top-level preset keys, same style as `beats_pattern`/`push_in`:

```jsonc
// capcut-beat-sync-shake.json would gain:
"shake": { "amp": 14, "decay": 6.0, "freq": 12.5, "angle_deg": 65,
           "heroes": 3, "min_gap_beats": 4 }

// capcut-velocity-ramp.json would gain:
"velocity": { "slow": 0.45, "floor": 0.25, "fast": 1.6,
              "heroes": 3, "min_slot_beats": 2, "min_gap_beats": 4 }
```

Core required-if-present: `shake{amp, decay}`, `velocity{slow, floor}`.
`floor` = slow-floor duration as a fraction of slot output duration.
Everything else optional with the defaults in §1.2/§2.1. Absent or `null`
= off (legacy identical). `amp: 0` / `slow: 1.0` = explicit no-op, still
validated.

### 4.2 Validation (mirror `validate_beats_pattern` style)

```python
def validate_shake(cfg, name):    # -> normalized dict or None
    # must be dict; unknown keys -> ValueError (typos must not silently no-op)
    # amp, decay required; numbers only, bool rejected (isinstance(True,int))
    # amp 0 or 4..16 ; decay 3..10 ; freq 8..14.5 ; angle_deg -180..180
    # heroes int 0..5 ; min_gap_beats 2..16, multiple of 0.5
def validate_velocity(cfg, name):
    # slow, floor required; slow 0.25..0.8 ; floor 0.10..0.45
    # fast 1.2..2.0 and fast > slow ; heroes int 0..5 (taste cap 3 = warn)
    # min_slot_beats 2..8 ; floor + 2*brake_frac < 1 by construction
    # mode gates: mode=lyrics -> shake amp<=8, velocity rejected
    #             mode=voice  -> shake rejected, velocity rejected
```

Mode gates are validation errors, not silent clamps — a lyrics preset
asking for amp 14 is an authoring bug the author should see. Taste caps
that depend on the *song* (heroes>3, slow<0.35 on 30fps source) are
warnings in the render report, not preset errors.

### 4.3 Plan-time checks (after `plan_slots`, before render)

1. Hero selection per §2.3/§1.4; every hero slot: shake fits
   (`t0+D <= slot_dur`), velocity slot ≥ `min_slot_beats` and ≥0.6s.
2. Shake×velocity overlap rule §2.5; loser slot demoted, reported.
3. `source_needed` per velocity slot (+ transition wings); clip pick must
   satisfy it or abort naming slot + needed vs available seconds.
4. Report (dry-run + render log): `shake_slots:[{slot,beat_t,amp,decay}]`,
   `velocity_slots:[{slot,centre_t,slow,floor,source_needed_s}]`,
   peak/centre offset vs beat grid in ms (must be <17ms = ½ frame).

### 4.4 Implementation order (when approved)

1. Validators + dry-run reporting only; presets gain fields; renders
   unchanged. Tests: valid/invalid/absent/bool/unknown-key/mode-gate.
2. Shake in `segment_filter()` (needs slot index + t0 → signature change;
   merge with `push_in` crop). Tests: expression string snapshot.
3. Velocity: per-slot `source_needed` plumbing through `pick_clips()` and
   input `-t`; `setpts` generation as a pure function
   `velocity_setpts(L, centre, slow, floor, fast) -> (expr, source_needed)`
   unit-tested against §2.2 table. This is the risky step — do it last,
   alone.
4. `taste_check.py` gates: hero counts, shake/velocity beat offsets,
   floor freeze check (duplicated-frame run in floor ≤3).

---

## 5. Taste limits (consolidated)

- Shake: amp ≤16px@1080, decay 5–8, visible ≤13f, drops only, ≤3/reel,
  min gap 4 beats, direction = clip/impact motion, face readable at peak
  frame. Lyrics: amp ≤8, once at climax. Voice/sad: none.
- Velocity: heroes ≤3, slow 0.35–0.6 (0.25 floor w/ 60fps), fast ≤1.6
  default (2.0 max, short), floor ≤40% of slot, one curve family copied
  to every hero, slow centre on beat, never on dialogue, never shake the
  floor, plain cuts between heroes.
- Both: motivated or removed. If the frame sheet hides the character or
  the muted watch reads as technique instead of reveal, intensity is too
  high whatever the numbers say (EFFECTS global limits).

---

## 6. Tested prototypes (synthetic lavfi, /tmp, deleted after)

ffmpeg 8.1.2. Static/moving white box on black so displacement and speed
are measurable from frame centroids (PIL), not eyeballed.

1. **Shake** — 1080×1920@30, 1.0s, beat t0=0.100s, Ax=6 Ay=13 decay=6
   fx=12.5 fy=10.5, overscan 1124×1996, `format=yuv444p` before crop,
   gate 0.45s. → **30 frames, 1.000s.** Pre-beat frames exactly 0
   displacement; beat frame content displacement (−6,−13)px vs expected
   (−6.2,−13.5); decay tracked expectation within 0.5px every frame
   (f4: +4/+6, f6: 0/−7, f9: +2/−3, f13: 0/+2); exactly 0 from f17
   (gate). First run without yuv444 quantised to even px (2px steps) —
   hence §1.1's format rule.
2. **Velocity** — 540×960@30, box moving 400px/s in source, §2.2
   expression, L=0.8. → **24 frames, 0.800s exactly.** Centroid-inferred
   source time tracked the inverse mapping within +0.045s worst case
   (≈1.4 source frames: fps-resample rounding + source-frame quantisation;
   systematic, not drift — error does not grow across the slot). Floor
   step ≈5px/frame vs rush ≈20px/frame, ratio 0.26 vs design
   0.45/1.6=0.28. Slow floor visibly slower, exit re-accelerates, total
   duration invariant as designed.

Not tested: real anime clips (taste/judder judgement needs the frame
sheet on real footage), 7-segment brake smoothing, `minterpolate` floor,
push_in+shake merged crop, xfade-boundary shake. Synthetic tests prove
the math and syntax, not the look.

## 7. Open decisions (for parent/user before engine work)

1. Hero selection policy §2.3 (longest slots after holds) vs explicit
   slot indices in preset — deterministic auto is proposed.
2. Shake angle: fixed per preset (proposed) vs per-clip motion estimate
   (needs motion analysis; not now).
3. Whether `capcut-beat-sync-shake` / `capcut-velocity-ramp` presets get
   the new fields first, or new preset names keep old behaviour available.

---

## 8. CapCut speed-curve presets — categories mapped to `velocity` (B16-B)

Style-only paraphrase, 2026-12-16. Public tutorials consistently name six
Curve presets — **Montage, Hero, Bullet, Jump Cut, Flash In, Flash Out** —
plus **Custom/Customized**, and warn names/layout vary by version and
platform. No preset points, assets, or templates were copied; exact
proprietary point values are not claimed below. What transfers is the
*shape taxonomy*: dip count, dip width/depth, symmetry, and whether the
speed change is smooth or stepped. Choose by shape, never by name.

### 8.1 The one workflow inversion

In CapCut, applying a curve changes the clip's duration, so tutorials say
curve first, beat-sync after. Our engine must do the opposite (§0.1, §2.2):
the output slot and beat grid are fixed first, then the curve is
*integrated* to learn how much source it consumes:

```
source_needed = ∫ speed(t) dt   over the output slot
```

A CapCut curve graph is speed-vs-time. ffmpeg `setpts` is the inverse map
(source time → output time, slope `1/speed`). Emitting the speed graph
directly as a `setpts` expression is the classic bug: it produces the
reciprocal ramp (slow where you wanted fast) and the wrong duration.
Convert by integrating, then inverting (§8.4).

### 8.2 Preset categories → `velocity` field (§4.1)

Values are ours, clamped to §5 taste caps — CapCut's reported custom range
(~0.1×–10×) is far outside them and is never imported raw.

| Preset | Category / shape (paraphrased) | Anime-reel use | Mapped `velocity` | Expressible today? |
|---|---|---|---|---|
| **Hero** | Single central dip: fast in, long slow middle, fast out | Reveal, turn, hair flip, held eye-flare | `slow 0.45, floor 0.25, fast 1.6` (§2.1 defaults) | **Yes** — this is the §2 shape |
| **Bullet** | Single narrow, deep dip: near-freeze at centre, fast both sides | Impact frame, sword pass, punch contact | `slow 0.35, floor 0.10–0.15, fast 1.6` (`slow 0.25` only w/ 60fps source, §2.4) | **Yes** — narrower/deeper Hero |
| **Montage** | Multi-dip: fast/slow alternation repeated across the clip | Multi-action sequence, combo hits | `slow 0.50, floor 0.12/dip, fast 1.5, dips 2–3, min_slot_beats 4` | **No** — needs `dips`; one dip per slot today |
| **Jump Cut** | Stepped: mostly fast, abrupt speed jumps, little easing | Choppy energetic passages | `slow 0.80, floor 0.20, fast 1.8, transition "step"` | **Partly** — §2 is already stepped, but reads as glitch if overused; prefer real cuts |
| **Flash In** | One-sided: burst of speed at entry, settles to normal/slow | Arrival into a reveal; settle point lands on beat | `shape "flash_in", fast 1.8 → end_speed 1.0` | **No** — asymmetric; needs `shape` + `end_speed` (validation caps `slow ≤0.8`) |
| **Flash Out** | One-sided mirror: normal/slow, rush out at exit | Whip exit into next clip | `shape "flash_out", start_speed 1.0 → fast 1.8` | **No** — same extension, mirrored |
| **Custom** | Arbitrary user points (x = when, y = speed) | Exact beat-placed dips | `shape "custom", points [[u, speed], …]`, u∈[0,1] of slot | **No** — needs `points` + integrator (§8.4) |

Taxonomy rule: every preset is one cell of
`dips (0/1/multi) × symmetry (symmetric/one-sided) × transition (smooth/step)`.
Hero/Bullet differ only in floor width and depth — one family, two
intensities; do not mix both in one reel (§5: one curve family per reel).

### 8.3 Lessons that survive translation

1. **Low point on the action peak, peak on the beat.** Tutorials place the
   slowest point on the peak action; §2.3 adds the missing half — that peak
   is then anchored to an internal beat frame, not the clip centre by
   default. For Flash In/Out the anchor moves: the *settle* point (In) or
   *launch* point (Out) sits on the beat, since there is no dip centre.
2. **Montage is a slot pattern, not a hero.** Repeated dips inside one long
   slot fight the heroes-only rule (§0.3): each dip centre wants its own
   beat, so a Montage slot needs ≥4 beats and counts as the reel's one
   velocity treatment, not as 2–3 heroes. On short phonk slots, plain
   beat cuts already give this rhythm for free — Montage is for one
   continuous action that must not be cut.
3. **Depth is limited by source fps, not by the slider.** Bullet-style
   near-freeze (0.1×) from 30fps anime is a slideshow of duplicated frames;
   §2.4 floor `slow ≥0.35` stands. Smooth-slow-mo/interpolation is the
   CapCut answer; ours stays opt-in, floor-segment only, never silent.
4. **Easing width is the taste knob.** Same slow/fast values feel violent
   with a narrow brake and dreamy with a wide one. Brake width (§2.1:
   18.75% of slot, cap 0.30s) matters more than another 0.1× of depth.
5. **Stepped ≠ broken, smooth ≠ better.** Jump Cut's abruptness is a style
   for choppy passages; on a hero reveal it reads as a rendering glitch.
   Transition type is a per-preset choice, reported in dry-run.
6. **Curve before captions/grade, after clip choice.** Speed changes which
   source frames exist; caption timing and frame-sheet checks must run on
   the retimed slot. Clip audio stays muted (§2.4), so pitch-preservation
   options in CapCut have no analogue here. Voice mode: still no velocity.

### 8.4 Tested curve math — Hero with smoothstep brakes

§2 uses stepped speeds. Tested whether a *smooth* Hero (the CapCut feel)
keeps the invariants. Output-first, L=0.80s, `fast 1.6, slow 0.45`,
floor 0.20s (25%), brakes 0.15s each, wings 0.15s each; brake speed
interpolates with smoothstep `S(x)=x²(3−2x)`, x∈[0,1] across the brake.

```
speed(t): 1.6 ──wing──╲ smoothstep ╲__ 0.45 floor __╱ smoothstep ╱──wing── 1.6
t:        0.00      0.15          0.30    0.40    0.50          0.65      0.80
speed:    1.60      1.60          0.45    0.45    0.45          1.60      1.60
(mid-brake t=0.225 / 0.575: speed 1.025 = (fast+slow)/2, as symmetry requires)
```

Verified numerically (2M-sample trapezoid vs analytic, inline Python):

- **Source consumed:** brake average speed is exactly `(fast+slow)/2`
  (smoothstep is symmetric, ∫S = ½), so
  `source = 2·0.15·1.6 + 2·0.15·1.025 + 0.20·0.45 = 0.8775s`,
  numeric integral `0.877500`, diff `2.2e-16`. Ratio `1.097×L`.
- **vs stepped §2.2** (`0.825s`): smooth brakes cost **+6.36% more source**
  for identical slow/fast/floor — the brake spends half its time above
  `brake_v`. `pick_clips` must use the smooth figure when
  `transition:"smooth"`, or hero slots will under-run their source.
- **Beat anchor:** cumulative source at centre t=0.40 is `0.438750s` =
  exactly half of `0.8775` (symmetry), so §2.2 step 5
  (`start = peak_t − source_needed/2`) still holds unchanged.
- **Smoothness:** speed derivative is 0 at every join (no step glitch);
  max |dspeed/dt| = `1.5·(fast−slow)/brake = 11.5/s`, i.e. ≤0.383× speed
  change per frame at 30fps — fast, but continuous.
- **Monotonic:** min speed 0.45 > 0, source map strictly increasing;
  duration invariant by construction.

Implementation consequence: the brake integral is cubic in t, so its
inverse (what `setpts` needs) has no tidy closed form. Generate the
inverse numerically — cumulative-source lookup at output frame boundaries,
piecewise-linear between them — or approximate with the 7-segment stepped
brake (§2.1 v2 note). Do not hand-derive a `setpts` polynomial.

### 8.5 Schema extension proposal (future — NOT applied)

```jsonc
"velocity": { "slow": 0.45, "floor": 0.25, "fast": 1.6,   // §4.1, unchanged
              "shape": "hero",        // hero|bullet|montage|jump_cut|flash_in|flash_out|custom
              "transition": "step",   // step (legacy §2) | smooth (§8.4)
              "dips": 1,              // montage only, 2..3
              "end_speed": 1.0,       // flash_in only; start_speed for flash_out
              "points": [[0,1.6],[0.5,0.45],[1,1.6]] }  // custom only
```

Defaults (`shape:"hero", transition:"step", dips:1`) reproduce §2 exactly.
Validation additions: shape/transition enums; `dips>1` requires
`shape:"montage"` and `min_slot_beats≥4`; flash shapes require their
endpoint speed 0.8–1.2 and forbid `floor`; custom points strictly
increasing u, speeds within §5 caps, at least one point anchored to a beat
fraction; unknown keys still rejected (§4.2). All §5 taste caps and mode
gates apply to every shape — a preset name never overrides them.
