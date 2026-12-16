# CapCut Text Animation & Sticker-Shape Lessons (original recreation)

Style study only. No CapCut assets, stickers, templates, fonts, or downloads are used.
Everything below is recreated with our own ASS subtitles, ffmpeg `drawtext`/`drawbox`/`geq`,
or transparent PNG shapes generated in code (e.g. Pillow polygons).

## What CapCut offers (paraphrased)

Text animation is organised as **In** (entrance), **Out** (exit), **Loop** (repeats while
on screen), and **Combo** (stacked in+out+loop on one layer). A duration slider controls
speed; short entrances (~0.2–0.6s) feel snappy, fades run longer (~0.5–1.2s), and
typewriter reveals are often timed around ~0.1s per character. Keyframes on position,
scale, rotation, and opacity give custom motion beyond the presets, and easing curves
(ease-out for entrances) are what stop motion looking mechanical.

Text-template / text-effect categories seen in guides: pre-designed animated **titles and
hooks, lower thirds, captions, callouts, banners, subscribe prompts**, plus effect
groupings described as trending / basic / luminance, glow/neon, and 3D styles. Glow is
controlled by colour, intensity/range, and size, with soft vs sharp variants and layered
glow for depth. "3D" text is a styled effect (depth, shadow, rotation/perspective
adjustment), not true 3D geometry.

Overlay categories: **video, image, text, sticker, effects/filters, and transition**
overlays. Sticker/overlay examples in the wild include speed lines, speech/thought
bubbles, reaction bursts, arrows/callouts, hearts/sparkles, frames/borders, lower-third
pills, countdown rings, and caption-safe gradient bars. We recreate only generic shapes
from that list ourselves — never the artwork.

Sources (verbatim):
- https://videowizardtools.com/animate-text-with-keyframes-in-capcut/
- https://aitechbites.com/blog/capcut-text-animation-masterclass
- https://editatease.com/blogs/capcut-text-animation
- http://howtos.video/how-to/make-smooth-text-animations-in-capcut
- https://www.capcut.com/resource/how-to-add-capcut-overlays
- https://www.capcut.com/resource/best-glowing-text-generators
- https://www.capcut.com/resource/3d-text-effect
- https://www.capcut.com/resource/text-glow-effects
- https://www.createthat.ai/free-overlays/capcut
- ASS tag reference: https://aegisub.org/docs/3.5/ass_tags/

## ASS mechanics (the workhorse)

Canvas convention: `PlayResX: 1080`, `PlayResY: 1920`, alignment `\an5` (centre) for
hooks, `\an2` (bottom-centre) for lyric/story captions. Times in `\t`, `\fad`, `\move`
are **milliseconds** from line start; karaoke `\k` is **centiseconds**.

- `\fad(in,out)` — fade in/out. `\move(x1,y1,x2,y2,t1,t2)` — linear move (mutually
  exclusive with `\pos`). `\pos(x,y)` — fixed anchor. `\org(x,y)` — rotation origin.
- `\t(t1,t2,accel,tags)` — animate tags over an interval. Interpolation factor is
  `((t-t1)/(t2-t1))^accel`: accel `1` = linear, `<1` (e.g. `0.5`) = fast start /
  ease-out (good entrances), `>1` = slow start / ease-in (good exits).
- Animateable in `\t`: `\fscx \fscy` (scale %), `\frz \frx \fry` (rotation °),
  `\fs`, `\fsp`, `\bord`, `\shad`, `\blur`, `\be`, colours `\1c \3c`, `\alpha`,
  rectangular `\clip`. Prefer `\fscx/\fscy` over animating `\fs` (hinting).
- `\bord` = outline width, `\3c` = outline colour, `\shad`/`\xshad`/`\yshad` = shadow,
  `\blur` = edge blur (glow ingredient), `\alpha&HFF&` = fully transparent.

## Text animation catalog → ASS / drawtext

