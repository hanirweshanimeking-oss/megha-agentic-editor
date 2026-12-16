# CAPCUT-CANVAS — canvas ratio, background fill, blur, colour, frame (style lessons only)

CapCut research, 2026-12-16 (Batch 9B). Paraphrased mechanics for anime
reels. **No CapCut assets, templates, backgrounds, frames, or preset files
copied; nothing paid, installed, or downloaded.** Every ffmpeg filter named
below was verified present in local ffmpeg 8.1.2 (`-filters` / `-h filter=`):
`split`, `scale`, `crop`, `pad`, `overlay`, `gblur`, `boxblur`, `eq`,
`vignette`, `gradients`, `geq`, `hstack`, `vstack`, `hflip`, `vflip`,
`drawbox`, `format`, `setsar`. Two chains were tested on synthetic colour
sources and deleted (§11). Companions: `CAPCUT-MASK.md` (rounded-corner /
shape windows, blend), `CAPCUT-TEXT.md` + `CAPTIONS.md` (what goes in the
safe zone), `GRADE.md` (one colour world), `TASTE.md`.

## 0. Mental model — canvas is the project, framing is per clip

CapCut separates two decisions that beginners merge into one:

1. **Canvas / Ratio = shape of the finished video** (9:16 for Reels,
   1:1 square, 16:9 widescreen, Original). It belongs to the *project*,
   set once. On mobile it is **Ratio** (sometimes **Canvas / Aspect
   ratio**) in the main toolbar — deselect the clip first, because the
   toolbar changes when a clip is selected. On desktop it sits by the
   player / in project details. Changing it does not crop anything; it
   only changes the frame clips sit inside.
2. **Clip framing = how big each clip is and where it sits** inside that
   canvas: pinch / Scale to enlarge (edges crop away), or leave it fitted
   and fill the leftover space.
3. **Background / Canvas fill = what shows in the leftover space**:
   **Blur** (blurred enlarged copy of the same clip, strength adjustable),
   **Color** (solid swatch), or **Image** (picture/pattern; some versions
   only). Desktop: select clip → **Video → Basic → Canvas**. Mobile:
   **Background** (sometimes under Canvas) → Color / Image / Blur.
   **Apply to all**, where offered, stamps one fill on every clip — the
   consistency move (§7). Labels move between versions/platforms; look
   for the words Ratio / Canvas / Background, not an exact position.

Two different "blurs" must not be confused: **canvas blur** fills bars
around a clip whose shape ≠ canvas shape (this file). **Background blur
behind a subject** (sharp person, blurred scene) is a two-layer cutout
job (`CAPCUT-MASK.md` §6–7) — canvas settings will never do it.

Trap: a canvas colour can be set correctly and still be invisible,
because the clip fills the whole canvas. If the fill "doesn't work",
check clip scale before changing the colour again. There is also no
per-side border control in CapCut: the clip scales evenly, so a deeper
bottom edge (caption shelf, Polaroid look) means moving the clip up by
hand — trivial in ffmpeg (`overlay` y offset, §4).

## 1. Geometry — what each source shape costs in a 1080×1920 canvas

| Source | Fit whole clip (bars) | Bar each side | Cover-crop keeps | Verdict default |
|---|---|---|---|---|
| 9:16 (native) | 1080×1920 | 0 | 100% | Cover = fit; just scale |
| 4:5 | 1080×1350 | 285 top/bottom | 70% of width | Cover usually fine |
| 1:1 square | 1080×1080 | 420 top/bottom | 56% of width | Subject position decides (§9) |
| 4:3 | 1080×810 | 555 top/bottom | 42% of width | Fit + fill, unless single centred subject |
| 16:9 landscape | 1080×608 | 656 top/bottom | 32% of width | Fit + fill; cover only for centred close-ups |
| 21:9 ultrawide | 1080×463 | 728 top/bottom | 24% of width | Fit + fill, or rethink the clip |

Rules of thumb:

- Cover-crop loss = canvas ratio ÷ source ratio. Losing >40% of the
  width means two-shots, group scenes, wide establishing shots, and any
  on-screen text/signage at the edges are destroyed, not reframed.
- Anime clips are usually 16:9 with the subject off-centre (rule of
  thirds) and action at the edges (speed lines, aura, weapon arcs).
  Blind centre cover-crop is the single most common framing failure.
- Fit + fill keeps 100% of the shot but the picture occupies only
  32% (16:9) to 56% (1:1) of the screen height — captions and hook text
  must then live in the fill or over the clip, inside the safe zone (§8),
  never in the bottom bar.
- Terminology: landscape-in-vertical leaves **letterbox** bars
  (top/bottom); vertical-in-landscape leaves **pillarbox** bars (sides).
  Same fill methods, rotated. This file writes the 9:16 case; §6 notes
  the pillarbox mirror variant.

## 2. Method A — cover crop (fill the frame, lose the edges)

CapCut: Ratio 9:16, pinch/Scale the clip up until it fills, drag to
reposition so the face survives. ffmpeg:

```bash
# centre cover-crop to 1080x1920 (crop defaults to centre)
scale=1080:1920:force_original_aspect_ratio=increase:force_divisible_by=2,
crop=1080:1920,setsar=1
```

- **Subject-aware offset** — shift the crop window toward the subject
  instead of centring: `crop=1080:1920:x='(in_w-out_w)*0.30':y=0`
  (0 = left edge kept, 1 = right edge kept; pick per shot from a contact
  sheet, re-anchor at every cut — never one offset for a whole montage).
