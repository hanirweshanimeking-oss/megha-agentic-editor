# CAPCUT EFFECTS — style lessons → original ffmpeg approximations

Date: 2026-12-16. For anime reels in this skill only. Companion:
`CAPCUT-OVERLAYS.md` (layers placed over the clip — procedural
overlay/sticker recipes); this file is effects on the clip itself.

## Boundary (non-negotiable)

- **Style lessons only.** Nothing here downloads or copies CapCut templates,
  effects, stickers, fonts, music, overlays, or Pro assets. No paid service,
  no installs. Every chain below is an original ffmpeg approximation of a
  *visual idea* (shake, glow, grain…), written for this machine.
- Effect *names* below are generic descriptions of what editors do, learned
  from public category/trend write-ups (Sources). They are not CapCut assets
  and must not be presented as "the CapCut effect".
- Where ffmpeg cannot honestly do the thing (AI segmentation, depth,
  tracking), the row says **NO HONEST FFMPEG EQUIVALENT** — do not fake it
  with a blur and call it done. Use a different, motivated treatment or ask.
- Read `TASTE.md` first. This catalog does not override it: motivated
  effects only, one consistent treatment, contrast/restraint, no flash or
  shake spam, money shot saved for the payoff.

## How to read this file

Modes: **P** = pure edit / beat-sync (Montagem phonk, no narration) ·
**L** = lyrics / elegant song reel · **S** = story-voice reel ·
**M** = manga-panel edit. "Use" = fits that mode; "avoid" = usually breaks it.

Conventions: canvas 1080×1920 @30fps unless noted; `t` = segment-local
seconds (apply chains to a trimmed segment, then concat/xfade — safer than
timeline `enable=` on filters that may not support it); intensities are for
1080-wide output, halve pixel values at 540-wide preview. All filter names
below were verified present on this machine with `ffmpeg -filters`
(2026-12-16), including `chromashift` and `rgbashift`.

Global taste limits (apply to every row):

1. One hero effect per beat; stack at most 2 subtle ones (e.g. glow + grain).
2. Impact effects live 0.1–0.45s and decay to zero; a constant effect is a
   grade, not an effect — decide which it is.
3. Face/eyes stay readable at the peak frame. If the frame sheet hides the
   character, intensity is too high, whatever the slider says.
4. Effect direction = clip motion direction; effect peak = measured beat
   (see `BEAT-SYNC.md`), not "near" the beat.
5. Verify every render: ffprobe specs + frame sheet at effect start/peak/end
   + `taste_check.py`. Row "Verify" notes are the extra check for that effect.

## Tested chains (synthetic lavfi, 2026-12-16, tests deleted after)

Three chains were rendered on `testsrc2=size=540x960:rate=30:duration=2`
in `/tmp`, probed (h264, 540×960, 30fps, 60 frames, 2.000s each), decoded
clean with `ffmpeg -f null`, then deleted. They prove syntax, not taste —
taste is judged on real clips via the frame sheet.

1. **Glow/bloom** — `split[a][b];[b]gblur=sigma=18,eq=brightness=0.08:saturation=1.35[glow];[a][glow]blend=all_mode=screen:all_opacity=0.55,eq=contrast=1.05:saturation=1.08`
2. **Shake + RGB split** — `scale=583:1037,crop=540:960:(in_w-out_w)/2+7*sin(2*PI*t*16)*exp(-3*t):(in_h-out_h)/2+5*cos(2*PI*t*19)*exp(-3*t),rgbashift=rh=6:bh=-6:edge=smear,eq=contrast=1.08:saturation=1.15`
3. **Retro VHS/film (hand-built doc chain, not the engine `retro` or `vhs` overlay)** — `eq=saturation=0.72:contrast=1.06:brightness=0.02,chromashift=cbh=4:crh=-4:edge=smear,noise=alls=14:allf=t+u,vignette=PI/5,curves=all='0/0.04 0.5/0.52 1/0.96'`

---

## 1. Impact (shake, flash, dark, punch, velocity)

Anime use: the drop, a punch landing, eye-open reveal, transformation beat.
This is the most abused group — CapCut trend edits shake *on* the bass hit
and decay; they do not shake the whole clip.