| CapCut-style effect | Feel / use | ASS recipe (original) | ffmpeg drawtext equivalent |
|---|---|---|---|
| **Pop / Zoom In** | Hook word, punchline; 0.2–0.3s | `{\an5\pos(540,900)\fad(80,80)\fscx0\fscy0\t(0,180,0.5,\fscx112\fscy112)\t(180,280,\fscx100\fscy100)}WORD` | `fontsize='72*min(t/0.18,1)'` — but text_w shifts; prefer ASS |
| **Bounce In** | Playful/high-energy; overshoot then settle | Pop with two overshoots: `\fscx0\fscy0\t(0,160,\fscx118\fscy118)\t(160,260,\fscx94\fscy94)\t(260,360,\fscx100\fscy100)` plus `\move(540,1020,540,900,0,300)` | `fontsize='64+22*exp(-4*t)*sin(12*t)'`, `y='860-40*min(t/0.3,1)'` (tested pattern) |
| **Fade / Blur In** | Cinematic, story, soft lyric; 0.5–1.2s | `{\fad(500,400)\blur8\t(0,500,\blur0)}line` | `alpha='min(t/0.5,1)'` with `enable='between(t,0,3)'` |
| **Slide / Rise Up** | Lower thirds, lists; 0.25–0.35s | `{\an5\move(540,1120,540,960,0,320)\fad(220,150)}line` (from left: `\move(-200,960,540,960,0,320)`) | `x='(w-text_w)/2'`, `y='h-300-120*min(t/0.32,1)'`, `alpha='min(t/0.22,1)'` |
| **Wipe** | Clean informational reveal | `{\an5\pos(540,960)\clip(140,860,140,1060)\t(0,350,\clip(140,860,940,1060))}line` (animated rect clip) | Overlay a `drawbox` mask is messy — use ASS clip |
| **Typewriter** | Tension, quotes, tech; CapCut feel ~0.08–0.12s/char (ours follows word timings) | Karaoke reveal per character: `{\k10}W{\k10}O{\k10}R{\k10}D` with secondary colour = transparent-ish, or successive Dialogue lines each adding a character; blinking `▌` cursor would need successive prefix events — **not implemented** in our generator | **Use `captions_ass.py --mode typewriter`** (per-char alpha reveal from word-timed JSON; `--mode typewriter-word` = Indic-safe per-word). No cursor; pace follows word timings |
| **Spin / Rotate In** | Chaotic/meme; 0.3s, use sparingly | `{\frz-160\fscx40\fscy40\t(0,300,0.6,\frz0\fscx100\fscy100)}WORD` | No rotation in drawtext — render text layer, `rotate` filter, overlay; or ASS |
| **Shake (in/loop)** | Shock reveal, impact hit | Short `\frz` wobble: `\t(0,60,\frz6)\t(60,120,\frz-5)\t(120,180,\frz3)\t(180,240,\frz0)`; or 3–4 rapid `\move` hops via separate lines | `x='(w-text_w)/2+8*sin(90*t)*exp(-6*t)'` |
| **Glitch / Neon In** | Tech, dark edit | Two offset copies in cyan/magenta (`\1c&HFFFF00&` / `\1c&HFF00FF&`, `\pos` ±6px, `\alpha&H80&`) under main line, flicker via `\fad` steps on copies for first 0.3s only | Three stacked drawtexts with x offsets + `alpha` expressions |
| **Glow / Neon** | Titles, aura words; soft vs sharp | Duplicate line behind: `{\bord14\3c&H00D4FF&\blur12\alpha&H40&}` same pos; main line crisp on top. Pulse: `\t(0,600,\bord20)\t(600,1200,\bord12)` on glow copy | `split[a][b];[b]drawtext…,gblur=sigma=18[glow];[a][glow]blend=all_mode=screen,drawtext…` — or ASS duplicate (cheaper) |
| **Wave / Wiggle loop** | Playful per-character undulation | Per-character lines: char *i* at `\pos(x_i, 960+14*sin phase)` stepped every 80ms, or `\frz` oscillation `\t` chain ±4°. Generate in code, never by hand | Per-char drawtexts with `y='960+14*sin(6*t+i)'` |
| **Flicker loop** | Horror/retro/neon sign | Shipped as `captions_ass.py --effect flicker` (**off by default**, word-pop/karaoke, active word only): dip to ~60% visible (`\alpha&H66&`), 160ms/dip, ≤3 dips/line then steady, `--flicker-hz` default 2.0, **hard cap 3 flashes/s, above refused** (photosensitivity caution — not a medical guarantee; CAPTIONS §3.9). Hand recipe equivalent: `\alpha` steps repeated ≤3 times, then steady | `alpha='if(lt(mod(t,0.7),0.12),0.35,1)'` — cap total flicker time; never a fast strobe |
| **Curved / arc text** | Badge/title around a subject | No native tag: emit one Dialogue per character, `\pos` on a circle arc `x=cx+R*sin(θ)`, `y=cy-R*cos(θ)`, `\frz` = tangent angle in degrees; stagger `\fad` per char for a sweep-in. Generate in code | Same per-char drawtext with computed x/y; no rotation → ASS strongly preferred |
| **3D / extruded** | Big title, depth | Stack 5–8 copies offset `\pos(540+k*3,900+k*3)` in dark shade behind, face copy bright on top; tilt with `\frx18\fry-14` + `\org(540,900)`, animate `\t(0,500,\frx0\fry0)` for a settle-in. Pseudo-3D only — say so | Stacked drawtexts with x/y offsets; tilt needs ASS or perspective filter on a layer |
| **Highlighter swipe** | Emphasis under a word | Text line + shape layer (below): bar width animates 0→full in 0.25s, text pops after | `drawbox=x=60:y=…:w='900*min(t/0.25,1)':h=90:color=0xFFD400@0.85:t=fill` then drawtext (tested pattern) |
| **Word-by-word pop (lyrics)** | Lyric captions, real lyrics only | One event per word (or `\kf` karaoke fill): active word `\fscx118` + accent `\1c`, neighbours 100% white; timing from measured vocal onsets, not guessed | Per-word drawtext with `enable` windows — ASS karaoke preferred |

Exit (Out) mirrors: pop-out = reverse scale `\t(0,180,\fscx0\fscy0)` at line end via a
second event; slide-out = `\move` away + `\fad(0,180)`; most reels should just hard-cut
text on the beat — an Out animation on every line reads as lag.

## Per-mode choice

| Mode | Family (pick ONE) | Placement | Avoid |
|---|---|---|---|
| Pure Montagem/phonk edit | Pop or bounce, 1–3 words, on measured beat; shake only on impact hit | Centre or lower-third, big | Typewriter, fade, curved, sticker clutter |
| Lyric reel | Word-by-word pop / karaoke fill, real lyrics synced to audio | Lower safe zone, consistent baseline | Changing family mid-song, fake lyrics |
| Story / voice reel | Fade or slide-up, full short lines | Bottom-centre `\an2`, readable size | Pop/bounce on dialogue, glow on body text |
| Hook / title card (first 1s) | Zoom-pop, glow, or pseudo-3D extrude; arc text for badge feel | Centre, largest text in reel | More than one title treatment |
| Comedy / meme beat | Bounce, spin-in, reaction burst shape | Near subject, tilted ≤8° | Repeating the gag every cut |

## Original shape overlays (drawn by us, no sticker downloads)

Generate transparent PNGs in code (Pillow `ImageDraw`: rounded_rectangle, ellipse,
polygon, line) at 2–4× final size, then `overlay` with `enable`/fade, or draw directly:

- **Bar / highlighter / lower-third band** — `drawbox` with animated `w` (swipe) or
  `color=black@0.45` caption-safe gradient band at bottom. Pill = rounded-rect PNG.
- **Circle / ring / countdown arc** — PNG ellipse outline, or `geq`:
  `geq=r='255':g='212':b='0':a='if(between(hypot(X-540,Y-960),300,318),255,0)'`
  on a transparent `color=black@0.0:s=1080x1920` source; animate radius via `t` in geq
  (slow — prefer pre-rendered PNG sequence or scale an overlay PNG with `scale` expr).
- **Arrow / callout** — PNG polygon (shaft + head) or ASS drawing `\p1` path; slide in
  with overlay `x='-300+300*min(t/0.25,1)'`, point at subject, remove after ≤1s.
- **Speed lines (radial/horizontal)** — PNG: lines from centre outward with random
  lengths/alpha (seeded, our own drawing), `blend=screen` or overlay at 0.5 alpha for
  3–6 frames on impact only. Horizontal variant: tapered streak polygons.