- **Slow pan across a wide shot** (CapCut keyframed position): animate
  the crop x over the clip, e.g.
  `x='(in_w-out_w)*clip(t/4,0,1)'` for a 4 s left→right drift. Ease it
  (`CAPCUT-KEYFRAMES.md`); a linear pan that stops dead reads mechanical.
  Pan direction should follow the subject's gaze/motion, not fight it.
- **Punch-in instead of full cover**: scale to ~120–140% of fit and let
  a fill (§3–6) take the smaller remaining bars. Often the best
  compromise for 1:1 and 4:3: bigger picture, small bars, no lost faces.
- Check before committing: faces/eyes, hands, weapons, subtitles burned
  into the source, and the second character. If any sit in the cropped
  zone, this method is wrong for that shot (§9).

## 3. Method B — blurred background (the default fill)

CapCut: Ratio 9:16 → Canvas/Background → **Blur** → strength. Under the
hood it is exactly the manual recipe: duplicate the clip, scale the lower
copy to cover the canvas, blur it, lay the fitted original on top.
ffmpeg (tested form, §11; numbers here are production 1080×1920):

```bash
[0:v]split=2[bg][fg];
[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,
    gblur=sigma=35,eq=brightness=-0.08:saturation=0.85[bgb];
[fg]scale=1080:-2[fgs];
[bgb][fgs]overlay=0:(H-h)/2,setsar=1[out]
```

Tuning that separates taste from default:

- **Blur strength**: at 1080 wide, `gblur=sigma=25–50`. Too light and
  the background face/text is still readable — a distracting ghost
  duplicate behind the real clip (CapCut guides warn about exactly this);
  too heavy and it turns to flat colour mush, losing the "same scene"
  warmth that makes blur fill attractive. `boxblur` is the cheaper,
  harsher alternative; `gblur` looks like CapCut's.
- **Darken + desaturate the bg** (`eq=brightness=-0.05…-0.12`,
  `saturation=0.8–0.9`): the sharp clip must win the eye. An undarkened
  blur fill competes with the foreground, especially on bright anime
  skies. Optional `vignette` on the bg deepens the frame edges.
- **Vertical placement is a design choice, not always centre.**
  `overlay=0:(H-h)/2` centres. Shifting the clip up
  (`y=(H-h)*0.38`) leaves a deeper bottom shelf for lyric captions;
  shifting down leaves headroom for a hook title. Decide from where the
  text goes (§8), then keep it identical across the reel.
- **Seam**: a hard fg edge against blur is normal (it is the CapCut
  look). A 1–2 px dark edge line (`drawbox` at the fg's top/bottom y,
  `color=black@0.35`) or a soft shadow copy (dark blurred fg offset a
  few px under the fg) makes it look intentional rather than pasted.
  Feathering the fg edge itself belongs to masks (`CAPCUT-MASK.md`).
- **Privacy**: light blur does not hide text, logos, or faces. If the
  bar must conceal something, raise sigma until unreadable or use
  colour (§4) — check a still frame, not the moving preview.
- Cost note: bg is cover-scaled then blurred at full canvas size.
  Downscale bg to 270×480, blur with sigma÷4, upscale back — visually
  identical after that much blur, much faster. Do this for long renders.

## 4. Method C — solid colour background + frame/border

CapCut: Canvas/Background → **Color** → swatch (Apply to all for a
series look). ffmpeg, fit-then-pad (no split needed):

```bash
scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,
pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x0B0B12,setsar=1
```

- **Colour choice**: pure black = cinematic, lets dark scenes merge into
  the bars (good for villain/aura edits); white = clean/Polaroid, makes
  dark clips pop but glares on a phone at night; a **sampled colour**
  from the scene (dominant sky/costume colour, darkened ~40%) ties the
  bars to the shot like blur does, but flat. Sample honestly: scale one
  representative frame to 1×1 and read the average, then darken — don't
  eyeball a hex from memory. One colour world per reel (`GRADE.md`);
  changing bar colour per clip reads as a template slideshow.
- **Frame / border** is not a CapCut button; it is this same trick with
  the clip shrunk so colour shows on all four sides: scale fg to
  92–96% of canvas (e.g. fit inside 1000×1780), pad/overlay centred on
  the colour. Even margins = poster frame; clip pushed up = deeper
  bottom margin for a caption (Polaroid). Verify opposite margins match
  on several shots — an off-centre frame is instantly visible.
- **Drawn frame lines** (thin outline, double rule, corner ticks) are
  ours to draw: `drawbox=x=36:y=36:w=iw-72:h=ih-72:color=white@0.8:t=3`
  over the composite. Keep line weight ≥3 px at 1080 wide or compression
  eats it; keep it inside the safe zone if it carries meaning, or accept
  the UI will cross it (§8). Rounded corners = rectangle mask with
  corner radius (`CAPCUT-MASK.md` §1.2), never a traced CapCut frame.
- Overlay frame PNGs (neon/anime/gaming borders) are **assets** — not
  used here. If a frame look is wanted, draw our own geometry as above.
- Colour bars + burned captions in the bar: only the *top* bar is even
  partly safe; the bottom bar sits under Instagram's caption/UI (§8).
  Put lyrics over the clip or in the upper fill, not the bottom shelf,
  unless the shelf is deep enough that text ends above y≈1248.

