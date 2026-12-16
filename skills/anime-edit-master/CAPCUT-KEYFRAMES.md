# CAPCUT-KEYFRAMES — keyframes, graph editor, velocity curves (style lessons only)

CapCut C research, 2026-12-16. Paraphrased style/mechanics lessons for anime
reels. **No CapCut assets, templates, fonts, music, or preset files copied.**
Speed-point numbers below are our own approximations by feel, not extracted
preset data. Nothing paid, nothing installed. Companions: `BEAT-SYNC.md`
(measured beat, transition CENTRE on beat), `CAPTIONS.md` (ASS styles),
`TASTE.md` (curve choice is taste, not just correctness).

## 0. The two graphs — never confuse them

| Graph | Y axis | What a shape means | ffmpeg analogue |
|---|---|---|---|
| **Keyframe / value graph** (position, scale, rotation, opacity, mask) | property value | **slope = velocity** of that property. Flat = hold, steep = fast move | `zoompan` / `crop` / `scale eval=frame` / overlay `x,y` expression in `on` or `t` |
| **Speed / velocity graph** (Speed → Curve) | playback speed × | **height = speed**. High point = fast, low point = slow | time remap: `setpts` mapping (slope = 1/speed), or split-at-beats + per-segment `setpts=PTS/speed` + concat |

CapCut defaults to **linear interpolation** between keyframes: constant speed,
instant start, abrupt stop — the main reason keyframed motion looks robotic /
slideshow-like. The fix is easing in the curves/graph panel (desktop:
right-click clip → Show Keyframe Animation, Alt/Option+K, then Graphs;
mobile: graph icon beside the keyframe diamond). Preset names/availability
vary by version/platform. If a build hides easing for a property, fake it:
add a third keyframe near the end with a value very close to final, so the
last stretch crawls (ease-out by hand).

**Anchor point first.** Scale/rotation pivot around the anchor (default:
centre). Set it before any keyframe; moving it afterwards recalculates every
keyframe and the layer jumps. Text pop = anchor centre; text slam from
baseline = anchor bottom-centre; character swing/tilt = anchor at feet/neck,
never centre, or it orbits like a door.

## 1. Curve library (value-graph easing)

Notation used in every expression below:

```
u = clamp((t - t0) / D, 0, 1)        # normalised progress, D = duration s
value = A + (B - A) * f(u)            # A start value, B end value
```

In ffmpeg expressions `u` is built with registers so it is computed once:
`st(0,min(max((on-F0)/NF,0),1))` then `ld(0)` (zoompan, `on` = output
frame, `NF = D*fps`), or `st(0,min(max((t-T0)/D,0),1))` in filters that
expose `t`. Commas inside `if()/min()/pow()` must be escaped `\,` in a
`-vf` filtergraph string. ASCII sparkline = `f(u)` from u=0→1 (value), and
velocity shape in words.

| # | Curve | f(u) shape | Velocity | ffmpeg `f(u)` (u = `ld(0)`) | Duration @30fps | Use / avoid |
|---|---|---|---|---|---|---|
| 1 | **Linear** | `▁▂▄▅▆▇█` straight | constant, instant start/stop | `ld(0)` | any | USE: continuous drift with no on-screen start/end (slow background pan whole clip), mask following a moving subject, mechanical/robot moves. AVOID: anything that arrives or leaves — reads PowerPoint. |
| 2 | **Ease-in** (quad/cubic) | `▁▁▁▂▄▆█` flat then steep | slow → fast | quad `pow(ld(0),2)` · cubic `pow(ld(0),3)` | 6–15f exit, 10–20f zoom build | USE: element exits frame, whip/push-in that hands off to a cut, zoom accelerating into a beat. AVOID: arrivals (slams into place at max speed). |
| 3 | **Ease-out** (quad/cubic/quart) | `▁▄▆▇███` steep then flat | fast → gentle settle | quad `1-pow(1-ld(0),2)` · cubic `1-pow(1-ld(0),3)` · quart `1-pow(1-ld(0),4)` | 5–10f pop/punch, 12–24f pan settle | USE: default arrival — text slide-in, punch zoom landing on face/eyes, pan settling into focus. Cubic = anime standard; quart = harder hit, longer tail. AVOID: exits (starts at max speed from rest = pop). |
| 4 | **Ease-in-out / smoothstep** | `▁▁▂▄▆▇█` S-curve | slow–fast–slow, peak mid | smoothstep `ld(0)*ld(0)*(3-2*ld(0))` · smootherstep `pow(ld(0),3)*(ld(0)*(ld(0)*6-15)+10)` | 15–30f (0.5–1s) moves | USE: safest default for a move that starts AND ends on screen; slow push-in 100→108%, reveal pull-out, overlay reposition. AVOID: beat hits (peak velocity mid-move, not on the beat — the hit feels late/soft). |
| 5 | **Expo-out (snap)** | `▁▆█████` near-vertical then dead flat | explosive, instant settle | `1-pow(2,-10*ld(0))` (clamp u; ≈0.999 at u=1) | 4–8f | USE: impact frame zoom, eye-flare scale, SFX-hit graphic, jump-scare punch. AVOID: readable text (arrives before eye tracks), repeated every beat (fatigue). |
| 6 | **Expo-in (whip)** | `▁▁▁▁▁▂█` dead then vertical | still → violent | `pow(2,10*(ld(0)-1))` | 5–10f into cut | USE: whip-pan/zoom INTO a transition whose centre is on the beat; charge-up before release. AVOID: standalone (ends at max velocity with nowhere to go). |
| 7 | **Back-out (overshoot)** | `▁▄▆█▇██` passes B, comes back | fast, overshoot ~10% of Δ at u≈0.7, settle | `1+2.70158*pow(ld(0)-1,3)+1.70158*pow(ld(0)-1,2)` · gentle: `1+2*pow(ld(0)-1,3)+1*pow(ld(0)-1,2)` (~5% overshoot) | 8–14f text, 10–16f character | USE: caption pop, sticker/logo land, chibi bounce-in. Scale 60→100% overshoots to ~104–110% then settles 100%. AVOID: serious/cold scenes, full-frame video zoom (edges breathe), >1 overshoot per beat. |
| 8 | **Elastic-out** | `▁▆█▅▇▆█` decaying oscillation | spring wobble | `1+pow(2,-8*ld(0))*sin((ld(0)*8-0.75)*2.094)` | 15–25f | USE: comedy/mass entry, jelly text, playful overlay. AVOID: phonk/cold/sad modes entirely; scale on real footage (rubber face). |
| 9 | **Bounce (approx)** | `▁█▂▆▃▇█` hops shrinking | gravity hops | approx for Y-offset only: `1-pow(1-ld(0),2)*abs(cos(ld(0)*7.85))` — or segment 3 ease-out/ease-in hops by hand for accuracy | 12–20f | USE: dropped object/text landing, manga SFX word. AVOID: scale (use back-out), anything dramatic. CapCut lists Bounce among graph presets; treat as comedy-only here. |
| 10 | **Hold / step** | `▁▁▁▁▁▁█` nothing, then jump | zero, then infinite | `if(lt(ld(0),1),0,1)` | 1f jump | USE: jump-cut speed steps, manga panel snap, flash-frame swap, punch-in hiding a cut (110–120% instant). AVOID: pretending it is motion — it is a cut, place it ON the beat. |
| 11 | **Anticipation + release** (2-segment) | `▂▁▂▆█` small reverse, then go | dip back, then ease-out | segment 1 (u 0–0.25): `A-(B-A)*0.06*ease-out(u/0.25)`; segment 2: back-out/ease-out to B. Implement as two keyframe spans or nested `if()` | total 10–18f | USE: character dash start, sword swing, text that "loads" before pop. AVOID: if the dip crosses the beat — release, not dip, lands on beat. |
| 12 | **Drift + settle** (fake ease, 3 keys) | `▁▂▄▅▆▇█` mostly linear, soft end | near-constant, gentle stop | keys at (0, A), (0.8D, A+0.92Δ), (D, B), linear between | 1–3s | USE: builds without graph panel; slow Ken-Burns push that must not visibly stop. AVOID: short moves (the kink at 0.8D shows). |

