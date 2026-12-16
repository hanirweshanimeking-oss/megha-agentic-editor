---
name: anime-edit-master
description: Unified anime reel editing workflow inside MUSE Super Studio (muse-super-studio, the default editing environment for all edits) combining rea-video breakdown, measured beat-sync, smooth transitions, captions/voice, color grade, studio QC + taste verification (taste_check.py + qc_probe.py + eye gate; TASTE.md incl. Batch 7 sound-design + Batch 8 energy-curve/section pacing), export presets, and Instagram upload. Style docs: CAPCUT-STYLES.md (36 styles: 11 have / 25 approx / 0 gap; GRADE.md 16 grade worlds = 9 §4 + 2 §10 + 5 §11), templates/VIRAL-100-A/B/C (100 entries), CAPCUT-CANVAS.md, caption taxonomy in CAPCUT-TEXT.md; 69 presets incl. 6 tech-* (Batch51-55 sports/neon/pastel/horror/life/ambition/commerce/culture) voice presets; freeze accents preset-real in 7/49 presets, true RGB glitch heroes in 3/49 (glitch{} in 4/49 incl. slice-only capcut-alt-double-exposure-dissolve, slice=true in 2/49), white-flash heroes preset-real in 3/49 (capcut-countdown-drop/transformation-loop/capcut-food-warm-pop), dark-beat heroes preset-real in 3/49 checked 2026-12-16 (capcut-dark-villain-aura/capcut-attitude-slow-walk/capcut-alt-double-exposure-dissolve), split layouts preset-real in 4/49 (capcut-split-duo/capcut-manga-panels/capcut-grid4-recap/capcut-tier-list), whole-canvas overlays preset-real in 13/49 checked 2026-12-16 (capcut-slowed-aura aura@0.35 fixed-violet face-clear wash cap 0.5 warning not a matte/rim, taking overlays 8→9/49, then travel+nature 9→11/49, then food+alt 11→13/49; capcut-aesthetic-lofi vhs@0.35, capcut-sad-piano-memories grain@0.1, capcut-cinematic-slow-zoom lightleak@0.3, capcut-manga-panel vignette@0.3, capcut-birthday-celebration confetti@0.35 checked 2026-12-16 (birthday switch from particles@0.25 kept 7/49 at that switch, particles preset count 1→0 at that switch (nature later 0→1, food 1→2)), capcut-speed-lines-anime speedlines@0.35, capcut-dark-villain-aura glow@0.6 threshold bloom (glow itself not a coloured wash — aura type is), capcut-travel-landscape lightleak@0.18, capcut-nature-scenery-green particles@0.12 (Batch 47, JSONs checked 2026-12-16; styles travel/nature gap→approx, not have — no landscape grade world), capcut-food-warm-pop particles@0.15, capcut-alt-double-exposure-dissolve glow@0.35 (Batch 48, JSONs checked 2026-12-16; styles food/alternative gap→approx, not have — no food/alternative grade world, steam/recipe layout or true superposition layer, explicit ask only); retro overlay type engine-real (sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning, not VHS; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49); vhs overlay type engine-real opt-in (tracking band/scanlines/fringe/0.7Hz flicker, cap 0.5 warning, no date stamp/head-switch) preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1), overlays stayed 8/49 at that switch then 9/49 with slowed-aura aura, then 11/49 with travel+nature, then 13/49 with food+alt; preset total 49 at 2026-12-16 check (food+alt landed Batch 48) and changing with parallel preset additions — recheck denominator); captions_ass.py 14 generator styles incl. Handwritten (Caveat -2deg) + MinimalSans (Inter fade-only) + HollowOutline/--hollow transparent fill, --box BorderStyle3 rectangle not pill, box+hollow refused, 65 tests, Caveat/Inter not installed here; mask/cutout lessons CAPCUT-MASK.md B44-C; beat-marker workflow CAPCUT-AUDIO.md B42-C; speed-curve categories mapped to velocity in CAPCUT-SHAKE-VELOCITY.md §8, overlays doc CAPCUT-OVERLAYS.md. Use for every reference-style or pure-edit reel.
---

# Anime Edit Master — unified workflow (this machine)

All custom skills are indexed in `~/workspace/custom-skills/INDEX.md` (count grows; do not quote the old 53/54 figure as current).
This skill is the conductor: it picks the right specialist skill at each step.
Read the specialist SKILL.md (and SKILL.original.md on first use) before using it.