## 5. Method D — gradient background

CapCut reaches this via a gradient image/pattern background where the
version offers one; we generate our own gradient (no asset). Two-colour
vertical gradient, colours sampled from the scene (sky → ground):

```bash
# input 0 = clip, input 1 = generated gradient (lavfi source)
ffmpeg -i in.mp4 -f lavfi -i \
 "gradients=size=1080x1920:rate=30:c0=0x1B2A6B:c1=0x0B0B12:\
x0=540:y0=0:x1=540:y1=1920:speed=0" \
 -filter_complex "[0:v]scale=1080:-2[fg];[1:v][fg]overlay=0:(H-h)/2:shortest=1,setsar=1[out]" \
 -map "[out]" -map 0:a? ...
```

- `speed=0` is mandatory — the `gradients` source rotates by default
  (`speed=0.01`), which would slowly spin the background. Match `rate`
  to the clip fps and end with the clip (`shortest=1` / `-shortest`).
- Diagonal gradient: move `x0,y0 → x1,y1` corner to corner. Three-stop
  looks: `nb_colors=3` with `c2` — keep stops in one hue family or it
  reads as a stock template.
- When gradient beats blur: lyrics/story reels where a moving blurred
  duplicate fights word-by-word captions; manga-panel layouts; brand
  series identity (same gradient every episode). When it loses: action
  edits, where blur's motion energy matches the cut pace.
- `geq` can compute any gradient but is per-pixel slow at 1080×1920
  (`CAPCUT-MASK.md` §1.1) — `gradients` source or a tiny generated PNG
  scaled up is the sane route. A 2×512 gradient image stretched to
  canvas is indistinguishable from a full-res one.

## 6. Method E — mirrored fill

No single CapCut button; editors build it by duplicating/flipping the
clip (Mirror + overlay). The fill is the clip reflected across its own
edges, so seams are continuous by construction. Construction: fit the
clip to canvas width, stack alternating original / vertically-flipped
copies symmetric around a centre original, crop the canvas out of the
middle (tested, §11):

```bash
# 16:9 source -> fg 1080x608; stack of 5 = 3040 tall; crop centre 1920
[0:v]scale=1080:608,split=5[a][b][c][d][e];
[b]vflip[bv];[d]vflip[dv];
[a][bv][c][dv][e]vstack=inputs=5,crop=1080:1920:0:560,setsar=1[out]
```

- General form: fg height `h`, stack `2k+1` alternating copies
  (original in the middle, flips adjacent to it), crop
  `y=(stack_height-1920)/2`. 1:1 source (fg 1080×1080) needs only 3
  copies: stack 3240, crop y=660. Add copies until stack ≥ canvas.
- **Pillarbox variant** (vertical clip in a landscape canvas, or a
  narrow clip in 9:16): same with `hflip` + `hstack`, crop x centred.
- Soften it: mirrored fill at full sharpness can look like a kaleidoscope
  accident. Slight `gblur=sigma=6–12` + darken on the *whole composite*
  is wrong (blurs fg too) — instead build the mirrored stack as bg,
  blur/darken it, overlay the sharp fg centred, exactly like §3 with a
  mirrored bg. Sharp mirror only when symmetry is the point.
- Works: symmetrical architecture, sky/water, aura/energy backgrounds,
  centred character with radial effects. Fails: faces near the seam
  (duplicated upside-down heads), readable text/signage, strong
  left-right asymmetry, a second character at the frame edge. Check the
  seam lines on a still before rendering the reel.

## 7. Mixed timelines — consistency is the style

- **One fill method per reel** (or per clearly-marked section). Alternating
  cover / blur / colour clip-to-clip is the fastest way to look
  amateur; CapCut's Apply-to-all exists precisely to prevent it. If one
  hero shot cover-crops while the rest are blur-filled, it must read as
  a deliberate punch-in on a beat, not an accident.
- **Same fg size + same y position** for every fitted clip, even when
  source ratios differ slightly (16:9 vs 4:3 in one montage): scale all
  to the same width and accept different bar heights, or scale to a
  common height and accept side gaps filled by the same bg. Jumping fg
  size between cuts reads as a zoom glitch.
- **Transitions cross the whole canvas**, bars included. A blur-fill
  reel whose transition only moves the fg window looks broken; apply
  transitions after compositing to canvas, or accept hard cuts on beat
  (usually right for phonk edits).
- Captions/hook text are placed against the *canvas + safe zone*, not
  against each clip's fg window — lock text y for the reel (§8).

## 8. Safe zones — where text and faces may live (1080×1920)

Instagram draws its own UI over the reel. Two standards, both useful:

| Zone | Conservative (Meta ads spec) | Practical organic |
|---|---|---|
| Top clear | 269 px (14%) | ~220–250 px |
| Bottom clear | 672 px → text ends above y=1248 (35%) | ~280–400 px → ends above y≈1520 |
| Sides clear | 65 px each (6%) | ~60 px |
| Button rail | right column x>890, y>1150 (like/comment/share) | same — never put text there |
| Safe box | x 65–1015, y 269–1248 (≈950×979) | x 60–1020, y 240–1520 minus rail |

Plus surface crops: profile-grid cover shows the central 3:4
(y 240–1680) — keep the cover title/face inside it; feed preview crops
to 4:5 (y 285–1635 centred). UI shifts between app versions, so treat
pixels as ranges, not promises.

Placement rules for our reels:

- **Hook text**: upper-middle band, y≈300–700 — below the header, inside
  every crop, clear of the rail. This is also where a top fill bar can
  carry a title *if* the bar is deep (16:9 fit: bar ends y=656).
- **Lyric / word-pop captions**: centre to lower-centre of the safe box,
  roughly y 900–1240, lines ending before x≈890 when low. Captions set
  at classic subtitle height (y≈1600+) land under Instagram's own
  caption block — the most common safe-zone failure.
- **Faces/eyes**: centre or centre-left, upper-middle. A face in the
  bottom third fights the caption block; a face at x>890 fights the rail.
- **Fill bars are not safe text zones.** The bottom blur/colour bar
  (y 1264–1920 for a centred 16:9 fit) is mostly UI-covered. Text there
  is decoration at best. The top bar is usable only below y≈269.
- Backgrounds, textures, frame lines, and aura may bleed into unsafe
  zones freely — only things that must be *read or recognised* are bound
  by the safe box.
- QA: render one contact frame with `drawbox` guides (safe box + rail +
  3:4 cover band), check hook/captions/face, then remove guides for the
  real render. Never ship the guide version.

## 9. Cover vs fit — the decision, per shot

Ask in order; first "yes" wins:

1. Source already 9:16 (or taller)? → scale/crop minimally, done.
2. Single subject, centred or offset-croppable, nothing important at the
   edges, cover keeps ≥55% of width (4:5, most 1:1)? → **cover** (§2),
   subject-aware offset.
3. Cover would cut a face, second character, weapon/aura, or burned-in
   text — or keeps <45% of width (4:3, 16:9, 21:9)? → **fit + fill**.
   Choose fill: blur (default, action/music), gradient/colour
   (lyrics/story/brand), mirror (symmetrical shots only).
4. Picture too small when fitted, but cover too destructive? →
   **punch-in compromise**: scale fg to 120–140% of fit over the same
   fill (§2). Re-check faces after scaling.
5. Shot is a wide establishing/group scene the story needs whole? →
   fit + fill and let captions/hook use the bars (top bar + safe zone);
   do not cover-crop the geography away.
6. Source quality low / already upscaled? → fit (smaller fg hides
   softness); cover magnifies every artifact. Blur fill also hides a
   multitude of compression sins in the bars.

Mode defaults (P=phonk edit, L=lyrics, S=story, M=manga): P = cover
close-ups + blur-fill wides, one method per section, cuts on beat;
L = fit + gradient/colour or darkened blur, captions in safe box, calm
bg; S = fit + colour/gradient (dialogue clarity, no ghost faces);
M = colour/gradient canvas as the page, panels as framed windows (§4).

## 10. Taste limits & failure checklist

- Blur bg brighter/sharper than fg → darken, desaturate, raise sigma.
- Ghost face/text readable in the blur → sigma up or switch to colour.
- Bar colour changes per clip → one colour/gradient per reel (§7).
- Fg size or y jumps between cuts → lock geometry for the reel.
- Captions in bottom bar / under UI → move into safe box (§8).
- Cover crop slices a face/second character → fit + fill that shot.
- Mirror seam through a head or sign → blur the mirrored bg or drop it.
- Frame margins uneven → centre mathematically, verify on stills.
- Gradient slowly rotating → `speed=0` (§5). Gradient hues fighting the
  grade → resample from the scene, one hue family.
- White bars on a dark villain edit (or black bars on a bright comedy)
  → match bar value to the reel's colour world.
- Fill applied before transitions/captions in the wrong order →
  composite to canvas first, then transitions, then text (§7).

Honest gaps: CapCut **Image/pattern backgrounds and frame overlays are
assets** — we generate colour/gradient/geometry equivalents only.
CapCut blur numerics (strength slider) don't map 1:1 to `gblur` sigma;
match by eye on a still. Auto-reframe (AI subject tracking crop) has no
ffmpeg equivalent here — subject offsets are chosen per shot by hand
from contact sheets.

## 11. Tested (synthetic, deleted after)

Local ffmpeg 8.1.2, canvas 270×480 (9:16, quarter scale), source
320×180 colour + drawn boxes, 30 fps, 15 frames; outputs probed by
pixel and deleted. Nothing downloaded.

1. **Blurred background** (§3 chain at quarter scale: bg cover-crop
   270×480, `gblur=sigma=20`, `eq=brightness=-0.08:saturation=0.85`;
   fg scaled 270×152, overlay centred): top-bar pixel (135,20) =
   (12,40,144) and bottom-bar (135,460) = (13,39,142) — darkened,
   desaturated version of source blue (32,64,192); fg centre (135,240)
   = (255,255,255), the source's white box untouched. PASS.
2. **Mirrored fill** (§6 chain at quarter scale: fg 270×152, split 5,
   vflip copies 2 and 4, vstack, crop 270×480 at y=140; source top band
   red, bottom band green): above-seam (135,155) = (253,0,0) matching
   fg-top (135,175) = (253,0,0), and below-seam (135,330) = (0,253,0)
   matching fg-bottom (135,305) = (0,253,0) — reflection continuous
   across both seams, fg centred. PASS.

Not tested: colour `pad` and `gradients` chains (filter options verified
via `-h filter=`; construction is the same overlay/pad geometry as
test 1 — verify on first real use), animated crop pan, pillarbox
(hflip/hstack) mirror variant, drawbox frame/safe-zone guides.

## Sources (paraphrased; style/mechanics only)

