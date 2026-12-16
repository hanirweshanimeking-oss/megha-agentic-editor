# CAPCUT-STYLES — visual style taxonomy for anime reels

Batch Styles A, 2026-12-16. **Style lessons only, paraphrased.** No CapCut
assets, templates, music, fonts, stickers, filters, LUTs or Pro items copied
or downloaded; no paid service, install or download authorised. CapCut
category names below are generic style labels learned from public guides;
availability varies by platform/region/account and CapCut is not offered in
India, so we replicate mechanics in our own ffmpeg/studio stack and never
tell the user to install it.

Companions (do not duplicate their mechanics here):
`GRADE.md` (**16 grade worlds** = 9 §4 + retro-faded/vibrant-anime
§10 + five gap worlds §11: neon-cyber, vhs-tape, grunge-dark,
horror-red, y2k-chrome), `templates/TRANSITIONS.md` (xfade grammar),
`templates/CAPCUT-TEMPLATES.md` (slot anatomy), `CAPCUT-EFFECTS.md`,
`CAPCUT-TEXT.md`, `CAPCUT-KEYFRAMES.md`, `CAPCUT-SHAKE-VELOCITY.md`,
`CAPCUT-SPLIT.md` (split/grid/tier layouts — **shipped**, preset-real in
4 of 49: `capcut-split-duo`, `capcut-manga-panels`,
`capcut-grid4-recap`, `capcut-tier-list` tier4 position-only — no labels),
`CAPCUT-OVERLAYS.md` (procedural overlay/sticker layers, original
ffmpeg recipes), `TASTE.md` (outranks
every style below).

**Coverage labels:** `have` = a preset in `templates/presets/` (49 presets,
listed §5) *and* a GRADE.md world directly serve the style.
`approx` = close preset and/or grade exists, but a signature element
(overlay, true transform, dedicated grade) is missing — usable today with
the gap named. A grade world alone is `approx`, never `have`; likewise an
engine feature no shipped preset enables by default is `approx`
until a preset turns it on (split/grid/tier now shipped in 4 presets). `gap` = no preset/world
honestly serves it; do not fake it by renaming an unrelated preset.

**Counts (36 styles, recounted 2026-12-16 after Batch 48 food+alternative
presets landed; preset JSONs checked 2026-12-16): have 11 · approx 25 ·
gap 0.** Batch 48 move: #21 food warm pop and #33 alternative/experimental
`gap → approx` — dedicated presets now ship (`capcut-food-warm-pop`
particles@0.15 + freeze/flash heroes, `capcut-alt-double-exposure-dissolve`
glow@0.35 + slice-only glitch/dark heroes; JSONs checked 2026-12-16), but
neither is `have`: food has no dedicated food grade world/selective
red-green lift (warm-mass-festival warmth intent only, global saturation
can orange skin), no steam/glow accent or recipe/menu layout, and
particles are spark dots not steam; alternative has no true
superposition/double-exposure layer or blend (the blend exists only
inside each 0.85s dissolve window), no morph/swirl/spin, no per-phrase
grade swap or experimental text placement — one deliberate weird beat
only, explicit ask only for both. Batch 47 move:
#20 travel/landscape and #36 nature/scenery `gap → approx` — dedicated
presets now ship (`capcut-travel-landscape` lightleak@0.18 + freeze
postcard, `capcut-nature-scenery-green` particles@0.12; preset JSONs
checked 2026-12-16), but neither is `have`: `have` needs a GRADE.md
world directly serving the style, and there is still no
landscape-vivid/scenery world or selective green/cyan lift in preset
grade fields (vibrant-anime intent only, saturation lifts skin too),
no map/pin/slide-in lower-third, and `push_in` is a fixed crop pan,
not an aerial/drone move — clip choice must carry true vistas/greens.
Moved since first count (11/17/8): VHS, grunge, horror, Y2K
`gap → approx` on grade worlds alone;
neon stays `approx` (grade added, still no preset/glow); glitch stays
`approx` (true RGB now preset-real in 3/49 — `capcut-glitch-rgb`,
`fast-beat`, `montagem-phonk` — and band-slice `slice=true` is
engine-real, enabled in `capcut-glitch-rgb` and slice-only (`rgb_shift:0`) in
`capcut-alt-double-exposure-dissolve` (`glitch{}` preset-real in 4/49,
`slice=true` in 2/49, true RGB still 3/49), but fixed-8-band
horizontal only with smear edges, no datamosh, and the preset
grade is hue-shift neon, not the neon-cyber chain); freeze and
split close sub-gaps inside rows but move no row to `have`; the `vhs`
overlay type is likewise engine-real and preset-real in
`capcut-aesthetic-lofi` at vhs@0.35 (tracking band/scanlines/fringe/
0.7Hz flicker, cap 0.5 warning, preset JSON checked 2026-12-16;
switch from grain@0.2 kept overlays 8/49) but row 10 stays `approx`
— no dedicated VHS preset, no date stamp/rewind/mono timestamp (freeze
preset-real in 7/49, §5; split preset-real in 4/49 — rows 12/31
stay `approx` for their other missing elements, §6).

---

## 1. How CapCut organises style (paraphrased taxonomy)

Four independent layers combine into one "style". A style fails when layers
fight (e.g. horror grade + cute bounce text). Pick one row of §3 and take
all its layers together; change family only at a phrase/drop.

| Layer | CapCut-style groupings seen in guides | Our equivalent |
|---|---|---|
| Filters (one-tap colour) | Featured, New, Hits, Life, Photo Booth, Pet, Landscape, Movies, Mono, Portrait, Retro, Night, Alternative, Food | GRADE.md worlds (§4/§10/§11); partial intensity = strength blend 0.80–0.90, never stack two looks |
| Video/body effects | Trending, Bling, Showing Line, Glowing, Dream, Superposition, Blur, Portrait, Party, Sporty, Background, Sticker/Emoji, Page; stylize/distort/blur/light/particle families | CAPCUT-EFFECTS.md original approximations; overlays we generate in code only |
| Transitions | Flash/light, blur/smooth, camera/motion (whip, shake, zoom), glitch/digital, mask wipe, spin/swirl, light-leak, morph, comic/panel cut | templates/TRANSITIONS.md xfade families, centred on measured beat |
| Animation (clip + text) | In / Out / Loop / Combo; fade, slide, pop/bounce, scale, rotate, blur-to-clear, typewriter, glitch/shake, glow; velocity/speed curves (montage, hero, bullet, flash-in/out) | CAPCUT-TEXT.md (ASS), CAPCUT-KEYFRAMES.md, fast_reel velocity |

Text-animation feel map (paraphrased): typewriter = quotes/story/tech;
pop/bounce = playful/energetic; slide/wipe = clean/professional;
fade/blur-in = calm/cinematic; glitch/shake = edgy/urgent; glow = luxury/
dreamy; word-by-word colour highlight = lyrics/karaoke. Elegant songs get
small serif lyric lines, never pop caps (TASTE.md; Kalyani verdict).

## 2. Style-selection rules

1. **Song first, style second.** Energy 5 phonk → dark/glitch/velocity/
   speed-lines; energy 1 sad piano → sad/mono/cinematic. A style that
   fights the song reads as a template demo.
2. **Character locks the colour world** (GRADE.md §4): Gojo ice-blue,
   Makima cream-red, villain cold-dark, Marin pastel. Style = world +
   motion + text; never re-grade a character into another's world for trend.
3. **One accent colour, rationed** (purple payoff, red hair, gold kite).
   Neon/grunge/alternative styles break this first — cap them hardest.
4. **Face readable at 120px thumbnail** in every style, including horror,
   VHS, grunge, mono. If the style hides the face, it is wrong here.
5. **Motivated effects only:** glitch = system/cursed power, speed-lines =
   dash/attack, glow = aura/reveal, grain = memory/film. No flash/shake spam.
6. **Change ≥3 things** from any reference (structure, audio window, text,
   look, casting/order — CAPCUT-TEMPLATES.md §4). Style is a family, never
   a specific template's song+timings+text+effect order.

## 3. The style matrix

Grade worlds are GRADE.md's 16 worlds: §4's nine, plus §10.1 retro-faded / vibrant-anime and §11 neon-cyber / vhs-tape / grunge-dark / horror-red / y2k-chrome.
Presets are `templates/presets/*.json` basenames without `.json`.
Song energy 1–5 as in CAPCUT-TEMPLATES.md §5.