## TASTE first (2026-12-16)
Read `TASTE.md` in this folder before every build. User: "what you lack
is taste." Beat/caption correctness alone fails. Taste = moment choice,
energy curve (build→dark beat→payoff→accelerating outro), ONE consistent
velocity/grade/caption treatment, motivated effects only, nothing still
>1s, small elegant lyric text for elegant songs, money shot at payoff.
Sound design is taste too: TASTE.md Batch 7 (B7.1–B7.8) — SFX budgets
per 15s, dip sizes before the drop, voice ducking, loudness gate
−14 LUFS / true peak ≤−1 dBTP. Energy curve is taste too: Batch 8
(B8.1–B8.8, added 2026-12-16) — map the song window in beats first,
section table for cut rate/energy, hero budget per section, grade/
overlay + caption-density ramps, hold-long vs 1-beat spam, loop energy
match, 15s/30s/60s templates; engine honesty: one beats_pattern + one
grade/overlay per reel today, so section pacing is a long arc pattern,
preset-cycle phase alignment, or clip/hero order — never claim a
per-section ramp the render doesn't have. B8 pre-render energy
checklist joins the §9 taste checkpoint.
Run `python3 taste_check.py <reel.mp4>` before sending (playable, static
spans, cut density, loudness), then `python3 qc_probe.py <reel.mp4>`
(see §7 Verify), then the eye gate in TASTE.md. Log every
user verdict in TASTE.md taste log; never repeat a rejected choice.

## MUSE Super Studio is the home (2026-12-16)
User: "I said integrate in your [environment]." PROJECT MUSE Super
Studio + Video Studio is integrated into Muse itself as
`~/workspace/custom-skills/muse-super-studio/SKILL.md` and is the
default editing environment for **all** edits — read it first.
This skill is the reel workflow *inside* that studio:
- Studio = plan / timeline / media / QC / export home. General
  timeline work (trim/split/reorder, effects, grade, 18 transitions,
  keyframes, text, audio mix, multi-format presets) uses the studio
  engine headless: `backend/video_engine.py`
  (`ai_edit_plan`, `op_split/trim/move/duplicate/delete/add_keyframe`,
  `render(timeline, preset)`, `qc`) or the Video Studio UI
  (`python3 .../muse-super-studio/backend/app.py`, 127.0.0.1:8766).
- Beat-synced pure reels still render with `fast_reel.py` / godmotion
  (measured beat, velocity, vocal-onset lyrics, verified clips) —
  record the shot list/timeline in the studio project. Never force
  the sequential studio timeline where it would lower beat/taste
  quality; TASTE.md outranks tool loyalty.
- Verify gate before sending, in order: studio QC (probe,
  black spans, volume, playable) + `taste_check.py` + `qc_probe.py`
  (report-only deep probe, §7) + eye gate (frame sheet). Export via studio presets (Reels 1080×1920 etc.),
  loudnorm −14, small faststart preview first.
- Canonical studio copy is the skill folder; `your_files/` zip is
  only the downloadable copy — refresh it when the skill changes.

## Non-negotiables (learned from user, 2026-12-14/15)
- Confirm scope/format in one short line before generating. Story-voice mode vs
  pure-edit mode are different; never mix. Pure edit = no narration.
- Real moving clips, one character focus, frame-check every clip segment
  (no rotated, wrong-character, subtitle-burned, or blurry frames).
- Hook in first frame / 2 seconds. One visual motif, one colour world.
  Cliffhanger or loop ending, not a flat ending.
- Transitions on every cut, smooth and varied, center on the beat.
  No white-flash spam, no shake spam, no still-frame zoom-pan feel.
- Beat is measured, never guessed. Report cut-vs-beat offset in ms.
- Story voice: clear, emotional, above music. Flat/robotic TTS is a failure;
  flag it, try another voice/delivery, or ask for user's own recording.
- Never copy reference footage, music, watermark, or exact text.
  Copyrighted track only if user supplies the audio file, or via Instagram
  music library at posting time. Never download it via ytd/converters.
- Paid/API skills (fal, HeyGen, ElevenLabs, Kling, Veo gateway, etc.) need
  explicit user approval + secure credentials. Never keys in chat.
- Verify before sending: ffprobe specs, volumedetect/loudnorm, frame sheet.
  Never call a preview "real". State blockers plainly with evidence.

## Pipeline

### 1. Breakdown first (rea)
Skills: `rea-video`, `hyperframes-reverse-any-video`, `videodb`
- Reference link: Instagram lookup for style/metadata first; rea-video needs
  a local file. Do not scrape-download copyrighted reels.
- Local file: run rea core decompose (see rea-video SKILL.md for exact CLI):
  `~/workspace/custom-skills/rea-video-work/.venv/bin/rea-video --lang en decompose <video> -o <out> --no-vlm --no-ocr --no-asr --no-speakers --no-stems --no-moments --lang en`
- Extract: hook, shot list/timing, transition types, text timing, colour
  world, character lock, pacing, ending. Existing breakdowns:
  `~/workspace/your_files/reel-breakdowns/ALL-REELS-BREAKDOWN.md`
- Formula from 5 references: hook frame 1, one focus, pacing locked to
  audio, one colour world, loop/cliffhanger ending.