- https://border.video/add-border-to-video-capcut
- https://www.capcutdownloadpc.com/guide/how-to-change-aspect-ratio-in-capcut-pc
- https://capcutguide.com/how-to-change-aspect-ratio-in-capcut/
- https://www.obsbot.com/blog/video-production/how-to-make-a-horizontal-video-vertical
- https://my-webcamtest.com/blog/how-to-change-background-color-in-capcut-material-27903/
- https://capcutguide.com/blur-background-capcut/
- https://contentcam.app/blog/convert-vertical-video-to-horizontal/
- https://capcutproapkdl.com/how-to-blur-background-in-capcut/
- https://heybraza.com/tutorials/capcut/blur-background
- https://www.geeksdigit.com/how-to-add-border-to-video-in-capcut/
- https://www.capcut.com/features/how-to-add-a-border-to-a-video-capcut-workflow
- https://www.joinugoki.com/blog/instagram-reels-safe-zone
- https://foxylab.ai/blog/instagram-reels-safe-zone
- https://www.reelguard.tech/instagram-reels-safe-zone-dimensions-2026
- https://arch2video.com/blog/text-captions-safe-zones-architecture-reels

---

## B25-C addendum — canvas ratio lessons (2026-12-16)

Paraphrased style/mechanics research for anime reels only. No CapCut
assets, templates, backgrounds, frames, or preset files copied; nothing
paid, installed, or downloaded. This addendum sharpens §§0–2 and §9; it
does not replace the fill methods (§§3–6) or safe zones (§8).

### 12. Order of operations — ratio first, everything else after

1. **Set the canvas ratio before captions, overlays, masks, stickers,
   or position keyframes.** Changing the frame mid-project reshuffles
   where every placed element sits relative to the new edges; text that
   was safely inside a 16:9 canvas can end up under the Reels UI, off
   the side rail, or floating over a bar after a switch to 9:16. The
   ratio tap is instant — repairing the composition is the real work.
2. **First-clip trap:** on an "Original" canvas, the project inherits
   the shape of the first clip on the main track. Importing a 16:9 anime
   clip first into a reel project silently starts a landscape project,
   and every later vertical decision fights it. Decide the destination
   shape first (9:16 for Reels/Shorts), set it explicitly, and never
   trust "Original" unless the source shape *is* the destination shape.
3. **Fix orientation before ratio.** A sideways or mirrored source is a
   Rotate/Mirror problem, not a canvas problem. Choosing a ratio around
   a rotated clip bakes the error into every framing decision after it.
4. Working order for our pipeline: probe source shape → lock canvas
   1080×1920 → per-shot fit/cover decision (§9) → composite to canvas →
   transitions → captions/hook in the safe box (§8) → export check (§15).

### 13. Four controls that sound alike and do different jobs

| Control | Changes | Does not change |
|---|---|---|
| Canvas ratio / Format / Resize (project) | Shape of the finished frame; everything sits inside it | Any clip's visible edges by itself |
| Crop (selected clip) | Which part of that one clip is visible; throws picture away | Project shape, other clips, clip length |
| Scale / pinch (selected clip) | How large the whole clip appears in the canvas | Which part of the source exists |
| Export resolution | Pixel count of the rendered file | Frame shape or composition |

- **Ratio ≠ resolution.** 720×1280 and 1080×1920 are both 9:16; only
  the second carries full detail. Picking 9:16 in CapCut does not by
  itself promise a 1080×1920 export — verify resolution, frame rate,
  and bitrate as separate export decisions.
- **Crop ≠ trim.** Trim removes time; crop removes picture. When a
  subject is missing after a ratio change, the culprit is crop/scale,
  never the trim.
- **Never stretch.** Forcing a clip to fill by unlocking its proportions
  (wide faces, oval eyes, distorted aura circles) is not a ratio
  change — it is deformation. The only honest options remain cover-crop,
  fit + fill, or the punch-in compromise (§§2–6). In ffmpeg terms this
  means `force_original_aspect_ratio` + `crop`/`pad` + `setsar=1`,
  never a bare `scale=1080:1920` on a non-9:16 source.
- Label drift is normal: Ratio / Format / Canvas / Aspect ratio /
  Resize may name the same project control across mobile, desktop, and
  web builds. If only clip controls (Crop, Transform) are visible,
  deselect the clip to get project controls back (§0).

### 14. Pixel budget — what a cover-crop actually costs in sharpness

Geometry (§1) says how much width survives; pixel budget says how soft
the survivor looks after enlargement to 1080 wide:

| Source | 9:16 crop window kept | Enlargement to 1080 wide | Read |
|---|---|---|---|
| 3840×2160 (4K 16:9) | 1215×2160 | 0.89× (downscale) | Cover is sharp; best case |
| 1920×1080 (1080p 16:9) | 608×1080 | 1.78× upscale | Noticeably soft; line art and eyes suffer first |
| 1280×720 (720p 16:9) | 405×720 | 2.67× upscale | Mushy; prefer fit + fill |
| 1080×1080 (1:1) | 608×1080 | 1.78× upscale | Same softness as 1080p landscape |
| 1080×1350 (4:5) | 759×1350 | 1.42× upscale | Acceptable punch-in territory |

- Rule: **cover-crop quality is set by the crop window's pixel width,
  not the source's headline resolution.** A "1080p" landscape clip
  cover-cropped to vertical is a 608-pixel-wide image stretched to
  1080 — judge it as such, especially for clean anime line art where
  upscale softness is obvious against flat colour.