- **Starburst / impact burst** — PNG spiky polygon behind a pop word, scale 0.6→1.1→1
  via overlay scale expression; one per impact, not per cut.
- **Speech/thought bubble** — rounded-rect PNG + triangle tail polygon; text inside via
  ASS `\pos` matched to bubble centre. Thought = ellipse + two small circles.
- **Underline / brackets / frame corners** — `drawbox` thin bars; corner brackets = 8
  small drawboxes or one PNG; animate draw-on by width/height expressions.
- **Sparkle / heart / check / cross** — simple polygons (4-point star, heart via two
  circles + triangle, thick polyline check) as PNGs; pop with scale, fade out fast.
- **Reaction text burst ("?!")** — just ASS pop text with `\frz-8` — no artwork needed.

Overlay animation pattern:
`[0][1]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,1.0,1.6)'` plus
`fade=t=in:st=1.0:d=0.12:alpha=1,fade=t=out:st=1.45:d=0.15:alpha=1` on the PNG input
(`-loop 1 -t …`).

## Rules

1. **One text animation family per reel** (plus the hook title). Mixing pop + typewriter
   + spin reads as template spam.
2. **Safe zone (1080×1920):** keep text/shapes within x 60–1020, y 180–1480; bottom
   ~350px and right rail belong to platform UI. Captions sit above that, never under it.
3. **No sticker spam:** max 1 shape accent on screen at a time, ≤1s each, tied to a beat
   or joke. If removing it changes nothing, remove it.
4. Entrance ≤0.35s for edits (land on the beat, settle fast); fades only where calm is
   intended. Text must be readable at rest — animation serves the word, not vice versa.
5. Contrast always: outline `\bord` 3–5 or a dark band behind text on bright clips;
   glow colour = the reel's one accent colour, not rainbow.
6. Curved/3D/wave/per-character effects are generated in code and checked on a contact
   sheet — never hand-placed, never shipped unseen.
7. Lyrics = real lyrics, synced word-for-word; style never excuses wrong words.

## Verified on this machine (2026-12-16, synthetic, tests deleted)

- Fonts present: DejaVu Sans Bold at
  `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` (plus Liberation/Noto families),
  so ASS `ass=` filter and `drawtext fontfile=` both have a real font — no missing-font
  fallback needed. ASS style fontname used: `DejaVu Sans`.
- Test 1 (ASS): colour source 1080×1920 + `ass=` with pop
  (`\fad` + `\fscx0→115→100` via two `\t`) and slide (`\move` + `\frz-4→0`) events →
  rendered 4.0s MP4 successfully; re-run at 540×960 with frame extraction confirmed
  bright text pixels present. 
- Test 2 (drawtext/drawbox): animated highlighter `drawbox` width expression +
  `drawtext` with `alpha='min(t/0.2,1)'`, rising `y`, and decaying-sine `fontsize`
  bounce → rendered 3.0s MP4 successfully; frame extraction confirmed bar + text pixels.
- All synthetic test files were deleted after verification.

---

## Caption/text style taxonomy — CapCut categories mapped to CAPTIONS.md (2026-12-16)

Style study only, paraphrased from the sources below. No CapCut assets,
templates, fonts, stickers or text were copied or downloaded, and nothing
was installed or paid for. Font names below are candidates to verify
(licence file + `fc-match` + glyph test, per `CAPTIONS.md` §1/§4) before
first use — naming one does not mean it is installed.

What the sources describe, in our words: CapCut splits text into default
text, pre-designed animated text templates, auto captions and manual/local
captions. Caption presets are sold by look — classic white with outline,
large bold/impact, active-word highlight, karaoke fill, boxed background,
minimal small text, platform-style bold pop-in. The style controls
underneath are colour, stroke/outline, glow, background, shadow, curve,
spacing, weight/italic and case; template/effect shelves group looks as
bubble/badge, banner/ribbon, box/frame, neon/glow, handwritten,
bold/block, outline-only, metallic/chrome, retro/typewriter,
cartoon/bubble/comic, and dark/horror. That is the taxonomy mapped here —
a *look* is always font + treatment (outline/shadow/glow/box) + animation
(pop/fade/karaoke/typewriter), never a font alone.

Sources (verbatim):
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-05-text-captions.md
- https://shotkit.com/add-text-capcut/
- https://editatease.com/blogs/how-to-add-captions-in-capcut
- https://sheetly.org/cheatsheets/capcut
- https://www.itechguides.com/the-best-capcut-fonts-for-captions-titles-and-every-video-style/
- https://www.influenceraiagents.com/blog/ai-captions-tiktok-trending-styles-tools
- https://www.ddaverse.com/viral-subtitle-style-generator
- https://subtivio.com/styles
- https://think.games/licences
- https://www.podmadeeasy.com/blog/best-fonts-for-tshirts
- https://brndle.com/horror-fonts/

### Taxonomy → CAPTIONS.md 7 styles + generator `Typewriter`/`HorrorHook`/`CuteBubble`/`LuxuryTitle`/`Handwritten`/`MinimalSans`/`HollowOutline` + OFL fonts

CAPTIONS.md styles: `PhonkPop`, `ElegantSerif`, `KaraokeHighlight`,
`ColdWordPop`, `MassFestival`, `SadMinimal`, `MangaPanel` — plus the
generator-owned 8th `Typewriter`, 9th `HorrorHook`, 10th
`CuteBubble`, 11th `LuxuryTitle`, 12th `Handwritten`, 13th
`MinimalSans` and 14th `HollowOutline` styles in
`captions_ass.py`: **14 generator styles** total (7 + 7;
65 tests pass, re-run 2026-12-16), plus `--box` (BorderStyle 3
rectangle, not a pill) / `--hollow` (transparent fill) options
on any style — `--box` + `--hollow` refused (CAPTIONS §3.14).
OFL = SIL OFL 1.1 per CAPTIONS.md §1 or the font-licence sources above;
Apache-2.0 faces are flagged and stay off the OFL shelf unless approved.