### 2. Plan (director / social)
Skills: `director`, `social-reels`, `content-engine`,
`anime-reel-manga-production`
- One character, clip list from separated library
  `~/workspace/your_files/reels-separated/<Anime>/<Character>/`
  (2,929 clips, 721 identified, 2,208 unknown — never invent names).
- Script/shot list with seconds shown before anything costs money.
- Character locks verbatim (Ike, Aryan, Veer/Adi) for original stories.

### 3. Beat grid (measured)
Skills: `music-to-video-beat-sync`, `music-to-video`, `audio-design`
- Analyze track once: BPM, beat period, first downbeat offset, onsets,
  syncopation. Spectral-flux/low-frequency onset grid (numpy/scipy) works
  today; librosa analyzer in beat-sync skill needs venv install first.
- Magenta Riddim: ~102.00 BPM, period 0.588235s, dembow syncopation;
  v1 failed because audio start was ~242ms after a beat. Anchor audio start
  to a phrase downbeat, transition CENTER on every 2-4 beats.
- Montagem phonk (synthesized, original): heavy distorted 808, tamborzao
  kick, chopped vocal loop; never light/generic phonk.
- Beat markers: `CAPCUT-AUDIO.md` B42-C (2026-12-16) — name every
  marker (grid beat / downbeat / accent / vocal onset / intent),
  anchor → grid → accents → prune, diagnose constant-offset vs drift
  vs bar-phase before nudging, marker→cut/hero/caption rules (vocal
  onsets drive captions, never cuts by default). Guide claims of
  exact-ms auto markers / density labels / marker-colour meaning are
  folklore there, not measurement; no visual waveform GUI exists.

### 4. Edit + transitions
Skills: `video-editing`, `video-edit-ffmpeg`, `ffmpeg-toolkit`,
`ffmpeg-transitions-effects`, `remotion-transitions`, `cut-the-curve`,
`hyperframes`, `hyperframes-slideshow`, `motion-graphics`
- 1080x1920, 30fps, real moving segments, speed ramps (slow-mo 0.5-0.9x
  with push-in, finale normal speed for impact).
- xfade transitions 0.3-0.42s varied: smooth-left/right/up/down,
  circle-open/close, blur (hblur), slide, zoom-in, radial, morph crossfade.
  Offset formula: transition center = beat time.
- Crop subtitle text / letterboxing; clean grade only at this stage.

### 5. Captions / voice (mode-dependent)
Skills: `video-captioner`, `speech-voiceover`, `video-translate-dubbing`,
`faceless-shorts`, `ai-video-editor`, `sound-effects`, `meme-maker`
- Pure edit: lyric/hook text only, fading in/out on beat, readable.
- Karaoke/typewriter/word-pop captions: generate with
  `captions_ass.py` (stdlib) from caller-supplied word-timed JSON
  (real lyrics/script only, force-aligned upstream):
  `--mode karaoke` (`\kf` sweep) | `karaoke-instant` (`\k`) |
  `typewriter` (per-char; refuses Devanagari/Telugu/Malayalam) |
  `typewriter-word` (Indic-safe) | `word-pop` (baseline, no
  read-ahead). **14 generator styles**: 7 CAPTIONS styles +
  generator `Typewriter` + `HorrorHook` + `CuteBubble` +
  `LuxuryTitle` + `Handwritten` + `MinimalSans` + `HollowOutline`,
  plus `--box`/`--hollow` options on any style (below)
  (`--style horror-hook`: Bebas Neue OFL shelf,
  ScaleX 82/ScaleY 112, 116px, Spacing 6 Latin, bone `#EDE6DA` +
  blood-red `#B3001B`, slow fade + creep 96→104%, max 2 words/line
  hook-only with warning, caps not auto-applied; `--effect flicker`
  off by default — dip ~60% visible 160ms, ≤3 dips/line, hard cap
  3 flashes/s refused above, photosensitivity caution;
  `--style cute-bubble`: Fredoka 78px, cream `#FFF3E4`/soft-pink
  `#FF8FAB`, gentle bounce 112→97→100% over 200ms, max 4
  words/line, **no rounded pill/badge** — BorderStyle 1 outline
  by default, `--box` adds a BorderStyle 3 opaque rectangle
  (not a pill); `--style luxury-title`: Cinzel 68px, Spacing 8 Latin,
  ivory `#F5EFE0`/flat gold `#D4AF37` (`--accent gold`), slow fade
  600/450ms, top title band, max 3 words/line title/hook-only
  with warning, caps not auto-applied, no metallic fill;
  `--style handwritten`: Caveat 72px, warm cream/amber, −2° Latin
  tilt, gentle pop 106→100%/180ms, max 5 words/line diary/lo-fi;
  `--style minimal-sans`: Inter 56px, neutral white/grey,
  fade-only 250/250ms pop_scale 100, max 7 words/line clean
  subtitles; `--style hollow-outline` / `--hollow`:
  transparent fill, outline only, accent outline on sung/active
  word, dark background + large type, hook/display only;
  `--box`: BorderStyle 3 opaque **rectangle** behind the line
  (`--box-colour`/`--box-padding`), sharp corners, **not a
  rounded pill**; `--box` + `--hollow` (or `--box` on
  `HollowOutline`) refused — transparent fill on the opaque box
  would be invisible; Bebas Neue / Fredoka / Cinzel / Caveat /
  Inter not installed here — `fc-match` verify each). Indic word
  modes force Spacing 0 (Handwritten Angle 0 too), +8% size,
  `--font` swap warning (all seven generator styles included).
  Limits: no typewriter cursor, width-estimate line breaks (eye
  gate still required), `fc-match` every font. 65 tests pass,
  legacy outputs byte-identical. Usage: CAPTIONS.md
  §3.9–§3.14/§7.