| Effect | What it does / when anime editors use it | ffmpeg approximation (original) | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Camera shake / jitter | Frame vibrates a few px, decaying; on drop, impact frame, roar | Tested chain 2: `scale=iw*1.08:ih*1.08,crop=1080:1920:(in_w-out_w)/2+14*sin(2*PI*t*16)*exp(-3*t):(in_h-out_h)/2+10*cos(2*PI*t*19)*exp(-3*t)` | ≤16px at 1080w, decay `exp(-3t)` or faster, 0.25–0.45s, max ~1 per 2 beats | P use; L/S avoid except one payoff hit | Peak frame still readable; no black edge (overscan covers travel) |
| Skew / rotational shake | Frame tilts ±1–3° with shake; villain laugh, unhinged moment, manga impact | `scale=iw*1.1:ih*1.1,rotate=a='0.035*sin(2*PI*t*12)*exp(-3*t)':ow=1080:oh=1920` then centre-crop | ≤2° (0.035 rad), once per reel section | P/M use; L avoid | Corners never show background; horizon returns level |
| White flash | 1–3 frames blow to white; drop, power-up, cut disguise | **Preset-real in 3/49** via `flash{heroes,beats,strength,min_gap_beats}` (`capcut-countdown-drop` 2 heroes/0.5 beat/0.45/min-gap 6, `transformation-loop` 2/0.5/0.4/min-gap 8, `capcut-food-warm-pop` 1/0.5/0.35/min-gap 8): raised-cosine `eq` brightness envelope centred on the incoming beat, peak = `strength`, zero at window edges; opt-in elsewhere via preset copy (no `--flash` CLI), stills may be heroes, no voice mode, lyrics ≤0.35. Hand-built alternative: segment `eq=brightness='0.55*exp(-14*t)':eval=frame` or `xfade=transition=fadewhite:duration=0.12` between clips (`capcut-flash-glow-reveal` ships only the latter + grade, no `flash{}`) | Peak ≤0.6 brightness add, ≤0.15s, never on consecutive cuts (no flash spam) | P use sparingly; L one at climax; S avoid | `signalstats` YAVG spike only at intended beat; no clipped face for >3 frames |
| Dark flash / blink cut (dark-beat envelope) | Frame dims toward black on the incoming beat; the "dark beat" before payoff | **Preset-real in 3/49 (checked 2026-12-16)** via `dark{heroes,beats,strength,min_gap_beats}` (defaults 3/0.5/0.5/4; `capcut-dark-villain-aura` 2/0.5/0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap 8, `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8): factor `1-strength*raised-cosine` centred on the incoming beat, minimum `(1-strength)` on the beat frame, gated `geq` dimming toward black/neutral (no hue shift); opt-in elsewhere via preset copy, stills eligible, voice banned, layout excluded, lyrics strength ≤0.35, `dark` absent = legacy bit-identical, report `dark_slots`. Flash+dark on one slot compose multiplicatively with a per-slot warning. Honest cost: gated `geq` frames are expensive at 1080×1920 (~4s/5 frames measured). Hand-built alternative: `fade=t=out:st=…:d=0.12` + hard cut / `fadeblack` join | `strength` 0–1 hard limit; taste warning >0.85 (near-black — face must survive or it is a story beat, not seasoning); never consecutive-beat spam (respect `min_gap_beats`) | P use; L ≤0.35 only; voice/S banned | `dark_slots` in report; `blackdetect`/sheet shows only the planned dip, no hue shift |
| Zoom punch / shockwave feel | Fast scale-in settling out; reveal, punch zoom on eyes | `scale=iw*1.25:ih*1.25,crop=1080:1920` with crop size eased via segment `zoompan=z='1.25-0.25*min(t/0.3,1)':d=1:s=1080x1920:fps=30` on stills; for moving clips prefer scale+crop expressions | 1.15–1.35× max, settle ≤0.35s, direction toward face | P/M use; L slow version only | No zoompan jitter on moving footage; face stays in frame |
| Speed ramp / velocity | Clip eases slow→fast (or reverse) so action peak lands on beat; core of trend edits | Segment split + `setpts=PTS/0.55` (slow) / `setpts=PTS/1.6` (fast), `framerate=fps=30` to smooth slow part; one curve copied to every clip (TASTE rule) | Anchor 100%, slow 0.4–0.7×, fast ≤1.6× short; same treatment all clips | P use; L gentle 0.8–1.2×; S avoid on dialogue | Beat offset reported in ms; no duplicated-frame stutter in slow part |
| Freeze hit / reverse hit | 3–6 frozen frames or brief reverse on impact, then resume | `trim` + `loop=loop=4:size=1` freeze insert; `reverse` on a 0.2–0.4s sub-segment | ≤0.2s freeze; reverse only if motion reads backwards cleanly | P/M use; S avoid | Audio beat still aligns after insert (re-measure) |
| Whip / directional blur cut | Frame smears sideways into next clip; fast montage, motion-matched cuts | `xfade=transition=smoothleft:duration=0.25` (or right/up/down matching motion) + `boxblur=lr=18:lp=2` on boundary segment | 0.2–0.35s, direction = subject motion, not random rotation | P use; L/S smooth fade instead | No direction mismatch on frame sheet |

## 2. Glow / light

Anime use: aura, glowing eyes, neon city, romantic backlight. Glow sells
"power" — but full-frame bloom on every clip reads cheap; glow the
highlights/character, keep blacks black.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Soft glow / bloom | Highlights bleed light; aura reveal, dreamy close-up, drop frame | Tested chain 1 (scale sigma to width: `gblur=sigma=24` at 1080w, `blend=all_mode=screen:all_opacity=0.35–0.6`) | Opacity ≤0.6, only on lit clips; dark clips get halo row below | P/L use; S one reveal | Blacks stay black on sheet; no milky wash over face |
| Edge / neon outline | Glowing contour line around character; neon-mask trend, villain silhouette | Partial: `split[a][b];[b]edgedetect=mode=colormix:high=0.25,gblur=sigma=3,hue=s=1.6[edge];[a][edge]blend=all_mode=screen:all_opacity=0.7`. True body-tracked outline = **NO HONEST FFMPEG EQUIVALENT** (needs segmentation) | Edge opacity ≤0.7; busy backgrounds will edge-glow too — pick clean clips | P/M use on clean shots; L avoid | Sheet: outline follows character, not background clutter |
| Aura / halo | Coloured light field behind character; power-up, dark villain | **Engine-real, preset-real:** `overlay{type:aura}` fixed-violet radial wash under text, face-clear centre ellipse, strongest edges/bottom, screen blend (`CAPCUT-OVERLAYS.md` §4); preset-real in `capcut-slowed-aura` at aura@0.35 (preset JSON checked 2026-12-16, overlays 8→9/49, then travel+nature 9→11/49, then food+alt 11→13/49). Hand-built alternative for other hues: `split[a][b];[b]gblur=sigma=40,eq=saturation=1.8:brightness=0.05,colorbalance=bm=0.25[halo];[a][halo]blend=all_mode=screen:all_opacity=0.5` | ≤0.5 opacity (engine + taste_check warning above, not an error); fixed violet only in engine — other hues are hand-built; **not a subject matte/rim** (off-centre/edge subject tinted; matte route `CAPCUT-MASK.md` B44-C) | P use; S climax only | Centred face untinted; violet matches colour world; never sold as rim/matte |
| Light leak | Warm streaks wash across frame; nostalgic/romantic transition | Original gradient: `gradients=s=1080x1920:c0=0xFF9A3C:c1=0x000000:x0=0:y0=0:x1=1080:y1=600:d=2` as overlay, `blend=all_mode=screen:all_opacity=0.25`, fade in/out | Opacity ≤0.3, ≤1s, warm only on warm scenes | L use; P rare; S avoid | No hard gradient edge visible |
| Lens flare / starburst | Bright point throws rays; eye glint, sun, energy ball | **NO HONEST FFMPEG EQUIVALENT** for tracked flare. Static approximation only: small `gradients` radial + screen blend at a *fixed* bright point, ≤0.4s | Never chase a moving point by hand-keyframing badly; skip instead | P/L rare | Flare sits exactly on the bright source or is removed |
| Sparkle / bling | Twinkling points on eyes/jewellery; cute/romantic edits | **NO HONEST FFMPEG EQUIVALENT** (tracked particles). Do not scatter random dots | — | L would use; skip in ffmpeg | Absence is the honest result; note it, don't fake |
| Cross flash / light sweep | Bright band sweeps across; reveal wipe with light | `drawbox` white band moving via `x='-400+2200*t'` + `gblur` on a split layer, screen blend 0.5, 0.3s | One sweep per section, direction matches cut | P/M use | Band exits frame fully; no lingering stripe |

## 3. Retro / film

Anime use: memory/flashback, lo-fi sad edit, manga nostalgia, VHS horror.
Retro is a *whole-reel or whole-section* look — one retro clip in a clean
reel reads as a mistake unless it's a marked flashback. Engine reality
(2026-12-16): `overlay{type:retro}` is engine-real — sepia+grain+
vignette+contrast in one opacity-scaled chain, >0.5 taste warning not
an error (`CAPCUT-OVERLAYS.md` §4). Retro itself has **no** tracking
lines, scratches, flicker, chroma fringing, or date stamp, never
claimable as VHS — the tape core is the separate `overlay{type:vhs}`
(engine-real opt-in, §3 row below); scratches/camcorder rows stay
doc-only hand-built recipes.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Film grain | Animated speckle; texture over flat digital anime, sad/lo-fi | `noise=alls=8:allf=t+u` (subtle) to `alls=18` (heavy) | ≤12 for lyrics (text must stay clean), ≤20 P | L/P/M use; S light only | Grain moves (temporal), captions still crisp |
| Retro film / faded stock | Lifted blacks, warm fade, soft contrast; memory, old-photo feel | **Engine-real:** `overlay{type:retro}` (sepia matrix interpolated by opacity + contrast `1+0.15*opacity` + saturation/brightness fade + vignette `opacity*PI/4` + grain `round(opacity*24)` last, under text); hand-built alternative: `curves=all='0/0.08 0.5/0.54 1/0.94',eq=saturation=0.8,colortemperature=temperature=5200` | Opacity ≤0.5 (engine taste warning above, not an error); one retro recipe per reel, don't stack sepia/grain/vignette twice or with VHS row | L/M use; P section only | Skin not orange; blacks lifted evenly |
| VHS / analog tape | Tracking band, scanlines, chroma fringe, slight flicker; horror, 90s nostalgia | **Engine-real, preset-real:** `overlay{type:vhs}` one stage under text — feathered tracking-noise band (~9% height) travelling down at 0.12 heights/s + scanlines (dark row every 2, black@0.35*opacity) + `rgbashift` fringe (max(1,round(3*opacity*W/1080))px) + 0.7Hz flicker (amplitude 0.03*opacity, capped 0.03); preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49 at that switch, grain preset count 2→1; slowed-aura aura@0.35 later took overlays to 9/49, then travel+nature 11/49, then food+alt 13/49, total changing, recheck). Hand-built chain 3 + `gblur=sigma=1` softness remains the doc-only alternative. `overlay{type:retro}` is **not** this | Opacity ≤0.5 (engine taste warning above, not an error); full-section only, explicit request; **no date stamp/head-switch/dropout/scratches/tear/wobble/softness** in the engine type | P/M use; L sad variant ok; S flashback only | Band travels/wraps, fringing visible but faces not smeared, flicker shallow |
| Old film scratches/dust | Vertical lines, dust specks, flicker | Partial: `noise=alls=10:allf=t,eq=brightness='0.03*sin(2*PI*t*7)':eval=frame` flicker; real scratch lines = drawbox 1px columns at random x per segment (original, sparse) | Flicker ≤±0.04; scratches ≤3 lines | M/L use | No seizure-rate flicker; check sheet + play |
| Halftone / manga dots | Dot-screen print texture; manga-panel trend, comic impact | Partial: `edgedetect=mode=wires` overlay at low opacity + grain approximates print feel; true halftone screening = **NO HONEST FFMPEG EQUIVALENT** in one filter | Overlay opacity ≤0.35, ≤0.5s hits or M sections | M use; P hit only | Dots/edges don't moiré at 1080×1920 |
| Sepia / 80s warm | Brown-gold monochrome-ish grade; past timeline | Engine `overlay{type:retro}` uses this classic sepia matrix interpolated from identity by opacity (plus grain/vignette/contrast — use it when the full film look is wanted); sepia-only hand-built: `colorchannelmixer=rr=0.393:rg=0.769:rb=0.189:gr=0.349:gg=0.686:gb=0.168:br=0.272:bg=0.534:bb=0.131,eq=saturation=0.85` | Flashback/past only, consistent | S/L use | Clearly "past" vs present grade |
| Camcorder frame / date stamp | Border + REC/date text; found-footage, diary | Original: `drawbox` border + `drawtext` with *our own* text/date (never copied overlay art), mono font from system | Only if story is camcorder; date must be story-true | S/M rare | Text legible, not covering face |

## 4. Blur / focus

Anime use: dream/memory, focus pull to eyes, hiding a cut, depth. Blur is
also the honest tool for "background blur" *without* subject isolation —
full-frame or edge blur, not fake AI depth.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Gaussian / dream blur | Whole frame softens; dream, fainting, memory dissolve | `gblur=sigma=12–30`, ramp by segment split + xfade `hblur` | Sigma ≤30; return to sharp on beat | L/S use; P transition only | Sharp frame lands exactly on beat |
| Motion blur | Smear along movement; speed ramps, whip pans, shake polish | `tmix=frames=3:weights='1 2 1'` or `tblend=all_mode=average` on fast segment; true optical-flow shutter blur = **NO HONEST FFMPEG EQUIVALENT** (this is frame blending, label it so) | 3 frames max or ghosting doubles faces | P use; L avoid | No double-face ghost on sheet |
| Zoom / radial blur | Streaks radiating from centre; impact, tunnel, reveal | Partial: scale-up + `gblur` + screen blend of scaled copy approximates centre streaks; true radial blur = **NO HONEST FFMPEG EQUIVALENT** | ≤0.3s hit only | P use | Centre (face) stays sharpest |
| Background blur / bokeh | Subject sharp, background creamy; portrait focus | Subject-isolated version = **NO HONEST FFMPEG EQUIVALENT** (needs segmentation). Honest alternative: edge/vignette blur — `split[a][b];[b]gblur=sigma=25[bg];[a]alphamerge` with radial mask via `geq` alpha, overlay centre sharp | Mask feather wide; never claim "AI background blur" | L/S alternative only | No halo ring around character |
| Blur edge / tilt-shift | Top/bottom (or edges) blur, centre band sharp; miniature, focus band | Two `crop`+`gblur` strips overlaid top/bottom with feathered `geq` alpha, or vignette-blur above | Band must contain eyes | L/M use | Blur boundary invisible |
| Focus pull (blur in/out) | Soft → snap sharp; shot-life opener, eye reveal | Segment A `gblur=sigma=18`, `xfade=transition=hblur:duration=0.3` into sharp segment B | Snap ≤0.35s (TASTE: start soft, snap ~0.3s) | P/L/S use | Sharp frame = beat/eye-open frame |
| Oblique / swoosh blur | Diagonal directional smear; trend intros, fast slide | `boxblur=lr=24:lp=2` + slight `rotate` on boundary segment, or xfade `smoothleft/right` | ≤0.3s, direction = motion | P/M use | Smear direction matches cut direction |
| Soft skin / beauty blur | Skin smoothed, edges kept; portrait polish | `smartblur=lr=3:ls=0.6` or `bilateral=sigmaS=4:sigmaR=0.08` very light; anime faces rarely need it | Barely visible; never plastic | L rare; P/S avoid | Line art still crisp |

## 5. Distortion / glitch

Anime use: villain/corruption, signal horror, phonk aggression, manga
impact. Glitch is punctuation — one hit, then clean footage makes it read.
Engine reality: true RGB split is preset-real in 3 of 49 presets
(`capcut-glitch-rgb`, `fast-beat`, `montagem-phonk`) via
`glitch{heroes,beats,rgb_shift,slice}` → time-gated `rgbashift`
centred on the incoming beat, pure-edit only. Band-slice
`slice=true` is engine-real in the same window, before
`rgbashift` (fringe follows the displaced bands): fixed 8
horizontal bands, even +dx / odd -dx, dx = `2*max(rgb_shift,8)`px
at 1080w scaled (even, min 2), edges smear-clamped, never
wrapped; slice-only (`rgb_shift=0`) works, and `slice`
absent/false is the legacy `rgbashift`-only chain bit-identical.
Enabled in `capcut-glitch-rgb` (with RGB) and slice-only in
`capcut-alt-double-exposure-dissolve` (1/0.5/`rgb_shift:0`), so
`glitch{}` preset-real in 4 of 49 and `slice=true` in 2 of 49;
`fast-beat`/`montagem-phonk` keep `slice=false`. Honest limits:
fixed 8 bands, horizontal only, smear edges, no datamosh. Freeze
accents are preset-real in 7 of 49 (see `templates/CAPCUT-TEMPLATES.md` §6 B5/B6).

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| RGB split / chromatic aberration | Colour channels offset, fringed edges; drop hit, VHS, corruption | `rgbashift=rh=8:bh=-8:edge=smear` (1080w) decaying via segment + clean segment xfade; or `chromashift=cbh=6:crh=-6` softer | ≤10px, ≤0.3s per hit | P/M use; L avoid | Fringe gone after hit; no permanent offset |
| Signal glitch / slice | Horizontal bands jump sideways; horror, hacked screen | **Engine-real:** `glitch.slice=true` — fixed 8 horizontal bands, even +dx / odd -dx (dx = `2*max(rgb_shift,8)`px at 1080w scaled), gated to the beat-centred hero window before `rgbashift`, smear-clamped edges, slice-only `rgb_shift=0` works, pure-edit only; enabled in `capcut-glitch-rgb`. Hand-built alternative: 3–5 `crop` bands, `scroll=horizontal=±0.01–0.03` or crop-x offset, `vstack` | Hero-window hits only, ≤2 hits per reel preferred; fixed 8 bands, horizontal only, no datamosh | P/M use; S horror beat | Bands realign perfectly after (outside the window untouched) |
| Pixelize / mosaic | Blocky censor/digital break; identity hide, glitch cut | `scale=iw/12:ih/12:flags=neighbor,scale=1080:1920:flags=neighbor` segment; or xfade `pixelize` | Block ≥8px to read; ≤0.4s | P/M use | Return to full res is clean |
| Wave / twirl warp | Image ripples or swirls; dream, portal, drunk POV | `displace` with generated gradient maps (3-input) for wave; true twirl = **NO HONEST FFMPEG EQUIVALENT** as a simple chain — skip or use rotate+scale pulse | Subtle displacement only; faces distort last | S dream rare; P avoid | No melted face on sheet |
| Wide-angle / fisheye punch | Centre bulges, edges stretch; trend intro, comedy, impact | `lenscorrection=cx=0.5:cy=0.5:k1=-0.25:k2=0.05:i=bilinear` ramped by segment | k1 ≥ −0.35; ≤0.5s or comedy section | P/M use; L avoid | Straight lines bend intentionally, face not grotesque |
| Mirror / kaleidoscope | Symmetrical split image; abstract, manga symmetry, loop | `crop=iw/2:ih:0:0,split[a][b];[b]hflip[c];[a][c]hstack` (mirror); true kaleidoscope = partial only via repeated mirror — label approximation | Section/loop only, not story footage | M/P use | Seam at centre invisible or intentional |
| Clone trail / echo | Ghost copies trail movement; speed, afterimage, aura dash | `lagfun=decay=0.92` (dark trails) or `tmix=frames=5:weights='1 1 1 1 1'` lighter; screen-blend delayed copy via `trim` offset | Decay 0.88–0.95; fast clips only | P use; L avoid | Trail behind subject, not ahead |
| Datamosh / melt | Frames smear into each other (codec abuse) | **NO HONEST FFMPEG EQUIVALENT** as a controllable filter; `tblend`/`lagfun` smear is a different look — name it smear, not datamosh | — | — | Don't promise it |

## 6. Colour / filter (grades)

Anime use: one colour world per reel (TASTE). A grade is chosen once,
copied to every clip, and only broken for a marked dark/flashback beat.
These are original recipes, not copied filter presets.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Vivid anime pop | Saturated, punchy, clean; default pure-edit grade | `eq=contrast=1.08:saturation=1.18,vibrance=intensity=0.25,unsharp=5:5:0.6` | Saturation ≤1.3 total; skin/line art not clipping | P use | Sheet: colours rich, whites not blown |
| Dark villain / low-key | Crushed blacks, cold shadows, one accent colour; aura edits | `curves=all='0/0 0.25/0.16 0.7/0.62 1/0.92',eq=saturation=0.9,colorbalance=bs=0.15:bm=0.1` + selective accent below | Face still readable; dark ≠ invisible | P/S villain | Eye/face detail survives on phone brightness |
| Warm cinematic | Golden highlights, teal-ish shadows; romantic, sunset | `colortemperature=temperature=4800,colorbalance=rh=0.12:bh=-0.1,eq=contrast=1.05:saturation=1.05` | One temperature per reel | L/S use | Whites warm, not yellow |
| Cool / night blue | Blue shadows, clean highlights; night city, sad | `colortemperature=temperature=7500,colorbalance=bs=0.18:bm=0.08,eq=saturation=0.95` | Don't blue the skin | P/L night | Skin neutral-ish vs blue bg |
| Mono / B&W manga | Black-and-white, high contrast; manga trend, grief, flashback | `hue=s=0,eq=contrast=1.15:brightness=0.02` or `monochrome` variant; add grain row | Whole section; contrast ≤1.25 | M/L/S use | Greys separate character from bg |
| Selective colour / duotone | One colour stays, rest grey (red eyes, golden kite); motif pop | `chromahold=color=red:similarity=0.18:blend=0.1` (tune colour) or `selectivecolor` for duotone push | Motif colour only; similarity tuned per clip | P/M/S motif | Only motif coloured; no grey skin patches |
| Faded pastel / dream | Low contrast, lifted, soft pastel; cute, memory, lo-fi | `curves=all='0/0.1 0.5/0.56 1/0.95',eq=saturation=0.75:contrast=0.95,huesaturation=saturation=-0.1` | Lyrics stay readable over it | L use | Text contrast check on sheet |
| Sharpen / clarity / "HD" | Crisp lines, local contrast; finishing pass | `cas=strength=0.5` or `unsharp=5:5:0.8:5:5:0`, optional `hqdn3d=2:1.5:3:2` before if noisy. AI upscale/enhance = **NO HONEST FFMPEG EQUIVALENT** | Once, at end; no halo outlines | All, finishing | No white halo on line art at 100% crop |
| Invert / negative flash | Colours flip 1–3 frames; horror, impact, manga shock | `negate` on 2–4 frame segment | ≤4 frames, ≤1–2 per reel | P/M horror | Returns to normal exactly on beat |

## 7. Overlay / frame

Anime use: framing device, atmosphere, speed/energy lines. Overlays must be
*generated by us* (drawbox/gradients/noise) or user-supplied — never
downloaded CapCut/sticker/overlay assets.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Letterbox bars | Black bars top/bottom, cinematic squeeze; dramatic beat | `drawbox=x=0:y=0:w=iw:h=140:color=black:t=fill,drawbox=x=0:y=ih-140:w=iw:h=140:color=black:t=fill`, animate h by segment | Bars ≤180px each; lyrics move inside frame | S/P dramatic | Captions not under bars |
| Film frame / border | Thin border, rounded feel, photo frame; manga panel, memory | `drawbox=x=24:y=24:w=iw-48:h=ih-48:color=white@0.85:t=6` (our own frame) | One frame style per reel | M/L use | Border even, not cropping faces |
| Speed lines | Radiating lines from centre; manga impact, dash | **Preset-real:** `overlay{type:speedlines}` in `capcut-speed-lines-anime` @0.35 (static procedural white radial rays, face-clear centre, under text); hand-built variant: original `geq` radial layer, screen blend ≤0.5 | Static rays, not animated/hand-drawn; opacity ≤0.5 | M/P use | Lines don't cross eyes (face-clear ellipse) |
| Particles: rain/snow/dust | Falling specks; mood, season, sad scene | Original: `noise` layer thresholded via `geq`/curves + `scroll=vertical` drift, screen blend low opacity; engine `overlay{type:particles}` preset-real in 2/49 presets as of 2026-12-16 (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15 spark dots not steam; birthday had switched to confetti, below); realistic tracked weather = **NO HONEST FFMPEG EQUIVALENT** | Opacity ≤0.35; density low | L/S mood | Particles don't read as compression noise |
| Confetti | Falling coloured pieces; birthday/party/celebration payoff | **Preset-real:** `overlay{type:confetti}` in `capcut-birthday-celebration` @0.35 (checked 2026-12-16; procedural axis-aligned coloured rectangles, quarter-res hash grid, fall + sway, screen blend under text; ~1.7× particles cost) | Opacity ≤0.4 (engine taste warning above, not an error); face-thinned, not face-clear; washes out on white; no rotation/flutter/paper physics or balloon shapes | P celebration | Pieces fall/sway, face + text readable, still visible on brightest frame |
| Retro film | Sepia faded-stock warmth + grain + vignette; memory, recap, flashback | **Engine-real:** `overlay{type:retro}` one opacity-scaled chain under text (sepia+grain+vignette+contrast; `CAPCUT-OVERLAYS.md` §4) | Opacity ≤0.5 (engine taste warning above, not an error); retro has no tracking lines/scratches/flicker/date stamp — tape look is the separate `vhs` type (§3, preset-real in `capcut-aesthetic-lofi` at vhs@0.35, checked 2026-12-16) | L/P/M memory/recap; S flashback | Past reads vs clean grade, face/identity colour survives, captions crisp |
| Smoke / fog wash | Soft drifting haze; villain entrance, dream | `perlin`/`gradients` layer, `gblur=sigma=30`, screen blend 0.2–0.35, slow `scroll` | Never hide face >1s | S/P entrance | Face emerges on beat |
| Gradient colour wash | Colour field over lower/upper frame; lyric readability, mood | `gradients` layer + `blend=all_mode=overlay:all_opacity=0.3` or drawbox black@0.35 behind text zone | Text zone only if for readability | L use | Lyrics readable, art not muddied |
| PiP / split screen | Two clips share frame; reaction, versus, before/after | `scale`+`overlay` PiP with drawbox border; `hstack`/`vstack`/`xstack` for split | One PiP max; both faces readable | S/P versus | No face cut by split line |
| Vignette | Darkened corners, centre focus; almost every grade | `vignette=PI/5` (soft) to `PI/4` (strong), or `vignette=a=0.6` style per build | Subtle default; strong only dark grade | All | Corners dark, centre untouched |

## 8. Mask / depth

Anime use: reveals, neon-mask trend, character pop-out, 3D photo zoom.
Geometric masks are honest ffmpeg; subject/depth masks are AI territory.
Mask-tracking/cutout workflow order, folklore to distrust, and our
honest routes (ffmpeg shape mask / anime-seg / PyMatting — the
segmentation routes catalogued, not installed): `CAPCUT-MASK.md`
B44-C (builds on B19-B). The `aura` overlay wash (§2) is not a
matte and does not close any row below.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Horizontal / shape mask reveal | Clip revealed through moving band/shape; manga intro, layered reveal | `crop` band + `overlay` with y animated by segment, feather via `geq` alpha mask + `alphamerge` | Feather 20–60px; reveal ≤0.6s, ease-out feel via segment timing | M/P use | Mask edge clean, no hard alias line |
| Mirror mask | Mirrored copy masked over original; neon-mask/symmetry trend | Mirror row (§5) + mask row above, rotate layer `rotate=a=0.6` before overlay if diagonal | One diagonal move, then settle | M/P use | Symmetry reads intentional |
| Chroma key | Green/blue screen removed; user-supplied keyed footage only | `chromakey=color=0x00FF00:similarity=0.18:blend=0.08,despill` (both verified present); `colorkey` alternative | Only on real key footage; tune per clip | S/P if footage exists | No green fringe on hair/edges |
| AI cutout / background remove | Subject isolated without green screen | **NO HONEST FFMPEG EQUIVALENT.** Needs segmentation (not installed/paid here). Alternative: geometric mask, chroma footage, or full-frame treatment | Never fake with blur and call it cutout | — | Report blocker plainly |
| Background replace / blur (subject) | New bg behind isolated subject | **NO HONEST FFMPEG EQUIVALENT** (same reason). Alternative: PiP, frame, gradient wash | — | — | As above |
| 3D zoom / parallax (photo) | Still photo gains depth, fg/bg move apart | True depth version = **NO HONEST FFMPEG EQUIVALENT**. Honest 2.5D approximation: blurred scaled bg layer + sharp fg crop layer moving at different `crop` rates — label 2.5D, stills only | Stills/manga panels only; movement ≤30px | M/L stills | No claim of real depth; edges don't tear |
| Body tracking outline / clone | Effect follows moving body | **NO HONEST FFMPEG EQUIVALENT** (tracking/segmentation). Edge-glow row is the honest static approximation | — | — | Don't promise tracking |
| AI stylize / face effects | Anime-ify, reshape, beauty AI, object removal | **NO HONEST FFMPEG EQUIVALENT** in ffmpeg. Grade/grain/edge rows are style, not AI stylize | — | — | Name the limit, offer grade alternative |

## 9. Text effects

Anime use: hook text, lyric captions, manga shout text. Rules from
`CAPTIONS.md`/`TASTE.md` outrank this table: real lyrics, word-synced,
small elegant text for elegant songs, max ~3 text animation families.
Fonts: system/user-supplied only — never downloaded CapCut fonts.

| Effect | What it does / when | ffmpeg approximation | Taste limit | Mode | Verify |
|---|---|---|---|---|---|
| Pop / scale-in | Word scales 0.8→1.05→1 on beat; hook, lyric hit | Render text layer (ASS via `ass` filter or drawtext per segment) scaled with `scale` expressions per segment; ASS `\fscx/\fscy` + `\t` is cleaner | Overshoot ≤1.08×; settle ≤0.25s | P/L hook | Word lands on vocal onset (see `VOCAL-ONSET.md`) |
| Fade / slide in-out | Gentle entrance/exit; elegant lyrics, story captions | ASS `\fad(120,120)` / `\move`, or drawtext `alpha='min(t/0.15,1)'` | 0.12–0.25s fades; no bounce in elegant mode | L/S use | Text readable ≥0.6s before exit |
| Typewriter | Letters appear sequentially; confession, chat, horror | ASS per-character timing or drawtext with substring by `t` (segment renders) | ≤12 chars/sec reading speed | S/M use | Full line readable before cut |
| Karaoke word highlight | Current word colours/scales as sung; lyric reels | ASS `\k` timing from measured vocal onsets, one accent colour = colour world | Highlight = real sung word, never guessed timing | L use | Spot-check 3 words against audio |
| Glow / outline / shadow text | Readable, styled text over busy art | ASS border+shadow+blur (`\bord`, `\shad`, `\blur`) or drawtext `borderw`+`shadowx/y`; glow = blurred duplicate layer screen blend | Outline thin; glow subtle; contrast first | All | Readable on brightest frame of clip |
| Shake / pulse emphasis | One word vibrates/pulses; shout, punchline | ASS `\t` scale pulse or segment x/y jitter ±3px decaying (like §1 shake, smaller) | One word, ≤0.4s | P/M shout; L avoid | Rest of line stays still |
| Curved / 3D / warped text | Text bends in space; trend titles | **NO HONEST FFMPEG EQUIVALENT** as live text; pre-rendered image we generate in code, then `perspective` warp, is an approximation — label it | Title only, not captions | M/P title | Letters not distorted unreadable |

---

## Choosing effects (quick routing)

- **Montagem pure edit (P):** velocity ramp + zoom punch + shake/RGB hit on
  drops + vivid or dark grade + vignette; glow only on payoff. Nothing else
  by default.
- **Elegant lyrics (L):** faded/warm grade + grain ≤12 + focus pull + soft
  glow + fade/karaoke text. No shake, no RGB, no flash spam.
- **Story voice (S):** clean grade + letterbox/dark beat + mask reveal;
  effects never compete with voice; captions first.
- **Manga panel (M):** mono/halftone-approx + mask reveal + speed lines +
  freeze/reverse hits + shout text pop.

If a requested look needs a **NO HONEST FFMPEG EQUIVALENT** row, say so in
one plain line, offer the nearest honest approximation from the same group,
and let the user choose — never silently substitute and call it the same.

## Sources (style/category lessons only; paraphrased, nothing copied)

- https://sheetly.org/cheatsheets/capcut
- https://www.pradumnafx.in/blog/trending-capcut-effects/
- https://aifordigitalmarketing.com/blog/capcut-effects-guide
- https://mycreativefx.com/blog/capcut-vfx-the-complete-guide-to-mobile-effects-for-tiktok-instagram-and-youtube-shorts
- https://universaledit.com/capcut-complete-guide/
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-09-effect-metadata-top150.md
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-04-filters.md
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-07-audio-music-intelligence.md
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-01-core-ui-navigation.md
- https://medium.com/@info.seoperson/10-advanced-capcut-transitions-to-make-your-tiktok-videos-go-viral-af114918d91d

---

## B22-B dated mapping — effect categories → engine gaps (2026-12-16)

Style-only paraphrase of the public category lessons above; no CapCut
template/effect/sticker/font/music/asset copied or downloaded, no paid
service, no installs. Counts below were read directly from the 49 preset
JSONs (Batch 48 recount 2026-12-16; modes pure-edit 31 / lyrics 9 /
voice 9; 31 distinct transition names, unchanged by food+alt) (incl. 6 tech-* voice presets: pop text in all 6, cool grade in
5 of 6, no freeze/glitch/flash/dark/split/overlay/shake/velocity heroes) in
`templates/presets/` and the supported fields in
`templates/render_template.py` on 2026-12-16. Status key: **have** =
preset-real in the engine today · **doc-only** = honest original ffmpeg
recipe in §§1–9 but no preset field, so it needs a hand-built chain ·
**gap** = no honest ffmpeg equivalent (say so, offer the nearest honest
alternative, never fake it). Denominators: `n/49` = presets;
transition-name counts are also given as `n/189` transition slots
(the summed `transitions[]` lengths across the 49 presets) — a
slot count must never be quoted over 49.

| Category (§) | Have (preset-real, of 49) | Doc-only (recipe exists, no preset field) | Gap / not implemented |
|---|---|---|---|
| 1 Impact | Shake heroes 5/49 (`shake{amp,decay,freq,angle_deg,heroes,min_gap_beats}`, decaying crop); velocity heroes 2/49 (`capcut-velocity-ramp`, `montagem-phonk`); freeze heroes 7/49; white-flash heroes 3/49 (`flash{heroes,beats,strength,min_gap_beats}` raised-cosine brightness envelope centred on incoming beat — `capcut-countdown-drop` 2/0.5 beat/0.45/min-gap 6, `transformation-loop` 2/0.5/0.4/min-gap 8, `capcut-food-warm-pop` 1/0.5/0.35/min-gap 8; stills eligible, no voice, lyrics ≤0.35); dark-beat heroes 3/49 checked 2026-12-16 (`dark{heroes,beats,strength,min_gap_beats}`, defaults 3/0.5/0.5/4 — `capcut-dark-villain-aura` 2/0.5/0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap 8, `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8; factor `1-strength*raised-cosine` centred on incoming beat, min `(1-strength)` on beat frame, gated `geq` toward black/neutral, no hue shift; strength 0–1 hard, taste warning >0.85, lyrics ≤0.35, voice banned, layout excluded, stills eligible, flash+dark multiplicative with per-slot warning, absent = legacy bit-identical, report `dark_slots`; gated `geq` expensive at 1080×1920, ~4s/5 frames measured); push-in pan 27/49; whip/smooth joins via xfade (`smoothleft` 20/189 slots in 17/49 presets, `smoothright` 7/189 in 7/49, `smoothup` 13/189 in 13/49, `smoothdown` 3/189 in 3/49, `zoomin` 36/189 slots in 16/49 presets); white/dark flash joins also as xfade (`fadewhite` 6/189 slots in 5/49 presets, `fadeblack` 3/189 slots in 2/49 presets) | Skew/rotational shake, zoom punch beyond push-in/`zoomin`, reverse hit | True shockwave distortion |
| 2 Glow / light | Whole-canvas `glow` overlay 2/49 (`capcut-dark-villain-aura` glow@0.6, `capcut-alt-double-exposure-dissolve` glow@0.35 threshold bloom — glow itself is not a coloured aura wash); `aura` overlay 1/49 (`capcut-slowed-aura` aura@0.35 checked 2026-12-16, fixed-violet radial wash, face-clear centre, >0.5 engine+taste_check warning, **not a subject matte/rim** — overlays 8→9/49, then travel+nature 9→11/49, then food+alt 11→13/49); `lightleak` overlay 2/49 (`capcut-cinematic-slow-zoom` @0.3, `capcut-travel-landscape` @0.18); `confetti` 1/49 (`capcut-birthday-celebration` confetti@0.35 checked 2026-12-16, procedural falling coloured rectangles, face-thinned not face-clear, screen blend washes on white, >0.4 taste warning, ~1.7× particles cost; `particles` type engine-real and now preset-real in 2/49 (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15; it was 0 after the birthday switch)) | Non-violet aura/halo tint wash (hand-built §2), edge/neon outline (clean shots), light sweep band | Tracked lens flare/starburst, tracked sparkle/bling, body-tracked neon outline/rim (segmentation — `CAPCUT-MASK.md` B44-C) |
| 3 Retro / film | `retro` overlay engine-real (sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49); `grain` overlay 1/49 (sad-piano @0.1; lo-fi switched grain@0.2 → vhs@0.35 checked 2026-12-16, overlays stayed 8/49 at that switch, slowed-aura aura@0.35 later 9/49, then travel+nature 11/49, then food+alt 13/49); B&W opening ratio 4/49 (`bw_first_ratio`, incl. alt 0.4); warm/cool grade flags (14/49, 20/49) | Scratches/dust, camcorder frame/date (own text only), VHS softness/wobble — retro has none of these; `vhs` overlay type engine-real, preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (tracking band/scanlines/fringe/0.7Hz flicker, >0.5 taste warning, checked 2026-12-16) | True halftone screening in one filter; VHS date stamp/head-switch/dropout/scratches/tear (not in the `vhs` type) |
| 4 Blur / focus | Blur-open 6/49 (`blur_open_s`, incl. alt 0.8s, constant `gblur` hold then xfade); `hblur` joins 11/189 slots in 11/49 presets; centre-portrait blurred-bg layout 1/49 (`voice-motivational`) | Dream blur ramp, focus pull, tilt-shift/edge blur, swoosh blur, light beauty blur | Subject-isolated background blur/bokeh, true radial/zoom blur, optical-flow motion blur (frame-blend `tmix` is the labelled approximation) |
| 5 Distortion / glitch | RGB split heroes 3/49 (`glitch{heroes,beats,rgb_shift,slice}` → time-gated `rgbashift`, pure-edit only; `glitch{}` preset-real in 4/49 incl. slice-only alt); band-slice `slice=true` engine-real (fixed 8 horizontal bands, even +dx / odd -dx, dx = `2*max(rgb_shift,8)`px at 1080w scaled, same beat-centred window before `rgbashift`, smear edges, slice-only `rgb_shift=0` works) and enabled in `capcut-glitch-rgb` + slice-only `capcut-alt-double-exposure-dissolve` (`slice=true` 2/49; `fast-beat`/`montagem-phonk` `slice=false`); dissolve joins 10/189 slots in 7/49 presets, `distance` 2/189 in 2/49 (alt superposition window is transition-only, no true double-exposure layer); slice-feel xfades `hlslice`/`vuslice` each 1/189 slots, both in 1/49 presets (`capcut-glitch-rgb`); `pixelize` xfade 1/189 slots in 1/49 presets | Pixelize segment, fisheye punch, mirror/kaleidoscope-approx, clone trail/echo, wave via `displace` | Variable-band/vertical slice, true twirl, datamosh/melt |
| 6 Colour / filter | Grade in 49/49 (`contrast/saturation/brightness`, `sharpen` 31/49, `vignette` 25/49, `warm` 14/49/`cool` 20/49, `hue` 1/49) | Dark villain curves, selective colour/duotone, faded pastel, invert flash, clarity (`cas`) | AI upscale/enhance; copied filter presets (never — original recipes only) |
| 7 Overlay / frame | Whole-canvas overlay 13/49 total (checked 2026-12-16, changing — recheck; `aura` in `capcut-slowed-aura` @0.35 fixed-violet face-clear wash, cap 0.5 warning, not a matte/rim, taking overlays 8→9/49, then travel+nature 9→11/49, then food+alt 11→13/49; `vhs` in `capcut-aesthetic-lofi` @0.35 (switched from grain@0.2, grain presets 2→1), `grain`, `lightleak`, `confetti` in `capcut-birthday-celebration` @0.35, `vignette`, `speedlines` in `capcut-speed-lines-anime` @0.35 static radial rays face-clear centre, `glow` in `capcut-dark-villain-aura` @0.6 + `capcut-alt-double-exposure-dissolve` @0.35 threshold bloom, `lightleak` in `capcut-travel-landscape` @0.18, `particles` in `capcut-nature-scenery-green` @0.12 + `capcut-food-warm-pop` @0.15; birthday switch particles→confetti kept 7/49 at that switch, particles preset count 1→0 at that switch (nature later 0→1, food 1→2); `retro` type engine-real, preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49); border 10/49; split layouts 4/49 (duo/manga3/grid4/tier4) | Letterbox bars, film frame, smoke/fog wash, gradient wash, PiP | Animated/hand-drawn speed lines (shipped speedlines are static procedural rays); realistic tracked rain/snow; confetti paper physics/rotation/flutter, balloon shapes, sticker library (confetti rectangles narrow, not close, that gap) |
| 8 Mask / depth | Geometric split/grid reveals via layout 4/49; `circleopen` xfade 5/189 slots in 4/49 presets (food pop joins), `circleclose` 3/189 in 3/49, `rectcrop`/`vertopen`/`horzopen` each 2/189 slots in 2/49 presets | Shape/band mask reveal, mirror mask, chroma key on real key footage, labelled 2.5D still parallax | AI cutout/background remove or replace, true 3D depth zoom, body tracking, AI stylize/face effects/object removal |
| 9 Text effects | Hook/line/ending drawtext in 49/49; pop text 37/49; title/line colour, size, position fields | ASS karaoke word highlight, typewriter, fade/slide, glow/outline/shadow beyond drawtext border, shake/pulse word | Curved/3D/warped live text (pre-rendered own image + `perspective` is the labelled approximation); downloaded fonts (never) |