| # | Style | Colour | Motion | Transition family | Text style | Grade world | Preset equivalent | Song fit | Character fit | Coverage | Gap / caution |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Retro / vintage | Faded warm, lifted blacks, muted reds/yellows | Slow push-in, gentle drift | Dissolve, fade, film-fade | Small serif / typewriter date line | retro-faded (§10.1) or lofi-warm | capcut-aesthetic-lofi, capcut-recap-photo-dump (retro@0.35) | Old Hindi, slowed romantic, lofi (1–2) | Tanjiro memory, Veer/Adi, flashback anyone | approx | No dedicated retro preset, but `retro` overlay type is engine-real (sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49); lofi preset now carries vhs@0.35 (switched from grain@0.2, checked 2026-12-16), no light-leak/date-stamp in it, and retro is not VHS (row 10) |
| 2 | Cinematic / Movies | Teal shadows, warm highlights, controlled saturation | Slow zoom, long holds, letterbox feel without bars | Fade, smooth push, light glare | Small title, fade/blur-in | cinematic-film | capcut-cinematic-slow-zoom, best-moments-montage | Trailer/epic, story voice bed (1–3) | Ike Dragon, Rengoku, story leads | have | No letterbox on vertical (by rule); keep split felt, not named |
| 3 | Anime clean / 90s anime | Crisp line, clean vibrant identity colours; 90s = softer cel + grain | Velocity, punch-in on hit | Whip, zoom, wind | Bold pop hook, impact words | vibrant-anime (§10.1) | capcut-speed-lines-anime, fast-beat | Shonen OP energy, phonk-lite (4–5) | Naruto, Luffy, Yuji, Gojo | approx | No clean-anime preset; AI anime-transform of real footage is irrelevant — clips already anime |
| 4 | Glitch / RGB / digital | Cyan/magenta split, hue-shift neon, crushed blacks | Slice jitter, strobe accents, shake on hit | Pixelize, slice, diagonal (0.06–0.15s) | Glitch/shake caps, RGB-offset words | neon-cyber (§11.1) / dark-villain + hue push | capcut-glitch-rgb | Ultrafunk, phonk, EDM drop (5) | Sukuna, Sasuke, cursed/system villain | approx | True RGB split **preset-real in 3/49** (`glitch{heroes,beats,rgb_shift,slice}` → time-gated `rgbashift`, pure-edit only; capcut-glitch-rgb 3 heroes/0.5 beat/8px with band-slice `slice=true` fixed 8 horizontal bands before `rgbashift`, fast-beat + montagem-phonk 2/0.5/6px `slice=false`; `glitch{}` preset-real in 4/49 incl. slice-only `capcut-alt-double-exposure-dissolve` 1/0.5/`rgb_shift:0`/`slice=true`, so `slice=true` in 2/49 and true RGB still 3/49) — row stays approx: band-slice is fixed-band/horizontal only with smear edges, no datamosh, preset grade is hue-shift neon not the neon-cyber chain; face-shredding risk, ≤10px/≤0.3s caps |
| 5 | Lofi aesthetic | Soft warm, lifted, tape texture | Slow push-in, dissolves | Fade, smooth L/R | Small elegant lyric lines | lofi-warm | capcut-aesthetic-lofi, slow-smooth-lyrics | Lofi, soft romantic vocal (1–2) | Makima lyrics, Marin, couple leads | have | `vhs@0.35` overlay preset-real in `capcut-aesthetic-lofi` (switched from grain@0.2, checked 2026-12-16; overlays stayed 8/49 at that switch, slowed-aura aura@0.35 later 9/49, then travel+nature 11/49, then food+alt 13/49, grain presets 2→1); do not add shake/glitch |
| 6 | Dark villain / aura | Cold desaturated, one hot accent (red/violet eye) | Slowed stare, push-in, radial aura | Fadeblack, radial, circleclose | Sparse menace words, cold serif/caps | dark-villain | capcut-dark-villain-aura, capcut-slowed-aura, montagem-phonk | Montagem phonk, slowed+reverb (3–5) | Sasuke, Sukuna, Ayanokoji, Ike | have | Face must survive darkness (gamma before brightness); dark-beat heroes preset-real in `capcut-dark-villain-aura` (`dark{}` 2/0.5/0.6/min-gap 8 checked 2026-12-16, also `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap 8 and `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8 — 3/49) |
| 7 | Vibrant / Hits / Featured | Punchy saturated social pop, bright skin | Fast cuts, punch zooms | Zoom, slide, whip | Big pop hook, key-word colour | warm-mass-festival / vibrant-anime | mass-dance-festival, fast-beat, capcut-photo-slideshow-beat | Mass/folk/dance vocal (4) | Naruto, Luffy, mass-entry hero | have | Saturation ceiling; neon skin = fail |
| 8 | Pastel | Pink-cream, lifted blacks, bright daylight | Bouncy soft cuts, gentle zoom | Circleopen, fade, smooth | Rounded pop, soft glow | pastel-cute | capcut-couple-love-story, capcut-birthday-celebration (close) | Cute pop, romantic (2–3) | Marin, cute/slice-of-life, romance lead | approx | No pastel preset; identity colours must still separate |
| 9 | Film / 35mm grain | Split-tone, subtle grain, soft highlight roll-off | Slow, deliberate, long joins | Dissolve (grainy), fade | Serif title, letter-spaced | cinematic-film + grain | capcut-cinematic-slow-zoom | Piano, indie, story (1–2) | Tanjiro, Rengoku, Ike story | approx | No film preset; grain ≥12 reads as damage on flat colour |
| 10 | VHS / analog tape | Soft colour shift, noise, crushed blacks, tracking lines | Jitter, rewind accents, date-stamp feel | Signal-glitch, fade through static | Mono/typewriter timestamp | vhs-tape (§11.2) | capcut-aesthetic-lofi (vhs@0.35) | Synthwave, slowed retro, horror-adjacent (2–4) | Flashback villain, 90s-style hero | approx | Grade world + `overlay{type:vhs}` engine-real, preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (feathered tracking band travelling down + scanlines + chroma fringe + 0.7Hz flicker capped 0.03 amplitude, opacity taste cap 0.5 warning; `CAPCUT-OVERLAYS.md` §4; preset JSON checked 2026-12-16, switch from grain@0.2 kept overlays 8/49, grain presets 2→1, total changing — recheck) but **no dedicated VHS preset** (lo-fi lyrics preset carries it; no mono timestamp text), so approx not have; still no head-switch band/date stamp/dropout/scratches/rewind/softness; `overlay{type:retro}` is faded film only, not this row; explicit request only, test face readability |
| 11 | Neon / cyberpunk / synthwave | Deep blacks, boosted blue/magenta neon | Velocity whip, glow trails | Glitch, zoom, light flash | Neon glow caps | neon-cyber (§11.1) | capcut-glitch-rgb, capcut-countdown-drop (close, neither is a neon preset) | Phonk, synth, EDM (4–5) | Gojo (blue), cyber villain, night-city hero | approx | Grade world now exists (selective blue/magenta/cyan, optional payoff `rgbashift` fringe) but no dedicated preset and no glow/bloom overlay; accent-rationing easily broken, one neon hue owns the reel |
| 12 | Manga / comic panel | Near-mono high contrast, one accent survives | Panel-open reveals, mask slide | Rectcrop, vert/horzopen, comic cut | Impact words, speech-bubble style | manga-mono | capcut-manga-panel, capcut-manga-panels | Slowed phonk, dramatic instrumental (3) | Iconic/manga audience, Ike, Gojo | approx | Multi-panel page shipped: `capcut-manga-panels` (`manga3` hero+2, beat reveals, CAPCUT-SPLIT.md); row stays approx — no speech bubbles/halftone/page-turn, strips/tall-left still design-only |
| 13 | Aesthetic soft / Life / Portrait | Warm natural, skin-first, light enhancement | Slow smooth, breathing push-in | Fade, blur dissolve | Small elegant lyrics | cream-red-makima / lofi-warm | slow-smooth-lyrics, lyrics-pop, capcut-aesthetic-lofi | Romantic vocal, Kalyani-type (2–3) | Makima, elegant/romantic lead | have | Real lyrics at vocal onsets or it fails (20% verdict) |
| 14 | Grunge | Dirty desaturated, harsh contrast, texture/noise, torn edges | Rough shake, abrupt cuts | Slice, pixelize, hard wipe | Distressed/grunge caps (own shapes only) | grunge-dark (§11.3) | — | Rock, dark phonk, angst (4–5) | Villain backstory, anti-hero | approx | Grade only (dirty desat, harsh contrast, heavy grain; synthetic-tested); no preset, torn edges/scratches/texture/distressed text; dirty flats + face rule conflict — explicit request only, frame-sheet proof on real clips |
| 15 | Dreamy / glow / bokeh | Soft pastel glow, lifted highlights, haze | Floaty slow-mo, blur resolves | Bubble/blur dissolve, light leak | Glow fade-in, small serif | pastel-cute / lofi-warm | capcut-couple-love-story, slow-smooth-lyrics | Dream pop, soft romantic (1–2) | Marin, romance lead, memory beats | approx | No bokeh/glow overlay in engine; blur must not eat face |
| 16 | Horror / thriller | Near-black, sickly desat, negative/strobe accents | Withheld reveal, sudden snap | Dark flash, signal glitch, fadeblack | Flicker, typewriter, sparse | horror-red (§11.4) | — (capcut-dark-villain-aura is menace, not horror) | Horror sting, dark ambient (1, spikes) | Cursed villain, horror-arc moment | approx | Grade only (near-black, colour withheld except red — red must already exist in clip; synthetic-tested); no horror preset, strobe/negative/flicker/jump timing not built (the hero-slot dark dip `dark{}` is preset-real in 3/49 checked 2026-12-16, but that is a menace dip, not a horror strobe/preset); strobe budget + face rule; only on explicit request, withheld reveal required or use dark-villain |
| 17 | Cute / kawaii | Bright pastel, glossy, high key | Bounce/pop cuts, sticker-shape accents (own-drawn) | Circleopen, zoomin, fadewhite (budgeted) | Rounded bounce pop | pastel-cute | capcut-birthday-celebration, capcut-photo-slideshow-beat | Cute pop, birthday (3–4) | Marin, chibi/cute moments, celebration | approx | No cute preset; no copied stickers — generic shapes only |
| 18 | Luxury / black-gold | Black + gold/bronze, rich shadows, polished highlights | Slow attitude walk, controlled push-in | Smooth slide, glare/light | Gold serif, shine/outline, letter-spaced | cream-red-makima darkened (partial) | capcut-attitude-slow-walk, capcut-flash-glow-reveal | Slowed luxury phonk, attitude (3) | Makima, Ayanokoji, rich/heir character, Ike | approx | No black-gold grade world; gold must stay accent, not wallpaper |
| 19 | Sports / action hype | Hot contrast, vivid kit/identity colours | Velocity, dive/bounce, freeze accents | Whip, zoom, shake | Bold italic-style caps, score/count words | vibrant-anime / warm-mass-festival | capcut-speed-lines-anime, fast-beat, capcut-ranking-top5 | Hype EDM, mass beat (4–5) | Shonen hero, tournament arc, duo rivals | approx | No sports preset (scorebug/stats overlay absent); freeze accent no longer a gap — real in 7 presets (§5) / `--freeze-beats`/`--freeze-slots`, borrow one, it is not sports-specific |
| 20 | Travel / landscape | Vivid sky/greenery, bright HDR feel | Aerial-feel push, pan across scenery | Smooth push, blur dissolve, mask wipe | Clean slide-in place/title | vibrant-anime intent + selective greens/cyans (partial, not in preset fields) | capcut-travel-landscape (lightleak@0.18, freeze postcard) | Travel pop, chill vocal (2–3) | Scenery-led moment, journey arc | approx | Preset shipped Batch 47 (JSON checked 2026-12-16) but no landscape-vivid grade world/selective green-cyan, no map/pin/lower-third, push_in is fixed crop pan not drone; anime clips rarely scenery-led — clip choice carries vistas, frame-sheet faces for saturation |
| 21 | Food warm pop | Warm saturated appetising pop | Quick pop cuts, steam/glow accents | Zoomin, circleopen | Bounce pop labels | warm-mass-festival (warmth only, no food world) | capcut-food-warm-pop (particles@0.15, freeze+flash) | Upbeat pop (3–4) | Comedy/food scene only | approx | Preset shipped Batch 48 (JSON checked 2026-12-16), explicit food/comedy ask only — not a priority anime-reel style; no selective red/green grade (skin can go orange, frame-sheet reaction slots), particles are spark dots not steam/confetti, steam must already be in the clip, no ingredient/step/price/menu layout |
| 22 | Fashion / outfit | Clean editorial colour, outfit colours pop | Outfit-change snap on beat, walk cycle | Hblur, smooth, circleopen | Minimal title, look-change word | pastel-cute / vibrant-anime by character | outfit-change, capcut-attitude-slow-walk | Fashion pop, phonk-lite (3–4) | Marin, Makima, stylish lead | have | Matched framing is clip choice, not an effect |
| 23 | Mono / B&W | Pure or near monochrome, contrast carries emotion | Slow holds, colour-return payoff | Fadegrays, fadeblack, dissolve | White serif/caps, sparse | manga-mono (pure mode) | capcut-manga-panel, capcut-sad-piano-memories | Piano, sad vocal, build-before-drop (1–3) | Flashback, grief, villain origin | have | Muddy mid-grey faces — gamma protects skin |
| 24 | Night city / sleepless | Cool blue city, neon hints, lifted night detail | Slow drift, light trails | Fadeblack, radial, blur | Small cold title | dark-villain / ice-blue-gojo | capcut-slowed-aura, voice-cold-monologue | Night lofi, slowed (2–3) | Gojo, Ayanokoji, city hero | approx | Night-lift is normalise+gamma, not a look; no city-light overlay |
| 25 | Sad / memories / shayari | Desaturated teal-grey, amber memory variant | Very slow push-in, fades not cuts | Fadegrays, dissolve, fadeslow | One quiet line / two-line couplet, small centre | sad-muted | capcut-sad-piano-memories, capcut-shayari-two-line, quote-portrait | Sad piano/vocal (1) | Tanjiro grief, backstory, Veer/Adi | have | Merely grey = fail; keep one colour to hold |
| 26 | Romantic / couple | Warm soft, glow, pink-cream highlights | Slow even slots, soft joins | Fade, dissolve | Names/date + one sweet line (own words) | pastel-cute / cream-red-makima | capcut-couple-love-story, slow-smooth-lyrics | Romantic vocal (2–3) | Couple leads, Ike romance arc | have | No copied heart motifs; grade+text carry it |
| 27 | Mass festival / party / celebration | Hot warm saturated, gold accents | Entry pose first/last, dance cuts on beat | Zoomin, smooth, hblur | Big pop hook | warm-mass-festival | mass-dance-festival, capcut-birthday-celebration | Folk/mass/dance (4) | Mass-entry hero, Naruto/Luffy joy | have | Confetti shipped in `capcut-birthday-celebration` only (confetti@0.35, preset JSON checked 2026-12-16; procedural rectangles, face-thinned, screen-blend, 0.4 taste cap; `mass-dance-festival` has no overlay); particles are engine-real and preset-real in 2/49 presets (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15); no paper physics, balloon shapes or sticker library |
| 28 | Velocity / shake edit | Any world, usually cool/dark, sharpened | Speed dips slow on hit, races between; decaying shake | Whip/zoom/hblur centred on beat | 0–1 hook word | Per character (ice-blue/dark/vibrant) | capcut-velocity-ramp, capcut-beat-sync-shake | Phonk/EDM (5) | Gojo, Sasuke, action hero | approx | Freeze heroes now preset-real in both named presets (beat-sync-shake 0.5-beat, velocity-ramp 1-beat; §5); row stays approx on its other signature elements as previously assessed (CAPCUT-SHAKE-VELOCITY.md) — freeze alone does not make it `have` |
| 29 | Speed-lines shonen | Hot saturation, wind streaks | 1 beat/slot, motion-direction joins | Hl/hr/vu/vd wind | Impact words | vibrant-anime / warm-mass | capcut-speed-lines-anime | Action OP, phonk (4–5) | Naruto, Luffy, Yuji, dash attacks | have | Four wind directions in one cycle + speedlines@0.35 static radial-ray overlay (face-clear centre; not animated/hand-drawn) |
| 30 | Aura / glow / bling | Dark base, glowing accent rim/aura | Blur-dark open resolving to stare, flash reveal | Radial, fadewhite (drop only), zoomin | Glow word at reveal only | dark-villain / ice-blue-gojo | capcut-flash-glow-reveal, capcut-slowed-aura, capcut-dark-villain-aura | Slowed aura, drop phonk (3–5) | Gojo domain, villain aura, power-up | approx | Threshold-bloom glow preset-real in `capcut-dark-villain-aura` (glow@0.6) and `capcut-alt-double-exposure-dissolve` (glow@0.35, dissolve-window bloom only), and fixed-violet aura wash preset-real in `capcut-slowed-aura` (aura@0.35, face-clear centre, cap 0.5 warning, checked 2026-12-16, overlays 13/49 after travel+nature 11/49 then food+alt); tracked rim/matte still gap (`CAPCUT-MASK.md` B44-C), flash-glow preset itself is grade+flash illusion; row stays approx |
| 31 | Photo dump / scrapbook / collage | Warm bright, mixed-media feel | Fast even stills, one hero hold | Zoomin cycle, fadewhite end | Title + date lines | warm-mass / lofi-warm | capcut-recap-photo-dump (retro@0.35 overlay), capcut-photo-slideshow-beat, capcut-grid4-recap | Recap pop (3–4) | Character journey, birthday, year recap | approx | Grid shipped: `capcut-grid4-recap` (`grid4`, 4 cells, CAPCUT-SPLIT.md) + `capcut-split-duo`; row stays approx — only fixed 2/3/4-cell layouts, no free collage/scrapbook or per-cell labels; tier rows shipped separately as `capcut-tier-list` (position only) |
| 32 | Y2K / internet | Chrome/pink, digicam flash, early-web graphics | Flash-photo cuts, jitter | Fadewhite, pixelize | Pixel/retro-web text (own shapes) | y2k-chrome (§11.5) | — | Y2K pop, hyperpop (4) | Marin fashion, playful lead | approx | Grade only (digicam-flash pink/cyan pop; synthetic-tested); no preset, chrome gradient/pixel text/HUD/sticker shapes — without those layers it can read as bright pastel, say so; trend-churn, low priority |
| 33 | Alternative / experimental | Radical colour schemes, superposition/double exposure | Morph, swirl, unpredictable | Spin/swirl, morph, mask wipe (shipped: long dissolve/distance/fade) | Experimental placement (shipped: sparse centred) | Phrase-swap only (§5 GRADE), mono→colour slot ratio | capcut-alt-double-exposure-dissolve (glow@0.35, slice-only glitch+dark) | Experimental/alt (varies) | One deliberate weird beat only | approx | Preset shipped Batch 48 (JSON checked 2026-12-16), explicit experimental ask only; no true superposition/double-exposure layer/blend — blend exists only inside each 0.85s transition window, never call it a double-exposure reel; no morph/swirl/spin/kaleidoscope, no per-phrase grade swap (bw switch is slot-count), no experimental text placement; whole-reel weird colour still breaks face/identity rules |
| 34 | Minimal clean / editorial | Neutral, lots of negative space, one colour | Slow, precise, few cuts | Fadefast, smooth slide | Clean slide/wipe lower-third style | cream-red-makima / cinematic-film | quote-portrait, capcut-text-hook, voice-motivational | Voice bed, calm vocal (1–2) | Ayanokoji quote, Makima, motivational | approx | No editorial preset; restraint is the style — easy to overdo text |
| 35 | Gaming / streamer | Neon-dark, HUD feel, high contrast | Fast cuts, countdown/ranking beats | Glitch, zoomin, squeeze | HUD-style caps, numbers | dark-villain + neon push | capcut-countdown-drop, capcut-ranking-top5, capcut-glitch-rgb, capcut-guess-reveal, capcut-tier-list | EDM/phonk (4–5) | Versus/ranking/guess/tier formats, duo | approx | No HUD overlay; numbers via timed lines only. Tier rows shipped as `capcut-tier-list` (`tier4`, S/A/B/C position only, bottom-up reveal, CAPCUT-SPLIT.md) — no tier letters/labels/header column in engine |
| 36 | Nature / scenery green | Vivid greens, fresh daylight, HDR detail | Slow pan/push, calm | Fade, smooth | Small clean title | vibrant-anime intent + selective greens (partial, not in preset fields) | capcut-nature-scenery-green (particles@0.12) | Chill, healing vocal (1–2) | Tanjiro forest, journey/healing beat | approx | Preset shipped Batch 47 (JSON checked 2026-12-16) but no scenery/landscape grade world or selective-green/HDR lift; particles are dust dots not petals/fireflies; clip choice must carry greens, saturation can tip foliage/identity colours neon |