- Story reel: emotional voice line-by-line or one natural take with pauses
  and emphasis, sidechain-duck music under speech, captions re-timed to
  real pauses, voice ~10-17dB above music, loudnorm -14 LUFS.
- Roblox 2D: Lilita One 1-3 word captions, key words colour, no full stops.

### 6. Grade / effects / cover
Skills: `threejs-postprocessing`, `hyperframes-media-use`,
`ai-visual-effects`, `fal-upscale`, `ffmpeg-stabilization-360`,
`background-removal`, `thumbnail-imagemagick`, `magic-animator`
- One colour world (e.g. Gojo blue, Ayanokoji blue<->orange), contrast/
  saturation lift, sharpen, vignette, subtle glow. No grade that hides face.
- Cover: character close-up + title, frame-checked, text readable.

### 7. Verify (rea again)
Skills: `rea-video`, `video-use`
- ffprobe: duration, 1080x1920, fps, audio+video present.
- volumedetect + loudnorm: integrated ~-14 LUFS, true peak <= -1 dBTP.
- Beat verify: re-run onset-phase on finished file; offset <50ms per cut
  (30fps quantization <=16.7ms is the floor). Report numbers.
- `qc_probe.py` (after `taste_check.py`, before the eye gate):
  `python3 qc_probe.py <reel.mp4> [--bpm N --beat-offset S]
  [--hero-at t1,t2] [--strict]` — one ffmpeg decode pass: scdet cut
  list, black/freeze segments, blur + signalstats luma, ebur128
  true-peak + loudnorm measure; with `--bpm`/`--beat-offset` it also
  reports cut-to-beat-grid deviation. `--hero-at` exempts intentional
  freeze heroes from freeze warnings. Warnings-only: exit 0 even with
  warnings (`--strict` exits 2 on any warning; unplayable/no-video
  exits 2) — read the warnings, don't just check the code. Caveats:
  blur score is unreliable on flat-colour frames (NaN/uncalibrated
  for anime, same-resolution comparison only) and scdet is
  threshold-sensitive (default 10; lower catches low-luma cuts with
  more false positives) — a missing/extra cut there is a prompt to
  look, not proof.
- Frame sheet: every sampled frame clean upright correct character.
- Optional full rea decompose on finished reel; trust rhythm/timeline,
  not no-VLM live/AI verdict for anime.

### 8. Instagram upload (only on user yes)
- Show finished reel first; upload only after explicit approval of that file
  and caption. Account: @dragon.studios.india (verify via instagram-cli
  accounts; never show FBIDs to user).
- Read `/opt/hatch/connectors/instagram/CONNECTOR.md` before posting.
  post-feed with --file, --cover, --caption (hook + hashtags, <=2200 chars).
  Files under ~/workspace/, each <=100MB, retries 0 for writes.
- Report live only from successful result; uncertain outcome = do not repeat.

## Fast workflow (one command)
`fast_reel.py` in this folder is the fast path for pure-edit reels:
character folder + audio + duration in, verified reel + cover out.
It frame-checks clips automatically (sharpness/brightness/saturation/
motion, rejects black/blurry/still/scene-cut windows), measures the beat
grid from the audio (spectral-flux onset, tempo+phase grid search),
starts audio on a beat in the highest-energy window, centers every
varied xfade transition on a beat, grades, adds text hook, loudnorms
-14 LUFS, makes cover + contact sheet, then verifies specs/volume and
re-measures finished-file beat phase (offset ms) into `<out>.json`.

