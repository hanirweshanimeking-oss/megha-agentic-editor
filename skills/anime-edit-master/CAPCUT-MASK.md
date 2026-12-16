# CAPCUT-MASK — masks, overlays, blend modes, chroma key, cutout (style lessons only)

CapCut research, 2026-12-16 (Batch 8C). Paraphrased mechanics for anime
reels. **No CapCut assets, templates, overlays, fonts, or preset files
copied; nothing paid, installed, or downloaded.** Every ffmpeg filter named
below was verified present in local ffmpeg 8.1.2 (`-filters` / `-h filter=`):
`geq`, `alphamerge`, `maskedmerge`, `overlay`, `crop`, `gblur`, `blend`,
`chromakey`, `colorkey`, `despill`, `curves`, `format`. Two chains were
tested on synthetic colour sources and deleted (§9). Companions:
`CAPCUT-KEYFRAMES.md` (easing the mask move), `CAPCUT-EFFECTS.md` §8
(mask/depth summary), `CAPCUT-AI-EXPORT.md` (cutout candidates),
`GITHUB-HF-TOOLS.md` B3-1 (anime-seg), `TASTE.md`.

## 0. Mental model — a mask is alpha, an overlay is a stack

CapCut builds everything in this file from three ideas:

1. **Layer stack.** Base clip on the bottom track; each overlay sits on a
   track above it and composites over what is below. Picture-in-picture,
   text-behind-subject, and split screens are all just stack order.
2. **Mask = per-pixel alpha on one layer.** A shape mask keeps the inside
   of the shape visible and hides the rest, so lower layers show through.
   Shared controls on every shape: position, size, rotation, **feather**
   (edge softness), **invert/reverse** (keep the outside instead), and
   keyframes on any of them. A mask does not cut the clip; it only changes
   what fraction of each pixel is shown.
3. **Blend mode = arithmetic instead of alpha.** Instead of "show this
   layer where its alpha is 1", the layer's pixels are combined with the
   layer below by a formula (screen, multiply, overlay…). This is how a
   black-background effect file loses its background with no keying.

Decision order when a layer's background must disappear:

| Layer background | Tool | Why |
|---|---|---|
| Already transparent (alpha PNG/MOV we made) | Normal overlay | Alpha is already correct; blending would corrupt colour |
| Pure black (glow, sparks, light leak, dust) | Blend **Screen** | Black contributes nothing under screen; soft glow edges survive |
| Pure white (dark ink, shadow texture) | Blend **Multiply** | White contributes nothing under multiply |
| Mid-grey (grain, paper texture) | Blend **Overlay / Soft light** | Grey is neutral there; texture lightens/darkens around it |
| Solid green/blue screen | **Chroma key** + despill | Colour is opaque and saturated; blend modes would tint everything |
| Real scene, no screen | **Cutout** (AI segmentation) | No colour or shape shortcut exists — see §6, honest gap |
| Only part of the frame wanted | **Shape mask** (§1) | Geometry, not colour, decides visibility |

Wrong-tool failures are diagnostic: chroma-keying a black glow file gives
crunchy jagged edges; screening a green-screen file leaves a green wash;
Normal-blending a black file shows a black box. If you see one of those,
the tool choice — not the slider — is wrong.

## 1. Shape masks → ffmpeg alpha

CapCut shape set (names/availability vary by platform/version): **linear**
(a.k.a. split/horizontal), **mirror** (a band between two parallel lines,
thickness adjustable; some builds also offer a filmstrip variant),
**circle/ellipse**, **rectangle** (corner roundness adjustable),
**heart/star** and other thematic shapes. Brush work is *not* a shape
mask — it lives under cutout/custom removal (§6).

### 1.1 The one construction that covers all shapes

Make the top layer `rgba`, compute its alpha per pixel with `geq`, then
`overlay` it on the base. With signed distance `d` (negative inside the
shape, positive outside, in pixels) and feather width `F` px:

```
alpha = 255 * clip(0.5 - d/F, 0, 1)
```

`F → 0` is CapCut feather 0 (hard edge, aliasing on diagonals); larger `F`
melts the seam. **Invert** is `255 - alpha`. Rotation is free: rotate the
coordinates before computing `d`.

```bash
# generic: top layer masked by <d-expression>, feather F, over base
[1:v]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(0.5-(<d>)/F,0,1)'[top];
[0:v][top]overlay=0:0
```

`geq` variables: `X,Y` pixel, `W,H` frame size, `T` seconds, `N` frame.
**Cost warning:** `geq` is per-pixel interpreted maths — at 1080×1920 it
is the slowest thing in this file. Prefer, in order: (a) `crop`+`overlay`
for axis-aligned hard edges (near-free), (b) a pre-rendered grey mask
video/image + `alphamerge` (mask luma → alpha) or `maskedmerge`
(base, top, mask), (c) `geq` at half resolution for the mask layer only,
scaled up — feather hides the softness. Reserve full-res `geq` for short
reveals.

### 1.2 Per-shape distance `d`