- Exporting that crop at 4K or a higher bitrate adds file size, not
  detail. If the source is soft, fit + fill (smaller foreground, §3)
  hides it better than cover ever will (§9, rule 6).
- The reverse trap: fit + fill and cover-crop exports are *both*
  1080×1920 files. Dimensions alone cannot tell you which one you made
  or whether bars are intentional — only looking at frames can (§15).

### 15. Ratio presets beyond 9:16 — when a compromise shape wins

- **3:4 (1080×1440)** is the gentlest vertical compromise: a 16:9 clip
  cover-cropped to 3:4 keeps 42% of its width (vs 32% for 9:16), and
  3:4 is also the profile-grid cover crop (§8), so what you frame is
  what the grid shows. Useful as an intermediate crop for a hero shot
  inside a 9:16 canvas (framed window, §4), not as the reel canvas
  itself — Reels will pillarbox/letterbox a non-9:16 upload.
- **4:5 (1080×1350)** suits feed portrait posts, not full-screen
  reels; a 4:5 canvas uploaded as a reel wastes the top/bottom screen
  the hook needs. Keep the reel canvas 9:16 and treat 4:5/3:4 as
  *crop windows or cover-art shapes* inside it.
- **1:1** remains the square-feed shape; inside a reel it is a design
  window (manga panel, framed still), never the project canvas.
- One canvas per destination: if the same edit must serve Reels (9:16)
  and feed (4:5), duplicate the project and re-check composition in
  each — do not export one shape and let the platform crop the other,
  because the platform's centre crop ignores faces, captions, and the
  safe box.

### 16. Auto-reframe vs manual offset (honest limits)

- CapCut's Auto Reframe follows a detected subject and moves the crop
  window over time; plain ratio change only reshapes the frame. They
  are different operations — resizing never repositions composition.
- Our ffmpeg equivalent is the animated, subject-aware crop offset
  (§2): chosen per shot from a contact sheet, eased, direction matched
  to gaze/motion. There is no subject tracker here, so a subject who
  crosses the frame (walk cycle, fight dash, camera pan in the source)
  needs either a keyframed crop path checked frame-by-frame or
  fit + fill. A fixed centre crop on a moving subject will lose them
  partway through the shot — check the *last* frame of the shot, not
  just the first, before committing to cover.
- Anime-specific caution: subject detection tuned on real people can
  lock onto the wrong character, a speech bubble, or a bright aura
  effect. Manual offsets from contact sheets are slower and correct;
  that trade is the right one for two-shots and group scenes.

### 17. Pre-export ratio checklist

- [ ] Canvas explicitly 9:16 (not "Original" inherited from clip one).
- [ ] No clip stretched: faces/eyes/circles keep true proportions.
- [ ] Every cover-cropped shot checked at first *and* last frame for
      faces, second character, weapon/aura, burned-in text (§2).
- [ ] One fill method + one foreground geometry across the reel (§7).
- [ ] Captions/hook inside the safe box after the final ratio (§8) —
      rechecked if the ratio changed after text was placed (§12).
- [ ] Export resolution 1080×1920 verified separately from ratio;
      frame rate matched to source; no pointless upscale of a soft
      crop (§§13–14).
- [ ] Final file watched outside the editor (phone or separate player)
      at full screen — preview panes hide bars, rail collisions, and
      bottom-UI overlap that the real surface will show.

### Sources for B25-C (paraphrased; style/mechanics only)

- https://editlogic.io/change-video-aspect-ratio-capcut/
- https://capcutguide.com/how-to-change-aspect-ratio-in-capcut/
- http://itechguides.com/how-to-change-the-aspect-ratio-in-capcut/
- https://digitaltreed.com/crop-on-capcut-pc
- https://capcuttemp.net/how-to-change-aspect-ratio-in-capcut/

---

## B48-C addendum — export/canvas advanced lessons + folklore audit (2026-12-16)

Paraphrased research only; no CapCut assets/presets copied, nothing paid,
installed, or downloaded. **Placement choice:** `CAPCUT-AI-EXPORT.md`
already owns the full Instagram export-target table, so this addendum
goes here, where export was only a checklist (§17) — it covers the
canvas↔export interaction and audits creator folklore instead of
repeating that table. Where this section and the AI-EXPORT target
disagree with our code, the code is stated plainly (§22).

### 18. The three sizes that must agree (or knowingly differ)

Every reel passes through three independent sizes, and most "blurry
after upload" reports are a mismatch between two of them:

1. **Canvas size** — the composition frame (§0): 1080×1920 for reels.
   Text, safe zones, and fill geometry are authored against this.
2. **Export size** — pixels in the rendered file. CapCut labels this
   720p/1080p/2K/4K beside Export; for a 9:16 canvas "1080p" means
   1080×1920, "4K" means 2160×3840. The label names the *short side*
   for vertical video, which is why phone menus confuse people.
3. **Display size** — what the platform serves and the phone shows,
   after its own re-encode ladder. Reported ceiling for reels is
   1080 wide; viewers on weak connections are served smaller rungs.

Rules that follow:

- Export size **below** canvas (720×1280 from a 1080 canvas) throws
  away caption edge detail permanently. Fine for a review copy,
  never the upload master — and label it review (§22).