```sh
python3 ~/workspace/custom-skills/anime-edit-master/fast_reel.py \
  --character-dir ~/workspace/your_files/reels-separated/Jujutsu-Kaisen/Satoru-Gojo \
  --clips-file ~/workspace/custom-skills/anime-edit-master/verified/gojo.json \
  --audio <user-supplied-audio.mp3> \
  --duration 18 --title "THE STRONGEST" --subtitle "SATORU GOJO" \
  --out ~/workspace/your_files/like-this-reel/fast-gojo-reel.mp4
```
Options: `--beats-per-clip 3` (2 = faster cuts), `--transition 0.35`,
`--audio-start <s>` override, `--max-candidates 18`, `--seed`,
`--preset ultrafast` (default; veryfast for smaller file).
Deps: ffmpeg + numpy only.
**Use `--clips-file` whenever possible**: automated scoring cannot detect
rotated or wrong-character source edits (first test picked rotated/Yuji/
laptop frames from the Gojo folder). Verified lists live in
`verified/<character>.json` (`[{"file": "...", "start": 2.0}]`, filenames
inside --character-dir); verified mode also skips scoring decode = faster.
Gojo list built 2026-12-15 by visually checking all 39 folder clips.
Test result (Gojo + user Magenta audio, 18s target): 17.65s reel,
1080x1920 30fps, measured 102.00 BPM, audio start 160.271s, transition
centers every 3 beats, finished-file beat offset -23.3ms, mean -15.0dB,
**59s total** (beat 5s, clips 3s, render 41s, cover/verify 10s).
Still frame-check the contact sheet visually before sending/uploading.
Story-voice reels use the full pipeline above, not this script.

## Reel templates library
`templates/` (README there) is the reusable preset library: one engine
`templates/render_template.py` + 49 JSON presets in `templates/presets/`
(pure-edit 31 / lyrics 9 / voice 9 incl. 6 tech-* voice presets;
full index in `templates/ROUTING.md`,
verify `python3 templates/render_template.py --list`). Same non-negotiables as
fast_reel.py (measured beat, transition centre on beat, loudnorm -14,
cover/sheet/JSON verify), plus per-template grade/transitions/text style,
caption lines file (plain auto-distributed or `start|end|text`), voice
sidechain ducking, border/blur-open/push-in/centre-portrait/B/W-first-half.
Pick the template matching the reference mode first; only hand-build when
no preset fits. For lyrics, `--audio-start` must anchor the captioned
phrase and lines must be timed to the sung words — auto start (highest
energy) will not match lyrics. Frame-check the sheet before sending.

## Style / viral / canvas / freeze / flash / split / overlays / speed curves / caption docs (2026-12-16)
Style lessons only — no paid/copyrighted assets, templates, fonts or
songs; replicate mechanics in our own stack, never tell the user to
install CapCut.
- `CAPCUT-STYLES.md` — visual style taxonomy, **36 styles: 11 have /
  25 approx / 0 gap** (food/alternative gap→approx Batch 48, explicit
  ask only, not have — no dedicated grade worlds); `GRADE.md` holds **16 grade worlds** (9 in §4
  + retro-faded/vibrant-anime §10 + five §11 gap worlds). Pick the
  style row (grade world + motion +
  text together) before the preset; `approx` = usable with the gap
  named, `gap` = do not fake by renaming an unrelated preset.
- `templates/VIRAL-100-A-TRANSITIONS.md` (entries 1–34) +
  `templates/VIRAL-100-B-TEMPLATES.md` (35–67) +
  `templates/VIRAL-100-C-EFFECTS.md` (68–100) — **100 entries**
  total; consult before inventing a join/template/effect. Each entry
  names our equivalent or the honest gap.
- `CAPCUT-CANVAS.md` — canvas ratio (9:16 project shape), background
  fill for leftover space (blurred copy / solid colour / frame),
  cover-vs-fit per shot, safe zones for text/faces.
