---
name: muse-super-studio
description: MUSE Super Studio + Video Studio integrated into Muse itself — the default editing environment for every edit. Real timeline editor (drag/trim/split/duplicate/delete/undo), effects, color grade, 18 transitions, scale/x/y/opacity keyframes, text clips, audio track with fades + loudnorm, AI edit planner, 7 export presets, QC per render, agent builder and production planner. Use for all video edits, reels, timelines, exports, and production planning; route reels through anime-edit-master templates/ROUTING.md (49 presets incl. 6 tech-* voice presets, capcut-duo-versus, capcut-ranking-top5, capcut-guess-reveal, split-layout capcut-split-duo/capcut-manga-panels/capcut-grid4-recap/capcut-tier-list; still-photo slots + ordered/duo clip modes; shake/velocity fields live in the template engine + 6 presets; freeze accents preset-real in 7/49 presets, dark-beat heroes preset-real in 3/49 checked 2026-12-16 (capcut-dark-villain-aura/capcut-attitude-slow-walk/capcut-alt-double-exposure-dissolve); flash 3/49, glitch{} 4/49 (true RGB 3, slice 2), modes pure-edit 31/lyrics 9/voice 9, split layouts in 4/49, whole-canvas overlays preset-real in 13/49 checked 2026-12-16 (incl. capcut-slowed-aura aura@0.35 fixed-violet face-clear wash cap 0.5 warning not a matte/rim taking overlays 8→9, then travel+nature 9→11, then food+alt 11→13/49, capcut-dark-villain-aura glow@0.6, capcut-recap-photo-dump retro@0.35 sepia+grain+vignette+contrast not VHS; vhs type engine-real opt-in tracking band/scanlines/fringe/0.7Hz flicker cap 0.5 warning no date stamp/head-switch preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1); total checked 2026-12-16, changing — recheck); captions_ass.py 14 generator styles incl. Handwritten Caveat -2deg + MinimalSans Inter fade-only + HollowOutline/--hollow transparent fill, --box BorderStyle3 rectangle not pill, box+hollow refused, 65 tests, fonts not installed here; mask lessons CAPCUT-MASK.md B44-C; beat markers CAPCUT-AUDIO.md B42-C; speed-curve categories (Montage/Hero/Bullet/Jump Cut/Flash In/Flash Out/Custom) mapped to `velocity` in `CAPCUT-SHAKE-VELOCITY.md` §8 — Hero/Bullet expressible today, Jump Cut partly (stepped), Montage/Flash In/Flash Out/Custom design-only), anime-edit-master/CAPCUT-STYLES.md (36 styles: 11 have / 25 approx / 0 gap), templates/VIRAL-100-A/B/C (100 entries), CAPCUT-CANVAS.md, CAPCUT-SPLIT.md, CAPCUT-OVERLAYS.md, caption taxonomy in CAPCUT-TEXT.md, TASTE.md (core + Batch 2 AMV + Batch 3 retention/cover/caption + Batch 7 sound-design), qc_probe.py deep QC probe (after taste_check, before eye gate), pre-render/pre-post checklists and verdict log, rendering beat-synced pure reels via fast_reel/godmotion inside this studio workflow.
---

# MUSE Super Studio — integrated into Muse (2026-12-16)

User, 2026-12-16: "I said integrate in your [environment]." This is no
longer just a zip in `your_files/`. The studio now lives in Muse itself:

- **Skill home (canonical):** `~/workspace/custom-skills/muse-super-studio/`
  — `backend/` (app.py + video_engine.py), `frontend/` (12-panel UI +
  timeline editor.js), `docs/`, `tests/`, `plugins/`, runtime `data/`
  (SQLite), `exports/`, `media/`. Zero installs: Python 3.12 stdlib +
  FFmpeg.
- **Deliverable copy (for the user to download/run):**
  `~/workspace/your_files/muse-super-studio/` + `muse-super-studio.zip`.
  When the skill copy changes materially, refresh that copy + zip so the
  two never drift silently; the skill copy is the source of truth.
- Read `docs/VIDEO-STUDIO.md` before timeline/export work and
  `docs/ARCHITECTURE.md` before extending panels/agents/automation.

## Default for ALL edits

Every edit Muse makes runs inside this studio workflow. That means the
studio is the project home — plan, timeline, media, QC, export — while
the best specialist engine still does the rendering it is best at.
Never force a weaker path just to say "studio": quality/taste gates in
`anime-edit-master/TASTE.md` outrank tool loyalty.