| CapCut-style category | Look (paraphrased) | Maps to | OFL font candidate(s) | Gap / verdict |
|---|---|---|---|---|
| **Bold pop** | Heavy condensed/block capitals, thick stroke, scale pop-in on the beat, 1–3 words | `PhonkPop` (primary), `MassFestival` (warm variant) | Anton, Bebas Neue, Montserrat ExtraBold (all in CAPTIONS §1) | Covered. Do not add a second bold-pop family; vary accent/outline only. |
| **Elegant serif** | High-contrast serif, sentence case, thin stroke, quiet fade/rise, small size | `ElegantSerif`; `SadMinimal` is its softer sibling | Playfair Display, Cormorant Garamond (CAPTIONS §1, Reserved Font Name caution) | Covered. |
| **Handwritten** | Script/marker/chalk casual lettering, slower reveal, personal/romantic feel | `Handwritten` (12th, generator-owned, Batch 42A; CAPTIONS §3.12) via `captions_ass.py --style handwritten`; never mixed with the serif family in one reel | Caveat (CAPTIONS §1 OFL 1.1 shelf — **not installed here**, `fc-match` verify) 72px, warm cream `#FFF1DC` / warm amber `#FFB35C`, **−2° Latin tilt**, gentle pop 106→100%/180ms, max 5 words/line. Kalam / Patrick Hand stay unadopted alternates | **Covered, diary/lo-fi short lines.** Indic: Angle forced 0 + Spacing 0 + `--font` swap (the hand/tilt do not travel, CAPTIONS §4/§3.12). Marker/chalk faces remain unadopted — one handwritten style, not per-reel swaps. |
| **Neon glow** | Bright tube/outline lettering, coloured halo, dark background, optional flicker | Treatment on `PhonkPop`/`ColdWordPop` hook word, not body captions | Same face as the mode (Anton/Montserrat); glow is the duplicate-line `\blur`+`\bord` recipe already in this file | Gap as a named style, intentionally: glow softens slam/readability, so ration to hook/aura word, one accent colour, never rainbow, never on full lyric lines. |
| **Outline** | Stroke-led text: thick outline for legibility, or hollow outline-only display | Treatment in all 7 + generator styles (outline 2–7 by mode); hollow shipped as `HollowOutline` (14th, Batch 44A; CAPTIONS §3.14) + `--hollow` on any style — transparent fill, outline-only, sung/active outline switches to accent | Mode face; ASS `\bord` + `\3c`; hollow forces fill alpha `&HFF&`, removes shadow, bumps outline (min 3px) | **Covered, hook/display only.** Hollow needs dark/contrasting background + large type and must pass the brightest-frame gate; double/gradient outline remains a gap. `--box` + `--hollow` refused (transparent fill on the opaque box would be invisible). |
| **Shadow** | Drop/offset/3D-extruded shadow for depth and separation | Treatment in 6 of 7 + `HorrorHook`/`CuteBubble`/`LuxuryTitle`/`Handwritten`/`MinimalSans` (`MangaPanel` deliberately flat, shadow 0); extrude = stacked copies in this file | Mode face; ASS `\shad`/`\xshad`/`\yshad` | Covered. Hard shadow for pop/mass, soft for elegant/sad; shadow colour = darkened world colour, not pure black everywhere. |
| **Karaoke** | Word/syllable fill or active-word highlight/box/underline as sung | `KaraokeHighlight` via `captions_ass.py --mode karaoke` (`\kf` sweep) / `karaoke-instant` (`\k`), word-timed JSON in | Montserrat ExtraBold; Poppins for Devanagari (CAPTIONS §4) | Covered (generator shipped, stdlib). `--box` (Batch 44A) adds a BorderStyle 3 opaque **rectangle** behind the line (full-line box from frame 1, `\kf` sweep on top) — sharp-cornered, **not a rounded pill**; underline/rounded-pill variants remain a small gap (own drawn shape), single accent, no colour cycling. |
| **Typewriter** | Monospace, character-by-character reveal, optional cursor, tension/retro/tech | `Typewriter` style (8th, generator-owned) via `captions_ass.py --mode typewriter` per-char / `typewriter-word` per-word | Courier Prime (OFL-listed in sources, verify licence + `fc-match`); Special Elite is Apache-2.0, not OFL — flag, don't assume | **Covered, with limits.** Story/quote short lines; per-char mode refuses Devanagari/Telugu/Malayalam (use `typewriter-word`, CAPTIONS §4); pace follows word timings, not fixed ~0.1s/char; **no cursor** (needs successive prefix events, not implemented). |
| **Minimal** | Small clean sans/serif, low contrast treatment, lots of empty frame | `MinimalSans` (13th, generator-owned, Batch 42A; CAPTIONS §3.13) via `captions_ass.py --style minimal-sans` for clean subtitles/explainers; `SadMinimal` stays the serif whisper, `ElegantSerif` the quiet lyric end | Inter (OFL candidate, Manrope alternate — **not installed here**, verify licence + `fc-match`; CAPTIONS §1) 56px, neutral white `#FFFFFF` / light-grey `#D9D9D9`, **fade-only 250/250ms, pop_scale 100** (no pop/bounce/creep/scale in any mode), max 7 words/line, lower-third-safe band | **Covered, clean subtitle register** (not a hook face). Indic: Spacing forced 0 + `--font` swap, white/fade treatment travels (CAPTIONS §4/§3.13). |
| **Meme** | Oversized impact/comic lettering, tilt, reaction timing, top/bottom gag text | Borrow `PhonkPop` mechanics (slam, tilt settle) at comedy beats; `MangaPanel` burst word | Bangers (OFL 1.1 per sources, comic display, 1–2 words); Luckiest Guy / Permanent Marker are Apache-2.0 — flag | Partial: no meme style, correctly. Meme face = one gag/hook word max; body captions stay in the mode family or it reads as template spam. |
| **Luxury** | Editorial serif capitals, wide letter-spacing, gold/champagne accent, hairline rules | `LuxuryTitle` (11th, generator-owned, Batch 39C; CAPTIONS §3.11) via `captions_ass.py --style luxury-title`; `ElegantSerif` + gold stays the lyric-line option | Cinzel (OFL candidate, inscriptional capitals — **not installed here**, `fc-match` verify; CAPTIONS §1) 68px, Spacing 8 Latin, ivory `#F5EFE0` + flat gold `#D4AF37` accent (`--accent gold`) | **Covered, title/hook-only.** Top title band (Alignment 8, MarginV 260), slow fade 600/450ms, no pop, max 3 words/line (generator warns past title length), caps not auto-applied, never full lyrics. No metallic/chrome/texture fill — flat gold only. Indic: Spacing forced 0 + `--font` swap + warning (CAPTIONS §4/§3.11). |
| **Horror** | Jagged/dripping display capitals, red/black, flicker/shake, dark grade | `HorrorHook` (9th, generator-owned, Batch 38C; CAPTIONS §3.9) via `captions_ass.py --style horror-hook` | Bebas Neue (CAPTIONS §1 OFL shelf — **not installed here**, `fc-match` verify; §1) squeezed ScaleX 82/ScaleY 112, 116px, Spacing 6 Latin, bone `#EDE6DA` + blood-red `#B3001B` accent. Creepster/Nosifer (OFL per sources) stay unadopted — drips/spikes fill in small | **Covered, hook-only.** Original squeeze/spacing/colour design, no dripping face: slow fade + scale creep 96→104%, max 2 words/line (generator warns past hook length), caps not auto-applied, dialogue/lyrics stay in mode family. `--effect flicker` off by default: dip ~60% visible, 160ms, ≤3 dips/line, hard cap 3 flashes/s refused above (photosensitivity caution). Indic: Spacing 0 + `--font` swap (CAPTIONS §4/§3.9). |
| **Cute bubble** | Rounded/bubbly letterforms, pill/badge background, pastel accent, bounce | `CuteBubble` (10th, generator-owned, Batch 39C; CAPTIONS §3.10) via `captions_ass.py --style cute-bubble` | Fredoka (OFL candidate, rounded — **not installed here**, `fc-match` verify; CAPTIONS §1; Baloo 2 heavier alternate) 78px, cream `#FFF3E4` + soft-pink `#FF8FAB` accent, thick soft-plum outline | **Covered, short phrases** (max 4 words/line, generator warns past that): gentle word-pop bounce 112→97→100% over 200ms. **Honest limit: no pill/badge background by default** — `BorderStyle 1` outline only; `--box` adds a BorderStyle 3 opaque rectangle (plum by default), never a rounded pill, which still needs our drawn shape layer. Never on dark villain/phonk grades. Indic: Spacing forced 0 + `--font` swap + warning (CAPTIONS §4/§3.10). |
| **Manga** | Flat heavy outline, no shadow, stamp-in, panel burst/reaction word, speed-line world | `MangaPanel` | Montserrat ExtraBold (current); Bangers or Comic Neue (OFL per sources, verify) as burst-word alternate | Covered. Keep invented original SFX words only; no copied panel lettering. Speech-bubble captions = our drawn bubble + `MangaPanel` text inside, occasional, not every line. |