| CapCut mask | Anime-reel use | `d` (centre `cx,cy`; angle `θ`) | Cheaper route |
|---|---|---|---|
| **Linear / split** | Wipe reveal, split-screen, before/after, sky swap | `d=(X-cx)*cosθ+(Y-cy)*sinθ` (signed distance to the line) | Axis-aligned: `crop` the kept side + `overlay` at its offset |
| **Mirror (band)** | Symmetrical composition, clone shot, band reveal, manga strip | `d=abs((X-cx)*cosθ+(Y-cy)*sinθ)-thickness/2` | Two linear masks, or `crop` a horizontal/vertical band + overlay |
| **Circle / ellipse** | Iris reveal, spotlight on face/eyes, PiP with soft edge, vignette-blur opening | `q=sqrt(((X-cx)/rx)^2+((Y-cy)/ry)^2)`; `d=(q-1)*min(rx,ry)` (approx. px) | Pre-drawn radial-gradient PNG + `alphamerge`, scaled/keyframed via `scale`+`overlay` |
| **Rectangle** | PiP, manga panel window, text block, clean geometric reveal | Rounded-rect SDF: `dx=abs(X-cx)-(hw-r)`, `dy=abs(Y-cy)-(hh-r)`, `d=hypot(max(dx,0),max(dy,0))+min(max(dx,dy),0)-r` | `crop=w:h:x:y` + `overlay` (hard corners); add feather only via mask layer |
| **Heart / star / thematic** | Niche thematic social content | Star is polar maths in `geq` (possible, ugly); heart has no clean closed form worth shipping | **Draw our own shape** as a white-on-black PNG (code/PIL), `alphamerge`; never trace CapCut's shape assets |

Notes that matter in practice:

- **Feather is the professionalism dial.** Zero feather on a split screen
  shows a cut line; a little feather (at 1080 wide: ~10–40 px for splits,
  40–120 px for spotlights/vignettes, i.e. roughly 1–4% / 4–11% of width)
  hides the seam — but too much feather on a split ghosts both subjects
  through each other. Graphic/manga reveals want the hard edge on purpose.
  Feather via mask layer instead of formula: `gblur=sigma≈F/3` on the grey
  mask before `alphamerge`.
- **Match the two sides before feathering.** A feathered seam between
  differently-graded clips still reads as a smudge line. Grade both layers
  into the reel's one colour world first (`GRADE.md`), then mask.
- **Invert flips the job, not the shape.** Inverted circle on a sharp copy
  over a blurred copy = blurred centre opening; non-inverted = sharp
  centre, blurred surround (the honest "background blur" alternative in
  `CAPCUT-EFFECTS.md`). Check which side is visible before sizing.
- **A static mask on a moving subject slips.** CapCut answers with mask
  keyframes (and a track-mask option on desktop). Ours: keyframe the
  `cx,cy,θ` in the `d` expression as functions of `T` (§3), re-anchored
  per shot, never across a cut. True subject-tracking masks are §8 gap.

## 2. Overlay compositing basics

- Overlay layer must match base **size, fps, and start frame** before
  `overlay`/`blend`, or the composite drifts/judders. Scale/crop the
  overlay to the canvas explicitly; don't trust source dimensions.
- **Opacity below 100% is the default taste setting** for texture/glow
  overlays (roughly 40–80%); full-strength overlays look pasted on.
  For `blend`, that is `all_opacity`. For alpha overlays, scale alpha
  (`format=rgba,colorchannelmixer=aa=0.7` or `geq` alpha × 0.7).
- **Fade overlays in/out** (a few frames) so effects don't pop. Trick by
  mode: fading a screen overlay toward black *is* fading it out; fading a
  multiply overlay toward white is fading it out; alpha overlays fade via
  alpha. A hard pop is only correct when it lands exactly on a beat hit.
- PiP polish = rectangle/circle mask + small feather + slight scale-down
  of the overlay, placed off the subject's face. A PiP covering the eyes
  is a composition error, not an effect.

## 3. Keyframed mask wipe (tested)

CapCut recipe: linear mask on the top layer, keyframe mask position from
hidden → revealed, feather to taste, ease the move so the edge arrives
gently (or slams, for a beat hit). Direction should match the camera/
subject motion it hands off to; the wipe's midpoint/arrival belongs on
the beat (`BEAT-SYNC.md` — transition centre on beat).

ffmpeg equivalent — feathered linear alpha edge sweeping left→right over
`D` seconds (this exact form was tested, §9):

```bash
# [0]=base clip, [1]=revealed clip, both same size/fps; D=1s, feather 40px@320w
[0:v]format=rgba[base];
[1:v]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':
  a='255*clip((W*clip(T/D,0,1)-X)/40+0.5,0,1)'[top];
[base][top]overlay=0:0
```

- Scale feather with width: `40` at 320w ≈ `135` at 1080w is very soft;
  for a graphic wipe at 1080w use 20–60, for a cinematic melt 80–160.
- Ease-out arrival: replace `clip(T/D,0,1)` with
  `1-pow(1-clip(T/D,0,1),3)`; ease-in exit: `pow(clip(T/D,0,1),3)`;
  hold-then-snap is a cut, not a wipe — just cut on the beat.
- Diagonal wipe: replace `X` with `(X*cosθ+Y*sinθ)` and `W` with the
  projected frame extent. Vertical wipe: swap `X→Y`, `W→H`.