## 4. Grade-world cross-reference (GRADE.md, 16 worlds)

| World | Styles it serves |
|---|---|
| ice-blue-gojo | Anime clean (Gojo), night city, aura, velocity |
| cream-red-makima | Aesthetic soft, luxury (darkened), minimal editorial, romantic |
| dark-villain | Dark aura, glitch, gaming, night city (neon/horror now have §11 worlds) |
| warm-mass-festival | Vibrant, mass/party, food warmth, photo dump |
| pastel-cute | Pastel, cute, dreamy, romantic, fashion (Marin) (Y2K now y2k-chrome) |
| sad-muted | Sad/shayari, mono-adjacent grief (grunge now grunge-dark) |
| manga-mono | Manga panel, mono/B&W, build-before-drop |
| cinematic-film | Cinematic, film grain, minimal editorial |
| lofi-warm | Lofi, retro, aesthetic, dreamy |
| retro-faded (§10.1) | Retro, flashback (VHS now has its own world below) |
| vibrant-anime (§10.1) | Anime clean, vibrant, sports, travel/nature (partial), speed-lines |
| neon-cyber (§11.1) | Neon/cyberpunk, glitch (payoff fringe), gaming neon push |
| vhs-tape (§11.2) | VHS/analog, flashback beat |
| grunge-dark (§11.3) | Grunge, dirty anti-hero backstory |
| horror-red (§11.4) | Horror/thriller (red-accent dread only) |
| y2k-chrome (§11.5) | Y2K/internet colour-flash feel |