Also seen in sources but **not** adopted: metallic/chrome and texture
fills (wood, velvet, liquid gold), gradient/rainbow fills, curved/wave
caption paths as a default, boxed-every-word captions, and
platform-clone caption looks. Reasons: texture/gradient fills need
rasterised text layers (breaks the ASS pipeline and the one-accent rule),
curve/wave hurt lyric readability, and clones date fast. Revisit only
with a contact-sheet test proving the ASS version fails.

### Gaps, in priority order

1. **Karaoke box + hollow outline: covered (Batch 44A)** —
   `--box` = BorderStyle 3 opaque **rectangle** behind the line
   (sharp corners, **not a rounded pill**; `--box-colour`/
   `--box-padding`), `HollowOutline`/`--hollow` = transparent
   fill, outline only, accent outline on the sung/active word;
   `--box` + `--hollow` refused (CAPTIONS §3.14). Remaining
   caption gaps: rounded pill/badge and underline variants
   (own drawn shape layer), double/gradient outline.
   (Handwritten standalone and neutral minimal sans, formerly
   #1 here, are now covered by `Handwritten`/`MinimalSans` in
   `captions_ass.py`, Batch 42A — CAPTIONS §3.12/§3.13, taxonomy
   rows above; remaining limits: Caveat/Inter not installed here,
   `fc-match` verify/install OFL faces before rendering, Indic
   angle/spacing forced 0 + font swap. Cute bubble/luxury likewise
   covered Batch 39C — §3.10/§3.11, Fredoka/Cinzel not installed,
   no rounded pill (rectangle `--box` only), no metallic fill.
   Horror hook likewise covered — §3.9, Bebas Neue not installed.
   Typewriter likewise covered; remaining limits: no cursor,
   Courier Prime verification. 14 generator styles total;
   65 tests pass, legacy outputs byte-identical.)
2. **Script coverage is the binding constraint:** every display face
   above (Bangers, Cinzel for `LuxuryTitle`, Creepster, Nosifer,
   Fredoka for `CuteBubble`, Caveat for `Handwritten`, Inter for
   `MinimalSans`, and Bebas Neue for `HorrorHook`) must be assumed
   Latin-only until a glyph test proves otherwise — generator forces
   Spacing 0 (and `Handwritten` Angle 0), +8% size and a `--font`
   swap warning for Indic text in all these styles. Hindi/Telugu
   lines keep the CAPTIONS §4 shelf (Poppins/Mukta/Hind/Noto Sans
   Devanagari; Noto Sans Telugu/Hind Guntur) with the mode's
   size/position/animation — the *treatment* travels, the display font
   does not. No fake-bold, no letter-spacing on Indic text.

### Per-mode choice (extends the table above in this file)

