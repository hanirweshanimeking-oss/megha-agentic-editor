# Reel Templates Library

Reusable ffmpeg reel templates for anime-edit-master. One engine
(`render_template.py`) + JSON presets (`presets/`). Every template keeps the
skill non-negotiables: **measured beat grid, transition centre on a beat,
real moving clips (still-photo slots excepted — see below), one
character (two only in a `--duo` versus or a split-layout preset),
loudnorm
−14 LUFS, cover + contact sheet +
JSON verify report**. Only user-supplied / original / authorized audio and
clips — nothing is downloaded.

## Templates (53 presets)

| Template | Mode | Look |
|---|---|---|
| `lyrics-pop` | lyrics | Word-pop lyric captions low-centre, 3-beat cuts, warm grade (Kalyani-style) |
| `montagem-phonk` | pure-edit | 2-beat cuts, hard transitions, bass boost, dark grade, hook only |
| `voice-motivational` | voice | Centre portrait over blurred backgrounds, voice over sidechain-ducked music, caption lines |
| `outfit-change` | lyrics | Pink border frame, blur opening reveal, push-in, warm grade, lyric captions |
| `quote-portrait` | pure-edit | B/W portraits, colour pop at the end, centred quote lines, slow cuts |
| `fast-beat` | pure-edit | 1-beat cuts, zoom/whip transitions, hook words, maximum energy |
| `slow-smooth-lyrics` | lyrics | 6-beat clips, long dissolves, soft warm grade, centred lyrics |
| `story-cliffhanger` | voice | Hook title, caption lines, dark grade, `PART 2 ?` ending |
| `best-moments-montage` | pure-edit | Long clips, crossfades, title only, calm |
| `transformation-loop` | pure-edit | B/W first half → colour, loop-style ending, white-flash heroes (`flash{}`, 2/0.5 beat/0.4) + freeze heroes |
| `capcut-velocity-ramp` | pure-edit | CapCut velocity: slow-on-beat dip → snap, zoom/hblur joins |
| `capcut-beat-sync-shake` | pure-edit | CapCut shake sync: 1-beat cuts, slide L/R, shake on drops only |
| `capcut-flash-glow-reveal` | pure-edit | Dark build → flash-white glow payoff, money shot last |
| `capcut-cinematic-slow-zoom` | pure-edit | 6-beat push-in, muted film grade, warm light-leak overlay (`lightleak@0.3`, under text), minimal text |
| `capcut-aesthetic-lofi` | lyrics | Soft warm lo-fi, gentle fades, vhs tape overlay (`vhs@0.35`, under text; switched from grain@0.2), small elegant lyrics |
| `capcut-photo-slideshow-beat` | pure-edit | 1-beat slots, push-in, 5-9 slots, flash outro feel |
| `capcut-text-hook` | lyrics | Big hook text frame 1, captions carry story |
| `capcut-glitch-rgb` | pure-edit | 1-beat slice/pixelize glitch joins + band-slice/RGB-split heroes (`glitch{}`, 3 heroes/0.5 beat/8px, `slice=true` fixed 8 horizontal bands before `rgbashift`; not datamosh), hue-shifted neon grade, cyan/magenta pop captions |
| `capcut-manga-panel` | pure-edit | Thick black panel frame, near-monochrome contrast grade, vignette overlay (`vignette@0.3`, its only vignette), panel-open joins |
| `capcut-dark-villain-aura` | pure-edit | Blurred dark open, cold vignette grade, fadeblack joins, red-violet menace text, dark-beat heroes (`dark{}`, 2/0.5 beat/0.6/min-gap 8, checked 2026-12-16) |
| `capcut-karaoke-highlight` | lyrics | Big low lyric lines highlighted line-by-line in cycling colours, calm 4-beat clips |
| `capcut-countdown-drop` | pure-edit | Huge centre 3-2-1 via timed lines, zoom/flash joins + true white-flash heroes (`flash{}`, 2/0.5 beat/0.45), drop clip after 1 |
| `capcut-sad-piano-memories` | lyrics | 8-beat clips, grey dissolves, B/W memory opening into muted colour, low grain overlay (`grain@0.1`, under text), quiet lines |
| `capcut-speed-lines-anime` | pure-edit | 1-beat wind/speed-line joins all directions, push-in, hot grade, impact words, speedlines@0.35 overlay (static white radial manga rays under text, face-clear centre; not animated/hand-drawn) |
| `voice-cold-monologue` | voice | Cold genius/villain monologue, dark cool grade, low pop captions, phonk bed ducked under voice |
| `mass-dance-festival` | pure-edit | Telugu mass/folk/dance: hot warm grade, gold frame, 2-beat zoom/slide, big pop hook words |
| `capcut-slowed-aura` | pure-edit | Slowed+reverb aura: long 2-beat clips, blurred dark open, violet cold grade, quiet text, heavy bass, aura@0.35 fixed-violet face-clear wash under text (not a matte/rim) |
| `capcut-birthday-celebration` | pure-edit | Birthday: 2-beat slots, bright warm grade, gold border, pop name title + date/age subtitle, wish lines, zoom joins, confetti@0.35 overlay under text (procedural falling coloured rectangles, face-thinned not face-clear, screen blend washes on white; no balloon shapes/paper physics; checked 2026-12-16) |
| `capcut-couple-love-story` | lyrics | Couple: slow 5-beat slots, soft warm grade, thin pink border, two-names title + date subtitle, one payoff line, fade/dissolve joins |
| `capcut-shayari-two-line` | lyrics | Shayari: 8-beat slots, grey-cool grade, small centred lines, exactly two timed lines carry the reel, long fades |
| `capcut-recap-photo-dump` | pure-edit | Recap dump: 2-beat slots over 24–33s, many clips, warm grade, title + date-range subtitle + date lines, punch-zoom joins, retro@0.35 overlay under text (sepia+grain+vignette+contrast, faded film — no VHS lines/scratches/date stamp) |
| `capcut-attitude-slow-walk` | pure-edit | Attitude slow-walk: 4-beat push-in, sharpen + vignette, hot warm grade, same-direction smooth/slide joins, sparse bold hook, no blur open, dark-beat heroes (`dark{}`, 2/0.5 beat/0.5/min-gap 8, checked 2026-12-16) |
| `capcut-duo-versus` | pure-edit | Duo/1v1 versus (use `--duo "a1,a2\|b1,b2"`): paired slots trade A/B shot-for-shot (4,4 → 2s → 1-beat burst → 2,2), slide L/R joins only, neutral grade (one engine grade — colour-world clash must be in the clips), `A VS B` title, `WHO WINS?` ending |
| `capcut-ranking-top5` | pure-edit | Ranking Top 5 (use `--clips a,b,c,d,e --clips-ordered`, #5→#1): pattern 4,4,4,4,8 so #1 held longest, zoomin joins only, neutral grade + gold frame, timed `#5`…`#1` lines, `AGREE?` ending; sequential reveal only — no persistent rank badge in engine; simultaneous tier rows are `capcut-tier-list` (position only, no labels) |
| `capcut-guess-reveal` | pure-edit | Guess reveal (use `--clips tease1,tease2,reveal --clips-ordered`): pattern 6,6,8 (two thinking slots, reveal held longest), circleopen joins only, blur-open cold grade, question title + timed hint/count + answer lines, `DID YOU GUESS?` ending; no quiz UI in engine — no timer bar, A–D grid, or true silhouette mask (concealment is clip choice) |
| `capcut-split-duo` | pure-edit | Split duo (`layout duo-stack`, use `--clips top,bottom`): both clips on screen at once for the whole duration, 12px black gutter, bottom cover lifts on beat 1, neutral grade, title/lines/ending on the centre seam, `WHO WINS?` ending; simultaneous pair — `capcut-duo-versus` is the alternating version; one grade both cells, no VS badge/per-cell labels or heroes in split mode |
| `capcut-manga-panels` | pure-edit | Manga page (`layout manga3`, use `--clips hero,left,right`): wide hero cell over two narrow cells, 16px white gutter + black page border, near-mono grade, bottom cells reveal first and hero last (beat 2), seam lines, `NEXT PAGE ?` ending; simultaneous page — `capcut-manga-panel` is the full-screen framed-slot version; no speech bubbles/halftone/page-turn in engine |
| `capcut-grid4-recap` | pure-edit | Grid recap (`layout grid4`, use `--clips a,b,c,d` TL,TR,BL,BR): four moments/photos at once, 12px black gutter + gold frame, warm grade, covers lift Z-order one per beat, title/date subtitle + date lines on the seam, no ending text; only 4 cells whole reel — `capcut-recap-photo-dump` is the many-clip sequential version; no per-cell labels/rank badges |
| `capcut-tier-list` | pure-edit | Tier list (`layout tier4`, use `--clips s,a,b,c` top-to-bottom): four full-width S/A/B/C rows at once, 12px black gutter + red frame, neutral grade, covers lift C→B→A→S last (beat 3), title over the covered S row, seam lines, `YOUR TIER?` ending; simultaneous ranked rows — `capcut-ranking-top5` is the sequential reveal; **no labels in engine** — no S/A/B/C letters, header column, rank badges or per-row names, tier is position only (top = best), one clip per tier |
| `capcut-travel-landscape` | pure-edit | Travel/landscape (Batch 47, style `approx`): vista-hook journey, detail pairs, closing vista, pattern 4,2,2,4,2,2,1,1,4, smooth/dissolve joins, vibrant saturation grade, lightleak@0.18 overlay under text, small clean place lines (pop off), one 1-beat freeze postcard, push-in; no landscape grade world/selective green-cyan, no map/pin/lower-third, clip choice must carry vistas |
| `capcut-nature-scenery-green` | pure-edit | Nature/scenery green (Batch 47, style `approx`): one place, long 8,6,8,6-beat green holds, fade/dissolve/fadeslow/smoothup joins, fresh saturation grade (no hue cast), particles@0.12 overlay under text (dust dots, not petals/fireflies), quiet small text (pop off), no heroes, push-in; no selective-green/HDR grade, greens are clip-dependent |
| `capcut-food-warm-pop` | pure-edit | Food warm-pop (Batch 49, style `approx`, explicit food/comedy ask only): dish-reveal hook, pattern 2,1,1,2,1,1,2,4 process pops + final plate hold, zoomin/circleopen joins + one fade, warm saturated grade, particles@0.15 overlay under text (spark dots, not steam), pop dish/reaction labels, one 0.5-beat freeze bite hold + one 0.5-beat flash reveal (1/0.5/0.35), gold border, push-in; no steam/glow tracking, no selective red/green grade (skin can go orange), no ingredient/price/menu layout, steam must be in the clip |
| `capcut-alt-double-exposure-dissolve` | pure-edit | Alternative/experimental dissolve (Batch 49, style `approx`, explicit experimental ask / one weird beat only): blur-resolving portrait hold, pattern 6,6,2,2,6, long 0.85s dissolve/distance/fade joins as superposition window, mono opening (bw_first_ratio 0.4) → colour, cool vignetted grade, glow@0.35 overlay, sparse small text (pop off), one slice-only glitch (`rgb_shift=0`, `slice=true`) + one dark dip (1/0.5/0.45), push-in; **no true double exposure** (no second layer/blend/mask — blend lives only inside each transition), no morph/swirl/kaleidoscope |
| `capcut-sports-action-hype` | pure-edit | Batch51 sports hype: result hook, 2,1,1,2,1,1,1,4, freeze+velocity, score words lines only, no scorebug |
| `capcut-neon-cyber-glow` | pure-edit | Batch51 neon cyber: glow@0.45, one neon hue, dark night, no tracked rim |
| `capcut-pastel-cute-pop` | pure-edit | Batch51 pastel cute: confetti@0.2, lifted pastel, pink border, no copied stickers |
| `capcut-horror-withheld-reveal` | pure-edit | Batch51 horror explicit only: grain@0.15, 8,6,2,6 dread holds, dark hero, no strobe |
| `tech-tool-repo` | voice | Tech tool/repo: pain-question hook, tool name by 3s, supplied screen/proof clips, 3 benefits + proof number in timed lines, follow CTA; no generated proof background/overlay, captions hand-timed whole lines (keep 2–4 words) |
| `tech-skill-pipeline` | voice | Tech skill/tool pipeline (<20s): pain-command hook, supplied solution/proof clips, compatibility line, link-in-caption ending; no generated screen/bullet overlay, captions hand-timed |
| `tech-capcut-alternative` | voice | Free CapCut-alternative tool (~29s): subscription-pain hook, free answer by 3s, supplied scrolling proof clips, 3 benefits + star proof in lines, follow CTA; no generated scrolling/star overlay |
| `tech-5-skills-list` | voice | Tech listicle (40–50s, 8-beat slots): frame-1 list hook, numbered items via ordered supplied proof clips + timed `01/05` lines, favourite flagged in wording, comment-keyword ending; no avatar/proof split or item cards in engine |
| `tech-model-demo` | voice | Tech model demo (35–45s, 8-beat slots): demo/output first, name after, one claim per supplied slide/proof clip, orange-on-black, open-source ending; no generated slides/waveform/ranking graphics, lines hand-timed |
| `tech-gaze-attention` | voice | Tech attention/gaze model (25–30s, 8-beat slots): impossible-sounding capability hook frame 1, model name + trained-on-real-data trust line, exactly 2 proof numbers, audience pivot with 3 uses, comment-keyword DM CTA; supplied ordered proof/face clips + hand-timed 2–5-word lines, no split face/proof layout or heatmap generation in engine; Orion itself is paid/API, not integrated without user approval |

Which preset for which song/character/goal: see `ROUTING.md` (picker +
goal/character/music-pack tables). Companion docs: `HOOKS.md` (original
hook/cover/ending/caption text), `TRANSITIONS.md` (xfade grammar: which
join, how long, which preset family), `CAPCUT-TEMPLATES.md` (CapCut
template taxonomy + slot recipes, style lessons only),
`VIRAL-100-A-TRANSITIONS.md` (entries 1–34) +
`VIRAL-100-B-TEMPLATES.md` (35–67) + `VIRAL-100-C-EFFECTS.md`
(68–100) — 100-entry viral idea bank, each with our equivalent or
honest gap. Specialist docs in `../`: `BEAT-SYNC.md`, `CAPTIONS.md`,
`GRADE.md` (16 grade worlds: 9 §4 + 2 §10 + 5 §11), `SFX.md`,
`CAPCUT-STYLES.md` (visual style taxonomy:
36 styles, 11 have / 25 approx / 0 gap — pick style before preset),
`CAPCUT-CANVAS.md` (canvas ratio, background blur/colour/frame fill,
cover-vs-fit, safe zones), `CAPCUT-EFFECTS.md`, `CAPCUT-KEYFRAMES.md`,
`CAPCUT-AUDIO.md` (incl. B42-C beat-marker workflow: marker
taxonomy, anchor→grid→accents→prune, offset/drift/bar-phase
diagnosis), `CAPCUT-TEXT.md` (text animation/sticker shapes as
ASS + caption/text style taxonomy mapped to the 7 `CAPTIONS.md`
styles + 7 generator styles = 14, incl. `Handwritten`/`MinimalSans`/
`HollowOutline`, `--box` rectangle not pill / `--hollow`
transparent fill, box+hollow refused, 65 tests), `CAPCUT-SHAKE-VELOCITY.md` (shake/velocity heroes — live in
this engine + 6 presets; §8 speed-curve categories mapped to
`velocity` — Hero/Bullet expressible, Jump Cut partly,
Montage/Flash/Custom design-only), `CAPCUT-AI-EXPORT.md` (AI-feature
equivalents/gaps + Instagram export settings),
`../CAPCUT-SPLIT.md` (split/grid/tier layouts — shipped, preset-real in
4 of 49 above; tier4 rows carry no labels), `../CAPCUT-OVERLAYS.md`
(whole-canvas overlay shipped, preset-real in 13 of 49 checked
2026-12-16 — `capcut-slowed-aura` aura@0.35 fixed-violet
face-clear wash cap 0.5 warning not a matte/rim, taking
overlays 8→9/49, then travel+nature 9→11, then food+alt 11→13/49 (mask lessons `../CAPCUT-MASK.md` B44-C),
`capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories` grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3, `capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration` confetti@0.35 (checked 2026-12-16; birthday switch from particles@0.25 kept 7/49 at that switch, particles preset count 1→0 at that switch (nature+food later 0→2)), `capcut-speed-lines-anime` speedlines@0.35, `capcut-dark-villain-aura` glow@0.6 threshold bloom, `capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green` particles@0.12 (Batch 47, taking overlays 9→11, then food+alt 11→13/49), `capcut-food-warm-pop` particles@0.15, `capcut-alt-double-exposure-dissolve` glow@0.35 (Batch 49);
`retro` type engine-real — sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning, not VHS; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49; `vhs` type engine-real opt-in (tracking band/scanlines/fringe/0.7Hz flicker, cap 0.5 warning, no date stamp/head-switch) preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1) —
plus procedural overlay/sticker recipes/gaps for other types).
Freeze-frame accents are live in this engine and preset-real in 7
of 49 presets; `glitch{}` in 4 of 49 (true RGB heroes 3 of 49,
band-slice `slice=true` in 2 of 49); white-flash
heroes (`flash{}` brightness envelope on the incoming beat) in
3 of 49 (`capcut-countdown-drop`, `transformation-loop`,
`capcut-food-warm-pop`); dark-beat
heroes (`dark{}` dimming envelope on the incoming beat) in 3 of 49
checked 2026-12-16 (`capcut-dark-villain-aura`,
`capcut-attitude-slow-walk`, `capcut-alt-double-exposure-dissolve`
— see Preset fields). Modes: pure-edit 31 / lyrics 9 / voice 9.