- Freeze + glitch + flash + dark engines — all engine-real in
  `templates/render_template.py`. Freeze-frame accents:
  `freeze{heroes,beats,min_gap_beats}` preset field +
  `--freeze-beats` / `--freeze-slots` CLI, hold on the beat grid,
  **preset-real in 7 of 49** (`capcut-beat-sync-shake`,
  `capcut-dark-villain-aura`, `capcut-food-warm-pop` 0.5-beat bite hold,
  `capcut-travel-landscape` 1-beat postcard,
  `capcut-velocity-ramp`, `montagem-phonk`, `transformation-loop`); elsewhere opt-in via
  CLI/preset copy. Never still-photo slots, no active freeze in
  voice mode, never shares a slot with velocity or an overlapping
  shake. True RGB glitch: `glitch{heroes,beats,rgb_shift,slice}` →
  time-gated `rgbashift` centred on the incoming beat, pure-edit
  only, **preset-real in 3 of 49** (`capcut-glitch-rgb`,
  `fast-beat`, `montagem-phonk`); `glitch{}` preset-real in 4 of 49
  incl. slice-only `capcut-alt-double-exposure-dissolve`
  (1/0.5/`rgb_shift:0`/`slice=true`), so `slice=true` in 2 of 49. Band-slice `slice=true` is
  engine-real: fixed 8 horizontal bands, even +dx / odd -dx
  (dx = `2*max(rgb_shift,8)`px at 1080w, scaled), same
  beat-centred hero window, before `rgbashift`, smear-clamped
  edges; slice-only (`rgb_shift=0`) works, `slice` absent/false
  is the legacy chain bit-identical. Enabled in
  `capcut-glitch-rgb` (with RGB) and slice-only in
  `capcut-alt-double-exposure-dissolve`; `fast-beat`/`montagem-phonk` keep
  `slice=false`. Horizontal/fixed-band only, no datamosh. White-flash heroes: `flash{heroes,beats,strength,
  min_gap_beats}` → raised-cosine `eq` brightness envelope centred
  on the slot's incoming beat, **preset-real in 3 of 49**
  (`capcut-countdown-drop` 2 heroes/0.5 beat/strength 0.45/min-gap
  6, `transformation-loop` 2/0.5/0.4/min-gap 8,
  `capcut-food-warm-pop` 1/0.5/0.35/min-gap 8); opt-in elsewhere
  via preset copy (no `--flash` CLI). Still-photo slots may be
  flash heroes; no active flash in voice mode, lyrics strength
  ≤0.35, peak ≤0.6. `capcut-flash-glow-reveal` itself ships no
  `flash{}` — its payoff is `fadewhite` joins + grade (detail:
  `templates/CAPCUT-TEMPLATES.md` §6). Dark-beat heroes:
  `dark{heroes,beats,strength,min_gap_beats}` (defaults
  3/0.5/0.5/4) → factor `1-strength*raised-cosine` centred on the
  incoming beat, minimum `(1-strength)` on the beat frame, gated
  `geq` dimming toward black/neutral (no hue shift), **preset-real
  in 3 of 49 checked 2026-12-16** (`capcut-dark-villain-aura`
  2/0.5/0.6/min-gap 8, `capcut-attitude-slow-walk` 2/0.5/0.5/min-gap
  8, `capcut-alt-double-exposure-dissolve` 1/0.5/0.45/min-gap 8); opt-in elsewhere via preset copy. Strength 0–1 hard, taste
  warning >0.85, lyrics ≤0.35, voice banned, layout excluded,
  stills eligible; flash+dark on one slot compose multiplicatively
  with a per-slot warning; absent = legacy bit-identical; report
  `dark_slots`. Honest cost: gated `geq` frames are expensive at
  1080×1920 (~4s/5 frames measured).
  Speed curves: speed-curve categories (Montage/Hero/Bullet/Jump Cut/Flash In/Flash Out/Custom) mapped to `velocity` in `CAPCUT-SHAKE-VELOCITY.md` §8 — Hero/Bullet expressible today, Jump Cut partly (stepped), Montage/Flash In/Flash Out/Custom design-only;
  choose by shape, never by CapCut preset name, beat grid fixed first.
- Split layouts — **shipped, preset-real in 4 of 49**
  (`capcut-split-duo` duo-stack, `capcut-manga-panels` manga3,
  `capcut-grid4-recap` grid4, `capcut-tier-list` tier4; `layout{}` +
  beat cover-reveal, no heroes/transitions in split mode; tier4 is
  position only — no tier letters/labels).
  Design/gaps: `CAPCUT-SPLIT.md`; routing: `templates/ROUTING.md`.