The five §11 worlds are grade-only `approx` (synthetic `testsrc2`-tested;
real-clip frame sheet + face A/B still required, GRADE.md §11) — they do
not close their rows' preset/overlay/text sides. Still-missing worlds if
ever built (own chains, frame-sheet tested, never downloaded LUTs):
black-gold-luxury, landscape-vivid (food/alternative likewise have presets but no dedicated grade world, Batch 48). Priority order for this user:
black-gold (phonk/attitude reels) > a dedicated neon preset
(`glitch{}` itself is now preset-real in 4/49, true RGB in 3/49) >
horror/grunge preset+overlay layers and a dedicated VHS preset (the
`vhs` overlay layer itself is preset-real in `capcut-aesthetic-lofi`
vhs@0.35 checked 2026-12-16; retro is not a VHS layer) >
landscape-vivid world (travel/nature presets now ship as `approx`,
§3 rows 20/36) / Y2K (skip; food/alternative presets ship as `approx`
Batch 48, §3 rows 21/33, explicit ask only, no dedicated worlds).

## 5. Preset inventory (49, verified by `ls templates/presets/`)

best-moments-montage, capcut-aesthetic-lofi,
capcut-alt-double-exposure-dissolve, capcut-attitude-slow-walk,
capcut-beat-sync-shake, capcut-birthday-celebration,
capcut-cinematic-slow-zoom, capcut-countdown-drop, capcut-couple-love-story,
capcut-dark-villain-aura, capcut-duo-versus, capcut-flash-glow-reveal,
capcut-food-warm-pop, capcut-glitch-rgb, capcut-grid4-recap, capcut-guess-reveal,
capcut-karaoke-highlight, capcut-manga-panel, capcut-manga-panels,
capcut-nature-scenery-green, capcut-photo-slideshow-beat, capcut-ranking-top5,
capcut-recap-photo-dump, capcut-sad-piano-memories, capcut-shayari-two-line,
capcut-slowed-aura, capcut-speed-lines-anime, capcut-split-duo,
capcut-text-hook, capcut-tier-list, capcut-travel-landscape,
capcut-velocity-ramp, fast-beat, lyrics-pop, mass-dance-festival,
montagem-phonk, outfit-change, quote-portrait, slow-smooth-lyrics,
story-cliffhanger, tech-5-skills-list, tech-capcut-alternative,
tech-gaze-attention, tech-model-demo, tech-skill-pipeline, tech-tool-repo,
transformation-loop, voice-cold-monologue,
voice-motivational.

Preset-to-style quick pick: phonk/dark → montagem-phonk,
capcut-dark-villain-aura, capcut-slowed-aura · lyrics/elegant → lyrics-pop,
slow-smooth-lyrics, capcut-aesthetic-lofi, capcut-karaoke-highlight ·
sad/quote → capcut-sad-piano-memories, capcut-shayari-two-line,
quote-portrait · energy/action → fast-beat, capcut-beat-sync-shake,
capcut-velocity-ramp, capcut-speed-lines-anime, capcut-glitch-rgb ·
reveal/format → transformation-loop, capcut-flash-glow-reveal,
capcut-countdown-drop, capcut-ranking-top5, capcut-guess-reveal,
capcut-duo-versus · life/celebration → capcut-couple-love-story,
capcut-birthday-celebration, capcut-recap-photo-dump,
capcut-photo-slideshow-beat, outfit-change, mass-dance-festival ·
story/voice → story-cliffhanger, voice-cold-monologue, voice-motivational,
capcut-text-hook, capcut-cinematic-slow-zoom, best-moments-montage ·
tech/voice → tech-5-skills-list, tech-capcut-alternative,
tech-gaze-attention, tech-model-demo, tech-skill-pipeline, tech-tool-repo (voice mode,
pop text, cool grade 5/6; proof/screen clips + timed lines supplied
by user, no generated cards/overlays) ·
manga → capcut-manga-panel, capcut-manga-panels · split/grid →
capcut-split-duo, capcut-grid4-recap, capcut-tier-list · attitude →
capcut-attitude-slow-walk · travel/scenery → capcut-travel-landscape
(several places, route, place lines), capcut-nature-scenery-green
(one place, long green holds, no labels) · food/comedy (explicit ask
only) → capcut-food-warm-pop · alternative/experimental (explicit ask,
one weird beat) → capcut-alt-double-exposure-dissolve.