`python3 render_template.py --list` prints the same from the presets.

## Use

```sh
cd ~/workspace/custom-skills/anime-edit-master/templates

# Lyrics reel (align --audio-start to the lyric phrase you caption!)
python3 render_template.py --template lyrics-pop \
  --character-dir ~/workspace/your_files/reels-separated/<Anime>/<Character> \
  --clips-file ../verified/gojo.json \
  --audio <user-supplied.mp3> --audio-start 29.31 --duration 18 \
  --title "KALYANI" --lines-file examples/lyrics.txt \
  --out ~/workspace/your_files/like-this-reel/lyrics-pop.mp4

# Phonk / fast / quote / montage: same, swap --template, drop --lines-file
python3 render_template.py --template montagem-phonk \
  --character-dir <dir> --clips-file <verified.json> \
  --audio <montagem.mp3> --duration 15 --title "THE STRONGEST" \
  --out out.mp4

# Voice reel: music low + voice ducked on top, lines timed to voice pauses
python3 render_template.py --template voice-motivational \
  --character-dir <dir> --clips-file <verified.json> \
  --audio <music.mp3> --voice <voice.mp3> \
  --title "STOP COMPARING" --lines-file examples/voice-lines.txt \
  --out out.mp4

# Duo / 1v1 versus: sides alternate A,B,A,B... from A, each side cycles
# its own list in order (unequal lengths OK). Pick A clips from one colour
# world and B clips from the opposite — the engine grades all slots alike,
# so the clash has to be in the clips. Save money shots for the burst pair.
python3 render_template.py --template capcut-duo-versus \
  --duo "<a1.mp4>,<a2.mp4>|<b1.mp4>,<b2.mp4>" \
  --audio <montagem.mp3> --duration 15 \
  --title "GOJO VS SUKUNA" --subtitle "ROUND 1" \
  --out out.mp4

# Ordered clips (any preset): exact given order, cycling, never shuffled
... --clips a.mp4,b.mp4,c.mp4 --clips-ordered

# Preview size, or plan-only dry run (prints filter graph, renders nothing)
... --width 540 --height 960
... --dry-run

# Variable slot lengths (long build -> short burst), overrides preset pattern
... --beats-pattern "4,4,2,2,1,1,1,2"
# Force uniform slots instead (beats both preset pattern and --beats-pattern)
... --beats-per-clip 2
```