Routing (canonical detail lives in `anime-edit-master/` — apply it,
don't re-derive or copy it here):

1. **Plan + taste checkpoint (Director):** confirm scope/format in one
   short line; story-voice vs pure-edit never mixed. For a
   reference/song/character brief, write the directed prompt with
   `reel-editor-prompt-writer`. Review the verdict log first
   (`TASTE.md` user taste log + B3.10): never repeat a rejected choice,
   cite the last diagnosis / one-variable change. State ONE consolidated
   choice set before rendering — preset, caption style+place, grade
   world, edit level, clip-variety plan (`TASTE.md` §9) — or defaults
   chosen and why; don't re-ask mid-render.
2. **Preset choice — always via `anime-edit-master/templates/ROUTING.md`**
   (49 presets in `templates/presets/`, split-layout
   `capcut-split-duo` + `capcut-manga-panels` + `capcut-grid4-recap` +
   `capcut-tier-list` (tier4, position only — no labels),
   incl. `capcut-duo-versus` 1v1, `capcut-ranking-top5`,
   `capcut-guess-reveal`, and 6 tech-* voice presets
   (`tech-5-skills-list`, `tech-capcut-alternative`, `tech-gaze-attention`,
   `tech-model-demo`, `tech-skill-pipeline`, `tech-tool-repo`); verify
   `python3 render_template.py --list`). Use its 30-second picker in
   order: voice track? → real-lyrics captions needed? → energy 1–5,
   then goal table, character-type tie-breakers, beats-per-clip sanity
   (clip ≈ beats×60/BPM; override `--beats-per-clip` when measured BPM
   is off-preset; build→burst songs use preset `beats_pattern` /
   `--beats-pattern "4,4,2,2,1,1,1,2"`, uniform `--beats-per-clip`
   overrides it — schema in `templates/README.md`; clip order modes
   `--clips-ordered` / `--duo "a1,a2|b1,b2"` preserve exact order/
   A-B alternation and abort on a bad slot instead of substituting,
   and image files (.jpg/.jpeg/.png/.webp) anywhere a clip is
   accepted become still-photo slots with a centred push-in —
   schema + limits in `templates/README.md`), and music-pack routing
   for the user's songs
   (confirm by listening/measuring the actual window; compilations =
   one 12–20s window on a downbeat, skip voice tags/watermarks).
   Non-negotiables there bind: real lyrics timed to sung words (never
   invented), voice clear above music, one colour world matched to the
   song, contact-sheet frame-check, one character (two only in a
   `--duo` versus or 2–4 cells in a split-layout preset), 9:16, measured beat grid, transition centre on a
   beat, real moving clips (still-photo slots excepted). Make it ours:
   change ≥3 of hook wording/frame-1 clip, audio window, clip
   order/seed + payoff clip, ending text/loop pose, duration/beats,
   caption colours/place, per-character signature. With ≤3 verified
   clips (`anime-edit-master/verified/`) keep it 10–14s or verify more
   first; never render an unverified character folder blind. Presets
   borrow style only — no copied CapCut template/asset/song. Style
   choice before preset: `anime-edit-master/CAPCUT-STYLES.md` (36
   styles — 11 have / 25 approx / 0 gap; an `approx` style's gap is named,
   never faked as `have` by renaming a preset). Idea bank before inventing
   a join/template/effect: `templates/VIRAL-100-A-TRANSITIONS.md`
   (entries 1–34), `VIRAL-100-B-TEMPLATES.md` (35–67),
   `VIRAL-100-C-EFFECTS.md` (68–100) — 100 entries total, each with
   our equivalent or honest gap. Canvas/ratio/background-fill
   (blur/colour/frame) + safe zones: `CAPCUT-CANVAS.md`. Split/grid
   layouts (shipped, 4/49 presets): `CAPCUT-SPLIT.md`. Procedural
   overlay/sticker layers: `CAPCUT-OVERLAYS.md` (whole-canvas
   `overlay{type,opacity}` shipped, preset-real in 13/49 presets
   (`capcut-slowed-aura` aura@0.35 fixed-violet face-clear wash,
   cap 0.5 warning, not a matte/rim — `CAPCUT-MASK.md` B44-C,
   taking overlays 8→9, then travel+nature 9→11, then food+alt 11→13/49),
   (total checked 2026-12-16, changing — recheck) —
   `capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories` grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3, `capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration` confetti@0.35 (procedural falling coloured rectangles, face-thinned not face-clear, screen blend washes on white, >0.4 taste warning, ~1.7× particles cost, no paper physics/balloon shapes; checked 2026-12-16, switch from particles@0.25 kept 7/49 at that switch, particles preset count 1→0 at that switch (nature+food later 0→2)), `capcut-speed-lines-anime` speedlines@0.35, `capcut-dark-villain-aura` glow@0.6 threshold bloom, `capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15, `capcut-alt-double-exposure-dissolve` glow@0.35;
   `retro` type engine-real — sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning, not VHS; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49;
   `vhs` type engine-real opt-in — tracking band/scanlines/fringe/0.7Hz flicker, cap 0.5 warning, no date stamp/head-switch, preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49 at that switch, grain preset count 2→1, then slowed-aura aura took overlays to 9/49, then travel+nature 11/49, then food+alt 13/49);
   other overlay/sticker types remain recipes/gaps — confetti narrows the sticker/celebration gap, no sticker library). Caption look choice: caption/text style taxonomy in `CAPCUT-TEXT.md`
   mapped to the 7 `CAPTIONS.md` styles + generator
   `Typewriter`/`HorrorHook`/`CuteBubble`/`LuxuryTitle`/
   `Handwritten`/`MinimalSans`/`HollowOutline` (**14 generator
   styles**, 65 tests; horror hook-only §3.9, cute-bubble §3.10
   no rounded pill (`--box` rectangle only), luxury title-only
   §3.11, handwritten Caveat −2° §3.12, minimal Inter fade-only
   §3.13, hollow §3.14 transparent fill / `--box` BorderStyle 3
   rectangle not pill, box+hollow refused, Caveat/Inter not
   installed here; remaining gaps rounded pill/underline —
   named there). Beat markers:
   `CAPCUT-AUDIO.md` B42-C taxonomy/anchor→grid→accents→prune/
   diagnosis — guide folklore flagged there, no waveform GUI.
3. **Breakdown:** reference style via `rea-video` / Instagram lookup
   (style only; never scrape-download or copy footage/music/watermark).
4. **Taste rules — `anime-edit-master/TASTE.md`, in order:**
   - *Core (§1–9):* picking the moment is the edit; energy is a curve;
     consistency reads as style; effects motivated, no flash/shake
     spam; nothing static >1s; text less/smaller/exactly in time; one
     colour world = emotion; sound felt not noticed; §9 checkpoint.
   - *Batch 2 AMV (B2.1–B2.10):* score first, peak first; four syncs
     (internal/lyric over external cut); flow — eye never thrown
     backwards; clip prep makes sync; velocity rush–brake–moment–exit
     for heroes only; ≤1 clean mask trick (+1); typography as a system
     (roles/accent/safe zone, no read-ahead); operational colour
     palette; hook/re-hook/loop retention; sound transient+body+tail,
     silence once.
   - *Batch 3 retention/cover/caption (B3.1–B3.10):* retention =
     promise kept on schedule (frame-1 poster hook, re-hooks ~3s /
     ~8–10s / final quarter, no dead tail); cover + caption rules in
     step 6; ≤5 true hashtags; one specific comment prompt; series
     parts stand alone with a named withheld thread; honest one-variable
     A/B; analytics read in order vs ourselves. Official-vs-folklore
     note at B3 head governs — don't present folklore as platform fact.
   - *Batch 7 sound-design (B7.1–B7.8):* SFX budget per 15s (help vs
     spam), transition-vs-action SFX owner, silence/dip sizes before
     the drop, bass-hit alignment with dark/flash heroes, voice-mode
     ducking (cold voice on top), lyric-mode restraint, loop-point
     audio seam, loudness gate −14 LUFS / true peak ≤−1 dBTP
     (ebur128). B7 pre-render sound checklist joins the §9 checkpoint.
   - *Batch 8 energy-curve / section pacing (B8.1–B8.8, added
     2026-12-16):* map the song window in beats first, section table
     (cut rate/energy/job), hero budget per section, grade/overlay +
     caption-density ramps, hold-long vs 1-beat spam, loop energy
     match, 15s/30s/60s templates. Engine honesty: one beats_pattern
     + one grade/overlay per reel today — section pacing via long arc
     pattern, preset-cycle phase alignment, or clip/hero order, never
     a claimed per-section ramp. B8 pre-render energy checklist joins
     the §9 checkpoint.
5. **Timeline build — pick the engine:**
   - Template preset chosen in step 2: `templates/render_template.py`
     with that preset JSON (pure-edit / lyrics / voice families in
     ROUTING.md preset index). Shake/velocity hero fields are live in
     the engine and in 6 presets (`capcut-beat-sync-shake`,
     `capcut-dark-villain-aura`, `capcut-speed-lines-anime`,
     `capcut-velocity-ramp`, `fast-beat`, `montagem-phonk`) — schema,
     mode gates and hero rules in `CAPCUT-SHAKE-VELOCITY.md` +
     `templates/README.md` (speed-curve categories (Montage/Hero/Bullet/Jump Cut/Flash In/Flash Out/Custom) mapped to `velocity` in `CAPCUT-SHAKE-VELOCITY.md` §8 — Hero/Bullet expressible today, Jump Cut partly (stepped), Montage/Flash In/Flash Out/Custom design-only;
     choose by shape, beat grid fixed first). Freeze-frame accents are likewise
     engine-real (`freeze{heroes,beats}` preset field,
     `--freeze-beats` / `--freeze-slots`; preset-real in 7 of 49 presets
     and opt-in elsewhere; never stills, no active freeze in
     voice mode, never shares a slot with velocity/overlapping shake).
     White-flash heroes (`flash{}`, 3 of 49) and dark-beat heroes
     (`dark{heroes,beats,strength,min_gap_beats}`, defaults
     3/0.5/0.5/4, factor `1-strength*raised-cosine` centred on the
     incoming beat, min `(1-strength)` on the beat frame, gated
     `geq` toward black/neutral, no hue shift; preset-real in 2 of
     45 checked 2026-12-16 — `capcut-dark-villain-aura`
     2/0.5/0.6/min-gap 8, `capcut-attitude-slow-walk`
     2/0.5/0.5/min-gap 8, `capcut-alt-double-exposure-dissolve`
     1/0.5/0.45/min-gap 8; strength 0–1 hard, taste warning >0.85,
     lyrics ≤0.35, voice banned, layout excluded, stills eligible,
     flash+dark multiplicative with per-slot warning, absent =
     legacy bit-identical, report `dark_slots`; gated `geq`
     expensive at 1080×1920, ~4s/5 frames measured) are likewise
     engine-real.
     Whole-canvas `overlay{type,opacity}` (grain/vignette/lightleak/
     particles/speedlines/glow/confetti/retro/vhs/aura, applied once under the text) is
     preset-real in 13 of 49 presets (`capcut-slowed-aura` aura@0.35
     fixed-violet face-clear wash cap 0.5 warning, not a matte/rim,
     taking overlays 8→9, then travel+nature 9→11, then food+alt 11→13/49; total checked 2026-12-16,
     changing — recheck; `capcut-aesthetic-lofi` vhs@0.35, `capcut-sad-piano-memories` grain@0.1, `capcut-cinematic-slow-zoom` lightleak@0.3, `capcut-manga-panel` vignette@0.3, `capcut-birthday-celebration` confetti@0.35 (procedural falling coloured rectangles, face-thinned not face-clear, screen blend washes on white, >0.4 taste warning, ~1.7× particles cost, no paper physics/balloon shapes; checked 2026-12-16, switch from particles@0.25 kept 7/49 at that switch, particles preset count 1→0 at that switch (nature+food later 0→2)), `capcut-speed-lines-anime` speedlines@0.35, `capcut-dark-villain-aura` glow@0.6, `capcut-travel-landscape` lightleak@0.18, `capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15, `capcut-alt-double-exposure-dissolve` glow@0.35;
     `retro` engine-real — sepia+grain+vignette+contrast, opacity-scaled, >0.5 taste warning, not VHS; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49;
     `vhs` engine-real opt-in — tracking band/scanlines/fringe/0.7Hz flicker, cap 0.5 warning, no date stamp/head-switch, preset-real in `capcut-aesthetic-lofi` at vhs@0.35 (preset JSON checked 2026-12-16; switch from grain@0.2 kept overlays 8/49, grain preset count 2→1));
     absent/null = legacy unchanged, opt-in elsewhere via preset copy.
   - Beat-synced pure reel (phonk/lyrics/outfit/fast-beat) needing the
     full engine: `anime-edit-master/fast_reel.py` or
     `godmotion/godmotion.py` (measured beat grid, velocity,
     vocal-onset lyrics, verified clips).
   - General timeline edit (trim/split/reorder, effects, grade,
     transitions, keyframes, text, audio mix, multi-format export):
     this studio's `backend/video_engine.py` directly (headless, below)
     or the Video Studio UI timeline.
   - Story/voice, faceless, Blender, Roblox, manga: their specialist
     skills render; studio holds plan/media/QC/export.
   Record the resulting shot list/timeline + preset/seed/audio window
   in the studio project either way.
6. **Lyrics/captions + cover/caption pack:**
   - On-screen: actual sung words at vocal onsets
     (`anime-edit-master/vocal_onset.py`), elegant style for elegant
     songs, 1–3 words/line in safe zone; never guessed lyrics. Voice
     lines timed to pauses, voice clear above ducked bed.
     Karaoke/typewriter/word-pop ASS: `anime-edit-master/captions_ass.py`
     (stdlib) from word-timed JSON — modes `karaoke` (`\kf`) /
     `karaoke-instant` (`\k`) / `typewriter` (per-char, refuses
     Devanagari/Telugu/Malayalam) / `typewriter-word` (Indic-safe) /
     `word-pop`; **14 generator styles** = 7 CAPTIONS styles +
     `Typewriter` + `HorrorHook` + `CuteBubble` + `LuxuryTitle` +
     `Handwritten` + `MinimalSans` + `HollowOutline`
     (`--style horror-hook`, hook-only max 2 words/line, Bebas Neue
     not installed here; `--style cute-bubble`, Fredoka 78px
     cream/pink bounce 112→97→100%/200ms, max 4 words/line, no
     rounded pill (BorderStyle 1, or `--box` rectangle), Fredoka
     not installed here;
     `--style luxury-title`, Cinzel 68px Spacing 8 ivory/flat-gold
     `#D4AF37`, slow fade 600/490ms top title band, max 3
     words/line title-only, Cinzel not installed here;
     `--style handwritten`, Caveat 72px −2° Latin warm-ink gentle
     pop, max 5 words/line, Caveat not installed here;
     `--style minimal-sans`, Inter 56px neutral fade-only
     250/250ms pop_scale 100, max 7 words/line, Inter not
     installed here; `--style hollow-outline`/`--hollow`
     transparent fill outline-only, `--box` BorderStyle 3 opaque
     rectangle not pill, box+hollow refused — `fc-match` verify
     all, caps not
     auto-applied; `--effect flicker` off by default, ≤3
     dips/line, hard cap 3 flashes/s; Indic Spacing 0
     (Handwritten Angle 0) + `--font` swap warning); no
     typewriter cursor, `fc-match` fonts, eye gate still required
     (CAPTIONS.md §3.9–§3.14/§7; 65 tests pass, legacy
     byte-identical).
   - Cover (B3.3): 1080×1920, matter inside central ~1080×1350 (nothing
     important in top/bottom ~300px), one large face matching reel
     emotion, ~3 words (5 max), one accent word, honest promise,
     series template shared; grid-crop + 120px shrink test.
   - Post caption (B3.4–B3.6): line 1 searchable sentence (character +
     anime + song/mode, no hashtags/emoji wall), line 2 one human
     line, line 3 honest user-supplied/Instagram-library credit only
     (never invent credit/rights), line 4 ONE specific ≤3-word-answer
     comment prompt, then 3–5 true hashtags (max 5). No CTA stack,
     keyword stuffing, or caption explaining the whole reel.
7. **Checklists — both, every reel:**
   - *Pre-render* (`TASTE.md` §9 + B2/B7/B8 pre-render checklists): song
     window + primary/secondary sync map, peak built first; sync type
     per primary hit (≥half internal/lyric, no lip flap); flow arrows +
     scale, no reversals/dead heads; velocity heroes ≤3 phonk / none
     elegant, mask tricks ≤1+1 clean edges; type roles/accent/safe
     zone, emphasis rationed; palette named, clips normalised pre-look;
     hook interrupt+promise+open loop, re-hook breaks, loop pair
     matched; SFX triads within the B7.1 budget, dip size chosen
     (B7.3), ≤1 silence drop, phone-speaker check planned;
     small faststart playable preview first.
   - *Pre-send / pre-post* (taste gate + B3 pre-post checklist):
     studio QC (probe, black spans, volume, playable/moov) **and**
     `anime-edit-master/taste_check.py` **and**
     `anime-edit-master/qc_probe.py` (report-only: scdet cuts,
     black/freeze segments, blur/signalstats, ebur128 true-peak +
     loudnorm measure, optional `--bpm`/`--beat-offset` cut-to-grid
     deviation; `--hero-at` exempts intentional freeze heroes;
     warnings-only exit 0, `--strict` exit 2 on warnings; blur
     unreliable on flat frames, scdet threshold-sensitive — read
     warnings, don't just check exit code) **and** eye gate (frame sheet:
     upright, correct character, no burned subtitles, hook frame 1
     readable muted, energy curve, one velocity/grade/caption
     treatment, clip variety, money shot at payoff, loop ending, beat
     offset <50ms, loudnorm −14 LUFS); frame-1 frozen/muted/grid test,
     promise kept by body, re-hooks = new information, cover + caption
     + hashtags + series rules from step 6, one-variable test metric
     written if testing, log entry started. Never send an
     incomplete/moov-missing file.
8. **Export + verdict log:** studio presets — Reels/Shorts 1080×1920,
   YouTube 1920×1080, Square, Preview 540×960, Archival CRF14, WebM
   VP9; loudnorm −14 LUFS. Instagram upload only on the user's yes for
   that exact reel + cover + caption. Append a B3.10 verdict-log entry
   per published reel within 24h, update at 7d (user verdict and
   audience numbers separate; rejected style stays rejected even if it
   performed; one change per iteration; winning hook/cover/prompt
   2–3× becomes template, losing twice retires).

Specialist docs in `anime-edit-master/` — read on demand, don't copy:
beat grid/cuts `BEAT-SYNC.md`; joins `templates/TRANSITIONS.md`; hooks/
covers/endings text `templates/HOOKS.md`; CapCut template taxonomy/slot
recipes `templates/CAPCUT-TEMPLATES.md`; effects approximations
`CAPCUT-EFFECTS.md`; keyframes/velocity curves `CAPCUT-KEYFRAMES.md`;
caption style system `CAPTIONS.md` (incl. §3.9 `HorrorHook`, §3.10 `CuteBubble`, §3.11 `LuxuryTitle`, §3.12 `Handwritten`, §3.13 `MinimalSans`, §3.14 `HollowOutline`/`--box` rectangle/`--hollow` transparent fill, box+hollow refused; 14 generator styles, 65 tests) + karaoke/typewriter/word-pop generator `captions_ass.py`; vocal-onset timed lyrics
`VOCAL-ONSET.md`; grade/LUT `GRADE.md`; original SFX
synthesis `SFX.md`; audio tools/lessons + B42-C beat-marker workflow `CAPCUT-AUDIO.md`; text
animation/sticker-shape ASS recipes + caption/text style taxonomy
(mapped to `CAPTIONS.md` 7 styles + 7 generator styles = 14; box rectangle/hollow covered, rounded pill/underline gaps) `CAPCUT-TEXT.md`; mask/cutout lessons `CAPCUT-MASK.md` B44-C; visual style
taxonomy, 36 styles (11 have / 25 approx / 0 gap) `CAPCUT-STYLES.md`;
canvas ratio/background blur-colour-frame/safe zones
`CAPCUT-CANVAS.md`; split/grid/tier layouts shipped in 4/49 presets
`CAPCUT-SPLIT.md`; whole-canvas overlays shipped in 13/49 presets
(incl. slowed-aura aura@0.35 fixed-violet face-clear wash not a
matte/rim, villain glow@0.6, birthday confetti@0.35 checked 2026-12-16;
retro type engine-real, sepia+grain+vignette+contrast, >0.5 warning,
not VHS; preset-real in `capcut-recap-photo-dump` at retro@0.35 (preset JSON checked 2026-12-16), taking whole-canvas overlays 7→8/49;
vhs type engine-real opt-in, tracking band/scanlines/fringe/0.7Hz
flicker, cap 0.5 warning, no date stamp/head-switch, preset-real
in `capcut-aesthetic-lofi` vhs@0.35; aura type engine-real,
preset-real in `capcut-slowed-aura` aura@0.35 taking overlays
8→9, then travel+nature 9→11, then food+alt 11→13/49; total changing, recheck) + procedural
overlay/sticker recipes/gaps `CAPCUT-OVERLAYS.md`; viral idea bank, 100 entries
`templates/VIRAL-100-A-TRANSITIONS.md` (1–34) +
`VIRAL-100-B-TEMPLATES.md` (35–67) + `VIRAL-100-C-EFFECTS.md`
(68–100); shake/velocity heroes live in the template engine + 6
presets, freeze accents preset-real in 7 of 49 presets
(opt-in elsewhere; `--freeze-beats`/`--freeze-slots`), and
dark-beat heroes preset-real in 3 of 49 checked 2026-12-16
(`capcut-dark-villain-aura`/`capcut-attitude-slow-walk`/`capcut-alt-double-exposure-dissolve`) — schema/gates in
`CAPCUT-SHAKE-VELOCITY.md` (§8: speed-curve categories (Montage/Hero/Bullet/Jump Cut/Flash In/Flash Out/Custom) mapped to `velocity`) + `templates/CAPCUT-TEMPLATES.md`;
AI-feature equivalents/gaps/licence flags + Instagram export
settings `CAPCUT-AI-EXPORT.md`. All style/
workflow lessons only — no paid/copyrighted assets, templates, or songs.

## Tool adoption gate (`anime-edit-master/GITHUB-HF-TOOLS.md`)

Taste > tools; analysis before enhancement. Adoption order: reference
breakdown → scene/shot mining → beat/downbeat grid → clip choice →
lyric alignment → ONE LUT/palette grade → cutout/depth accents →
taste gate; interpolation/upscale last, optional, per hero clip only,
never a blanket pass. Every adopted tool must report a number into
the taste gate (beat/lyric offset ms, palette distance, LUFS/voice-bed
gap, similarity rank) — no number, no adoption. CPU budget: analysis
in seconds, keep pipeline near current render time; per-frame neural
= keyframe-only or Later.

Candidates (researched, **not installed** — each needs explicit user
install approval before any download/install, in this order):
1. ~~`pysubs2`~~ — superseded for karaoke/typewriter/word-pop by the
   shipped stdlib `anime-edit-master/captions_ass.py` (no install);
   remaining need is only verifying FFmpeg libass (`ass=`/`subtitles=`
   filter) + licensed, `fc-match`-verified fonts. pysubs2 stays an
   uninstalled candidate if a future need exceeds the generator.
2. `pyloudnorm` — LUFS/LRA + voice-vs-bed gap number in the taste gate;
   one loudness target per batch, don't flatten phonk dynamics.
3. Palette extraction (Pylette/color-thief method; verify Pylette
   license or reimplement median-cut/k-means) — measured one colour
   world: preset accent, clip scoring, palette-distance gate, cover
   accent with contrast check.
4. SigLIP 2 base / OpenCLIP + sqlite-vec (or FAISS) clip search —
   offline batch embedding of the clip library (T4 for first index),
   then text/reference-still search for clip choice incl. unknowns;
   if top matches score low, say so instead of forcing a clip.

License gate before any download: code ≠ weights ≠ voice ≠ font ≠
training-data terms — check each, pin exact checkpoint/voice/version,
re-verify on upstream card. **Never NC / paid / gated-conditional /
AGPL-or-enterprise-license tools or weights** (skip list in
GITHUB-HF-TOOLS.md), never paid APIs, never unconsented voice
conversion/cloning (consent is a license), never copyrighted downloads.
No installs without approval — current workflow stays zero-install
(Python stdlib + FFmpeg + existing engines) until the user approves a
named candidate.

## Headless use (how Muse edits without the UI)

```python
import sys
sys.path.insert(0, "./custom-skills/muse-super-studio/backend")
import video_engine as ve

tl = ve.default_timeline()                 # or load a saved timeline JSON
plan = ve.ai_edit_plan("cinematic trailer vertical reel add subtitles", tl)
tl = plan["timeline"]                      # applied ops + steps + unsupported
tl = ve.op_split(tl, clip_id, at_seconds)  # also op_trim/op_move/
                                           # op_duplicate/op_delete/
                                           # op_add_keyframe, or ve.OPS
result = ve.render(ve.validate(tl), "reels")   # preset name -> file+probe+QC
print(result["file"], result["probe"], result["qc"])
```

- Timeline model: sequential V1 clips (start = prev end − transition +
  gap), text clips, one audio track. Per-clip effects
  (brightness/contrast/saturation/hue/blur/sharpen/vignette/grain/
  rotation), grade presets (cinematic/warm/cool/vivid/anime/bw),
  18 xfade transitions with matched audio acrossfade, keyframes
  scale/x/y/opacity, speed, clip volume.
- `ai_edit_plan` is an honest rule-based planner over the real engine,
  not an external LLM: unsupported asks (AI generation, auto
  best-scene) come back in `unsupported`, never faked/simulated.
- Media paths are restricted to `~/workspace` (`safe_media_path`);
  authorized media only. Copyrighted audio only user-supplied or via
  Instagram's music library at posting; never download it.
- Approval checkpoints: publish, spend/paid generation, delete —
  always ask first. Secrets never in chat/code.

## UI use (when the user wants to see/drive the studio)

```bash
python3 ~/workspace/custom-skills/muse-super-studio/backend/app.py
# http://127.0.0.1:8766 — 12 panels; Video Studio = timeline editor
```

API: `GET /api/health /api/presets /api/timeline /api/projects
/api/agents /api/jobs /api/media` · `PUT /api/timeline` (autosave +
30 version snapshots) · `POST /api/timeline/op /api/ai-edit
/api/render /api/media/import /api/media/upload` · legacy
`/api/plan /api/export`. Agent Builder nodes and projects/jobs persist
in `data/muse.db`. Don't leave the server running unasked; start it
for the session that needs it.

## Verify

```bash
cd ~/workspace/custom-skills/muse-super-studio
python3 -m unittest discover tests -v   # ops, AI plan, security, real renders, QC
```

M1+M2 verified 2026-12-16: 10/10 tests, real Reels export 1080×1920,
QC no black spans. Honest limits: single sequential video track
(multitrack compositing/PiP next), no proxy/waveform thumbnails yet,
AI-generation adapters need an approved provider (never simulated),
subtitle word-timing via `vocal_onset.py` ASR, desktop (Tauri) later.

## Memory note (for parent to retain)

PROJECT MUSE Super Studio + Video Studio is integrated into Muse
itself as the custom skill `muse-super-studio`
(`~/workspace/custom-skills/muse-super-studio/SKILL.md`, 2026-12-16,
user: "I said integrate in your [environment]") and is the default
editing environment for all edits: plan/timeline/media/QC/export home,
routing every reel through anime-edit-master `templates/ROUTING.md`
(49 presets incl. 6 tech-* voice presets, capcut-duo-versus, capcut-ranking-top5,
capcut-guess-reveal, split-layout capcut-split-duo/
capcut-manga-panels/capcut-grid4-recap/capcut-tier-list, still-photo slots,
ordered/duo modes,
shake/velocity fields live in engine + 6 presets, freeze accents
preset-real in 7/49, dark-beat heroes preset-real in 3/49 checked
2026-12-16, split layouts in 4/49, overlays in 13/49
(slowed-aura aura@0.35 face-clear violet wash not matte/rim, villain glow@0.6, birthday confetti@0.35; total checked 2026-12-16,
changing — recheck);
`CAPCUT-SHAKE-VELOCITY.md` §8 speed-curve categories), `CAPCUT-STYLES.md` 36 styles
(11 have / 25 approx / 0 gap), `templates/VIRAL-100-A/B/C` 100
entries, `CAPCUT-CANVAS.md`, `CAPCUT-SPLIT.md`,
`CAPCUT-OVERLAYS.md`, caption taxonomy in `CAPCUT-TEXT.md`,
`TASTE.md` core + Batch 2 AMV + Batch 3
retention/cover/caption + Batch 7 sound-design (SFX budgets, dip
sizes, voice ducking, −14 LUFS/TP≤−1 gate) + Batch 8 energy-curve/
section pacing (B8.1–B8.8: section map in beats, hero/caption budgets
per section, loop energy match), pre-render + pre-post
checklists and B3.10 verdict log, with fast_reel/godmotion/
render_template rendering and taste_check + qc_probe (scdet/black/
freeze/blur/signalstats/ebur128/loudnorm, optional beat-grid
deviation, warnings-only) + eye gate before sending; tool candidates
(pyloudnorm, palette, SigLIP search; pysubs2 superseded by stdlib
captions_ass.py) need install
approval, never NC/paid. The zip in `your_files/` is only the
downloadable copy; the skill copy is canonical.