- Circle iris: animate `rx,ry` in §1.2 from 0 → 1.5× frame diagonal with
  ease-in-out; ≤0.6 s or it reads as a slideshow transition.
- Cheap hard-edge version (no feather, axis-aligned): `crop` the top
  layer to the revealed width each frame is awkward; instead overlay the
  full top layer with `overlay=x='-W+W*clip(T/D,0,1)':y=0` — the layer
  slides in, which is a push, not a wipe (content moves). Only use when
  moving content is intended. A true static-content wipe needs the alpha
  mask above or a mask layer + `alphamerge`.

## 4. Blend modes → `blend` filter

Verified locally: `blend` takes **top input first, bottom second**
(`ffmpeg -h filter=blend`), `all_mode` ∈ {normal, addition, multiply,
screen, overlay, softlight, darken, lighten, difference, …},
`all_opacity` 0–1. Convert both inputs to the same format first;
`format=gbrp` keeps the maths in RGB like CapCut's, whereas blending in
YUV can shift hues (screen in YUV is not the same colour result).
Screen/multiply/overlay are symmetric, so input order only bites for
normal/darken-style and opacity behaviour — still write top-first.

| CapCut blend | Neutral bg | Anime use | ffmpeg | Taste cap |
|---|---|---|---|---|
| **Screen** (mobile may label Filter/Lighten) | Black | Glow, aura, sparks, light leak, dust, speed-line layer on black | `[top][base]blend=all_mode=screen:all_opacity=0.35–0.7` | ≤0.7; crush overlay blacks first (`curves`/levels) or a grey box remains |
| **Add / addition** | Black | Stronger burst than screen: impact flash, energy ball | `all_mode=addition`, lower opacity than screen | ≤0.5, ≤0.4 s; clips to white fast |
| **Multiply** | White | Ink splatter, paper shadow, dark texture, vignette plate | `all_mode=multiply:all_opacity=0.3–0.6` | ≤0.6; whites must be pure or frame darkens overall |
| **Overlay** | Mid-grey | Grain, paper, contrast punch, colour wash | `all_mode=overlay:all_opacity=0.25–0.5` | ≤0.5; saturates skin if pushed |
| **Soft light** | Mid-grey | Gentler grain/wash, dreamy grade layer | `all_mode=softlight:all_opacity=0.3–0.6` | The safe default when overlay feels harsh |
| **Darken / Lighten** | — | Sky replacement, keeping darker/lighter of two shots | `all_mode=darken` / `lighten` | Only when one layer is uniformly darker/lighter in the swap region |
| Difference, exclusion, etc. | — | Glitch/negative accents | available, rarely honest for anime | ≤0.3 s accent or skip; reads as codec error |

Rules:

- **One blend job per layer.** Glow (screen) + grain (overlay) + leak
  (screen) stacked at full opacity = milky, washed frame. Budget total
  overlay energy; if everything glows, nothing does.
- **Screen lifts blacks.** On a dark villain scene, a screen layer at 0.7
  destroys the black level the grade built. Lower opacity or mask the
  blend to the lit region (§1) — blend + mask compose: mask the overlay's
  alpha first, then blend.
- Blend results differ slightly from CapCut's (colour space, rounding).
  Match by eye on a contact sheet, not by copying slider numbers.

## 5. Chroma key + despill

CapCut: select overlay → Remove BG / Cutout → Chroma key → pick the screen
colour → raise Intensity until the background vanishes → clean edges with
the shadow/edge control. Even screen lighting and subject distance from
the screen decide quality before any slider does.

ffmpeg (both verified present; `colorkey` is the RGB-space sibling):

```bash
# green-screen overlay [1] over base [0]
[1:v]format=rgba,chromakey=color=0x00FF00:similarity=0.18:blend=0.08,
     despill=type=green:mix=0.5:expand=0[top];
[0:v][top]overlay=0:0
```

- `similarity` ≈ CapCut Intensity (start 0.10–0.25, raise until screen
  clears, stop before subject colours start holing); `blend` ≈ edge
  softness (0.05–0.15). Sample the actual screen colour from a frame;
  `0x00FF00` is a placeholder, real screens are uneven.
- `despill` removes the green/blue fringe on hair/edges
  (`type=green|blue`, `mix` 0.3–0.7). Fringe remaining after despill =
  similarity too low or screen spill baked into the footage.
- **Anime warning:** chroma key is for user-supplied keyed footage only.
  Keying a colour out of a finished anime frame holes everything sharing
  that hue — green hair, teal aura, blue sky through a window. Flat cel
  colour makes this worse, not better. For anime subject isolation use
  §6 cutout or a shape mask, never chroma.
- Never chroma-key black-background glow/spark files (§0) — screen blend
  is cleaner and edge-preserving.

## 6. Cutout / auto removal / brush — the AI part

CapCut Remove BG has three modes: **Auto removal** (one-click AI subject
segmentation, aimed at human subjects), **Custom removal** (smart brush
to keep missed areas, smart eraser / simple eraser to remove leftovers —
this is the "brush mask"), and **Chroma key** (§5). Availability and
Pro-gating vary by platform/account; some builds label the menu Cutout.