Clips: `--clips-file` (visually verified `[{file,start}]`, preferred — see
`../verified/`) or `--clips a.mp4,b.mp4,...` or a bare `--character-dir`
(filename order, seeded shuffle). If fewer clips than slots, clips cycle at
different start windows. Two opt-in modes preserve your order exactly:
`--clips ... --clips-ordered` (slots = a,b,c,a,b,c..., `--seed` ignored;
requires `--clips`, excludes `--character-dir`/`--clips-file`) and
`--duo "a1,a2|b1,b2"` (1v1: slots alternate A,B,A,B... from A, each side
cycles independently; exclusive with `--clips`/`--character-dir`/
`--clips-file`/`--clips-ordered`). Paths are comma-separated, so a path
cannot contain a comma (or `|` for `--duo`); empty entries/sides are
errors. Ordered/duo never substitutes or skips a clip — a
missing/unreadable/too-short clip aborts naming the slot, so the intended
order/alternation cannot silently break; a reused clip takes a later
window each time. The report/dry-run JSON carries `clip_order_mode` +
`clip_order` (`{slot, side, source_index, path}`, side null outside duo).

## Split-panel layout

`--split duo-stack|manga3|grid4|tier4` (or preset field
`"layout": {"type": ..., "gutter": 12, "gutter_color": "black"}`;
`--split off` disables a preset layout, `--split-gutter PX` overrides
the gutter, even int 0–64) renders ONE split composition for the whole
beat-rounded duration instead of slots (design: `../CAPCUT-SPLIT.md`).
The first N ordered `--clips` fill the cells (duo-stack top,bottom;
manga3 hero,bottom-left,bottom-right; grid4 TL,TR,BL,BR; tier4
S,A,B,C rows top-to-bottom; extra clips
reported unused, fewer than N errors; clips start at 0, must run
longer than the whole duration + 0.2s, stills allowed), cover-cropped to their cell and
xstacked with the gutter as fill. Black cover boxes lift one cell per
measured beat (manga3: bottom-left → bottom-right → hero last;
tier4: C → B → A → S last).
Title/lines/ending/border still apply. Split limits are explicit
errors: no shake/velocity/freeze/glitch/flash/dark heroes, slot-timing CLI flags,
`bw_first_ratio`/`center_portrait`, or `--duo`/`--character-dir`/
`--clips-file` with a layout. Report/dry-run JSON gains `layout`
(cells + clip + `reveal_t`, unused clips) in split mode only. Four
shipped presets enable a layout by default (no `--split` flag needed):
`capcut-split-duo` (`duo-stack`, 2 clips), `capcut-manga-panels`
(`manga3`, 3 clips, hero first in the list but revealed last),
`capcut-grid4-recap` (`grid4`, 4 clips) and `capcut-tier-list`
(`tier4`, 4 clips S,A,B,C — position only, no S/A/B/C labels,
header column, rank badges or per-row names are rendered); their
`beats_per_clip`/`transitions` are only the `--split off` fallback.
Any other preset can still borrow a layout via `--split`.