| Mode | Caption category | Style | Avoid |
|---|---|---|---|
| Pure Montagem/phonk edit | Bold pop (+ neon hook word max) | `PhonkPop` | Handwritten, cute bubble, typewriter, luxury |
| Lyric reel, elegant song | Elegant serif | `ElegantSerif` | Bold pop, meme, horror face on lyrics |
| Diary / lo-fi / romantic personal lines | Handwritten | `Handwritten` (Caveat −2° Latin, max 5 words; font not installed here) | Serif family in the same reel, bold pop |
| Clean subtitle / explainer | Minimal sans, fade-only | `MinimalSans` (Inter, max 7 words; font not installed here) | Pop/bounce, hook faces, karaoke colour |
| Lyric reel, sing-along energy | Karaoke | `KaraokeHighlight` | Colour cycling, pop on top of fill |
| Cold voice / monologue | Minimal-bold word-pop | `ColdWordPop` | Bounce, meme, bubble pill |
| Mass/festival entry | Bold pop, warm | `MassFestival` | Neon, horror, sad serif |
| Sad / memory / piano | Minimal serif | `SadMinimal` | Karaoke, pop, glow |
| Manga panel edit | Manga (+ burst word) | `MangaPanel` | Shadow/extrude, serif, pastel |
| Comedy/meme beat (inside another mode) | Meme gag word, then back | `PhonkPop` mechanics / Bangers hook | Whole reel in meme face |
| Dark villain hook (first 1s) | Horror or neon title word, then mode style | `HorrorHook` hook override only (flicker off unless needed) | Horror face for body captions |
| Cute/couple/comedy | Cute bubble | `CuteBubble` (no rounded pill — BorderStyle 1, or `--box` rectangle) | Phonk slam, horror, cold minimal |
| Luxury/editorial title (hook only) | Luxury | `LuxuryTitle` top title band, then mode style | Luxury face for body lyrics, metallic fill |

Rule unchanged: one caption family + one accent per reel (hook title may
borrow one display category), ≤3 animation families, real lyrics synced
word-for-word, and every new category passes CAPTIONS.md §5 verification
before it ships.

---

## B21-B — CapCut text-template categories → ASS layer recipes (2026-12-16)

Style-only research, paraphrased. No CapCut template, asset, font, sticker,
wording or download is used; every recipe below is our own grouped ASS
events on the 1080×1920 canvas already defined in this file.

Key idea the sources agree on, in our words: a text template is not one
text box. It is a **grouped set of layers** — typically two or three text
lines, a background shape, and an underline or accent mark, each with its
own timing — picked by job (title, lower third, callout, step number, end
card) and then reworded/recoloured. So our ASS equivalent is never a
single Dialogue line: it is a small, reusable **layer stack** with named
slots (`{line1}`, `{line2}`, `{accent}`), fixed geometry, and staggered
entrances. Change the words and the one accent colour; never re-place by
hand per reel.

Layer convention for every recipe below (ASS `Layer` field, higher draws
on top): `0` = shape/bar/pill drawing, `1` = glow/shadow duplicate,
`2` = main text, `3` = accent word / underline / badge. Shape events use
drawing mode `{\p1}m … l …{\p0}` with `\pos` as anchor; text events use
`\an` + `\pos`/`\move`. Entrances stagger 60–120ms per layer (shape
first, text second, accent last) so the group reads as one designed
object, not three captions. Hold times: hook 0.8–1.5s, informational
templates long enough to read twice, CTA/end card ≥1.5s. Exit is a hard
cut on the beat for edits, `\fad(0,150)` only for calm/story modes.

Sources (verbatim):
- https://editatease.com/blogs/capcut-text-animation
- http://socialblaze.ai/capcut-text-templates/
- https://sales.grin.co/net-perspective/capcut-headline-templates-easy-video-titles-1767648253
- https://www.createthat.ai/free-overlays/capcut
- https://www.pippit.ai/blog/capcut-alternative/how-to-add-text-to-capcut
- https://hikarisub.org/en/docs/reference/ass-tags
- https://subtitleedit.github.io/subtitleedit/reference/assa-override-tags.html

### Category → ASS mapping

| Template category (by job) | Grouped layers in the template | Our ASS recipe (original) | Anime-reel use / avoid |
|---|---|---|---|
| **Hook / headline title** | Big line + accent word or highlight pill behind it, pop/bounce in | L0 pill `{\an5\pos(540,880)\p1}m -430 -70 l 430 -70 430 70 -430 70{\p0}` scaled `\fscx0→100` in 180ms; L2 `{\an5\pos(540,880)\fad(60,60)\fscx40\fscy40\t(0,180,0.5,\fscx112\fscy112)\t(180,280,\fscx100\fscy100)}{line1}`; accent word inline `{\1c&H00D4FF&}{accent}{\r}`. 3–6 words, frame 1 | First 1s only, largest text in reel. One hook treatment per reel; no pill + glow + extrude stacked |
| **Intro / channel title card** | Name line + smaller tagline + rule/underline drawing on | L2 name `{\an5\pos(540,900)\fad(250,200)\fsp14\t(0,400,\fsp4)}` (letter-spacing settle, Latin only); L3 rule = thin `\p1` rect, width via animated `\clip(140,990,140,996)` → `\t(120,420,\clip(140,990,940,996))`; L2 tagline fades in at +250ms, 40% size | Series/part opener, ≤1.2s before action. Skip entirely on pure edits — hook word does this job faster |
| **Segment / chapter plate** | Chapter number badge + section title, slide or wipe in | L0 badge circle/square `\p1` at `\pos(180,420)` pop 200ms; L3 number centred on badge; L2 title `{\an4\move(300,420,340,420,80,380)\fad(180,120)}` left-aligned beside badge | Part/episode markers, arc changes in story reels. Same geometry every part so viewers learn the pattern |
| **Lower third / name super** | Name (bold) + role/handle (small) + accent spine or translucent band, slide in | L0 band `\p1` rect `color` dark at `\alpha&H55&`, `\move` in from left 320ms; L0 spine = 10px accent rect at band's left edge; L2 `{\an4\pos(150,1330)}` name, L2 second event `{\an4\pos(150,1400)\fs}` role at 55% size, +80ms stagger. Hold ≥2s, slide/fade out | Character introduction (name + title), location card. Keep above y≈1480 safe limit; never over lyric captions — pick one |
| **Caption template** (animated auto-caption look) | One line, active word highlighted/boxed as spoken | Generate with `captions_ass.py` from word-timed JSON (`karaoke` `{\kf}` sweep / `karaoke-instant` / `word-pop` accumulating active-word events); boxed variant: generator `--box` BorderStyle 3 rectangle behind the whole line (not a pill, not per-word); per-active-word box still hand-built L0 `\p1` rect repositioned per word in code | Lyric/story captions per CAPTIONS.md styles. Template changes treatment only — words/timing still from real audio |
| **Callout / price / stat** | Big value + small label + arrow or burst accent pointing at subject | L2 value pop (hook recipe, smaller, `\pos` near subject, tilt `\frz-4→0`); L2 label under it fade +100ms; L3 arrow = own `\p1` polygon (shaft+head) sliding in 250ms, removed ≤1s. Value is the biggest element | Power level, episode number, "Part 2" pointer, damage/stat gag. One callout at a time; arrow must point at something real |
| **Step / list item** | Number chip + short instruction line, identical template repeated | Chip L0+L3 as chapter plate but at list x/y; each row is the same stack offset +140px y, entrances staggered 150ms row by row, previous rows dim via `\alpha&H70&` duplicate events | Tutorial/how-to, ranking/top-5, rules list. Consistency is the point — never restyle row 3 |
| **Banner / ribbon** | Full-width or edge band + centred short text, swipe in | L0 `\p1` rect spanning x 0–1080 (or 60–1020 inset), `\clip` wipe left→right 300ms; L2 centred text fades in after wipe passes midpoint (+150ms); optional L3 small tag at band end | Announcement, time-skip ("3 YEARS LATER"), location banner. Full-width band fights vertical safe zones — inset version preferred, ≤1.5s |
| **CTA / subscribe prompt** | Pill/badge + action text + pulsing dot or bell-shaped accent | L0 rounded pill (own PNG or `\p1` with bézier corners) bottom-centre above UI zone; L2 text pop; L3 dot `\p1` circle with pulse `\t` loop `\fscx100→130→100` twice max, then steady | End beat / Part-2 cliffhanger only, once per reel. No platform-UI clones (fake buttons/notifications) — generic pill + our words only |
| **Quote card** | Quote lines + attribution + oversized quote mark or side rule | L3 quote mark as large text glyph at low alpha behind, or L0 vertical rule drawing down via `\clip`; L2 quote typewriter or fade per line (story mode), L2 attribution small caps +300ms after last line | Cold monologue, villain line, emotional beat. Short lines only; typewriter never splits Indic words |
| **Countdown** | Large numerals swapping + ring/bar draining | One L2 event per numeral (pop recipe, hard cut between), L0 ring = own PNG/`geq` arc or `\p1` circle outline scaling down; each numeral exactly on the beat/grid | Hook tension, transformation charge-up. 3 counts max in a reel; numerals huge or don't bother |
| **End card / outro** | Name/handle + next-part tease + CTA, held static after entrance | Intro stack reversed: name settles centre, tease line below, CTA pill last (+400ms); then **no motion** for the hold so it can be read/screenshotted; fade out only if video fades | Final 1.5–2.5s. Check no template/logo outro sneaks in — outro is ours, words are ours |
| **Meme / reaction** | Oversized word + burst shape, tilted, slam timing | L0 starburst `\p1` spiky polygon scale 0.6→1.1→1 in 240ms; L2 word pop with `\frz-8` settle to `-4`; hard cut out ≤0.8s | One gag/impact beat inside another mode, then back to mode family. Never the caption style for the whole reel |