Hero-feature reality check (verified in preset JSON, 2026-12-16):
**freeze is preset-real in 7/49** — capcut-beat-sync-shake (1 hero,
0.5 beat), capcut-dark-villain-aura (2, 1 beat), capcut-food-warm-pop
(1, 0.5 beat bite hold), capcut-travel-landscape
(1, 1 beat postcard), capcut-velocity-ramp (1, 1 beat), montagem-phonk
(2, 1 beat), transformation-loop (2, 1 beat);
plus `--freeze-beats`/`--freeze-slots` elsewhere (never stills, no active
freeze in voice mode, never shares a slot with velocity). **True RGB
glitch is preset-real in 3/49** — capcut-glitch-rgb (3 heroes,
0.5 beat, 8px, `slice=true`), fast-beat (2, 0.5, 6px,
`slice=false`), montagem-phonk (2, 0.5, 6px, `slice=false`)
enable true-RGB `glitch{}` (`rgbashift` window centred on the incoming
beat, pure-edit only); `glitch{}` preset-real in 4/49 incl. slice-only
capcut-alt-double-exposure-dissolve (1, 0.5, `rgb_shift:0`, `slice=true`),
so `slice=true` in 2/49. Band-slice `slice=true` is engine-real:
fixed 8 horizontal bands, even +dx / odd -dx,
dx = `2*max(rgb_shift,8)`px at 1080w scaled, same beat-centred
window before `rgbashift`, smear-clamped edges, slice-only
`rgb_shift=0` works, `slice` absent/false legacy bit-identical;
horizontal/fixed-band only, no datamosh. **White-flash heroes are
preset-real in 3/49** (`capcut-countdown-drop`,
`transformation-loop`, `capcut-food-warm-pop` 1/0.5/0.35/min-gap 8). **Dark-beat heroes are preset-real in
3/49 checked 2026-12-16** — `dark{heroes,beats,strength,
min_gap_beats}` (defaults 3/0.5/0.5/4) in
`capcut-dark-villain-aura` (2, 0.5 beat, 0.6, min-gap 8) and
`capcut-attitude-slow-walk` (2, 0.5, 0.5, min-gap 8) and
`capcut-alt-double-exposure-dissolve` (1, 0.5, 0.45, min-gap 8): factor
`1-strength*raised-cosine` centred on the incoming beat, min
`(1-strength)` on the beat frame, gated `geq` toward
black/neutral (no hue shift); strength 0–1 hard, taste warning
>0.85, lyrics ≤0.35, voice banned, layout excluded, stills
eligible, flash+dark multiplicative with per-slot warning,
absent = legacy bit-identical, report `dark_slots`; gated `geq`
expensive at 1080×1920 (~4s/5 frames measured).
Split/grid/tier layouts: **shipped, preset-real in 4/49** —
`capcut-split-duo` (`duo-stack`), `capcut-manga-panels` (`manga3`),
`capcut-grid4-recap` (`grid4`), `capcut-tier-list` (`tier4`,
position only — no tier letters/labels; CAPCUT-SPLIT.md). Overlays: whole-canvas overlay **shipped, preset-real in 13/49**
(total checked 2026-12-16, changing — recheck;
`capcut-slowed-aura` aura@0.35 fixed-violet face-clear wash
cap 0.5 warning, not a matte/rim (`CAPCUT-MASK.md` B44-C),
taking overlays 8→9/49, then travel+nature 9→11/49, then food+alt 11→13/49, `capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories`
grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3,
`capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration`
confetti@0.35 procedural rectangles, face-thinned, screen-blend,
0.4 taste cap — no paper physics or sticker library,
`capcut-speed-lines-anime` speedlines@0.35
static radial rays, face-clear centre, `capcut-dark-villain-aura`
glow@0.6 threshold bloom — glow itself not a coloured wash,
`capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green`
particles@0.12, `capcut-food-warm-pop` particles@0.15,
`capcut-alt-double-exposure-dissolve` glow@0.35 — travel+nature taking
overlays 9→11/49, then food+alt 11→13/49, preset JSONs
checked 2026-12-16); `particles` (warm spark/dust dots) is engine-real
and preset-real in 2/49 presets (nature + food, above); `glow` likewise
2/49 (dark-villain @0.6 + alt @0.35). `retro` type is engine-real
(sepia+grain+vignette+contrast, one opacity-scaled chain under text,
>0.5 taste warning not error, no tracking lines/scratches/flicker/
date stamp; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49).
`vhs` type is also engine-real (tracking band + scanlines + chroma
fringe + 0.7Hz flicker, opacity taste cap 0.5 warning, no date
stamp/head-switch), preset-real in `capcut-aesthetic-lofi` at
vhs@0.35 at the same check — switched from grain@0.2, so the
preset-real overlay count stayed 8/49 at that switch and grain
presets drop 2→1; slowed-aura aura@0.35 later took overlays to
9/49, then travel+nature to 11/49, then food+alt to 13/49 (total changing — recheck).
`CAPCUT-OVERLAYS.md` holds the wider procedural recipes/gaps for
other overlay types.

## 6. Gaps summary (honest, do not fake)

- **Gap styles (0):** none of the 36 rows is `gap` after Batch 48.
  Food + alternative/experimental left `gap` in Batch 48 (presets
  shipped, JSONs checked 2026-12-16) for `approx`, not `have` — neither
  is a priority anime-reel style for this user, explicit ask only; no
  food grade world/selective red-green, steam or recipe layout, and no
  true superposition layer/blend, morph/swirl or per-phrase grade swap.
  Travel/landscape + nature/scenery likewise left `gap` in Batch 47
  for `approx`, not `have` — no landscape-vivid/scenery grade world or
  selective green/cyan lift. `gap 0` means every row has an honest
  starting point, not that every signature element exists.
- **Approx styles (25), by missing signature element:** food/alternative
  (dedicated preset, no dedicated grade world; food: no selective
  colour/steam/recipe layout, particles are spark dots; alternative:
  no true double-exposure layer/blend, morph/swirl, per-phrase swap or
  experimental text); travel/nature
  (dedicated preset, no dedicated grade world/selective colour,
  no map/pin/lower-third, fixed push_in pan); grade-only with
  no dedicated preset — VHS (`vhs` overlay preset-real in
  `capcut-aesthetic-lofi` vhs@0.35 checked 2026-12-16: tracking
  band/scanlines/fringe/flicker, still no date stamp/head-switch/
  rewind; retro is not VHS), grunge (texture/
  distressed text), horror (preset + strobe/flicker timing), Y2K (chrome/
  pixel text/HUD), neon (dedicated preset + glow/bloom);
  datamosh glitch (true RGB split itself is preset-real,
  `glitch{}` in 4/49 (true RGB 3/49), and band-slice `slice=true` is enabled in
  `capcut-glitch-rgb` + slice-only alt preset (2/49) as fixed-8-band horizontal only, but no
  datamosh and no neon-cyber preset grade); split shipped in
  4/49 but fixed layouts only — free collage/scrapbook,
  labelled tier board (letters/header/
  multi-tile rows), speech bubbles/halftone still design-only
  (CAPCUT-SPLIT.md; tier4 rows themselves shipped, position only); still missing — glow/bokeh
  overlay layers in presets (confetti now preset-real in
  `capcut-birthday-celebration` confetti@0.35, checked 2026-12-16 —
  procedural rectangles, face-thinned, screen-blend, 0.4 taste cap,
  no paper physics/sticker library; `particles` is engine-real and
  preset-real in 2/49 presets (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15); recipes: CAPCUT-OVERLAYS.md),
  still-photo input, HUD/scorebug, black-gold/pastel dedicated grades,
  dedicated retro/clean-anime/film/pastel/cute/editorial presets
  (retro overlay type engine-real, preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49; still no
  dedicated retro preset, row 1 stays `approx`). Freeze
  accent is **closed** (preset-real in 7, §5) and dark-beat heroes
  are **closed** (preset-real in 3/49 checked 2026-12-16, §5);
  neither counts as a gap. Each remaining gap is named in its matrix row; CAPCUT-EFFECTS.md /
  CAPCUT-SHAKE-VELOCITY.md / CAPCUT-SPLIT.md / CAPCUT-OVERLAYS.md
  own the approximation designs.
- **Have styles (11):** cinematic, lofi, dark villain/aura, vibrant,
  aesthetic soft, fashion, mono, sad/shayari, romantic, mass festival,
  speed-lines. No row was promoted to `have` in this recount — travel/nature
  and food/alternative gained presets but no dedicated grade world, and grade worlds
  alone are not a shipped preset, and glitch's
  preset-real RGB heroes (3/49, band-slice `slice=true` in
  `capcut-glitch-rgb` + slice-only alt, fixed-8-band horizontal only) still lack
  datamosh + a neon-cyber preset grade.
- **Never-gap rules:** no style justifies copied CapCut assets/fonts/music,
  downloaded LUT packs, flash/shake spam, hidden faces, or wrong lyrics.
  A named style is never evidence the reel works — frame sheet + taste
  gate decide (TASTE.md, GRADE.md §8).

## Sources (paraphrased, style only; URLs verbatim)

- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-04-filters.md
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-09-effect-metadata-top150.md
- https://github.com/tashisleepy/capcut-ai-director/blob/HEAD/knowledge-base/KF-07-audio-music-intelligence.md
- https://www.capcut.com/help/recommended-alternative-effects
- https://filmora.wondershare.com/video-creative-tips/capcut-aesthetic-luts-for-edits.html
- https://mycreativefx.com/blog/capcut-effect-packs-the-complete-guide-to-mobile-effects-bundle-resources
- https://editatease.com/blogs/capcut-text-animation
- https://capsapk.com/trending-capcut-transitions-2026/
- https://www.videoproc.com/video-editor/how-to-make-a-velocity-edit.htm

---

## 7. Gap-style preset designs (Batch 36C, 2026-12-16 — travel+nature shipped Batch 47; food/alternative shipped Batch 48)