### Engine gaps worth closing next (priority order, all original ffmpeg)

1. **Glow/aura hero field** (payoff-only, §2 recipe): **partly
   closed** — whole-canvas `glow` threshold bloom is preset-real
   (`capcut-dark-villain-aura` glow@0.6, `capcut-alt-double-exposure-dissolve` glow@0.35) and the fixed-violet
   `aura` wash is engine-real + preset-real (`capcut-slowed-aura`
   aura@0.35, face-clear centre, cap 0.5 warning, checked
   2026-12-16; overlays 13/49 after travel+nature 11/49 then food+alt). What remains is a *hero-gated*
   field (heroes/min-gap, pure-edit + one lyrics climax) and any
   non-violet hue; a tracked rim/outline is still a matte gap
   (`CAPCUT-MASK.md` B44-C), never claimable from the wash.
2. **Dark-beat envelope field** (§1): **closed** — both halves are
   preset-real. White-flash `flash{heroes,beats,strength,min_gap_beats}`
   in 3/49 (`capcut-countdown-drop`, `transformation-loop`, `capcut-food-warm-pop`), and the
   negative dark dip `dark{heroes,beats,strength,min_gap_beats}`
   (defaults 3/0.5/0.5/4) in 3/49 checked 2026-12-16
   (`capcut-dark-villain-aura` 2/0.5/0.6/min-gap 8,
   `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap 8,
   `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8): factor
   `1-strength*raised-cosine` centred on the incoming beat, minimum
   `(1-strength)` on the beat frame, gated `geq` dimming toward
   black/neutral (no hue shift); strength 0–1 hard, taste warning
   >0.85, lyrics ≤0.35, voice banned, layout excluded, stills
   eligible, flash+dark compose multiplicatively with a per-slot
   warning, absent = legacy bit-identical, report `dark_slots`.
   Honest cost: gated `geq` frames are expensive at 1080×1920
   (~4s/5 frames measured) — budget render time, do not wallpaper
   it. `fadeblack` joins (3/189 slots, 2/49) remain the through-black
   join, a different tool from the hero-slot dip.