- Export size **above** canvas (2160×3840) is an upscale of the
  composition: captions and drawn geometry get smoother edges, but
  source clips gain no detail (§14 pixel budget still applies —
  a 608px-wide cover-crop window upscaled twice is still 608px of
  information). It costs file size, upload time, and a platform
  downscale we do not control.
- CapCut reportedly hides 2K/4K when no clip in the project reaches
  that resolution, and availability also varies by device, frame
  rate, platform, and version. A missing 4K option is usually the
  source telling the truth, not a paywall to route around.
- Preview quality ≠ export quality. Editor previews are routinely
  rendered at reduced resolution for smooth scrubbing; judging
  sharpness, grain, or caption edges from the preview pane is
  judging the proxy. Judge from the exported file at 100% (§17).

### 19. Folklore audit — claims, verdicts, what to do instead

Creator guides repeat a set of export rituals. Sorted by evidence:

| Claim (paraphrased folklore) | Verdict | Honest version |
|---|---|---|
| "Export 4K / 2160×3840 and Instagram will keep it sharper" | **Mostly myth for our sources** | Platform serves ≤1080 wide and re-encodes regardless. From genuinely 4K sources, a high-quality downscale *by us* to 1080×1920 controls the scaler; uploading 4K hands that choice to the platform. From ≤1080p anime clips, 4K export is pure upscale (§18). A few creators report a benefit; none of the sources here show a controlled test, and several report the opposite. Default: 1080×1920. |
| "Export 60fps even from 24/30fps clips — smoother, algorithm likes it" | **Myth as stated** | Container fps adds no motion; duplicated frames only raise bitrate need. 60fps is right when the *motion* is 60 (native source, real interpolation, fast velocity edits authored at 60). Our beat/caption grid is authored at 30; exporting it at 60 changes nothing visible. No source here evidences an algorithmic fps preference. |
| "Bitrate: max / 50+ Mbps custom, always Higher" | **Half-true, ceiling exists** | Higher export bitrate preserves detail *in our file*, and a starved export gets squeezed twice (ours, then platform). But reported platform ceiling is ~25 Mbps VBR; beyond the clean-source point, extra Mbps buy upload time, not served quality. CapCut's Lower/Recommended/Higher ("code rate") labels hide the number — on desktop custom Kbps exists. Target range stays in `CAPCUT-AI-EXPORT.md`; do not chase 50. |
| "Smart HDR on = more vibrant / pro look" | **Off for anime reels** | HDR export from SDR sources remaps colour into a container many phones tone-map differently — washed out or over-dark on part of the audience. Our library clips are SDR Rec.709. Smart HDR only if the whole chain (source → grade → destination) is HDR, which ours is not. |
| "HEVC/H.265 export = better quality, platform prefers it" | **Efficiency true, preference unproven** | HEVC reaches similar quality at lower bitrate, but H.264 High is the compatibility-safe upload; platform re-encodes either way. Smaller file ≠ sharper served reel. Keep H.264 for masters; HEVC only if upload bandwidth is the binding constraint and the route accepts it. |
| "Recommended bitrate label is a trap / is optimal" | **Neither — it is opaque** | The label maps to different numbers by resolution/fps/version, so folklore argues about a word. Prefer a numeric target we can probe in the output file (§22) over trusting or distrusting the label. |
| "Upload from desktop/web to bypass compression" | **Unproven** | Re-encode happens server-side on every route. Web upload avoids phone data-saver behaviour, which is a real but narrower win. Do not promise a quality bypass. |
| "Low-view accounts get worse compression; quality unlocks after X views/followers" | **Folklore, unverified here** | Tiered encoding by popularity is widely repeated and may exist in some form, but no source in this batch documents it for reels, and it is not actionable: we cannot export our way past it. Never use it to explain away a fixable export fault, and never promise the user it will lift. |
| "Re-export / re-upload the same file to refresh quality" | **Harmful** | Every encode generation loses detail, especially caption edges, grain, glow, and dark gradients. Always export once from the project/timeline; never upload a copy that passed through WhatsApp/Telegram/screen-recording — messaging apps recompress and often downscale, a top real-world cause of "blurry reel". |
| "Sharpen / add grain before export so compression keeps detail" | **Trade-off, taste-gated** | Mild sharpening can offset encoder softening on line art; heavy grain/noise is bitrate poison — the encoder spends its budget describing noise and starves faces/captions, and platform re-encode turns it to mush. If grain is the look (lofi preset), accept a higher bitrate need; do not add grain as a compression hack. |

### 20. Where quality actually dies — diagnostic ladder

When a posted reel looks soft, check in this order before changing
export numbers. Each rung is a different fix:

1. **Source** — soft/low-res clip, cover-crop upscale (§14), or a
   messaging-app copy of the clip. No export setting rescues this.
2. **Canvas** — wrong ratio inherited from first clip (§12), clip
   stretched, fg fitted small then exported small (§18).
3. **Export** — below-canvas resolution, low/code-rate-starved
   bitrate, VFR instead of constant fps, HDR remap, wrong colour
   range/tags (washed blacks or crushed shadows = range/tag fault,
   not bitrate).
4. **Transfer** — file reached the phone via a compressing app or a
   space-saving cloud copy instead of the original master.
5. **Upload** — Instagram "Upload at highest quality" off (Profile →
   Menu → Media quality / Data usage and media quality; label
   varies), data-saver/"use less cellular data" on, or a weak
   connection during upload. Sources consistently report this
   toggle as the single most common fixable cause; it can reset
   after app updates/reinstalls, so recheck rather than assume.
   Higher-quality upload takes longer — say so, do not hide it.