Original preset *designs* for the four former `gap` rows (#20
travel/landscape, #21 food, #33 alternative/experimental, #36
nature/scenery). **Batch 47 update (2026-12-16):** §7.1 travel and §7.4
nature preset JSONs are now shipped in `templates/presets/` (fields
match the sketches below; JSONs checked 2026-12-16 — travel
lightleak@0.18 + 1-beat freeze, nature particles@0.12, no heroes),
taking overlays 9→11/49 and freeze 5→6/49, and rows 20/36 moved
`gap → approx` (not `have` — no landscape-vivid/scenery grade world or
selective green/cyan; see Counts note). **Batch 48 update (2026-12-16):**
§7.2 food and §7.3 alternative preset JSONs are now shipped too (fields
match the sketches below; JSONs checked 2026-12-16 — food particles@0.15
+ 0.5-beat freeze/flash, alt glow@0.35 + slice-only glitch + dark dip),
taking overlays 11→13/49, freeze 6→7/49, flash 2→3/49, dark 2→3/49,
`glitch{}` 3→4/49 (`slice=true` 1→2/49, true RGB still 3/49), and rows
21/33 moved `gap → approx` (not `have` — no food/alternative grade
world, steam/recipe layout, or true superposition layer; see Counts
note). **Counts: have 11 · approx 25 · gap 0.** Shipped ≠ taste-proven:
all four still need a frame sheet on real clips + taste gate before any
reel is called good (clip choice carries vistas/greens/dishes/faces).

**Field reality check (read-only, 2026-12-16).** Every JSON sketch below
uses only fields the current engine already reads, verified against
`templates/render_template.py` `validate()` and its hero/overlay/layout
validators plus the segment/text/main readers:

- Required: `name, description, mode` (`pure-edit|voice|lyrics`),
  `beats_per_clip` (1–16), `transition_s` (0.05–1.0), non-empty
  `transitions`, `grade`, `text`, `audio`, `ending_text`.
- Optional validated: `beats_pattern` (0.5–16, multiple of 0.5),
  `shake/velocity/freeze/glitch/flash/dark` heroes (mode-gated; glitch is
  pure-edit only, freeze/flash/dark banned in voice, lyrics caps apply),
  `hero_priority`, `overlay` (`grain|vignette|lightleak|particles|
  speedlines|glow|confetti|retro|vhs|aura` + glow-only `threshold/knee/sigma/legacy`;
  retro = sepia+grain+vignette+contrast, >0.5 taste warning, not VHS;
  vhs = tracking band/scanlines/fringe/0.7Hz flicker, >0.5 taste
  warning, no date stamp/head-switch, preset-real in
  `capcut-aesthetic-lofi` vhs@0.35 checked 2026-12-16),
  `layout` (`duo-stack|manga3|grid4|tier4`, rejects all hero fields).
- Optional read-but-not-validated: `push_in` (fixed left→right crop pan on
  clips; stills get their own 1.00→1.12 push-in zoom), `border{color,
  width}`, `blur_open_s`, `bw_first_ratio` (first `round(n×ratio)` slots
  at saturation 0), `center_portrait`. `grade` is only
  `contrast/saturation/brightness` (eq) + `hue` + `warm|cool`
  (colorbalance) + `sharpen` + `vignette` — it is **not** a GRADE.md world
  chain and has no selective-colour/HSL, curves, or per-phrase swap.
  `text` is only centred drawtext title/subtitle/lines/ending
  (`hook_s, title_size/y/color, subtitle_size, line_size/y, ending_y,
  pop, colors`) with fade or pop sizing — no slide-in, lower-third,
  typewriter, or word-by-word highlight in the preset path. `audio` is
  only `music_volume` + `bass_boost_db`. Transition names below are only
  xfade names already used by shipped presets.
- **Confetti landed after this design check (2026-12-16):** `confetti`
  is now an engine overlay type and `capcut-birthday-celebration` ships
  confetti@0.35 (preset JSON checked 2026-12-16; procedural axis-aligned
  coloured rectangles, quarter-res hash grid, fall + sway, face-thinned
  not face-clear, screen blend washes on white, >0.4 taste warning not
  error, ~1.7× particles cost; no rotation/flutter/paper physics or
  balloon shapes). The birthday switch from particles@0.25 keeps
  whole-canvas overlays preset-real in 7/49 at that switch (recap
  retro@0.35 later took them to 8/49); the particles preset count
  drops 1 → 0 at that switch (`particles` = warm spark/dust dots,
  engine-real, explicitly not confetti; nature later took it 0→1
  with particles@0.12, Batch 47, food 1→2 with particles@0.15, Batch 48). `captions_ass` is not referenced by
  `render_template.py` or any preset. No sketch below needs confetti or
  ASS captions, and none silently gains either — revisit a design
  explicitly if confetti ever fits it. This note changes no §7 design,
  count, or shipped status.
- **Retro landed after this design check (2026-12-16):** `retro` is
  now an engine overlay type (sepia+grain+vignette+contrast,
  opacity-scaled, >0.5 taste warning not error; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49)
  — warm faded film only, no tracking lines/scratches/flicker/date
  stamp, and no §7 design gains retro silently; revisit a design
  explicitly if it ever fits.
- **VHS landed after this design check (2026-12-16, Batch 43C sync):**
  `vhs` is now an engine overlay type (tracking band + scanlines +
  chroma fringe + 0.7Hz flicker, opacity taste cap 0.5 warning, no
  date stamp/head-switch/dropout/scratches), preset-real in
  `capcut-aesthetic-lofi` at vhs@0.35 at the 2026-12-16 check
  (switched from grain@0.2; overlays stayed preset-real 8/49 at
  that switch, slowed-aura aura@0.35 later 9/49, then travel+nature 11/49,
  then food+alt 13/49, grain
  presets 2→1, total changing with parallel additions — recheck),
  so row 10 stays `approx` (no dedicated VHS preset) and no §7
  design gains vhs silently.
- Each sketch was checked in-memory against the current `validate()`
  (2026-12-16, all four pass). That proves field/shape legality only:
  `validate()` does not check unvalidated sub-keys or transition names,
  and legality is not a render, a frame sheet, or a taste verdict.

**Research basis (paraphrased, style structure only).** Public guides
describe: travel templates as a fast/hook opening, a steadier middle that
lets each place breathe, place/date title text, and a calm closing view,
organised by route or time of day and mixing wide views with human-scale
details; food looks as warmth + clarity + moderate saturation with short
varied clips alternating movement and finished-plate holds; alternative/
superposition looks as two layers blended (screen/overlay/soft-light,
opacity-tuned) so a second scene shows through the first; scenery filters
as amplified natural colour — bluer sky, greener grass, more vivid sunset
— with depth/contrast/vibrancy. **Folklore flagged, not used as rules:**
"first 3 seconds decide it", "80% watch on mute", template use-counts,
exact slider recipes (e.g. saturation +10–20, temperature +5–15), named
filter/LUT availability, and any claim that a look is trending or viral.
Those are guide folklore/marketing, vary by platform/region/account, and
none of the numbers below are copied from them — pacing/grade numbers are
our own starting points for a frame-sheet test, nothing more. No CapCut
assets, templates, filters, LUTs, fonts, stickers or music were copied or
downloaded; every design is an original combination of our own fields.

### 7.1 #20 Travel / landscape — shipped preset `capcut-travel-landscape` (Batch 47, `approx`)

- **Structure.** Hook: the widest vista first, character small inside the
  place (scale is the hook, not a face close-up), clean title = place or
  journey name in the hook window. Pacing `beats_pattern`
  `[4,2,2,4,2,2,1,1,4]`: 4-beat establishing vista → two 2-beat details
  (station/street/sign/food-equivalent) → 4-beat hero vista → two details
  → two 1-beat flashes of movement → 4-beat closing vista that mirrors the
  opening (route closes; loop-friendly if first/last place match).
  Transitions: smooth-push/dissolve family only (`smoothleft, dissolve,
  smoothright, fade, smoothup`, 0.45s, centred on beat) — direction
  changes read as travel, hard/glitch joins would break the place spell.
  Grade world: **vibrant-anime** (§10.1) as intent; the sketch's eq grade
  (contrast 1.08, saturation 1.22, brightness 0.02, sharpen) is only its
  preset-level shadow — the selective green/cyan lift that would make it
  a landscape world does not exist in preset grade fields. Overlay:
  `lightleak@0.18` as sun seasoning. Caption style: small clean centred
  lines, `pop:false`, place names only via a timed lines file, one per
  place, never a paragraph. Heroes: one `freeze` (1 hero, 1 beat) as a
  postcard hold — hero selection is deterministic (longest eligible slot
  first), so the hold is not guaranteed to land on the closing vista;
  name the slot with `--freeze-slots` if the exact postcard matters.
- **Preset JSON (shipped file `templates/presets/capcut-travel-landscape.json`, checked 2026-12-16; sketch fields match, shipped description drops the DESIGN ONLY prefix):**