3. **Band-slice `glitch.slice=true`** (§5): **closed** — fixed 8
   horizontal bands (even +dx / odd -dx, dx = `2*max(rgb_shift,8)`px
   at 1080w scaled) in the same beat-centred hero window, before
   `rgbashift`, smear-clamped edges, slice-only `rgb_shift=0`
   works, pure-edit only; enabled in `capcut-glitch-rgb` (with RGB)
   and slice-only in `capcut-alt-double-exposure-dissolve`
   (`slice=true` 2/49, `glitch{}` 4/49, true RGB 3/49). Bands
   realign exactly outside the window. What remains is only
   variable-band/vertical slice and datamosh — neither is this
   field, and neither may be claimed from it.
4. **Retro section field** (§3 faded/sepia as one validated choice):
   **closed for retro film** — `overlay{type:retro}` is engine-real
   (sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning
   not error; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49). One recipe per reel, never stacked
   with a second sepia/grain/vignette grade. **VHS is not closed by
   retro** — it is closed separately by `overlay{type:vhs}` (§3:
   tracking band/scanlines/fringe/0.7Hz flicker, cap 0.5 warning,
   opt-preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1)); head-switch/dropout/
   scratches/date stamp/tear remain gaps, explicit request only.
5. **ASS text route** (§9): karaoke/typewriter/glow text stays doc-only
   until an ASS path exists beside drawtext; lyric timing must come from
   measured vocal onsets, never guessed.