- Overlays/stickers — **whole-canvas overlay shipped, preset-real
  in 13 of 49 checked 2026-12-16** (`overlay{type,opacity}` grain/vignette/lightleak/particles/speedlines/glow/confetti/retro/vhs/aura,
  applied once under the text; absent/null = legacy): `capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories` grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3, `capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration` confetti@0.35 (procedural axis-aligned coloured rectangles, quarter-res hash grid, fall + sway, face-thinned not face-clear, screen blend washes on white, >0.4 taste warning not error, ~1.7× particles cost; no rotation/flutter/paper physics or balloon shapes — checked 2026-12-16; switch from particles@0.25 kept 7/49 at that switch, particles preset count 1→0 at that switch (nature later 0→1, food 1→2), type still engine-real opt-in), `capcut-speed-lines-anime` speedlines@0.35 (static white radial manga rays, face-clear centre — not animated/hand-drawn lines), `capcut-dark-villain-aura` glow@0.6 (threshold bloom under text — aura/eye highlights bleed, dark areas stay dark; glow itself not a coloured wash/rim), `capcut-slowed-aura` aura@0.35 (fixed-violet radial wash, face-clear centre, strongest edges/bottom, cap 0.5 engine+taste_check warning not error, checked 2026-12-16 taking overlays 8→9/49, then travel+nature 9→11/49, then food+alt 11→13/49; **not a subject matte/rim** — off-centre/edge subject tinted; matte lessons/routes `CAPCUT-MASK.md` B44-C), `capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green` particles@0.12 (Batch 47, JSONs checked 2026-12-16, taking overlays 9→11/49; particles dust dots not petals/fireflies), `capcut-food-warm-pop` particles@0.15 (spark dots not steam/confetti), `capcut-alt-double-exposure-dissolve` glow@0.35 (Batch 48, JSONs checked 2026-12-16, taking overlays 11→13/49; glow 2/49, particles 2/49). `retro` type is engine-real (sepia+grain+vignette+contrast, one opacity-scaled chain under text, >0.5 taste warning not error; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49) — warm faded film only, not VHS. `vhs` type is engine-real opt-in (feathered tracking band travelling down + scanlines + chroma fringe + 0.7Hz flicker capped 0.03 amplitude, opacity taste cap 0.5 warning, **no date stamp/head-switch/dropout/scratches**) preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1), so overlays stayed preset-real 8/49 at that switch, then 9/49 with slowed-aura aura, then 11/49 with travel+nature, then 13/49 with food+alt. Preset total is 49 at the 2026-12-16 check (travel+nature landed Batch 47, food+alt Batch 48) and is changing with parallel additions, so recheck the denominator before quoting it.
  `CAPCUT-OVERLAYS.md` holds the wider procedural recipes
  (glow/aura/leak/particles/confetti/retro/vhs/grain/sticker alpha), blend/opacity
  ceilings and honest no-equivalent rows for everything else
  (heart/rain/sticker-library/balloon/paper-physics still gaps —
  confetti rectangles narrow the sticker/celebration gap, they do not
  close it; animated/hand-drawn speed lines
  remain a gap — shipped speedlines are static procedural rays);
  never copied packs.
- Caption taxonomy — `CAPCUT-TEXT.md` §"Caption/text style taxonomy"
  maps CapCut-style caption categories (bold pop, elegant serif,
  handwritten, neon, outline, shadow, karaoke, typewriter, minimal,
  meme, luxury, horror, cute bubble, manga) onto the 7 `CAPTIONS.md`
  styles (`PhonkPop`, `ElegantSerif`, `KaraokeHighlight`,
  `ColdWordPop`, `MassFestival`, `SadMinimal`, `MangaPanel`) +
  generator `Typewriter`/`HorrorHook`/`CuteBubble`/`LuxuryTitle`/
  `Handwritten`/`MinimalSans`/`HollowOutline` (**14 generator
  styles**, 65 tests pass), with gaps named (horror covered
  hook-only by `HorrorHook` — CAPTIONS §3.9, flicker off by
  default capped 3 flashes/s, Bebas Neue not installed here;
  cute-bubble covered by `CuteBubble` §3.10 — Fredoka not
  installed here, no rounded pill, `--box` rectangle only;
  luxury covered title-only by `LuxuryTitle` §3.11 — Cinzel not
  installed here, flat gold only; handwritten covered by
  `Handwritten` §3.12 — Caveat 72px −2° Latin, not installed
  here; minimal covered by `MinimalSans` §3.13 — Inter 56px
  fade-only, not installed here; hollow covered by
  `HollowOutline`/`--hollow` §3.14 transparent fill, `--box`
  BorderStyle 3 rectangle not pill, box+hollow refused;
  typewriter covered by `captions_ass.py` — no cursor; remaining
  caption gaps: rounded pill/badge, underline, double/gradient
  outline).
  A look = font + treatment + animation, never a font alone.

## Specialist map
- AI generation: ai-video-gen, fal-ai-media, seedance-2-0, veo-use,
  ai-avatar-video, fal-lip-sync, faceswap (consent only),
  byted-las-video-inpaint (own footage only)
- Code video: faceless-shorts, blender-story-shorts, roblox-story-shorts,
  remotion-video-creation, remotion-to-hyperframes, hyperframes,
  manim-video, ascii-video, slack-gif-creator, ui-demo,
  playwright-recording, web-video-presentation
- Full index with descriptions: `~/workspace/custom-skills/INDEX.md`

## SSS level (2026-12-16, Instagram + CapCut study)
Full lessons: `~/workspace/your_files/editing-practice/SSS-EDITING-LESSONS.md`
- Black/quote hook 0-1s then character slam = highest-engagement open.
- Beats first, clips second. Velocity curve: slow 0.1-0.5x ON beat hit,
  fast 2-3x between, snap slow on next beat (CapCut Flash In/Out/Montage).
  Constant-speed segments = amateur. Slow point = transition center.
- Template thinking: build one perfect beat segment, duplicate timing
  skeleton, swap footage. Timing is the template.
- Motion-matched transitions: transition direction = clip motion direction.
  Alternate slide L/R, tremble-zoom/flash-shake at 0.2 intensity max.