6. **Playback** — viewer-side connection/data-saver serves a lower
   rung. Check the same post on Wi-Fi/another device before
   re-exporting anything; a reel that is sharp on Wi-Fi was never
   an export problem.

Anime-specific encoder stress, in order of fragility: thin caption
outlines and small text, red-on-black / saturated colour edges
(chroma is stored at quarter resolution in yuv420p — pure-red thin
lines bleed first; keep lyric text white/light with dark outline,
never thin red on black), dark gradients and aura glow (banding),
speed lines and confetti-like detail (bitrate starvation), film
grain (§19). If a test export must be judged, judge these frames,
not a static close-up.

### 21. Canvas decisions that are secretly export decisions

- **Fill bars spend bitrate.** A moving blurred background (§3) is
  real motion the encoder must describe; a static colour/gradient
  (§§4–5) is nearly free. For a long or bitrate-capped reel
  (full-song), colour/gradient fill buys bits for the foreground.
  Mirror fill (§6) is the most expensive fill — full-detail motion
  in the bars.
- **Caption size is a compression decision.** Word-pop captions at
  large size with thick outline survive re-encode; small thin
  captions at the same bitrate dissolve. Safe-zone placement (§8)
  plus survivable stroke weight, together.
- **Frame rate is authored, not exported.** Beat cuts, velocity
  ramps, and caption pops are timed on the 30fps grid; a 60fps
  export of that grid is duplicates (§19). A genuine 60fps edit
  must be authored at 60 from the start — a different pipeline
  setting, not an export toggle.
- **Cover is a separate export.** First frame doubles as thumbnail
  if no cover is set; grid/feed crops (§8) apply. Export the cover
  still from the master timeline, not a screenshot of the preview.
- **One master, labelled derivatives.** Master (upload) / review
  (small, for verdict) / proxy (edit) are three files with three
  jobs. The folklore failures above mostly come from uploading a
  derivative. Naming/status discipline lives in
  `CAPCUT-AI-EXPORT.md` — the canvas rule is simply: never let a
  derivative inherit the master's name.

### 22. Our export settings — honest state vs target

Updated 2026-12-16 (Batch 49B/50A): `templates/render_template.py`
now has `--master`. Default encode is bit-identical to before;
`fast_reel.py` does **not** have `--master` yet — do not claim it does.

| Setting | Default (review/test) | `--master` (upload) | Target / note |
|---|---|---|---|
| Canvas / fps | 1080x1920, constant 30 | same | 1080x1920/30 |
| Codec / profile | libx264 yuv420p, profile unpinned | **High profile pinned** | H.264 High yuv420p |
| Rate control | CRF 20, `ultrafast` (`--preset` overridable) | CRF 20, `medium`, maxrate 14M / bufsize 28M | VBV caps peaks; CRF still decides average size |
| GOP | x264 default | exactly 60 (2s @30fps, `keyint_min 60`, `sc_threshold 0`) | ~2s |
| Colour tags | not written | bt709 primaries/transfer/space via `-color_*` + `-x264-params` VUI pin | SDR Rec.709; **tags only, no conversion** — source assumed bt709 |
| Audio | AAC 192 kbps, rate inherits source | AAC 192 kbps, **48 kHz forced** | AAC-LC 48 kHz |
| Fast-start | `+faststart` | `+faststart` | required |
| Report | `encode_mode: default` | `encode_mode: master` | dry-run + render JSON + stdout |

Rules:
- Review/test-batch renders: default (speed). Final upload: `--master`.
- `--master --preset <not medium>` is a fail-fast error (never silently
  ignored); `--preset medium` with `--master` is accepted.
- Master does not guarantee <100 MB: a long full-song reel at CRF20/14M cap
  can still exceed it — decide per reel and tell the user (see
  CAPCUT-AI-EXPORT.md file-size math).
- Still `ffprobe` + full phone watch before calling a master ready.
  Report the file actually made, never the target table as the render.
- A/B folklore tests only same-source/same-route, proposed never run
  unasked on the user's channel.

### Sources for B48-C (paraphrased; URLs verbatim)

Export settings / folklore:

- https://cliplint.com/capcut-export-settings
- https://knowledge-arrow.com/capcut-export-settings-reels-tiktok-shorts/
- https://creatorsoftoday.com/learn/creation/capcut-export-settings-instagram-reels
- https://editwithstitch.com/blog/capcut-for-instagram-reels
- https://iimagined.ai/blog/instagram-reels-export-settings
- https://www.cloudspress.com/step-by-step-tutorial-to-get-the-highest-video-quality-in-capcut/
- https://inkroy.com/learn/best-capcut-export-settings
- https://capcutmods.com.co/capcut-export-settings/
- https://blogwolf.com/7-capcut-export-settings-you-should-be-using-for-youtube-ig-reels/amp/

Upload quality / blurry-reel diagnosis:

- https://selestl.com/blog/how-to-fix-blurry-instagram-reels-and-stories-the-ultimate-high-quality-upload-guide
- https://arch2video.com/blog/instagram-video-blurry-upload-hd-fix
- https://saveitbro.com/guides/why-instagram-reels-look-blurry
- https://mrjarvis.in/how-to-fix-instagram-reel-quality-drop-after-upload/
- https://vantr.app/guides/publishing/instagram-video-quality-downscaling-guide