**ffmpeg has no honest equivalent.** A cutout is a per-frame segmentation
matte; no filter invents it. Our candidate (already catalogued, **not**
installed or downloaded for this task): **skytnt anime-seg ISNet ONNX**
(`GITHUB-HF-TOOLS.md` B3-1 — anime-specific foreground model; only that
foreground model is licence-cleared there, neighbouring parsers are not),
also reachable as rembg's `isnet-anime`; rembg + BiRefNet-lite/isnet/u2netp
is the general-purpose shelf (#6 there). Pipeline once approved/tested:

```
frames → anime-seg matte per frame (grey PNG sequence)
       → clean matte: curves threshold (kill grey haze), gblur sigma 1–2
         (feather), optional 1–2px shrink (eat the background halo)
       → [clip][matte]alphamerge → overlay on new background / text stack
       → contact-sheet check: hair spikes, fingers, speed lines, motion blur
```

Failure modes to check before shipping any cutout: **temporal flicker**
(edge crawls frame-to-frame — reads worse than no cutout), spiky hair
eaten or haloed, speed lines/effects classified as background (or kept as
confetti), a second character merged into the matte, background colour
close to costume colour. Still-image cutout success does not prove video
matting; test on the actual moving clip, short segment first.

Brush cleanup equivalent: paint corrections into the matte PNGs (any
image editor / code-drawn strokes) and re-`alphamerge` — manual, per
frame, only sane for a held pose or a few frames. There is no interactive
smart brush here; don't promise one.

## 7. Text behind subject (the sandwich)

CapCut's signature depth trick, and the main reason to want a cutout:
three layers, same clip twice.

```
top:    duplicate clip, background removed (cutout §6) — subject only
middle: text — few huge bold words, crossing the body
bottom: original clip, untouched
```

Where the subject overlaps the letters, the top layer covers them; the
word reads as standing *behind* the character. ffmpeg form (matte from
§6; text via ASS/drawtext per `CAPTIONS.md`):

```bash
# draw text on base, then overlay the cut-out subject copy on top
[0:v]drawtext=...:fontsize=220:x=(w-text_w)/2:y=h*0.30[withtext];
[1:v][2:v]alphamerge[subject];          # [1]=same clip, [2]=its matte
[withtext][subject]overlay=0:0
```

Non-negotiables:

- **Frame-exact sync** between bottom and top copies — same trim, scale,
  crop, speed. One frame off and the subject doubles at the edges.
  (In CapCut terms: mute the duplicate so audio doesn't double; here,
  only map audio from the base.)
- Text must **overlap the body** (shoulders/torso) or the effect is
  invisible; must **not cross the face/eyes** or it fights the subject.
  One word or a very short phrase, heavy weight, tight spacing — a large
  fraction gets covered, so small text dies.
- A still matte only holds while the subject holds still. Movement needs
  per-frame mattes (§6) or a re-cut per segment; a travelling character
  outruns a static cutout immediately.
- Cheap honest variant without segmentation: shape-mask the top copy to
  a simple silhouette region (linear/circle, §1) when only a shoulder or
  head edge crosses the text. Label it a mask trick, not a cutout.
- Same stack with a colour band/circle in the middle instead of text =
  halo-behind-head / band-behind-chest graphic. One such graphic per
  section; it is a poster moment, not a caption style.

## 8. Taste limits & honest gaps

Taste (anime reels; P=phonk edit, L=lyrics, S=story, M=manga):

- One mask move per section, arriving on a beat; mask wipes ≤0.6 s,
  iris ≤0.6 s, split-screen held only while both subjects earn it.
- Split/clone: both sides graded to one colour world, feather small,
  subjects not sliced through faces by the seam. Mirror band: symmetry
  must read intentional (centred subject), else it reads as a glitch.
- Blend overlays: opacity caps in §4; grain/leak/glow are seasoning —
  if the overlay is the first thing noticed, halve it. Screen glow on
  every beat = flash spam (`TASTE.md`); reserve for reveal/drop (P),
  climax (S), soft moments (L).
- Text-behind-subject: poster moment once per reel/section, huge type,
  body overlap, face clear. Not a substitute for lyric captions (L).
- Cutout over a new background: rebuild rim/shadow/grade or the character
  looks pasted on; the original anime background is part of the colour
  world — removing it is a design decision, not an upgrade.

Honest gaps (do not promise, do not fake):

- **AI cutout / auto removal / smart brush:** no ffmpeg equivalent;
  anime-seg/rembg candidates catalogued but unproven in our pipeline
  until tested on a real clip with approval to install/download.
- **Track mask / body-tracked outline:** needs tracking/segmentation;
  manual `cx,cy(T)` keyframing per shot is the approximation.
- **Heart/star/thematic masks:** only as our own drawn alpha shapes.
- **CapCut-identical blend/mask numerics:** colour-space and rounding
  differences; match by eye.
- **`geq` speed:** full-res per-pixel alpha is slow; use crop/mask-layer
  routes (§1.1) for anything long.

## 9. Tested (synthetic, deleted after)

Local ffmpeg 8.1.2, 320×568, 30 fps, 1 s colour sources; outputs probed
by pixel and deleted. Nothing downloaded.

1. **Feathered linear mask wipe** (§3 chain, feather 40, D=1): at t=0.5 s
   left pixel red (190,31,30), centre pixel feather blend (109,46,113),
   right pixel blue (30,61,190) — edge mid-frame with a real gradient,
   not a hard step. PASS.
2. **Blend screen** (dark base 0x102040, black overlay with white box,
   `blend=all_mode=screen:all_opacity=1`, `gbrp`): corner pixel
   (15,30,62) ≈ base preserved (black dropped), box pixel (255,255,255).
   PASS. (Screen is symmetric; §4 top-first order is from filter help.)

Not tested: chroma key/despill on real keyed footage (none supplied),
anime-seg matte (not installed), heart/star shapes, diagonal/circle/
rectangle `d` expressions (same `geq` alpha construction as test 1,
untested geometry — verify on first real use).

## Sources (paraphrased; style/mechanics only)

- https://capcutguide.com/capcut-masking-tutorial/
- https://aifordigitalmarketing.com/blog/capcut-masking-guide
- https://editlogic.io/creative-video-masking-split-screen-overlays-in-capcut-desktop/
- https://anfx.co/blog/how-to-use-video-overlays-capcut/
- https://capsapk.com/capcut-overlay-tutorial/
- https://www.chipscat.com/en/blog/how-to-add-overlay-in-capcut/
- https://www.createthat.ai/blog/how-to-remove-black-background-from-video-overlay
- https://www.technobezz.com/how-to-put-text-behind-a-person-in-capcut
- https://zippyclip.net/blog/text-behind-person-effect
- https://www.lilachbullock.com/how-to-remove-background-in-capcut/
- https://www.capcut.com/resource/how-to-remove-background-in-capcut

---

## B19-B addendum — 2026-12-16: mask tracking, cutout routing, chroma chain tested

> Continuous-integration research, **style/workflow lessons only,
> paraphrased**. No CapCut assets, templates, overlays, fonts or presets
> copied/downloaded; nothing paid or installed. Menu names, tracking
> availability and free/Pro gating differ by mobile/desktop/web, version,
> account and region — a control previewing is not proof it exports, and
> nothing below assumes the user can open CapCut. This refines §§1, 5–8;
> §5's chroma starting values are corrected by the test in B19-B.3.

### B19-B.1 Tracking — three different jobs that get conflated

Sources use "tracking" for three separable things; keeping them apart
is the lesson:

1. **Track mask** — a *shape* mask (§1) is analysed forward so its
   position (sometimes size/rotation) follows a face/object, e.g. a
   circle over a face on a blurred duplicate layer, inverted if the
   sharp/blurred sides come out reversed. It tracks a region, not a
   silhouette: hair, hands and shoulders crossing the shape edge are
   simply in or out by geometry.
2. **Motion tracking** — a *box* on a subject drives another element
   (text, sticker, graphic) so it rides the movement; guides suggest
   disabling scale/distance following when it makes the ride jittery.
   A tracked box gives an anchor point, never a matte.
3. **Auto cutout** (§6) — per-frame segmentation re-decided each frame.
   It is not tracking at all, which is why its characteristic failure
   is edge flicker/crawl rather than drift.

Shared failure modes and the repair loop guides converge on: tracking
needs the target reasonably large, sharp and continuously visible;
occlusion, leaving frame, motion blur, a background similar to the
subject, or a hard cut breaks or drifts the track. Workflow: place the
mask/box at the *start* of the segment, run the track, then review the
whole segment (start/middle/end at minimum) and repair drift with
manual keyframes — auto first, hand-correct second, never trust
unreviewed. Two transform traps: mask position/size/rotation/feather/
invert belong to the mask on the selected layer, so moving the *clip*
transform instead is the common "mask won't move right" error; and a
basic position keyframe animates the clip, not the mask, unless the
mask's own keyframe/track control is used.

**Our mapping (unchanged in kind, sharpened):** no track-mask or
motion-track control exists in ffmpeg. The honest equivalents are
(a) hand-keyframed `cx,cy,θ` as functions of `T` in the §1.2 distance
expression, re-anchored per shot and never across a cut, verified on a
frame sheet at start/middle/end; (b) a catalogued tracker/face-anchor
candidate (`CAPCUT-AI-EXPORT.md`) for a text/graphic anchor point only,
if/when approved and tested — a box, not a cutout. Selective-blur
stack (sharp masked duplicate over blurred original, or inverted) and
the text-behind sandwich (§7) both inherit this: a tracked *shape* is
enough only for a simple silhouette or small letter overlap; a head
turn, raised hand or spiky hair crossing the letters needs a real
per-frame matte (§6), and pretending the shape is a cutout is the
failure to refuse.

### B19-B.2 Cutout routing — pick by background, then refine edges

Refinement of §0/§6 decision order from this batch's sources:

| Situation | Route | Watch-out |
|---|---|---|
| Even green/blue backdrop, subject not wearing it | Chroma key (B19-B.3) | It removes a *colour*, not a subject — matching costume/eyes/aura vanish too |
| Real scene, clear human subject | Auto removal (AI) | Pro-gated in some builds (preview runs, export blocked); flicker, merged second person, eaten hair/props |
| Auto result mostly right, local errors | Custom removal brush/eraser | Smart brushes may be gated where manual brushes are not; corrections are per-frame work |
| Only a simple region must show/hide | Shape mask + keyframes/track | Geometry edge, not silhouette (B19-B.1) |
| Black/white/grey effect plate | Blend mode (§4) | Keying these is the wrong tool and crunches edges |

Edge refinement is three separate jobs, in this order: **shrink/erode**
the matte 1–2 px to eat the background halo, **feather** 1–2 px so the
edge is not scissored, **despill** to remove key-colour fringe from
surviving edge pixels. CapCut surfaces these as feather-edge /
clean-up-edge style controls next to intensity and a shadow control
(keeps dark subject areas from going transparent); in our chain they
are matte `curves`/`gblur` (§6) plus `despill` after the key
(B19-B.3) — do not use one slider to do another's job, e.g. raising
key intensity to chase fringe holes the subject. Brush cleanup here
stays: paint corrections into matte PNGs and re-`alphamerge`, sane
only for a held pose or a few frames.

### B19-B.3 Chroma chain — tested 2026-12-16 (synthetic, deleted)

Closes §9's "chroma not tested" for the *synthetic* case only. Local
ffmpeg 8.1.2, 320×240 colour sources, one frame probed by pixel,
outputs deleted, nothing downloaded. Base blue `0x1E3CBE`; foreground
screen `0x00B140` (a sampled-style green, not pure `0x00FF00`) with a
red box, a pale-green spill strip at its edge, and in a second set a
neutral grey `0x808080` box.

```bash
# corrected chain: key -> despill -> overlay, same graph
[1:v]format=rgba,chromakey=color=<sampled>:similarity=0.10:blend=0.05,
     format=gbrap,despill=type=green:mix=0.5:expand=0,format=rgba[top];
[0:v][top]overlay=0:0
```

Measured results:

1. **Order is key → despill → composite.** Correct order: corner =
   base (29,57,190), red centre intact (198,27,28), spill-strip pixel
   (39,61,151) vs (25,70,137) with no despill — green fringe reduced
   toward the base. Despill *before* the key: corner (16,45,133),
   i.e. the screen no longer matches the key colour and does not
   clear. Despill after compositing would recolour the new background
   too — never.
2. **§5's start (similarity 0.18, blend 0.08) is too hot for neutral
   subjects.** Grey box: 0.10/0.05 = intact (128,128,128);
   0.18/0.08 = semi-transparent ghost (92,102,149, base showing
   through); 0.30/0.08 = gone. Reason: `chromakey` compares YUV
   chroma, not brightness, so grey/white/black subject areas sit
   closer to any key colour than they look, and effective reach is
   roughly similarity + blend. **Corrected start: similarity 0.10,
   blend 0.05; raise similarity in ~0.02 steps only until the screen
   clears, and lower blend first if the subject goes ghostly.**
   `colorkey` (RGB distance, brightness counts) is the alternative
   when neutrals hole, at higher similarity values — untested here.
3. **Format:** §5's `format=rgba,…,despill` and the explicit
   `format=gbrap,despill,format=rgba` above produced identical pixels
   in this test (auto-negotiation); write `gbrap` explicitly anyway so
   the chain does not silently change with input format. Prefer
   4:4:4 alpha (`yuva444p`/`gbrap`) over 4:2:0 for edge quality.
4. **Alpha does not survive H.264/MP4.** Composite in the same filter
   graph, or use an alpha-capable intermediate (VP9/WebM, ProRes 4444,
   PNG sequence) if the keyed layer must be stored — an MP4 "cutout"
   is a flattened rectangle.

Still untested: real keyed footage (uneven screen, hair, motion blur,
compression artefacts), blue screen, `colorkey` comparison. Synthetic
flat colour is the easy case; it validates chain order and starting
values, not real-world edge quality. The §5 anime warning stands
unchanged: never key a colour out of a finished anime frame.

### B19-B.4 Honest gaps (consolidated, 2026-12-16)

- **Track mask / motion tracking:** no ffmpeg equivalent; hand-keyframed
  mask geometry per shot, or a future approved tracker for anchor
  points only. Drift, occlusion and cut-crossing are unfixable by
  sliders — re-anchor or drop the effect.
- **AI cutout / smart brush:** still no equivalent in our stack;
  anime-seg/rembg candidates catalogued (§6) but uninstalled/unproven
  until approved and tested on a real moving clip, flicker included.
  CapCut-side gating (preview vs export) is a further reason not to
  plan around its auto removal.
- **Chroma:** chain order and safe starting values now measured on
  synthetic sources; real-footage quality, uneven screens and
  `colorkey` remain unproven. Neutral/grey costume areas are the
  known casualty — check them first on any real key.
- **Standing rules unchanged:** style lessons only, no CapCut assets/
  templates/fonts copied, no paid tools or installs/downloads without
  approval, upload only on the user's yes.

Sources (paraphrased; style/mechanics only):
https://capcutguide.com/capcut-masking-tutorial/ ·
https://sekin.in/how-to-blur-on-capcut-step-by-step-guide/ ·
https://vidbgremover.com/blog/guides/how-to-remove-video-background-in-capcut-free ·
https://en.androidayuda.com/applications/Tutorials/Capcut-guide-to-mastering-chroma-key-and-motion-tracking/ ·
https://www.capcut.com/resource/how-to-put-text-behind-a-person-in-capcut ·
https://www.technobezz.com/how-to-put-text-behind-a-person-in-capcut ·
https://www.geeky-gadgets.com/capcut-video-editing-tips/ ·
https://reelsdk.com/guides/ffmpeg-green-screen ·
https://dev.to/aivideogt/ffmpeg-chromakey-erased-my-grey-shirt-similarity-and-blend-measured-548f ·
https://dev.to/shu_jing_915fa287b22539ad/put-despill-before-chromakey-and-the-green-screen-stops-keying-10ln

---

## B44-C addendum — 2026-12-16: mask-tracking / cutout workflow order

> Research addendum, **style/workflow lessons only, paraphrased**. No
> CapCut assets, templates, overlays, fonts or presets copied or
> downloaded; nothing paid, installed, or downloaded for this batch.
> Menu names, Track-mask availability, and free/Pro gating vary by
> mobile/desktop/web, version, account and region — nothing here
> assumes the user can open CapCut, and a control previewing is not
> proof it exports. This builds on B19-B (three kinds of "tracking",
> cutout routing, tested chroma chain) without repeating it: B44-C is
> the *order of operations*, the folklore to distrust, and the current
> honest status of our three routes (ffmpeg / anime-seg / PyMatting).

### B44-C.1 Workflow order — rough, move, refine, composite, judge in motion

Guides that describe a full job (rather than one button) converge on
the same sequence; skipping ahead is where most failures are baked in:

1. **Name the job first** (B19-B.1): shape region, anchor point, or
   silhouette matte. Picking Auto removal for a job a shape mask
   solves — or a shape mask for a silhouette job — cannot be repaired
   by sliders later.
2. **Lock the stack before masking.** Duplicate layers must match
   start frame, trim, scale, crop and speed (§2, §7); align starts
   with snapping where available. A one-frame offset reads as edge
   doubling and gets misdiagnosed as a bad matte.
3. **Rough placement at the segment start**, mask/box sized with
   margin for the whole head/subject (forehead, chin, hair spikes,
   hands), invert checked explicitly — guides repeatedly show the
   wrong-side mask as the first error, and desktop vs mobile recipes
   for the same blur job use *opposite* layer order + invert, so a
   recipe copied across platforms inverts the effect. Follow one
   platform's stack end-to-end; never mix halves.
4. **Move it**: run Track mask where it exists, else keyframe the
   mask's own position/size (not the clip transform, B19-B.1).
   Correction anchors belong *before, during and after* a head turn
   or direction change, not only at the ends — interpolation between
   two end anchors cuts the corner through the turn. Re-anchor per
   shot; never track across a cut, occlusion, or exit/re-entry.
5. **Refine only after the move is right**: feather, shrink/erode,
   despill in that order (B19-B.2). Feather is a trade, not a polish
   slider: more feather hides a seam but widens the semi-transparent
   band where background, letters, or readable detail ghost through.
   Editorial split = small feather; spotlight/blur = larger, sized
   to the job (§1.2 numbers stand).
6. **Cutout repair loop**: Auto removal first, then Custom removal
   for local errors only — smart brush to restore missed foreground,
   smart/simple eraser to remove leftovers, small brush and short
   strokes near hair/fingers, working paused on a frame where the
   error is visible. Then **scrub the whole segment**: a repair that
   is right on the paused frame can drift, crawl, or reappear wrong
   once the subject moves. Check the fastest movement and both sides
   of every cut, not a hero still.
7. **Composite, then judge in motion at delivery size.** Edge crawl /
   flicker, halo, and doubled edges are motion-and-scale defects; a
   paused 200%-zoom frame both invents problems that vanish on a
   phone and hides flicker that dominates there. Frame sheet
   (start/middle/end + fastest move) plus a play-through, per §8.
8. **Export check**: if the cutout/mask must survive as a layer, it
   needs an alpha-capable intermediate (B19-B.3.4); an MP4 export is
   a flattened composite, however transparent the preview looked.

Failure triage by symptom: mask lags/cuts corners → anchors or track
drift (step 4), not feather. Ghost band at seam → feather too wide
or layers ungraded (§1.2). Hair/fingers eaten, second person merged,
edge shimmer → matte quality (step 6), not mask geometry. Subject
doubles at edges → stack sync (step 2). Whole frame tinted/box
visible → wrong blend/key tool (§0).

### B44-C.2 Folklore flagged — do not build on these

Single-source or marketing claims found in this batch's guides,
recorded so they are not repeated as fact:

- **"Matte fitness"-style scores and fixed slider recipes** from
  individual blogs: invented rubrics, not CapCut or measured values.
  Our measured starting points are §5 as corrected by B19-B.3.
- **"Edge crawl grows over seconds / no polish can hide it"**: the
  flicker mechanism (matte re-decided per frame) is real (§6,
  B19-B.1); the growth timeline and hopelessness are one author's
  framing. Shorter segment, calmer clip, or a shape-mask fallback
  are legitimate repairs — judge on the actual clip.
- **"Chroma key for a plain black backdrop"** (one guide's routing):
  conflicts with §0 — black plates are Screen-blend territory;
  keying them crunches soft glow edges. Routing by background type
  (B19-B.2) stands.
- **Universal Pro/free claims** ("Auto removal is Pro", "masking is
  free"): gating differs by surface/version/account and changes;
  some builds preview a gated tool and block export. Never plan a
  delivery around a specific gate state.
- **"Brush fix applies to the whole clip"**: guides imply a Custom
  removal correction holds through the segment, but none establishes
  how far it propagates through large motion. Treat every repair as
  per-segment until scrub-verified (step 6).
- **"Track mask follows the face"**: it follows a *region* (B19-B.1);
  hair, hands and shoulders crossing the shape edge are in/out by
  geometry. Compound-clip vs export-first blur recipes also differ
  between guides — version-dependent workflow, not a law.

### B44-C.3 Our routes — current honest status (checked 2026-12-16)

| Route | Status here | What it honestly does | Gap / risk |
|---|---|---|---|
| **ffmpeg shape mask + `alphamerge`/`maskedmerge`/`overlay`** | Filters verified present in local ffmpeg (`-filters`, `-h filter=`); chains in §3/B19-B.3 tested synthetic | Geometry masks, wipes, selective blur, text sandwich *given* a matte; `maskedmerge` takes base/overlay/mask in that order, `alphamerge` takes main/alpha and copies matte luma into alpha | No tracking, no segmentation. **Silent-repeat trap (verified in local help):** `alphamerge` and `overlay` default to repeating the secondary input's last frame at EOF — a matte one frame short freezes its last edge over a moving subject instead of erroring. Match matte/clip frame counts explicitly, or set `eof_action=endall`/`shortest=1` so a short matte fails loud. Straight vs premultiplied alpha must be declared (`overlay alpha=`) or edges halo |
| **skytnt anime-seg ISNet** (`GITHUB-HF-TOOLS.md` B3-1; rembg `isnet-anime`) | **Catalogued only — not installed** (`rembg`/`onnxruntime` absent, checked this batch); no code route in this skill | Proposed default matte for drawn subjects: per-frame or keyframe matte → clean → `alphamerge` (§6 pipeline) | Unproven on our clips: temporal flicker, spiky hair, speed lines, second character, costume/background colour clash all untested. Only the foreground ISNet weights are licence-cleared in B3-1; neighbouring parsers are not. Keyframe-matte + alpha interpolation is a proposal, not a built feature. Needs approval to download/install, then a short real-clip test before any promise |
| **PyMatting** (`GITHUB-HF-TOOLS.md` B6-15) | **Catalogued only — not installed** (`pymatting` absent, checked this batch) | Trimap refinement *after* a rough matte exists: erode/dilate the anime-seg mask into foreground/background/unknown, closed-form or KNN matting solves alpha in the unknown band, foreground estimation decontaminates background colour spill from edge pixels | Still-image method: no tracking, no temporal consistency — per-frame use can *add* flicker if trimaps wobble. CPU timing at 1080×1920 unverified (crop-to-subject/downscale likely; keyframes/heroes only). Trimap band width is a tuning knob: too narrow keeps the halo, too wide lets the solver eat flat cel colour — the local-smoothness assumption behind closed-form matting is a *risk to test* on flat anime colour, not a proven fit. Foreground estimation can shift costume colour; A/B against raw anime-seg alpha per shot type (B6-15) and keep the winner |

Route order when a cutout is approved and tested: anime-seg matte →
trimap → PyMatting alpha/foreground (hero/keyframes) → ffmpeg
`alphamerge` composite → motion QC (B44-C.1 step 7). Until the first
two stages exist here, the honest deliverables are shape-mask tricks
labelled as such (§7), chroma on user-supplied keyed footage
(B19-B.3), or no cutout — never a promised auto removal.

### B44-C.4 Standing rules (unchanged)

Style lessons only; no CapCut assets/templates/fonts copied; no paid
tools, installs or downloads without approval; upload only on the
user's yes. A cutout that flickers is worse than no cutout (§6) —
shorten, simplify to a shape mask, or drop the effect rather than
shipping a crawling edge.

Sources (paraphrased; style/mechanics only, folklore flagged above):
https://capcutguide.com/capcut-masking-tutorial/ ·
https://capcutguide.com/how-to-blur-face-in-capcut/ ·
https://capcutguide.com/remove-background-capcut-without-green-screen/ ·
https://editlogic.io/creative-video-masking-split-screen-overlays-in-capcut-desktop/ ·
https://blur.kids/guides/blur-faces-capcut ·
https://weandthecolor.com/remove-background-in-capcut-cleanly-by-reading-your-backdrop-before-you-pick-a-mode/213408 ·
https://videobgremover.net/blog/how-to-remove-background-in-capcut ·
https://www.lilachbullock.com/how-to-remove-background-in-capcut/ ·
https://joss.theoj.org/papers/10.21105/joss.02481.pdf ·
https://pypi.org/project/PyMatting/1.1.2/