Everything in the **gap** column stays a plain spoken limit with the
nearest honest alternative offered (§§2/4/5/8) — closing the
remaining items above does not change that, and no item above
justifies copying an asset, a preset look, or a font.

---

## B29-C dated body-effects lessons — honest gaps (2026-12-16)

Style-only paraphrase of public write-ups on body effects; no CapCut
template, effect, sticker, font, music, overlay, or Pro asset copied or
downloaded, no paid service, no installs. This section does not change
§§1–9 or the B22-B mapping above — it records what the *body-effects*
category teaches, and where this engine honestly cannot follow.

### What "body effects" means (and what it does not)

- A body effect is **subject-local**: the treatment is meant to hug,
  follow, or emanate from a person/character, while a video effect
  covers the whole frame. That distinction is the whole lesson — and
  the whole gap, because subject-local means the editor first has to
  know where the subject is in every frame (segmentation/tracking).
- Public category write-ups group body effects roughly as: stroke /
  outline, portrait, mood/soft-light, and playful face/body
  distortion, plus motion treatments (trails, bursts, velocity lines)
  sold for dance, sports, and trend transitions. Body *retouch*
  (reshaping shoulders/arms/waist/head proportions) is a separate
  cosmetic family, not an edit effect.
- Anime caveat: these tools are demonstrated on real people. A drawn
  character — flat colour, line art, exaggerated hair, speed-line
  backgrounds, several characters crossing — is not the input that
  person-segmentation expects. Even where a segmentation route exists
  elsewhere, expect edge chatter on hair spikes, capes, weapons, and
  overlapping characters, and judge it on a moving frame sheet, never
  on one still.