```bash
python3 render_template.py --template capcut-manga-panels \
  --clips hero.mp4,left.mp4,right.mp4 \
  --audio <user-supplied.mp3> --duration 8 --title "CHAPTER 1" \
  --out manga-panels.mp4
# same shape: capcut-split-duo --clips top.mp4,bottom.mp4
#             capcut-grid4-recap --clips a.mp4,b.mp4,c.jpg,d.mp4
#             capcut-tier-list --clips s.mp4,a.mp4,b.mp4,c.mp4
```

## Still-photo slots

An image file (`.jpg`/`.jpeg`/`.png`/`.webp`, any case) anywhere a clip
is accepted — `--clips`, `--clips-ordered`, `--duo`, `--character-dir`
scan, `--clips-file` entries — becomes a still slot instead of a moving
clip. This is the honest version of the CapCut photo/birthday/recap
shapes (`capcut-photo-slideshow-beat`, `capcut-birthday-celebration`,
`capcut-recap-photo-dump`): our own photos, style only, no CapCut
template/asset.

```sh
# Photo slideshow: stills in exact order, 1-beat slots
python3 render_template.py --template capcut-photo-slideshow-beat \
  --clips p1.jpg,p2.jpg,p3.png,p4.webp --clips-ordered \
  --audio <user-supplied.mp3> --duration 12 --title "MEMORIES" \
  --out out.mp4
# Mixed stills + clips in one reel are fine, e.g. --clips a.mp4,photo.jpg,b.mp4
```