```json
{
  "name": "capcut-travel-landscape",
  "description": "DESIGN ONLY (Batch 36C, not shipped): vista-hook journey, detail pairs, closing vista; vibrant-anime intent, lightleak seasoning, one freeze postcard. Limits: no landscape grade world or selective green/cyan in preset fields, no map/pin/lower-third, push_in is a fixed crop pan not a drone move.",
  "mode": "pure-edit",
  "beats_per_clip": 4,
  "beats_pattern": [4, 2, 2, 4, 2, 2, 1, 1, 4],
  "transition_s": 0.45,
  "transitions": ["smoothleft", "dissolve", "smoothright", "fade", "smoothup", "dissolve"],
  "grade": {"contrast": 1.08, "saturation": 1.22, "brightness": 0.02, "sharpen": true},
  "text": {"hook_s": 2.4, "title_size": 72, "title_y": 0.1, "title_color": "white",
           "line_size": 60, "line_y": 0.78, "pop": false, "colors": ["white", "#cfeeff"]},
  "audio": {"music_volume": 0.92},
  "ending_text": "",
  "push_in": true,
  "freeze": {"heroes": 1, "beats": 1, "min_gap_beats": 8},
  "overlay": {"type": "lightleak", "opacity": 0.18}
}
```

- **Footage/stills needed.** Ordered clips (`--clips-ordered`, route order
  is the story): 2–3 wide establishing vistas with the horizon/landmark
  safe under a vertical centre crop, character-in-place mids, 4 detail
  clips (sign, street, transport, food, hands), one closing vista
  (sunset/dusk preferred). Landscape stills are real slots (push-in zoom)
  and suit the vista slots, but moving water/clouds/crowds beat a still
  wherever the clip library has them. Song energy 2–3 (travel pop / chill
  vocal, user-supplied); a phonk drop fights this design — route that to
  velocity/glitch presets instead.
- **Honest limits.** No landscape-vivid grade world (§4 still lists it
  missing); saturation 1.22 lifts everything, so skin and identity colours
  can go neon before the sky looks HDR — frame-sheet the face slots, not
  just the vistas. `lightleak` always falls from the top-right corner
  whether the sun is there or not. `push_in` is a fixed horizontal crop
  pan, not an aerial push or a pan you can aim; stills zoom but do not
  pan. No map, route line, location pin, sticker, or slide-in lower-third
  exists in preset fields — place names are centred fading lines. Anime
  clips are rarely scenery-led, so clip choice carries this style; if the
  library has no true vistas, the design collapses into a generic montage
  and should not be faked by renaming one.
- **Routing.** Use for a journey/place-led reel with several
  locations and a route to close. Vs existing: `best-moments-montage` is
  the generic 8-beat calm montage with no route/detail rhythm;
  `capcut-cinematic-slow-zoom` is story/film (6-beat, lightleak@0.3,
  muted) — pick it when a character's moment matters more than the place;
  `capcut-recap-photo-dump`/`capcut-photo-slideshow-beat` are fast stills
  recaps with no vista holds; `capcut-aesthetic-lofi` is lyrics-led. One
  place, no journey → §7.4 nature preset, not this.

### 7.2 #21 Food warm pop — shipped preset `capcut-food-warm-pop` (Batch 48, `approx`)

- **Structure.** Hook: finished dish close-up or the bite/reaction face in
  frame 1 — appetite or comedy, never raw ingredients first. Pacing
  `beats_pattern` `[2,1,1,2,1,1,2,4]`: 2-beat reveal → two 1-beat process
  pops (pour/pull/flip/steam-equivalent action) → 2-beat second dish or
  reaction → two 1-beat pops → 2-beat bite → 4-beat final hold on the
  finished plate / satisfied face (the hold is the payoff; do not cut it
  short for one more pop). Transitions: pop family (`zoomin, circleopen`,
  one `fade` to land the hold, 0.18s) — quick and round, no whip/glitch.
  Grade world: **warm-mass-festival** warmth as intent; sketch eq grade
  contrast 1.10, saturation 1.28, brightness 0.04, `warm:true`, sharpen.
  Overlay: `particles@0.15` warm spark dots as seasoning only — they are
  not steam, not confetti, and must never be sold as either. Caption
  style: `pop:true` short labels (dish name, one-word reaction) via timed
  lines; a recipe's steps do not fit this text system. Heroes: one
  `freeze` (0.5 beat, bite/reaction hold) + one `flash` (0.5 beat,
  strength 0.35, reveal sparkle on the cut); selection keeps flash off a
  freeze hold it would reach, but exact slots still need
  `--freeze-slots`/report checking. Border `#ffb300` width 10 = menu-card
  frame, our own shape.
- **Preset JSON (shipped file `templates/presets/capcut-food-warm-pop.json`, checked 2026-12-16; sketch fields match, shipped description rewritten with the honest limits):**

```json
{
  "name": "capcut-food-warm-pop",
  "description": "DESIGN ONLY (Batch 36C, not shipped): dish-reveal hook, process pops, bite freeze, final plate hold; warm-mass warmth, pop labels, particles seasoning. Limits: particles are spark dots not steam/confetti, no selective red/green grade, no recipe-step layout.",
  "mode": "pure-edit",
  "beats_per_clip": 2,
  "beats_pattern": [2, 1, 1, 2, 1, 1, 2, 4],
  "transition_s": 0.18,
  "transitions": ["zoomin", "circleopen", "zoomin", "zoomin", "circleopen", "fade"],
  "grade": {"contrast": 1.1, "saturation": 1.28, "brightness": 0.04, "warm": true, "sharpen": true},
  "text": {"hook_s": 1.6, "title_size": 88, "title_y": 0.1, "title_color": "#ffe600",
           "line_size": 76, "line_y": 0.74, "pop": true,
           "colors": ["white", "#ffe9a8", "#ffb3c1"]},
  "audio": {"music_volume": 0.95, "bass_boost_db": 2},
  "ending_text": "",
  "push_in": true,
  "border": {"color": "#ffb300", "width": 10},
  "freeze": {"heroes": 1, "beats": 0.5, "min_gap_beats": 8},
  "flash": {"heroes": 1, "beats": 0.5, "strength": 0.35, "min_gap_beats": 8},
  "overlay": {"type": "particles", "opacity": 0.15}
}
```

- **Footage/stills needed.** Finished-dish close-ups (vertical-crop safe,
  dish centred), action clips (pour, cheese-pull, flip, steam rising —
  the steam must already be in the clip), one readable bite/reaction face
  for the freeze, comedy beat if the scene has one. Dish stills work as
  reveal/hold slots (push-in zoom); process slots need real motion or the
  pops read as a slideshow. Song energy 3–4 upbeat pop, user-supplied.
- **Honest limits.** This is the lowest-priority style for this user
  (§3/§6: not an anime-reel style here; explicit food/comedy ask only) —
  the shipped preset exists so such a request has an honest starting
  point, not as a recommendation. Global warm saturation makes skin orange and
  reds neon before greens look fresh; there is no selective HSL in preset
  grade fields to protect faces, so reaction slots need a frame-sheet
  check and may need saturation pulled to ~1.15. No steam/glow accent can
  be added or tracked; `flash` brightens the whole frame on the beat, it
  does not make food glisten. No ingredient list, step cards, price/menu
  layout exists in current fields; confetti now exists as an overlay
  field (`capcut-birthday-celebration` confetti@0.35, checked
  2026-12-16) but this preset does not use it — celebration rectangles
  are not a food accent.
- **Routing.** Use only on an explicit food/comedy ask
  for a dish-led or eating-comedy scene. Vs existing:
  `capcut-birthday-celebration` is person/celebration-led (confetti@0.35
  checked 2026-12-16, gold border, wish lines) — a birthday cake with a person belongs there;
  `mass-dance-festival` is entry/dance energy, warmth only by coincidence;
  `capcut-photo-slideshow-beat` is uniform fast stills with no reveal/hold
  rhythm. A travel reel with one food detail stays §7.1; do not switch
  families for a single slot (§1).

### 7.3 #33 Alternative / experimental — shipped preset `capcut-alt-double-exposure-dissolve` (Batch 48, `approx`)

- **Structure.** One deliberate weird phrase inside an otherwise readable
  reel — never whole-reel weird colour (§3 row 33, §2 rules 3–4). Hook: a
  readable face/portrait hold, small title, `blur_open_s` 0.8 so the face
  resolves out of blur. Pacing `beats_pattern` `[6,6,2,2,6]`: two 6-beat
  slow holds joined by a long dissolve (the superposition window: both
  scenes visible only while the 0.85s xfade crosses, centred on the beat)
  → two 2-beat disturbance slots → 6-beat return hold in full colour.
  `bw_first_ratio: 0.4` puts the opening slots in mono and returns colour
  for the payoff (grade-world intent: **manga-mono → vibrant-anime**
  phrase-swap, §5 GRADE; the preset grade itself is one global eq —
  contrast 1.12, saturation 1.18, brightness −0.01, `cool:true`,
  vignette — and cannot swap per phrase). Transitions: dissolve family
  only (`dissolve, distance, fade`, 0.85s); no spin/swirl/morph name is
  used because none is in the shipped preset transition inventory.
  Overlay: `glow@0.35` (threshold 0.72, knee 0.08, sigma 18) so highlights
  bloom through the dissolve. Caption style: sparse, small, `pop:false`,
  centred — experimental placement is not available in preset text fields,
  so restraint carries it. Heroes: exactly one slice-only `glitch`
  (`rgb_shift:0, slice:true`, 1 hero, 0.5 beat — band displacement with
  no RGB fringe) + one `dark` dip (1 hero, 0.5 beat, strength 0.45) as
  the single disturbance; more heroes turn "one weird beat" into a glitch
  reel, which already has a preset.