**Handle craft (custom Bezier):** dragging a keyframe's graph handles
horizontally stretches that side's ramp — long flat handle = long cinematic
deceleration; short handle = tight/snappy. Keep handles matched across
Position-X, Position-Y and Scale of the same move, or the path bends and the
zoom pulses. One property, one curve, one intention per move.

### Zoom / pan expression templates (tested form, §6)

```bash
# Ease-out cubic punch zoom 1.00 -> 1.25 over 18f (0.6s @30), then hold.
# Upscale 2x BEFORE zoompan: it truncates crop window to whole source
# pixels, so slow zooms jitter unless rounding is sub-output-pixel.
scale=2160:3840,zoompan=z='st(0\,min(on/18\,1));1+0.25*(1-pow(1-ld(0)\,3))'\
:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p
```

- `d=1` for video input (one output frame per input frame); `d=NF` only for
  a still. Seed zoom-out on `on` (`if(lte(on,1),1.5,...)`), never on
  `zoom<=1.0`, or it re-triggers and bounces when it lands.
- Pan at fixed zoom: `x='(iw-iw/zoom)*f(u)'` with the same `f` — ease-out pan
  arrives, ease-in pan departs, smoothstep pan travels.
- Alternative without zoompan jitter: `scale=w='1080*(1+0.25*f)':h='1920*(1+0.25*f)':eval=frame,crop=1080:1920`
  (exprs see `t`/`n`; even dimensions required — round to `2*trunc(.../2)`).
  Heavier per frame; prefer zoompan-on-upscale for long clips.
- Overlays/text go AFTER the motion filters, never before.

## 2. Keyframe rules (start/end values, overshoot, settle)

1. **Two keys minimum, three for craft:** start key, (overshoot/anticipation
   key), settle key. Then a **hold key** — duplicate the settle value at the
   end of the shot so nothing drifts after landing.
2. **Start/end value shelf (anime reel, 1080×1920):**
   - Slow push (tension): scale 100→105–110% over 3–6s, smoothstep/linear-drift.
   - Punch zoom (beat hit): 100→118–130% over 5–10f, ease-out cubic/quart,
     land exactly on beat frame; or 130→100% reveal pull-out 10–20f.
   - Static punch-in (hide cut / stress line): instant 110–120%, hold/step.
   - Slide-in overlay/text: from ±8–15% of frame width off-position (not
     fully off-screen unless entering), ease-out; exit ease-in, faster than
     entry (exit ≈ 60% of entry duration).
   - Rotation accent: 0→∓2–4° with scale punch (Dutch tilt energy); >6° =
     comedy/chaos only. Return to 0° on settle or cut on the tilt.
   - Opacity reveal: 0→100% over 8–15f ease-out; fades >0.5s feel sluggish
     in reels. Flash frame: white/black overlay 100→0% in 2–4f expo-out.
3. **Overshoot budget:** text/graphic scale overshoot 4–10% of final size;
   position overshoot 1–3% of frame width past rest, then back. Full-frame
   video: NO overshoot (edges/face breathe) — ease-out only.
4. **Settle time:** after landing, hold ≥6–10f before next move/cut so the
   eye registers; text needs its full read time at rest (CAPTIONS gate),
   animation time does not count as read time.
5. **Sync across properties:** scale + position + rotation of one move share
   start frame, duration, and curve family. Opacity may lead by 1–2f.
6. **Beat placement:** the LANDING frame (settle / max scale / slow point)
   is the beat frame, per BEAT-SYNC centre-on-beat law — start the move
   `duration` frames BEFORE the beat, not on it. Report offset in ms.
7. **Anchor before keys** (§0); snapping on so keys sit on frame/beat edges,
   not fractional frames.

## 3. Velocity speed curves → BEAT-SYNC recipes

Core law (velocity edition): **fast between beats, slow point CENTRED on the
beat/downbeat.** Start decelerating ~½ beat before the hit so minimum speed
coincides with the kick; accelerate out after. `T = 60/BPM` (150 BPM →
T=0.40s; slow window ≈0.2–0.4s; 90 BPM → T=0.67s, slow window 0.35–0.6s).
Custom curve craft: drag points up = faster, down = slower; add points where
speed must change; keep ramps between points gradual or it chops. Presets are
a starting shape — always re-place their slow points onto measured beats;
an unmoved preset almost never aligns with your track. Slow sections need
source fps headroom (60fps source, or frame interpolation / minterpolate —
expensive, optional) and motion blur on fast sections sells the ramp;
mute clip audio, music carries it. Use clips with clear motion (turn, walk,
hair/cloth flip, dash, spin); velocity on a near-static face = judder.

Speed points below: `(position in clip, speed×)` — our approximation.