### Building a template once, reusing it

1. **Slots, not copies:** write each category as a generator function
   taking `line1`, optional `line2`/`accent`, accent colour, start time
   and anchor y — emitting the L0–L3 events. A template edited by hand
   per reel is just a caption with extra steps.
2. **Measure, then place:** pill/band widths come from measured text
   width (render or font metrics in code), never guessed — a pill wider
   than its word by a fixed margin (40–60px each side) is the template
   look; a pill the word touches is a mistake.
3. **One category per moment:** hook *or* lower third *or* callout on
   screen, plus captions only if they don't share the same zone. Two
   templates at once reads as a template pack demo, not an edit.
4. **Same template, same geometry** across a series (chapter plate,
   step rows, end card): recognition is the retention value. Vary words
   and accent, not position/size/timing.
5. **Verify grouped:** contact-sheet the stack at entrance-midpoint,
   settled, and exit frames. Check pill-vs-text fit, stagger order,
   safe zone (x 60–1020, y 180–1480), and 120px-wide readability of
   the main line before the template joins the shelf.
6. **Not adopted:** fake platform notifications/buttons, logo-reveal
   clones, texture/metallic fills, and any template whose shape *is*
   recognisable artwork. Generic geometry (pill, band, badge, burst,
   rule, arrow) drawn by us is the whole shelf.

---

## B30-C — Auto captions: lessons and honest gaps (2026-12-16)

Style/workflow study only, paraphrased from the sources below. No CapCut
account, project, template, font, asset or caption output was used or
downloaded for this batch, and no CapCut feature was tested here. Treat
auto captions as a **timed first draft**, never as finished text: the
recogniser proposes words and timings, then a human (or our measured
pipeline) corrects the words, re-segments the lines, and only then styles
them. That order — words, timing, segmentation, style — is the lesson;
styling an uncorrected transcript just makes errors prettier.

Sources (verbatim):
- http://www.capcut.com/resource/how-to-generate-automatic-captions-and-correct-recognition-errors
- https://blablascribe.ai/blog/capcut-auto-captions
- https://subtitlebee.com/blog/how-to-add-subtitles-in-capcut/
- https://www.everestx.com/tutorials/capcut/capcut-auto-captions-workflow
- https://www.captionit.in/alternatives/capcut
- https://koolcaptions.com/blog/hinglish-captions-in-capcut/
- https://capsai.co/blogs/capcut-auto-captions-free-in-2026
- https://www.reson8.dev/wiki/captions-srt-vtt-timing
- https://besimtech.com/en/guides/auto-subtitles-for-video/

### What the sources agree on (paraphrased)

1. **Generate from the cleanest voice you have, late in the edit.**
   Recognition degrades with music, effects, echo, overlapping speakers,
   fast or quiet speech and accents. So: lock picture cuts first (cutting
   after captioning orphans caption blocks), then run recognition on a
   voice-only stem or with music/effects muted, one speaker at a time.
   For our reels that means captioning the dialogue/voice track *before*
   the Montagem/underscore is mixed under it — never recognising through
   a finished phonk mix and trusting the result.
2. **Set language and audio source explicitly; do not trust detection.**
   Wrong-language detection and wrong-track selection are a whole class
   of "empty/garbage captions" failures. Pick the spoken language and
   the exact voice clip/track before generating, then check the first
   lines before doing any styling work.