- Motion blur second pass sells speed; reverse clips so motion lands
  INTO the beat. Overlay cutout slide-in on beat for depth.
- Lyrics timed to measured vocal onsets, never guessed; word-pop
  low-center, key word colour. (DdOt v1 failed here = 20% verdict.)
- Clip variety every cut: look/angle/outfit change, not same shot repeats.
- SSS gate: hook muted-readable, beat offset <50ms reported, velocity
  present, one colour world, loop ending, frame sheet checked.
- CapCut unavailable in India: replicate mechanics in ffmpeg, never
  tell user to install it.

## SSS batch 2026-12-16 (100 skills)
Full list: `~/workspace/custom-skills/SSS-BATCH-2026-12-16.md`
- Core cutting/shorts: claude-shorts, clipify, cut-video, claude-video-edit,
  vertical-video-editing, edit-video, video-editing-skill, tasteforge-video
- Captions/lyrics/hooks: captions, remotion-captions, scenario-caption-studio,
  lyric-video, music-video, viral-captions-and-ctas, viral-short-form
- Motion/code: remotion-*, motion-canvas, manim, fal-motion-graphics,
  scenario-motion-loops, scenario-kinetic-music-video, motion-overlays
- Grade/composite/VFX: scenario-video-color-grade, video-compositing,
  scenario-after-effects-*, scenario-video-editing, video-enhancement
- Story/visual: cinematography, fal-shot-craft, storytelling,
  storyboard-creation, storyboard-to-short-film, character-sheet,
  scenario-mangaka, scenario-comic-creator, scenario-thumbnails
- Audio/voice: music-and-sound, voice-and-audio, dialogue-audio,
  speech-to-text, text-to-speech, ai-music-generation, fal-audio-generation
Use these before building; paid/API/script parts still need user approval.
Song/lyric timing measured from actual audio, offset <50ms, is the SSS gate.

## 100x upgrade (2026-12-16)
- `fast_reel.py`: `--character <slug>` (verified registry: gojo, makima,
  tanjiro, naruto, sasuke, luffy, yuji, rengoku, marin — see
  `verified/README.md`), correct monotonic CapCut velocity
  (`--velocity 0.30` default, fast->slow-on-beat->fast; godmotion's old
  setpts formula was non-monotonic and is fixed to share
  `fast_reel.velocity_expr`), `--punch`, `--motion-blur`,
  `--energy-curve` (build long -> drop short -> accelerating outro ->
  final hold, centres still on beats), `--lyrics` timed vocal-onset
  lines (`start|end|text`, `--lyrics-song-time` shifts by -audio-start)
  with `--lyric-style elegant` (small serif low-centre, Kalyani taste)
  or `pop` (phonk only), anti-repetition phash clip selection,
  `--width/--height` preview renders, taste gate in report
  (`--strict-taste` exits 2 on fail).
- `vocal_onset.py`: faster-whisper word timestamps -> timed lyrics +
  word JSON (see VOCAL-ONSET.md). Lyrics must be actual sung words at
  vocal onsets, never guessed.
- `taste_check.py`: importable `check(path)` gate — playable, vertical,
  static spans >1s, cut density, black spans, loudness -14. Both
  fast_reel and godmotion run it and embed result in report JSON.
  Eye-check sheet still required (gate cannot see rotated/wrong char).
- `qc_probe.py`: report-only companion to taste_check (scdet cuts,
  black/freeze, blur/signalstats, ebur128 true-peak + loudnorm,
  optional beat-grid deviation); run after taste_check, before the
  eye gate — full flags/caveats in §7 Verify.
- `godmotion.py`: velocity fix, +faststart (moov playability),
  `--lyrics-song-time`, `--velocity-scale`, taste gate, hook=best clip /
  payoff=second-best / no immediate repeats, elegant captions smaller.
- `GITHUB-HF-TOOLS.md`: free/open GitHub+HF shortlist. Adopt-now CPU:
  PySceneDetect, faster-whisper, Beat This!, rembg+BiRefNet-lite
  (never default bria-rmbg), own .cube LUTs. RIFE/upscalers are
  Vulkan-GPU = later, hero-clip only. No installs without approval.

## Master system integration (2026-12-16)
Read ~/workspace/custom-skills/megha-master-system/SKILL.md first for routing. Every edit: plan-approve-make (references+storyboard sheet before render), style bible numbers (HEX, pace, safe area, -14 LUFS, 0.3s silence before reveal, NEVER list), measured sync (librosa beats + faster-whisper words, transition centre on beat, frame=round(sec*fps)), taste scoring 8->10 (hook/readability/motion/continuity/sync/light/sound/ending, fix 3 lowest) on top of TASTE.md + taste_check.py. Lyric/docu -> muse-lyric-documentary; code styles -> lemo-opuscar + vibe DEEP-RESEARCH; explainer -> techxplain recipes + diagram-design.