| Preset | Shape (speed vs time) | Points approx | Beat mapping | Anime use / avoid |
|---|---|---|---|---|
| **Montage** | `▆▂▆▂▆▂▆` repeated fast–slow waves | (0, 2.0) (0.25, 0.5) (0.5, 2.0) (0.75, 0.5) (1, 2.0) | One wave per 2 beats; each trough centred on a beat, peaks mid-beat. Classic velocity-edit pulse. | USE: phonk montage, walk/turn cycles, repeated action. AVOID: dialogue/lyric clarity, >4 waves without a cut (hypnotic → boring). |
| **Hero (hero time)** | `▆▅▂▁▂▅▆` fast, dramatic slow centre, fast out | (0, 1.8) (0.35, 1.8) (0.5, 0.4–0.6) (0.65, 1.8) (1, 1.8) | Slow trough centred on downbeat/drop; ramp down over the beat before, up over the beat after. | USE: character reveal, eye-open, transformation, sports/action peak. AVOID: trough longer than ~1 beat at high BPM (energy dies). |
| **Bullet (bullet time)** | `▅▂▁▁▁▂▅` near-instant drop, deep flat slow middle | (0, 1.0) (0.3, 0.15–0.3) (0.7, 0.15–0.3) (1, 1.0–2.0) | Flat slow floor spans the downbeat; entry drop can itself hit a beat. | USE: jump/spin/sword arc, dramatic mid-action freeze-feel. AVOID: 24/30fps source slowed <0.3× without interpolation (slideshow judder); long floors. |
| **Jump cut** | `█▁█▁█▁` sudden speed steps, no ramps | alternating 2.5× / 0.5× steps | Step edges ON beats (it is a cut, §1 #10); choppy energetic rhythm. | USE: energetic transitions, comedy timing, beat-chop montage. AVOID: smooth/cinematic modes; steps off-beat read as errors. |
| **Flash in** | `█▆▄▂▁` very fast entry decaying to normal | (0, 3–4) (0.3, 1.0) (1, 1.0) | Entry burst starts just before beat, settles to 1× ON the beat; pair with ease-out punch zoom + 2–4f flash overlay. | USE: clip entrances, impact arrivals, transition heads. AVOID: every clip (no contrast left for the drop). |
| **Flash out** | `▁▂▄▆█` normal accelerating to very fast exit | (0, 1.0) (0.7, 1.0) (1, 3–4) | Acceleration hands off to a cut/transition whose centre is the next beat/downbeat. | USE: exits, build into drop, whip into next character. AVOID: ending the reel (viewer left at max speed — land with hero/flash-in instead). |
| **Custom (preferred)** | hand-placed points | as needed | Slow points on measured beats/downbeats, fast points between; add a point per beat only if the clip spans it. | USE: always, once presets are understood. This is the BEAT-SYNC-correct route. |

### ffmpeg speed-curve approximation

`setpts` maps input time → output time; **slope of the mapping = 1/speed**.
Piecewise-linear mapping = piecewise-constant speed with instant changes
(jump-cut feel); smooth it by using more, shorter segments (one per ½ beat)
or accept segment+concat as the practical route:

```bash
# Per-segment (robust, beat-exact): split at beat times, retime, concat.
# slow segment 0.5x -> setpts=2.0*PTS ; fast 2x -> setpts=0.5*PTS
# then fps=30, settb=AVTB on each segment before concat.

# Single-expression hero remap (tested, §6): 2.0s in -> 1.8s out
# 0-0.6s in @2x (fast) | 0.6-1.4s in @0.67x (slow trough) | 1.4-2.0s @2x
setpts='(if(lt(T\,0.6)\,T/2\,if(lt(T\,1.4)\,0.3+(T-0.6)*1.5\,1.5+(T-1.4)/2)))/TB',fps=30
```

- `T` = input timestamp seconds, `/TB` converts back to PTS units. Always
  follow with `fps=30` to resample onto the reel grid; add
  `minterpolate` only if judder is visible and render budget allows.
- To centre a trough on beat time `Tb` (output timeline): choose segment
  boundaries in OUTPUT time first (trough = Tb ± slow_window/2), then invert
  to input times via cumulative `duration_in = duration_out × speed`.
  Verify by probing output duration and checking the slow frame's timestamp
  against the beat grid; report offset ms (BEAT-SYNC gate).
- Audio: clip audio muted under music; if clip audio must stay, `atempo`
  per segment (chain for >2×), never one atempo for a curve.

## 4. Text pop curves → CAPTIONS.md styles

ASS `\t(t1,t2,accel,tags)` animates `\fscx/\fscy/\move`-style changes;
`accel<1` ≈ ease-out (fast start), `accel>1` ≈ ease-in, `1` = linear
(power-curve approximation — verify in the actual renderer). Overshoot needs
two `\t` spans: grow past 100, settle back. Word-by-word pop: stagger each
word's `\t` start by its onset (VOCAL-ONSET / lyric timing), landing frame
on the word/beat, animation starting 4–8f earlier.

| CAPTIONS mode | Curve | Keyframes (scale / Y / opacity) | Avoid |
|---|---|---|---|
| 3.1 Phonk pop | Back-out gentle, or expo-out + settle | 60→108% in 5f, 108→100% in 4f; Y +12px→0; opacity 0→100% 2f. Keyword bigger: 50→115→100%. | Elastic/bounce (kills menace); linear grow. |
| 3.2 Elegant serif lyrics | Ease-in-out / smoothstep, slow | 98→100% + opacity 0→100% over 10–15f; Y +6px→0. No overshoot. | Any pop/overshoot; scale >102%. |
| 3.3 Karaoke highlight | Linear fill, ease-out line entry | Line fades/slides ease-out 8f; sung fill `\k` linear by syllable timing (fill IS the clock). | Easing the fill (desyncs from voice). |
| 3.4 Cold voice word-pop | Ease-out cubic, restrained | 85→100% in 6f, Y +8px→0, opacity 0→100% 3f. No overshoot — cold = controlled. | Back/elastic; bounce reads comic against cold voice. |
| 3.5 Mass/festival | Back-out full / elastic-out | 40→112→100% over 10–14f, rotation ∓3°→0, Y +20px→0. Entry energy. | Slow smoothstep (no mass feel); overshoot on every word (only hero word). |
| 3.6 Sad minimal | Ease-in-out, near-still | Opacity 0→90% over 15–25f, scale 100→101% drift. Or no text. | Pop of any kind. |
| 3.7 Manga panel | Hold/step + back-out SFX word | Panel snap 1f (step); speech text ease-out 6f; SFX word 30→120→100% back-out 8f + rotation. | Smooth fades (manga is ink, not fog). |

## 5. Overlay & mask keyframes

- **Overlay move:** position/scale/opacity/rotation keys on the overlay
  layer; changing the value at a new playhead position auto-creates the next
  key. Slide character/sticker across with ease-in-out for travel, ease-out
  for arrival; match curve family across X/Y/scale (§2.5).
- **Mask wipe reveal:** linear/horizontal mask on the top layer, keyframe
  mask position from hidden → revealed. Ease-out edge = text uncovered
  fast then gently (readable sooner); ease-in-out = travelling reveal synced
  to a moving overlay (character walks, text uncovered behind them — rotate
  a horizontal mask 90° for a vertical edge). Feather the edge 2–6% of frame
  width: hard edge = graphic/manga, feathered = cinematic blend.
- **Split-screen / clone:** overlay above base, linear/mirror mask, feather
  slightly; if the subject moves, keyframe mask position/rotation step by
  step to follow — a static mask on a moving subject slips visibly.
- **Walk-behind-text (depth sandwich):** duplicate subject clip above the
  text layer, mask/cutout isolates subject on top layer, text sits between
  background and subject. Keyframe text entry ease-out; subject layer keys
  must match base layer exactly or the sandwich ghosts.
- **Circle/iris mask:** keyframe mask scale 0→150% ease-in-out for reveal,
  ease-in for closing iris into a cut. Centre the iris on eyes/face, not
  frame centre, unless symmetrical by design.

```bash
# ffmpeg mask-wipe approx: reveal top layer left->right, ease-out edge.
# overlay x goes -W -> 0 with f(u); swap f for smoothstep for travel feel.
[0:v][1:v]overlay=x='-1080+1080*(1-pow(1-min(max((t-1.0)/0.4\,0)\,1)\,3))':y=0
# Feathered edge instead: gradient alpha via geq/alphamerge, edge position
# driven by same f(u): alpha = clamp((edge_px - X)/feather_px, 0, 1)*255.
# Diagonal wipe: edge_px = (X + 0.35*Y) threshold; iris: distance from centre.
# xfade=transition=wipeleft/smoothleft/circleopen is the quick built-in,
# but its timing curve is fixed — use overlay/geq when beat-landing matters.
```

## 6. Tested expressions (synthetic lavfi, /tmp, deleted after)

ffmpeg 8.1.2, `testsrc2` 540×960@30, 2.0s. Both rendered clean:

1. **Ease-out cubic zoompan** (§1 template, scaled to test size):
   `scale=1080:1920,zoompan=z='st(0\,min(on/18\,1));1+0.25*(1-pow(1-ld(0)\,3))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=540x960:fps=30`
   → 60 frames, 2.000s. Zoom 1.00→1.25 over 18f then holds; no reset/bounce.
2. **Hero speed remap** (§3): piecewise `setpts` mapping above
   → 54 frames, 1.800s exactly (0.3 fast + 1.2 slow + 0.3 fast), as designed.

Not tested: elastic/bounce/back expressions (same `st/ld/pow` mechanics as
#1, low risk), geq feathered mask (syntax sketched, verify on first real
use), ASS `\t` accel direction (verify in renderer per §4).

## Sources (paraphrased; URLs verbatim)

- https://editlogic.io/capcut-keyframe-mechanics-the-beginners-smooth-motion-guide/
- https://videowizardtools.com/keyframes-in-capcut/
- https://queststudio.io/blog/use-capcut-keyframe-graphs-desktop-easing
- https://www.scientificdev.net/courses/capcut-from-basics-to-professional/keyframes-and-motion-basics/
- https://capcutmoda.com/blogs/how-to-make-smooth-keyframes-in-capcut-pc/
- https://editatease.com/blogs/how-to-do-velocity-edit-in-capcut
- https://www.capcut.com/resource/how-to-use-capcut
- https://shotkit.com/velocity-capcut/
- https://ccapcutapk.com/capcut-velocity-edit/
- https://nerdschalk.com/how-to-do-the-velocity-trend-using-capcut/
- https://editlogic.io/creative-video-masking-split-screen-overlays-in-capcut-desktop/
- https://www.ffmpeg-micro.com/blog/ffmpeg-zoompan-filter-ken-burns-zoom-and-pan-without-the-jitter

## 7. Animation presets: In / Out / Combo (B15-B, 2026-12-16)

Style/mechanics lessons only, paraphrased; no CapCut presets/assets copied.
Preset names and availability vary by version, platform, and layer type.

**Naming trap:** clip / photo / sticker layers commonly show **In, Out,
Combo**; text layers commonly show **In, Out, Loop** (some builds also list
Combo for text). They are the same three jobs:

| Slot | Job | Timeline span | Our mapping |
|---|---|---|---|
| **In** | entrance: not-on-screen → rest state | first `D_in` of the layer | ease-out family (§1 #3/#5/#7); landing frame = beat/word onset |
| **Out** | exit: rest state → gone | last `D_out` of the layer | ease-in family (§1 #2/#6), usually `D_out ≈ 0.6 × D_in`; departure hands off to cut/next beat |
| **Combo / Loop** | motion across the whole layer: entry+exit combined, or a repeating hold-state effect (pulse, swing, wiggle) | whole layer, or scheduled repeats inside the hold | periodic/scheduled expression (`sin`, repeated `\t` spans); never a second entrance |

**Duration slider is the taste control.** The same preset at ~0.2s reads as a
viral-edit hit, at ~0.8s as a wedding/cinematic move. Reel defaults: pop/zoom
In 0.15–0.30s (5–9f @30), slide/rise 0.20–0.35s, fade/blur 0.3–0.6s (sad/
elegant only), Out 0.10–0.25s. Budget law: `D_in + readable hold + D_out ≤
layer duration` — if In and Out collide, lengthen the layer or shorten the
presets; animation time never counts as read time (§2.4). Stacking In+Combo+
Out on one layer is allowed in CapCut and in our mapping, but only ONE of
them may be the hero move; the others stay subtle or the eye has no rest
state to read. Combo/loop motion on text must stop or shrink during the
readable hold for lyric/cold modes (§4); it earns its place on stickers,
manga SFX words, badges, and photo layers.

### 7.1 In (entrance) categories → ffmpeg / ASS

ASS reminder: `\t(t1,t2,accel,tags)` times are **milliseconds from line
start**; progress follows `y = x^accel`, so `accel<1` = fast start / slow
settle (ease-out-like), `accel>1` = slow start / fast end (ease-in-like),
`1` = linear. `\move` is linear only — an eased slide needs segmented
`\move`/events in ASS, or an ffmpeg overlay expression with `f(u)` (§1).

| In category | Feel / anime use | ffmpeg (clip/overlay) | ASS (text) |
|---|---|---|---|
| **Fade / dissolve** | soft, cinematic; sad/elegant lyrics, memory | `fade=t=in:st=T0:d=0.3:alpha=1` on overlay, or opacity `f(u)` ease-out | `\fad(250,0)` or `\fade(255,0,0,0,250,0,0)`; 8–15f |
| **Slide / rise** (from L/R/bottom) | clean arrival; lower-third, name card, list beat | overlay `x/y = rest + offset*(1-f_easeout(u))`, offset 8–15% frame | `\move(x,y+24,x,y,0,250)` linear, or 2–3 segmented moves approximating ease-out; pair with `\fad(120,0)` |
| **Zoom / scale-up** | hook, title slam, reveal | `zoompan`/`scale eval=frame` 0.85→1.00 ease-out cubic (§1 template), land on beat | `\fscx70\fscy70\t(0,200,0.5,\fscx100\fscy100)` |
| **Pop / bounce-in** | punchline, hero word, sticker, chibi | scale back-out (§1 #7) on overlay; small→overshoot→rest 3-key pattern | two `\t` spans: 55→110% then 110→100% (tested §7.4); bounce = add a Y hop segment, comedy only |
| **Spin / flip / fold-in** | chaos, meme, manga panel turn | `rotate=a='(1-f(u))*0.26'` (−15°→0, 5f) with transparent fill; true 3D flip needs perspective/`rotate`+scale-x squash fake | `\frz-12\t(0,167,0.5,\frz0)`; flip fake: `\fscx0→100` fast (squash), `\frx/\fry` where renderer supports |
| **Wipe** (L→R reveal) | clean info text, mask reveal behind character | overlay x ease-out (§5 mask-wipe) or `xfade=wipeleft` (fixed curve) | animate `\clip(0,0,0,H)` → `\clip(0,0,W,H)` inside `\t` (clip is `\t`-animatable); feather needs ffmpeg geq, ASS clip is hard-edged |
| **Blur-in** | dream, memory, focus pull | `gblur` with sigma driven down over In (verify per-build timeline support), or pre-blurred copy crossfaded | `\blur8\t(0,300,0.7,\blur0)` + fade; keep ≤0.4s or text reads as broken |
| **Typewriter** | tension, terminal, confession line | per-character drawtext events (heavy) — prefer ASS | split into per-char/word events with staggered starts, or `\k` karaoke timing if fill-reveal is acceptable; land last char before read hold |
| **Glitch / shake reveal** | gaming, villain, system-error beat | RGB split (`rgbashift`) + x/y jitter decaying over 4–8f, then clean hold | `\frz` jitter via short `\t` spans + colour flash `\1c`; 2–3 hits max, then still — glitch during hold kills readability |

### 7.2 Out (exit) categories → ffmpeg / ASS

Mirror of In, but **faster and ease-in**: the element should leave like it is
being pulled away, not arrive in reverse. Start Out so its END (gone frame)
sits on the cut/next beat; a lingering half-transparent tail across a cut
reads as a rendering error.

| Out category | Feel / use | Mapping |
|---|---|---|
| **Fade out** | default safe exit, sad/elegant | ASS `\fad(0,180)`; ffmpeg `fade=t=out:alpha=1`. 4–8f reels, longer only sad mode |
| **Slide / sink out** | clean hand-off to next line | offset grows with ease-in `f(u)=u²/u³`; ASS segmented `\move` accelerating, or overlay expression |
| **Zoom / shrink out** | pop-chain exit, sticker gone | ASS `\t(D-167,D,2,\fscx70\fscy70)` + fade (tested §7.4); ffmpeg scale ease-in |
| **Pop / bounce out** | comedy, mass/festival | anticipation squash (100→92% Y, 3f) then scale→0 ease-in; never cold/phonk |
| **Spin / flip out** | meme exit, panel turn | rotation 0→+12–20° ease-in + shrink; cut on the tilt if it would settle visibly |
| **Wipe / dissolve / blur out** | memory, dream, scene melt | reverse of §7.1 wipe/blur; blur-out + fade = safest "vanish" for serious modes |
| **Glitch out** | villain/system cut | 3–5f RGB split + jitter increasing, hard cut to next clip on beat; no fade tail |

### 7.3 Combo / Loop categories → ffmpeg / ASS

Combo runs across the layer, so its period must be chosen against the beat
grid, not the preset default: period = 1 beat (pulse on kick), 2 beats
(swing), or a whole bar (slow drift). Amplitude budget: text ≤4% scale /
≤3° rotation / ≤6px travel; stickers/photos may double that. If the combo
is still moving at full amplitude when the Out starts, ramp amplitude down
over the last beat or the exit looks like a second animation fighting it.

| Combo category | Motion | ffmpeg / ASS mapping |
|---|---|---|
| **Pendulum / swing** | rotation oscillates around anchor (top-centre for hanging, feet for character) | ffmpeg `rotate=a='0.05*sin(2*PI*(t-T0)/Tbeat)'`; ASS repeated `\t` spans `\frz3→-3→3` per period (no native loop — schedule spans, or split events) |
| **Pulse / heartbeat** | scale throb 100→104→100 per beat | ASS two `\t` spans per beat (tested once in §7.4); ffmpeg scale `1+0.04*max(0,sin(...))` shaped to hit max ON beat |
| **Wiggle / shake** | small x/y jitter, chaotic energy | ffmpeg overlay `x='X+3*sin(37*t)'`-style incommensurate sines, amplitude envelope decaying after hit; ASS: avoid for text (unreadable), use `\frz` micro-jitter only for SFX words |
| **Wave** | per-character Y undulation | ASS only realistically: split chars, stagger `\move` Y by 1–2f per char; playful/kid/mass only |
| **Slow zoom drift / slip-slide** | whole-clip push or pan (photo layers, still panels) | §1 drift+settle / smoothstep zoompan 100→108% over layer; this is Combo's best use on stills |
| **Spin / rotate loop** | badge, stamp, loading motif | ffmpeg `rotate` linear angle in `t`; ASS `\t(0,D,1,\frz360)`; linear is correct here (continuous, no arrival) |
| **Flicker / neon** | opacity/glow blinking | ASS `\t` alpha spans or `\blur` pulse on hero word; 2–4 flickers then steady — constant flicker = broken sign, use only if that is the joke |
| **Flip (3D-ish)** | flat layer turns in space | fake with scale-x squash + slight `\frz`; true perspective flip = ffmpeg `perspective` with animated corners (expensive, verify first use) |

### 7.4 Tested pop chain (In pop + combo pulse + Out shrink/fade)

Synthetic lavfi, ffmpeg 8.1.2, 540×960@30, 1.6s, word `POP`, /tmp, deleted
after. One ASS line carries all three slots — In: 55→110% overshoot in
167ms (5f, accel 0.5) then settle 110→100% by 300ms; Combo: one subtle
pulse 100→104→100% at 600–867ms; Out: shrink 100→70% ease-in (accel 2)
1333–1500ms. Opacity handled separately by `\fade` (255→0 in 100ms,
0→255 over 1333–1500ms) — cleaner than chaining `\alpha` inside the scale
`\t` spans.

```ass
Dialogue: 0,0:00:00.00,0:00:01.50,Pop,,0,0,0,,{\an5\pos(270,480)\fade(255,0,255,0,100,1333,1500)\fscx55\fscy55\t(0,167,0.5,\fscx110\fscy110)\t(167,300,0.7,\fscx100\fscy100)\t(600,733,1,\fscx104\fscy104)\t(733,867,1,\fscx100\fscy100)\t(1333,1500,2,\fscx70\fscy70)}POP
```

Measured white-pixel bbox width per sampled frame: t=0 invisible →
0.083s 130px (mid-pop, already readable) → 0.167s 142px (overshoot peak) →
0.300s 134px (settled rest) → 0.500s 134px (still hold) → 0.667s 138px
(combo pulse) → 1.000s 134px (back to rest) → 1.333s 134px → 1.417s max
luminance 135 (mid fade-out, shrinking) → gone by line end. 48 frames,
1.600s exactly. Sequential `\t` spans chain correctly in libass (each span
starts from the previous span's end value). Lesson: accel 0.5 already puts
most of the growth in the first 2–3 frames — for a softer pop use accel
0.7 or a longer span, not a smaller overshoot. For word-by-word captions,
offset every `\t`/`\fade` time by the word onset; the overshoot peak, not
the span start, lands on the beat.

### 7.5 Sources for §7 (paraphrased; URLs verbatim)

- https://aitechbites.com/blog/capcut-text-animation-masterclass
- https://editatease.com/blogs/capcut-text-animation
- https://captyflow.com/articles/capcut-keyframe-animation/
- https://www.technobezz.com/how-to-add-animations-in-capcut
- https://www.techbloat.com/how-to-make-pictures-move-in-capcut-full-guide.html
- https://autoae.online/blog/how-to-do-text-animation-in-capcut-pc
- https://drpleaserespect.github.io/aegisub-documentation-backup/ASS_Tags.html
- https://hikarisub.org/en/docs/reference/ass-tags

## 8. Graph-reading lessons (B26-B, 2026-12-16)

Style/mechanics lessons only, paraphrased; no CapCut presets/assets copied.
Extends §0–§7 — where this repeats a law, it adds the diagnostic, not a
second copy of the recipe.

### 8.1 The segment is the unit, not the diamond

- Easing lives on the **segment between two keys on the same property**.
  One key = nothing to curve; tapping/selecting a diamond edits a value,
  selecting the stretch between diamonds edits how you travel. If the
  graph option is missing, check in order: (1) fewer than two keys on that
  property, (2) playhead/selection not between them, (3) wrong property
  lane (Scale keys do not ease Position), (4) you are in Speed→Curve
  (playback speed, §3) when you meant transform easing, or vice versa.
- **Ease last.** Trim, retime, and place beat frames first; shape curves
  after. Trimming a clip edge can drop or re-linearise the curve touching
  that edge in some builds, so a curve shaped before the final trim may
  silently revert to linear — re-open the graph after any trim and verify
  the shape survived before exporting.
- Platform split to expect, not fight: desktop builds tend to expose a
  fuller graph with draggable handles; mobile builds tend to expose
  per-segment preset eases. Same laws either way — on mobile, the preset
  choice plus key distance is the whole instrument, so spend effort on
  key placement (§8.3) instead of hunting for handles that are not there.
- A preset **Animation** (In/Out/Combo, §7) carries its own built-in ease
  and is not the same control as manual keyframe easing. Stacking a preset
  on a hand-keyframed property double-eases the move: the result is
  usually a slow, mushy middle. Pick one driver per property per move.

### 8.2 Reading a graph like spacing, not like a picture

Timing = how many frames the move takes. Spacing = how far it travels
each frame. The graph is spacing drawn for you:

| Graph symptom | Spacing meaning | On-screen feel | Fix |
|---|---|---|---|
| Straight diagonal | equal distance every frame | robotic, slideshow | ease the segment (§1) |
| Steep, then long flat tail | most travel in first frames | snap arrival, long settle | good for hits; shorten tail if it feels dead before the beat |
| Flat, then near-vertical at end | travel saved for last frames | charge-up / whip | only into a cut or release (§1 #6) |
| Symmetric S, peak mid-segment | slow–fast–slow | smooth travel, soft hit | travel moves only; hits need asymmetry (§8.4) |
| Curve crosses past target, returns | overshoot | weight / playfulness | budget per §2.3; remove for cold modes |
| Kink (sudden slope change mid-segment) | velocity jump | visible pop / hitch | move/delete the intermediate key causing it; smooth handles across it |
| Flat top in the middle | unintended hold | motion stalls, then restarts | delete redundant key or make the hold intentional and beat-placed |
| Segment slopes **downward** (value decreasing) | motion runs backward | reverse zoom/pan | intentional only (pull-out, rewind gag); accidental = keys in wrong value order |
| Two properties, different curve shapes | scale and position peak at different times | zoom pulses while panning, path bends | match curve family + duration across the move (§2.5) |

Minimum-keys rule: use the fewest keys that describe the move. Every
extra key is a possible kink. If deleting a key changes nothing visible,
it was noise; if deleting it changes the feel, it was craft — keep and
name its job (anticipation / overshoot / settle / hold, §2.1).

### 8.3 Key distance is a speed control before any curve

Same value change, keys closer together = faster move; farther apart =
slower. Curve choice cannot rescue wrong distance: an ease-out over 30f
still reads slow, and a graph stacked on a 2–3f gap has no frames to
shape — it reads as a jump cut whatever preset is picked. Order of
operations: (1) set start/end values, (2) set key distance from the beat
grid (landing frame on beat, §2.6), (3) shape the segment, (4) check
spacing at 25/50/75% of the segment — ease-out should be well past
halfway by the midpoint, ease-in well short of it. If the midpoint check
fails, the curve applied is not the curve you think it is.

### 8.4 Asymmetry is the anime-edit signature

A symmetric ease (equal in/out influence) is the safe default and the
boring one. Beat edits are asymmetric: **long deceleration, short
acceleration** for arrivals (violent launch, gentle lock — most of the
segment spent settling), and the mirror for exits. In handle terms:
pull the landing-side handle long and flat, keep the launch-side handle
short. In `f(u)` terms (§1) that is exactly cubic/quart ease-out rather
than smoothstep. CSS-style cubic-bezier equivalents for reference when
translating from web/motion specs (our mapping, approximate):
arrive `cubic-bezier(0.16,1,0.3,1)` ≈ expo/quart-out; depart
`cubic-bezier(0.7,0,0.84,0)` ≈ cubic-in; travel
`cubic-bezier(0.65,0,0.35,1)` ≈ smootherstep; playful overshoot
`cubic-bezier(0.34,1.56,0.64,1)` ≈ gentle back-out (second control
point above 1.0 is what creates the overshoot).

### 8.5 Overlap: parts should not all land on one frame

Follow-through in graph terms: secondary elements (caption shadow/glow,
sticker, overlay badge, rotation accent) land **1–3f after** the hero
element, with a slightly softer curve. Everything landing on the same
frame reads as one flat stamp; a 40–100ms stagger reads as mass.
Reverse for anticipation: the secondary dips/shrinks 2–4f **before** the
hero release (§1 #11), never crossing the beat — release lands on beat.
Cap total cascade: stagger × items should stay inside one beat interval
at reel BPMs, or shrink the stagger.

### 8.6 Shake as a decaying graph, not random jitter

Impact shake = oscillation with a decaying envelope: amplitude largest
on the hit frame, dead within ~8–15f. Constant-amplitude shake reads as
a broken tripod; growing shake reads as earthquake/comedy. Tested form
(synthetic lavfi, ffmpeg 8.1.2, 540×960@30, 30f/1.000s, clean):

```bash
# 8% punch zoom held, shake offset decaying exp(-6t), ~9-11Hz, x/y
# at different frequencies so the path is not a straight diagonal.
scale=1080:1920,zoompan=z='1.08'\
:x='iw/2-(iw/zoom/2)+18*exp(-6*on/30)*sin(2*PI*9*on/30)'\
:y='ih/2-(ih/zoom/2)+10*exp(-6*on/30)*cos(2*PI*11*on/30)'\
:d=1:s=540x960:fps=30,format=yuv420p
```

Amplitude shelf at 1080×1920: subtle hit 8–16px, heavy hit 20–36px,
always with headroom zoom (≥ amplitude + margin) so edges never show.
Pair with 2–4f flash overlay (§2.2) on the same frame; shake without a
visual hit marker feels like camera error. One shake per beat maximum,
and never under readable lyric text.

### 8.7 Graph QC checklist (before calling a move done)

1. Play from a short hold **before** the first key to a short hold
   **after** the last — starts/stops judged in context, not mid-move.
2. Midpoint spacing check (§8.3) matches the intended curve family.
3. Landing/settle frame = beat frame; report offset ms (BEAT-SYNC gate).
4. No kinks, no unintended flat tops, no accidental downward segments.
5. Scale/position/rotation curves matched; anchor unchanged since keys
   were set (§0).
6. Move does not cross captions or the subject's eyes at any sampled
   frame — a smooth move that covers the text still fails.
7. After any later trim/retime, re-open graph and confirm curves survived
   (§8.1). Export is not proof the graph is what you set.

### 8.8 Sources for §8 (paraphrased; URLs verbatim)

- https://www.cloudplys.top/2026/09/13/capcut-keyframe-easing-not-working-fix-the-curve-speed-ramp-2026/
- https://www.asendify.co/blog/how-to-use-graphs-in-capcut/
- https://www.videoproc.com/video-editor/how-to-use-graphs-on-capcut.htm
- https://www.capcut.com/resource/how-to-do-velocity-on-capcut
- https://semenklenov.com/journal/principles-of-animation/
- https://app.paraplex.ai/skills/motion-fundamentals
- https://www.mhmdalrosan.com/en/blog/easing-smooth-animation/

## 9. Compound / adjustment / nested workflow (B35-B, 2026-12-16)

Style/mechanics lessons only, paraphrased; no CapCut assets, templates, or
preset files copied. Names/availability vary by version and platform —
compound clips and adjustment layers are best documented on desktop;
mobile builds may offer only apply-to-all / save-preset / copy-paste-effects
equivalents. Check the current build before planning around a menu label.

### 9.1 Three containers, three different jobs — never interchangeable

| Tool | What it actually is | Scope of its effect | CapCut / other-editor names |
|---|---|---|---|
| **Compound clip** | Selected layers (video, overlay, text, audio, effects) wrapped into ONE timeline block; double-click opens a mini-timeline where the originals stay editable. It is containment, not a rendered file and not a merge/export. | Whatever is inside, for the block's duration. Effects added to the block from OUTSIDE sit on top of everything inside — including its text. | CapCut: Create compound clip (desktop, reportedly Alt/Option+G — verify per build). Premiere/DaVinci: nested sequence / compound clip. After Effects: pre-compose / precomp (same idea, different app — "pre-compose" is not a native CapCut label). |
| **Adjustment layer** | A transparent timeline item with no picture of its own; it carries colour/effect settings that process the composite of the layers BELOW it, only while it lasts. Sources stay on their own tracks, ungrouped. | Everything below it within its trimmed time range. Extend/trim it and you change coverage, not the clips. Layers ABOVE it are untouched. | CapCut desktop: Adjustment → Custom adjustment (or a dragged LUT, which creates one). Premiere/DaVinci/AE: adjustment layer/clip. |
| **Copy-paste attributes / apply-to-all / saved preset** | The same settings duplicated ONTO each destination clip. No container, no shared layer. | Each pasted clip individually, forever after — editing one copy does not update the others. Pasting can overwrite colour work already on a destination. | CapCut mobile fallback; desktop copy-paste attributes. |

Decision rule: **move/trim/retime a finished multi-layer section as a unit
→ compound. One look over a continuous time range → adjustment layer. Same
look on scattered clips that must own it individually → preset/copy-paste.**
Using a compound just to grade, or an adjustment layer just to tidy tracks,
creates the classic bugs: text unexpectedly graded (it was inside/under),
a look leaking onto footage past the intended section (layer trimmed too
long), or copies drifting apart after later tweaks.

Folklore flags: "compounding improves quality / makes export faster" —
unsupported; nesting reorganises, it does not re-render or upgrade sources.
"Undo/ungroup compound always restores everything losslessly" — treat as
version-dependent: if the outer block was trimmed, retimed, or effected,
un-grouping can shift timing/framing/audio; duplicate the project/section
first and verify entrance, exit, and sound after. "Adjustment layer only
affects the track directly beneath" vs "everything below" — sources word
this differently across apps/builds; the safe model is *the composite
below it in its range*, and the safe habit is inspecting what sits under
it (especially captions/graphics) before finalising. Shortcut and menu
labels quoted in tutorials age fast — verify, don't memorise.

### 9.2 What each is for in an anime reel

- **Grade stack (adjustment layer's home turf).** Two jobs, kept separate:
  (1) *correction* — per-clip exposure/white-balance matching so shots sit
  together (belongs on the clip or in a per-clip pre-step); (2) *creative
  grade* — the one shared colour world (contrast, saturation, HSL, curves,
  LUT at dialled-back intensity) on ONE adjustment layer spanning the reel
  or scene. Review clips at start/middle/end of its range before extending
  it. Split the layer at a genuine world-change (flashback, transformation,
  sad section) instead of stacking a second full grade over the first.
- **Effect stack (adjustment layer or compound-outside).** A shared
  treatment over a range: grain, vignette/darkening, glow, glitch hits.
  Time-boxed accents (flash, shake, RGB split) are short adjustment spans
  or overlay spans centred on the beat (§2.6, §8.6), not full-reel layers.
  If the effect must follow one multi-layer moment when it moves, it
  belongs on the compound's outside; if it must cover whatever clips pass
  under a time range, it belongs on an adjustment layer.
- **Text + shape group (compound's home turf).** Caption word + backing
  shape/plate + glow/shadow copy + sticker badge that enter, pop, and exit
  together (§7 slots) get compounded so one transform/keyframe set moves
  the group and internal offsets cannot drift. Keep the group OUTSIDE/
  ABOVE the grade adjustment layer unless graded text is the deliberate
  look — text graded by accident loses its designed colour and contrast.
- **Hero accent reuse (compound or recipe).** The drop moment — punch
  zoom + flash + shake + hero word (§3 hero, §8.6) — built once as a
  compound so it can be copied to the next drop intact. In CapCut a copied
  compound may or may not stay linked to the original depending on
  build/workflow; assume copies are independent and can drift (see §9.5
  recipe rule — that assumption is the whole point of our engine design).

### 9.3 Our ffmpeg equivalents

We have no timeline, so each container becomes a named stage in a
`filter_complex` graph or a named recipe in code. Labels ARE our compound
boundaries; label names should read like a table of contents.

| Editor concept | ffmpeg / engine equivalent |
|---|---|
| Compound clip (section as unit) | A labelled sub-graph: inputs → `[seg_name]`; everything downstream treats `[seg_name]` as one clip (trim/retime/overlay/concat). "Open and edit inside" = edit that sub-graph's filters; "effect on the outside" = filters applied to `[seg_name]` after the label. |
| Nested sequence inside a compound | A sub-graph feeding a label that feeds another sub-graph; or a pre-rendered intermediate segment file reused as an input. Pre-render only when the same section is reused or the graph gets unreadable — it bakes decisions in, so keep the recipe that made it. |
| Adjustment layer (grade/effect over a range) | Filters applied AFTER concat/overlay compositing, gated to a time range where needed: `eq`/`curves`/`hue`/`lut3d` for the grade world; `enable='between(t,T0,T1)'` on overlay/flash/dark stages for time-boxed accents. One post-composite stage = one adjustment layer; do not re-grade per segment. |
| Split-screen / PiP / depth sandwich (§5) | `split=2[a][b]` to branch one source into two labelled paths (e.g. graded base + masked subject copy), then `overlay` stacks in explicit order. Overlay order in the graph = track order; last overlay = topmost layer. |
| Copy-paste attributes | The same filter string generated from one preset dict for each segment — acceptable ONLY when generated from the single source of truth (below), never hand-copied strings. |
| Saved preset | A named preset record (fields below) in the engine config; changing the record re-renders every use identically. |

Preset/recipe fields (our schema, original): every reusable accent or
grade is ONE record, referenced by name, never pasted:

```python
HERO_DROP = {            # one recipe; every drop references this
  "name": "hero_drop", "version": 3,
  "zoom": {"from": 1.00, "to": 1.25, "frames": 8, "curve": "ease_out_cubic"},  # §1
  "flash_frames": 3, "flash_alpha": 0.6,
  "shake": {"amp_px": 24, "decay": 6.0, "frames": 12},                        # §8.6
  "word_pop": {"from_pct": 55, "overshoot_pct": 110, "settle_pct": 100},      # §7.4
  "anchor": "centre", "land_on": "beat",   # landing frame = beat frame, §2.6
}
GRADE_WORLD = {"name": "phonk_cold", "eq": "contrast=1.15:saturation=1.3",
               "curves": "0/0 0.5/0.55 1/1", "applies_to": "video_only_not_text"}
```

Per-use variation is passed as explicit overrides (`{"flash_alpha": 0.4}`)
recorded next to the segment, so a difference is a decision, not drift.

### 9.4 Honest gaps (what we do NOT have)

- **No interactive timeline.** No dragging layers, no double-click to dive
  into a compound, no visual track stack. Structure lives in graph labels
  and recipe records; inspecting it means reading the graph / rendering
  stills at sampled frames, not scrubbing a UI.
- **No per-layer keyframe graph UI.** Curves are expressions (§1, §8);
  there is no draggable handle, so spacing checks (§8.3 midpoint test) are
  done numerically or on rendered frames.
- **No live linked instances.** A reused segment/recipe is re-rendered per
  use; there is no editor-style "edit once, all copies update in place"
  until we re-run the render. The recipe record is our link — which is
  stronger against drift, weaker for instant preview.
- **No non-destructive undo of a baked intermediate.** A pre-rendered
  segment file cannot be un-compounded; only its recipe can rebuild it.
  Keep recipes with the render, or the section is frozen.
- **Render cost is real.** Deep nesting via intermediate files trades disk/
  time for simplicity; a single labelled graph is cheaper but harder to
  debug. Choose per section, and say which was chosen.

### 9.5 Workflow rules for our engine

1. **One grade world per reel** (per scene only on a deliberate world
   change): correction per clip first, then ONE creative grade stage after
   compositing the video layers. If two segments need different worlds,
   that is a scene change — name it, split the grade stage there, and let
   the transition (flash/dark) mask the seam. Never stack two full grades
   and average them by eye.
2. **Accent stack order is fixed: grade → glitch → flash → dark →
   overlay → text.** Grade first so accents sit in the world; glitch
   (RGB split/jitter, 3–8f) before flash so the flash frame cleans it;
   flash (2–4f, §2.2) then dark (vignette/darken) to settle the eye after
   the hit; pictorial overlays (sticker, badge, PiP) above dark so they
   are not dimmed; text LAST and ungraded, so captions keep designed
   colour/contrast and stay readable (CAPTIONS gate). Any deviation is a
   named exception in the recipe, not an accident of graph order.
3. **Reuse the hero recipe, never copy-paste drift.** The second drop
   references `HERO_DROP` with recorded overrides; it is never a pasted
   filter string edited in place. If the hero improves, bump the recipe
   version and every use improves; if one use must differ, the override
   says so. Same law for grade world, caption pop, and transition recipes.
4. **Inside vs outside is a decision, recorded.** Per-clip correction and
   clip-local motion live inside the segment sub-graph; shared grade,
   accents, and text live outside/after it. Before rendering, list what
   sits under each adjustment-equivalent stage — captions under a grade
   or glitch stage is a bug unless the recipe names it.
5. **Name every label/recipe like a section** (`[drop1_hero]`,
   `[grade_world]`, `[cap_hero_word]`), version recipes, and keep the
   graph + recipes beside the render so any section can be rebuilt —
   our substitute for double-clicking a compound.
6. **QC the boundaries:** play/sample across each compound-equivalent
   segment's entrance and exit (missing/doubled audio, flash tail across
   a cut, grade seam), and check start/middle/end frames under the grade
   stage. A tidy graph is not proof; sampled frames are (§8.7).

### 9.6 Tested graph (synthetic lavfi, /tmp, deleted after)

ffmpeg 8.1.2, `testsrc2` 540×960@30. Both rendered clean:

1. **Compound + adjustment equivalent** — segment label → grade stage →
   time-gated flash overlay (0.95–1.05s) → caption-plate box after:
   `[0:v]trim,setpts,scale[seg]; [seg]eq=contrast=1.15:saturation=1.3,
   curves=...[graded]; [1:v]format=rgba,colorchannelmixer=aa=0.6[flash];
   [graded][flash]overlay=enable='between(t,0.95,1.05)'[accent];
   [accent]drawbox=...:enable='gte(t,0.5)'[out]` → 60 frames, 2.000s.
   Confirms labels, post-composite grade, and `enable=` time-gating stack
   in the §9.5 order.
2. **Split/overlay reuse** — `split=2[a][b]`, graded base from `[a]`,
   scaled alpha PiP from `[b]`, `overlay=20:20` → 30 frames, 1.000s.
   Confirms one source branching into two labelled paths (sandwich/PiP).

Not tested: `lut3d` grade stage (same post-composite slot as `eq/curves`),
pre-rendered intermediate reuse (plain file input), ASS text after the
graph (already covered §7.4).

### 9.7 Sources for §9 (paraphrased; URLs verbatim)

- https://capcutguide.com/capcut-compound-clip/
- http://socialblaze.ai/capcut-compound-clip/
- https://filmora.wondershare.com/video-editing/compound-clip-capcut.html
- https://editfixer.com/2026/12/03/how-to-use-adjustment-layers-in-capcut/
- https://www.capcut.com/create/video-color-grading-batch
- https://videomontazher.com/en/edit/compound-adjustment-clips
- https://hardeststories.com/premiere-adjustment-layer-vs-source-effects/
- https://www.styleframe.ai/blog/how-to-combine-layers-in-after-effects