3. **Fix by error type, in passes.** The recurring taxonomy: (a) single
   misheard word — retype it; (b) name/brand/specialist term — fix it
   once, then search every other line for the same term; (c) bad
   segmentation — one block holding two thoughts or breaking mid-phrase
   gets split at the pause; (d) timing overrun — a block lingering after
   speech or colliding with the next gets shortened; (e) widespread
   errors — delete and regenerate from cleaner audio instead of patching
   dozens of lines. A pre-written glossary of character names, places
   and coined terms (Ike, Aryan, Veer, Adi, attack/arc names) makes pass
   (b) fast instead of archaeological.
4. **Punctuation and line breaks are editorial work, not recognition
   output.** Expect weak punctuation. Break cues at phrase/clause
   boundaries — never strand an article, preposition or half a name at a
   line end — and keep lines balanced. Broadcast/streaming guides cited
   in the sources converge on ≤2 lines, roughly 37–42 characters per
   line, about 15–20 characters/second reading speed, and roughly
   1–7s on screen; a narrow 1080×1920 frame needs *shorter* groups
   (commonly 3–5 words for vertical clips), so those figures are a
   ceiling to stay under, not a target to fill.
5. **Word-level timing is a separate asset from line timing.**
   Word-by-word pop and karaoke highlight (see `KaraokeHighlight` /
   `ColdWordPop` in CAPTIONS.md) cannot be faked from line-level blocks:
   they need a start/end per word. Two consequences: highlight a word
   *inside* a stable 3–5 word group rather than flashing one word at a
   time in dense speech (single-word display loses the sentence), and
   after correcting transcript text, re-align it to the audio — edited
   words do not inherit correct timings automatically.
6. **Timing polish is manual at the moments that matter.** Auto timing
   is broadly aligned; hooks, punchlines, reveals and CTA lines need
   frame-level checks so text lands with (not ~200ms after) the spoken
   word, and short cues may need a brief hold into following silence so
   they can actually be read. Snap cue starts to word onsets, keep a
   small gap between cues, and never let a cue run into the next line.
7. **Style last, batch-apply, keep it one family.** Once text is right,
   apply one CAPTIONS.md style to all lines at once (font, outline,
   accent, position in the safe zone y ≤ ~1480). Premium/template
   styling inside captions is also where paywall prompts reportedly
   appear at export — another reason our ASS styles, not borrowed
   templates, carry the look.
8. **Keep a portable caption file.** Where export is available, an
   SRT/VTT of the corrected captions is the reusable artefact: it can be
   re-imported, re-styled, translated, or converted to our ASS events.
   Burned-in captions alone lock in every error. (Import/export routes
   differ by platform — desktop/web vs mobile — per the sources.)

### Applying this to our modes

| Mode | Auto-caption role | Non-negotiable check |
|---|---|---|
| Story / voice reel | Draft transcript + timings from the clean voice stem, then corrected and re-segmented into short lines | Names/glossary pass; muted-playback read-through; speaker changes obvious without audio |
| Lyric reel | Timing aid only — **never** the source of lyric words; auto *lyrics* recognition over a full mix is the least reliable case | Real lyrics, synced word-for-word to the supplied audio (existing rule in this file); recognised text that disagrees with the known lyric loses |
| Pure Montagem/phonk edit | Usually none: 1–3 word hook/pop text is authored, not transcribed | If a vocal chop is captioned, the words must be verified, not recognised-through-bass and shipped |
| Cold monologue / quote | Draft + word timings for `ColdWordPop` | Pause structure preserved; highlight lands on the spoken word, not the line start |
| Comedy beat | Draft timings, hand-tuned | Punchline caption appears exactly on the word; no early reveal that spoils the joke |

### Honest gaps (what this batch does **not** establish)

- **Not tested in CapCut.** Nothing above was run in the app, on any
  platform, with our audio. Menu paths, labels and feature placement
  shift between desktop/mobile/web and versions; treat every UI claim
  here as "reported", and verify in the actual app before promising a
  workflow around it.
- **Language support is contradicted by the sources.** Third-party
  pages variously claim Hindi/Tamil/Telugu auto-captions work, claim
  Hindi/Tamil are not natively transcribed, or note CapCut's own pages
  say only "multiple languages" without naming Hindi/Hinglish. One
  source describes Hindi recognition outputting Devanagari (including
  English words) and English mode mishearing Hindi words — i.e. no
  native Roman Hinglish. **Unresolved:** whether Hindi, Telugu or
  code-switched Hinglish speech transcribes acceptably in the current
  CapCut available to us. Do not plan a Hindi/Telugu reel around it
  until a 15-second test clip in each language has been generated and
  read. Until then, supplied script/lyrics + manual timing remains the
  reliable route for Indic lines (and CAPTIONS.md §4 shaping rules
  still apply to whatever text results).
- **Free vs Pro and regional availability are likewise unsettled.**
  Sources report CapCut's own pages disagreeing (generator page calling
  captions free; help pages listing auto captions among Pro tools),
  possible free-tier minute caps, Pro prompts triggered by premium
  caption styling at export, and India availability problems (app-store
  absence / HTTP 451 reports). None of that was verified here, and no
  purchase is authorised by this note. If CapCut is ever used, export a
  short test first to learn what the account actually allows.
- **No accuracy number is claimed.** Marketing phrases like
  near-perfect accuracy in the sources are vendor wording, not a
  measurement on accented, code-switched, music-backed anime dialogue.
  Our only honest metric would be word-error rate on our own clips
  before/after correction — not measured in this batch.
- **Our pipeline gap:** `captions_ass.py` now generates karaoke /
  typewriter / word-pop ASS from word-timed JSON, but it assumes
  word timings exist and never supplies/corrects the words. Where they come from (forced alignment of a known script vs
  speech recognition of unknown audio) and how well that works for
  Hindi/Telugu/Hinglish voice lines is **not** settled by this research
  and must not be papered over by calling recognised text "synced".
  Lyrics especially: recognition can assist timing, but the words come
  from the real lyric, full stop.
- **Accessibility completeness is out of scope here:** speaker labels
  and non-speech sound descriptions (true captions vs dialogue-only
  subtitles) are mentioned in sources but not yet a rule in
  CAPTIONS.md. Flagged, not adopted, in this batch.