How a still slot renders:

- The photo fills its whole slot including the transition overlap, with
  a slow centred push-in zoom 1.00 → 1.12 over the slot (supersampled
  zoompan at 30 fps, so it does not jitter). That zoom is the still's
  motion: the preset `push_in` pan does not also apply to still slots.
- Everything else is identical to a clip slot: preset grade, border,
  transitions cycled in order, transition centres on the measured beat
  grid, text/ending, loudnorm, cover + contact sheet + JSON report.
- A still has no duration, so the too-short check never applies; it
  must exist and probe as a readable image (width/height > 0).
  `--clips-ordered`/`--duo` abort naming the slot on a
  missing/unreadable still, exactly like a bad clip, so order/
  alternation cannot silently break; legacy picking skips an
  unreadable still like a too-short clip.
- Reusing a still (slots outnumber inputs, or a deliberate repeat)
  repeats the identical push-in — there is no later window to take,
  unlike a reused clip.
- Report/dry-run JSON marks them: `clips[]` and `clip_order[]` entries
  gain `still` (bool) + `kind` (`"still"`/`"video"`), plus a top-level
  `still_slots` list of slot indices.

Limits (say them, don't fake past them): cover-crop is centred, so an
off-centre face/motif can be cropped — frame-check the contact sheet;
zoom amount/direction is fixed (no per-photo pan, no parallax/3D
depth); only the four extensions above count as stills (an animated
GIF is not a still slot); and a still is not a moving clip — keep
still slots short/on-beat (photo/birthday/recap shapes) rather than
passing a long static hold off as footage.

## Lines file

One caption per line (`examples/lyrics.txt`, `examples/voice-lines.txt`):

```
DUM DUM                 plain  -> auto-distributed after the hook
2.5|OO APNI             timed start, ends at next line
5.0|7.2|NAZDIKI         explicit start|end
```

For lyrics, time lines to the actual sung words and set `--audio-start` to
that phrase — auto start picks the highest-energy window, which will not
match your lyric lines. For voice, time lines to real voice pauses.
`capcut-karaoke-highlight` highlights one timed line at a time (the engine
has no per-word highlight). `capcut-countdown-drop` takes timed number
lines on the beats before the drop, e.g. `0.5|3`, `1.0|2`, `1.5|1`.

## Preset fields (make your own)

Copy any `presets/*.json`, rename file + `name`, tweak:

- `mode`: `pure-edit` | `lyrics` | `voice` (voice = use `--voice`)
- `beats_per_clip` (required fallback), `transition_s`, `transitions`
  (xfade names, cycled)
- `beats_pattern` (optional): variable beats per slot, e.g.
  `[4,4,2,2,1,1,1,2]`, cycled in order until `--duration` is filled
  (may end mid-cycle; slots never truncated, so total can differ from
  `--duration` by up to half the last slot; minimum 2 slots). Each entry
  0.5–16, multiple of 0.5, so transition centres stay on the measured
  beat grid (half-beat subdivisions allowed). Absent/`null` = uniform
  `beats_per_clip`. CLI: `--beats-pattern "4,4,2,1"` overrides the preset
  pattern; `--beats-per-clip N` overrides both (forces uniform).
  `--preset-file <path.json>` loads a preset from any path (one-off
  experiments) instead of `presets/<--template>.json`.
- `grade`: contrast / saturation / brightness / hue / warm / cool /
  sharpen / vignette
- `text`: hook_s, title/line sizes + y positions (fractions), `pop`
  (55%→125%→100% caption pop), `colors` (cycled per line)
- `audio`: music_volume, bass_boost_db
- `ending_text`: shown over the last 1.7s (`--ending-text` overrides)
- optional: `border {color,width}`, `blur_open_s`, `push_in`,
  `center_portrait`, `bw_first_ratio` (0–1 of clips in B/W)
- optional `layout {type, gutter, gutter_color}`: split-panel
  composition for the whole duration (`duo-stack` 2 cells / `manga3`
  3 / `grid4` 4 / `tier4` 4 full-width rows; gutter even int 0–64,
  black|white) — see
  Split-panel layout above; shipped in `capcut-split-duo`,
  `capcut-manga-panels`, `capcut-grid4-recap`, `capcut-tier-list`
  (tier4 renders no tier letters/labels — position only).
  Does not combine with hero accents, `bw_first_ratio` or `center_portrait` (explicit error)
- optional `overlay {type, opacity}`: whole-canvas film look,
  `type` = `grain`|`vignette`|`lightleak`|`particles`|`speedlines`|`glow`|`confetti`|`retro`|`vhs`|`aura`
  (glow also accepts threshold/knee/sigma/legacy keys; confetti,
  retro, vhs and aura take only `{type,opacity}` like the other
  non-glow types — aura's violet hue is fixed in the engine, no
  colour field: static radial wash, face-clear centre ellipse,
  strongest edges/bottom, screen under text, **not a subject
  matte/rim**; retro = sepia matrix interpolated by opacity + contrast
  `1+0.15*opacity` + saturation/brightness fade + vignette
  `opacity*PI/4` + grain `round(opacity*24)` last, one chain under
  text — warm faded film only, not VHS; vhs = feathered tracking
  band travelling down + scanlines + chroma fringe + 0.7Hz flicker
  (amplitude 0.03*opacity capped 0.03), one stage under text, no
  date stamp/head-switch/dropout/scratches, preset-real in
  `capcut-aesthetic-lofi` vhs@0.35 checked 2026-12-16),
  `opacity` 0–1 (0 = explicit
  no-op; both keys required, unknown keys/types error). Applied once
  to the finished canvas under the text (captions stay clean; works
  in split mode too); absent/`null` = legacy graph unchanged, no
  report key. **Shipped, preset-real in 13 of 49** (total checked 2026-12-16 and changing with parallel preset additions — recheck): `capcut-slowed-aura` aura@0.35 (fixed-violet face-clear wash, checked 2026-12-16, taking overlays 8→9/49, then travel+nature 9→11, then food+alt 11→13/49; not a matte/rim — `../CAPCUT-MASK.md` B44-C), `capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories` grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3, `capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration` confetti@0.35 (procedural axis-aligned coloured rectangles, quarter-res hash grid, fall + sway, face-thinned not face-clear, screen blend washes on white; checked 2026-12-16 — switch from particles@0.25 kept 7/49 at that switch, particles preset count drops 1→0 at that switch (nature+food later 0→2) while the `particles` type stays engine-real; nature later ships particles@0.12 and food particles@0.15), `capcut-speed-lines-anime` speedlines@0.35 (static white radial manga rays, face-clear centre), `capcut-dark-villain-aura` glow@0.6 (threshold bloom under text, dark areas stay dark; glow itself not a coloured wash — aura type above is), `capcut-recap-photo-dump` retro@0.35 (sepia+grain+vignette+contrast faded film under text, checked 2026-12-16 — taking overlays 7→8/49; no VHS lines/scratches/flicker/date stamp), `capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green` particles@0.12 (Batch 47, JSONs checked 2026-12-16, taking overlays 9→11, then food+alt 11→13/49), `capcut-food-warm-pop` particles@0.15, `capcut-alt-double-exposure-dissolve` glow@0.35 (Batch 49, JSONs checked 2026-12-16)
  (taste caps in tests: grain ≤0.25, vignette/lightleak/particles ≤0.35,
  speedlines ≤0.5, glow ≤0.85; confetti >0.4, retro >0.5, vhs >0.5
  and aura >0.5 are engine taste
  warnings via `overlay_warnings()` / report `overlay_warnings` key,
  not errors — confetti ~1.7× particles cost, no rotation/flutter/depth/
  paper physics or balloon shapes;
  `capcut-manga-panels` deliberately has none so its white gutter
  stays clean). Opt-in elsewhere via preset copy; other overlay
  types (heart/rain/sticker-library/balloon) are not in the
  engine — confetti rectangles narrow the sticker/celebration gap
  without closing it — and shipped speedlines are static procedural
  rays, not animated/hand-drawn lines — recipes/gaps in `../CAPCUT-OVERLAYS.md`.
- optional hero accents (schema/gates in `CAPCUT-TEMPLATES.md` +
  `../CAPCUT-SHAKE-VELOCITY.md`): `shake` / `velocity` hero fields
  (live in 6 shipped presets; speed-curve categories mapped to
  `velocity` in `../CAPCUT-SHAKE-VELOCITY.md` §8 — Hero/Bullet
  expressible today, Jump Cut partly/stepped, Montage/Flash In/
  Flash Out/Custom design-only, needing `dips`/`shape`/`points`), `freeze {heroes, beats,
  min_gap_beats}` — freeze-frame hold on the beat grid, CLI
  `--freeze-beats X` / `--freeze-slots i,j`, **preset-real in 7 of
  49** (`capcut-beat-sync-shake`, `capcut-dark-villain-aura`,
  `capcut-food-warm-pop`, `capcut-travel-landscape`,
  `capcut-velocity-ramp`, `montagem-phonk`, `transformation-loop`;
  opt-in elsewhere); never still-photo slots, no active freeze in
  voice mode, never shares a slot with velocity or an overlapping
  shake — and `glitch {heroes, beats, rgb_shift, slice,
  min_gap_beats}` — true RGB split (`rgbashift` window centred on
  the incoming beat, pure-edit only), **preset-real in 3 of 49**
  (`capcut-glitch-rgb` 3 heroes/8px, `fast-beat` and
  `montagem-phonk` 2 heroes/6px, all 0.5-beat windows;
  `glitch{}` total 4 of 49 incl. slice-only
  `capcut-alt-double-exposure-dissolve` 1 hero/0.5 beat/`rgb_shift=0`).
  `slice=true` (band-slice) is engine-real: fixed 8 horizontal
  bands, even +dx / odd -dx (dx = `2*max(rgb_shift,8)`px at 1080w
  scaled), same beat-centred window before `rgbashift`,
  smear-clamped edges, slice-only `rgb_shift=0` works, `slice`
  absent/false legacy bit-identical; enabled in 2 of 49 (`capcut-glitch-rgb` +
  slice-only `capcut-alt-double-exposure-dissolve`), `slice=false` in `fast-beat`/
  `montagem-phonk`; horizontal/fixed-band only, no datamosh — and
  `flash {heroes, beats, strength, min_gap_beats}` — white-flash
  heroes: raised-cosine `eq` brightness envelope (window `beats`
  0.25–1 in 0.25 steps, centred on the slot's incoming beat, peak
  `strength` 0.05–0.6 on the beat, zero at the edges),
  **preset-real in 3 of 49** (`capcut-countdown-drop` 2 heroes/
  0.5 beat/0.45/min-gap 6, `transformation-loop` 2/0.5/0.4/
  min-gap 8, `capcut-food-warm-pop` 1/0.5/0.35/min-gap 8; opt-in elsewhere via preset copy, no `--flash` CLI).
  Still-photo slots may be flash heroes; no active flash in voice
  mode, lyrics caps strength at 0.35; `heroes`/`beats`/`strength`
  = 0 is an explicit no-op; report JSON gains `flash_slots` — and
  `dark {heroes, beats, strength, min_gap_beats}` — dark-beat
  heroes (defaults 3/0.5/0.5/4): factor
  `1-strength*raised-cosine` centred on the slot's incoming beat,
  minimum `(1-strength)` on the beat frame, gated `geq` dimming
  toward black/neutral (no hue shift), **preset-real in 3 of 49
  checked 2026-12-16** (`capcut-dark-villain-aura` 2 heroes/
  0.5 beat/0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/
  min-gap 8, `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/
  min-gap 8; opt-in elsewhere via preset copy). Strength 0–1 hard
  limit, taste warning >0.85, lyrics caps strength at 0.35, voice
  mode banned, layout excluded, still-photo slots may be dark
  heroes; flash+dark on one slot compose multiplicatively with a
  per-slot warning; `dark` absent = legacy bit-identical; report
  JSON gains `dark_slots`. Honest cost: gated `geq` frames are
  expensive at 1080×1920 (~4s/5 frames measured).

## Verify

Each render writes `<out>.json` (BPM, audio start, transition centres,
beat offset ms, volume), `<out>-cover.jpg`, `<out>-sheet.jpg`.
**Always frame-check the sheet** before sending/uploading — automated
selection cannot see rotated/wrong-character/dark segments.
Beat offset is re-measured on the finished file; with a forced
`--audio-start` or voice-over-music it can read >50ms — judge against the
transition centres and by ear, and re-anchor the start on a downbeat if
cuts feel off. Upload only on the user's yes (see `../SKILL.md`).

Tests: `python3 tests/test_templates.py` (preset schema + line parsing).
| `capcut-wedding-invite` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-festival-celebration` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-family-memory` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-pet-cute` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-gym-fitness` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-study-motivation` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-business-money` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-exam-result` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-fashion-runway` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-car-bike` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-product-ad` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-real-estate` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-comedy-meme` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-gaming-clutch` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-devotional-calm` | pure-edit | Batch52-55 preset, see JSON description |
| `capcut-patriotic-pride` | pure-edit | Batch52-55 preset, see JSON description |