### Control lessons worth keeping (paraphrased)

1. **Four knobs, whatever they are named:** how strong (intensity /
   detail), how far it spreads (range / size), how fast it moves or
   decays (speed), and its colour/atmosphere. Map every body-effect
   idea onto our equivalents before rendering: blend opacity, blur
   sigma / edge width in px at 1080w, duration + decay envelope, and
   the reel's one colour world. If an idea cannot be stated in those
   four terms, it is not yet an edit decision.
2. **Start below the preset default.** Write-ups repeatedly warn that
   full-strength defaults clip highlights and oversaturate; the same
   holds here — begin at roughly half the imagined intensity, check
   the peak frame, then raise. Face/eyes readable at peak (§ How to
   read, rule 3) outranks any slider value.
3. **One body treatment + at most one light/motion companion.** Layering
   guidance in the sources is consistent: pair e.g. an outline glow
   with a light motion treatment rather than stacking several complex
   effects. This matches the global limit of one hero effect per beat.
4. **Trim the effect to the beat, don't wallpaper the clip.** Body
   effects sit on the timeline as their own bar whose ends are dragged
   to the moment; in our engine that is the segment + decay envelope
   (`exp(-3t)`-style) with the peak on the measured beat. A glow that
   runs the whole reel is a grade — decide which it is.