- **Preset JSON (shipped file `templates/presets/capcut-alt-double-exposure-dissolve.json`, checked 2026-12-16; sketch fields match, shipped description rewritten with the honest limits):**

```json
{
  "name": "capcut-alt-double-exposure-dissolve",
  "description": "DESIGN ONLY (Batch 36C, not shipped): mono portrait holds, long-dissolve superposition window, one slice-only disturbance, colour return. Limits: no true double-exposure layer/blend, no morph/swirl, no per-phrase grade swap or experimental text placement in preset fields.",
  "mode": "pure-edit",
  "beats_per_clip": 6,
  "beats_pattern": [6, 6, 2, 2, 6],
  "transition_s": 0.85,
  "transitions": ["dissolve", "distance", "dissolve", "fade"],
  "grade": {"contrast": 1.12, "saturation": 1.18, "brightness": -0.01, "cool": true, "vignette": true},
  "text": {"hook_s": 2.0, "title_size": 68, "title_y": 0.12, "title_color": "white",
           "line_size": 60, "line_y": 0.76, "pop": false, "colors": ["white", "#cfeeff"]},
  "audio": {"music_volume": 0.9},
  "ending_text": "",
  "push_in": true,
  "blur_open_s": 0.8,
  "bw_first_ratio": 0.4,
  "glitch": {"heroes": 1, "beats": 0.5, "rgb_shift": 0, "slice": true, "min_gap_beats": 8},
  "dark": {"heroes": 1, "beats": 0.5, "strength": 0.45, "min_gap_beats": 8},
  "overlay": {"type": "glow", "opacity": 0.35, "threshold": 0.72, "knee": 0.08, "sigma": 18}
}
```

- **Footage/stills needed.** Two slow portrait/place holds that can
  overlap without hiding the face (face high in one, texture/sky/city in
  the other — the dissolve is the only blend, so composition must do the
  superposition work), two short disturbance clips, one full-colour return
  hold with the identity colour strong. Stills are eligible glitch/dark
  heroes and suit the holds (push-in zoom), but at least the return slot
  should move. Song: experimental/alt or a deliberate weird beat inside a
  slower track (energy varies); a 5-energy phonk drop belongs to
  glitch/velocity presets, not here.
- **Honest limits.** There is **no true superposition/double exposure** in
  the engine: no second layer, blend mode, opacity keyframe, or mask in
  preset fields — the "blend" exists only inside each 0.85s transition
  window and is gone between cuts, so do not describe the result as a
  double-exposure reel. No morph, swirl, spin, kaleidoscope, or radical
  per-phrase colour scheme; `bw_first_ratio` is a slot-count ratio
  (`round(n×0.4)` opening slots), so the mono→colour switch lands wherever
  the slot count puts it, not on a chosen phrase — verify in the report/
  frame sheet. Slice-only glitch is fixed 8 horizontal bands with smear
  edges (§5). Face-at-120px and one-accent rules still apply; if the
  dissolve hides the face, the preset has failed, not succeeded.
- **Routing.** Use only on an explicit experimental ask or
  one deliberate weird beat. Vs existing: `capcut-glitch-rgb` is fast
  1-beat RGB/slice energy — pick it when disturbance is the whole point;
  `transformation-loop` already owns mono→colour story transformation
  (bw ratio + freeze + flash) — pick it when the change is the story;
  `capcut-manga-panel(s)` own mono graphic impact; `capcut-dark-villain-
  aura` owns menace. This preset's only distinct job is slow, dissolve-led
  strangeness with a colour return; if that sentence does not describe the
  request, route elsewhere.

### 7.4 #36 Nature / scenery green — shipped preset `capcut-nature-scenery-green` (Batch 47, `approx`)

- **Structure.** Hook: the greenest, most alive wide shot first (forest,
  water, sky with movement in it), character small or absent — calm is the
  hook, so the first slot is long, not fast. Pacing `beats_pattern`
  `[8,6,8,6]`: alternating long holds, one place explored slowly, no
  detail-pop rhythm and no itinerary. Transitions: calm family only
  (`fade, dissolve, fadeslow, smoothup`, 0.7s, centred on beat) —
  `smoothup` once per cycle reads as looking up through canopy/sky.
  Grade world: **vibrant-anime** (§10.1) + selective greens as intent;
  sketch eq grade is contrast 1.04, saturation 1.18, brightness 0.03 with
  deliberately **no `hue`** (a global hue shift would move skin and
  identity colours to chase the greens) and no warm/cool cast. Overlay:
  `particles@0.12` low warm dust dots as pollen/light seasoning — not
  petals, not fireflies, nothing tracked to the scene. Caption style:
  smallest text of the four designs, `pop:false`, title or one quiet line
  only; lyrics belong to lofi/slow-smooth presets, not here. Heroes:
  **none, deliberately** — freeze would stop leaves/water, flash/dark/
  shake/glitch all fight the calm; `push_in`'s slow crop pan plus the
  clips' own movement is the motion.
- **Preset JSON (shipped file `templates/presets/capcut-nature-scenery-green.json`, checked 2026-12-16; sketch fields match, shipped description drops the DESIGN ONLY prefix):**

```json
{
  "name": "capcut-nature-scenery-green",
  "description": "DESIGN ONLY (Batch 36C, not shipped): long green holds, calm dissolves, no heroes, particles seasoning. Limits: no selective-green/HDR grade in preset fields, particles are dust dots not petals/fireflies, greens are clip-dependent.",
  "mode": "pure-edit",
  "beats_per_clip": 8,
  "beats_pattern": [8, 6, 8, 6],
  "transition_s": 0.7,
  "transitions": ["fade", "dissolve", "fadeslow", "smoothup"],
  "grade": {"contrast": 1.04, "saturation": 1.18, "brightness": 0.03},
  "text": {"hook_s": 2.4, "title_size": 64, "title_y": 0.1, "title_color": "white",
           "line_size": 56, "line_y": 0.8, "pop": false, "colors": ["white", "#dff5d2"]},
  "audio": {"music_volume": 0.88},
  "ending_text": "",
  "push_in": true,
  "overlay": {"type": "particles", "opacity": 0.12}
}
```

- **Footage/stills needed.** Scenery-led clips where greens already exist
  and move (forest canopy, stream, grass in wind, sky/clouds), one
  character-in-nature healing beat (e.g. a Tanjiro-forest-type moment),
  vertical-crop-safe horizons. Scenery stills are real slots (push-in
  zoom) but a reel of stills loses the living movement that is this
  style's point — prefer moving clips, stills only for one hold. Song
  energy 1–2 chill/healing vocal or instrumental, user-supplied.
- **Honest limits.** No scenery/landscape grade world and no selective
  green lift in preset fields: saturation 1.18 raises every colour, so
  already-vivid clips can tip into neon green and identity colours shift
  with the foliage — clip choice must carry the greens (§3 row 36) and a
  frame sheet must check both foliage and any face. No HDR/detail
  recovery; blown sky stays blown. `push_in` pans one fixed direction
  regardless of where the subject sits. `particles` drift upward on a
  fixed scroll whether the scene is forest or beach. If the library has
  no true scenery clips, this design has nothing to stand on — do not
  substitute close-up character clips and call it nature.
- **Routing.** Use for one place, healing/calm, greens-led.
  Vs existing and §7.1: travel preset = several places, route, place
  labels, detail pops; nature = one place, no labels, long holds.
  `capcut-aesthetic-lofi`/`slow-smooth-lyrics` own warm lyric calm;
  `capcut-cinematic-slow-zoom` owns story-weighted slow holds;
  `capcut-sad-piano-memories` owns grief (desaturated, grain, bw ratio) —
  a sad forest memory belongs there, not in vivid green. If the song has
  real lyrics that must be read, route to a lyrics preset and let the
  scenery be clip choice, not the style.

### 7.5 Build order / what is still owed (all four designs shipped)

Priority for this user stays as §4/§6 set it: food/alternative do not jump
ahead of black-gold, a dedicated neon preset, or explicit-request
VHS/horror/grunge layers, and both route only on an explicit ask. All
four §7 designs completed the JSON step (travel/nature Batch 47,
food/alternative Batch 48; JSONs checked 2026-12-16) and moved to
`approx`; counts are **have 11 · approx 25 · gap 0**. Still owed before
any quality claim for any of the four: dry-run report check (hero slots,
bw switch point, pattern length vs duration) → render on real clips →
frame sheet (face at 120px, identity colour, saturation ceiling) →
taste gate. A shipped JSON is a starting point, not a taste verdict.

### Sources for §7 (paraphrased, style structure only; URLs verbatim)

- https://edittip.com/travel-capcut-template/
- https://www.capcut.com/explore/travelling-video-template
- https://herocontent.ai/venues/en/blog/capcut-restaurant-reels-editing
- https://aifordigitalmarketing.com/blog/capcut-color-grading-guide
- https://www.capcut.com/resource/double-exposure-effect
- https://capckutpro.net/how-to-use-blend-modes-in-capcut-pc/
- https://www.capcut.com/resource/photo-filter-online
- https://www.capcut.com/resource/video-filter-app