5. **Colour-match to the palette, not the preset.** Aura/outline colour
   follows the reel's colour world and the character's established
   accent (e.g. a golden eye motif), never a stock neon chosen because
   the category thumbnail used it.
6. **Preview on motion, check the failure frames:** hands crossing the
   face, hair against a same-colour background, a second character
   entering, fast pan. Those are where tracked outlines and cutouts
   break first; a clean first frame proves nothing.

### Category-by-category: lesson → honest status here

Status key as in B22-B: **have** = preset-real today · **doc-only** =
original ffmpeg recipe in §§1–9, no preset field · **gap** = no honest
ffmpeg equivalent; say so and offer the nearest honest alternative.

| Body-effect idea | Style lesson for anime reels | Status here |
|---|---|---|
| Outline / stroke glow around character | The signature power/villain read; thin, coloured, decays after the hit; best on clean silhouettes | **Gap** as a tracked body outline (segmentation). **Doc-only** approximation: §2 edge/neon outline (`edgedetect` + screen blend) on clean shots only — busy backgrounds glow too, so clip choice is part of the effect |
| Electric / aura field behind character | Sells power-up without covering the face; one aura colour = colour world | **Engine-real wash, gap as body aura:** `overlay{type:aura}` fixed-violet face-clear wash, preset-real `capcut-slowed-aura` aura@0.35 (checked 2026-12-16, cap 0.5 warning); preset-real `glow` (2/49: dark-villain @0.6, alt @0.35) is threshold bloom. Neither is a body aura/matte/rim — do not describe either as one (`CAPCUT-MASK.md` B44-C) |
| Clone trail / motion afterimages | Speed and dash beats; trail behind the subject, fading, never ahead | **Doc-only** §5 clone trail (`lagfun` decay 0.88–0.95 or `tmix`); whole-frame smear, so it trails background motion too — fast clips, static camera preferred |
| Particle burst / sparkle on the body | Accent on a pose hit or transformation; sparse beats dense | **Gap** for tracked bursts/sparkle (§2). Engine-real `particles` (2/49 presets as of 2026-12-16 — `capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15; birthday is confetti@0.35) and preset-real `confetti` (1/49) are whole-canvas atmosphere, not body-attached; label them so |
| Velocity / speed lines from subject | Manga impact and dash direction; lines point along motion, face stays clear | **Have** only as static procedural `speedlines` overlay (1/49, face-clear centre, §7); animated/hand-drawn or body-anchored lines are a **gap** |
| Portrait / mood soft glow | Romantic or dreamy close-up; softness on highlights, skin/line art intact | **Doc-only** §2 soft glow + §4 light `smartblur`/`bilateral`; anime faces rarely need beauty blur — barely visible or skip |
| Background blur / remove / replace behind subject | Subject pop for portrait and versus beats | **Gap** (segmentation, §8). Honest alternatives: edge/vignette blur (§4), PiP/frame/gradient wash (§7), or chroma key only on real key footage (§8) |
| Freeze clone / duplicate subject | Pose held while action continues; strong on the drop | **Gap** as an isolated duplicate (needs cutout). **Doc-only** whole-frame freeze/reverse hit (§1, preset-real freeze heroes 7/49) is a different look — name it freeze, not clone |
| Face/body retouch & reshape | Cosmetic proportion changes for real people | **Gap / out of scope:** no honest ffmpeg equivalent, and reshaping a locked character design breaks character consistency — do not offer it for anime characters |
| Playful face distortion / funny-face | Comedy beat on real faces | **Gap** (face tracking/landmarks). Honest comedy alternative: §5 fisheye punch or skew shake, whole-frame and labelled as such |
| Tracked sticker/text following body | Label or arrow rides the subject | **Gap** for automatic tracking. **Doc-only** hand-placed text per segment (§9) only when the subject is near-static; badly hand-keyframed chasing is worse than a fixed caption |

### Honest-gap summary (say it plainly, offer the alternative)

- Everything that needs to *know where the body is* — tracked outline,
  body-attached particles, cutout/clone, background replace, retouch,
  face distortion, auto-tracked labels — is **NO HONEST FFMPEG
  EQUIVALENT** in this engine (§§2/8). Frame-difference or edge tricks
  find *what moved / what has contrast*, not *who the character is*;
  they fail on camera pans, busy backgrounds, and two characters, so
  they may inform clip choice but must never be sold as body tracking.
- What we can honestly ship today is whole-frame or edge-based:
  threshold bloom, static speed lines, whole-canvas confetti/grain
  and the fixed-violet face-clear `aura` wash (preset-real,
  B22-B; particles engine-real, 2/49 presets (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15)), plus
  doc-only non-violet aura wash, edge outline on clean shots,
  clone-trail smear, and soft glow. Each must be named for what
  it is in the delivery note.
- Closing the remaining B22-B priorities (hero-gated glow/aura
  field — wash/bloom themselves now preset-real, §2/B22-B;
  ASS text (retro + vhs overlays now engine-real, §3 — vhs opt-in,
  no date stamp/head-switch);
  dark-beat envelope and band-slice
  `glitch.slice=true` is now closed, §5) would make the doc-only rows
  above preset-real; it would **not** close any gap row. A real
  body-effects route would need a segmentation/tracking step that is
  not installed or authorized here — that is a user decision to raise,
  not a gap to paper over with blur.

### Sources for this section (style/category lessons only; paraphrased)

- https://www.capcut.com/resource/ai-effect
- https://www.pradumnafx.in/blog/trending-capcut-effects/
- https://photography.tutsplus.com/tutorials/a-complete-guide-to-body-effects-in-capcut--cms-108858
- https://geniusjunkie.net/master-capcut-effects-transform-your-videos-for-free/
- https://www.createthat.ai/blog/how-to-blur-on-capcut
