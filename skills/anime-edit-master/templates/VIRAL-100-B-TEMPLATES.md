# VIRAL-100-B — Templates 35–67

Part B of the 100-entry viral transitions/templates catalogue for anime
reels. **Style only:** no assets, no downloads, no installs, no paid tools,
no template files copied. Every format below is re-expressed as a recipe
our own engine can render from user-supplied / authorized clips and audio.

**Scope note:** "Top viral" here is an editorial ordering of widely copied
template *formats* (CapCut/VN/Reels template culture), not a verified
platform-wide chart — no such public chart exists. Template use-counts,
"guaranteed viral", best-posting-time and algorithm-boost claims found in
template blogs are **folklore [F]** unless a source below states them as a
dated snapshot; treat them as marketing, not evidence.

**How to read:** Slots = clip/photo slots to fill. Beat = slot length in
measured beats (transition centre on a beat, per skill non-negotiables).
Text = on-screen text system. Preset = our closest existing preset (49
presets total in `presets/`; the 35 slot presets are mapped at least
once below — the 4 split-layout presets `capcut-split-duo`,
`capcut-manga-panels`, `capcut-grid4-recap`, `capcut-tier-list` and
the 6 tech-* voice presets, Batch 47 `capcut-travel-landscape` +
`capcut-nature-scenery-green`, and Batch 49 `capcut-food-warm-pop` +
`capcut-alt-double-exposure-dissolve` shipped after this bank and are routed in
`ROUTING.md`, not mapped here; tier4 rows are position only — no
labels).
Gap = what the viral original does that our engine does not yet do.

## Sources (paraphrased; URLs verbatim)

- Velocity edits slow the best moment on the beat then snap back to full
  speed; a template version needs only 1 action clip or 2–3 short clips,
  9:16, beat-drop audio built in:
  https://zorocases.com/slow-motion-velocity-capcut-template-smooth-reels-edit/
- CapCut's popular-effects shelf is dominated by velocity/slow-mo, shake
  zoom, glow and lyrics templates (use-counts are a changing snapshot [F]
  for any ranking claim):
  https://www.capcut.com/explore/capcut-popular-effects?enter_from=template_detail_page&from_page=template_detail_page&page=3
- Trending shake = position/rotation keyframes ~0.2s apart, ±small offset
  and ±2°, eased, total shake under ~1s, optional 1.2–1.5x speed:
  https://howtos.video/how-to/make-a-trending-shake-effect-in-capcut-mobile
- Funk/phonk anime edit recipe: auto beat markers, cut to markers, clips
  ~0.5–1s, shake/zoom only on strongest hits, slight zoom-in per cut:
  https://howtos.video/how-to/make-a-funk-mandala-anime-edit-in-capcut
- Kinetic text: something should change every few seconds; fast pacing is
  1–3 words per 0.15–0.4s beat for hooks/rankings, slow full sentences for
  cinematic; same text preset at 0.2s reads "viral", at 0.8s reads
  "wedding" (rule of thumb, not measured [F]):
  https://aitechbites.com/blog/capcut-text-animation-masterclass
- Template-format taxonomy (beat-sync slideshow, velocity ramp, birthday
  photo dump 8–15 photos, before/after snap on beat, flash photo beat,
  couple love story ~15s, month/year recap, calm aesthetic):
  https://capcutproapps.com/best-capcut-templates-for-reels/
- Birthday templates: aesthetic photo dumps, candle/lyric edits, typically
  10–33s and roughly 7–25 slots depending on style:
  https://www.templatecut.pro/blog/happy-birthday-capcut-template
- Birthday structure advice: one person, one structure (timeline, age
  counter, countdown, reasons list), 6–15 photos, clearest photo first,
  song with an obvious beat:
  https://reelclubapp.com/guides/birthday-reel-ideas/
- Birthday countdown styles: "X days to go" calendar flip, 3-2-1 beat-sync
  flash reveal, polaroid memory dump (10–15 photos), cinematic slow-mo
  intro, neon/confetti party, emotional partner/friend countdown:
  https://m4editor.com/birthday-countdown-vn-template-1-click-me-viral-birthday-reels-aur-status-kaise-banaye-a-to-z-guide-m4-218/
- Category census of a template directory (photo dump, sad, attitude,
  love/couple, birthday, glow-up transformation, recap/countdown) —
  directory counts only, not virality proof [F]:
  https://capcuttemplatess.com/
- Anime edit style families: manga, velocity, candy, glitch, raw, edgy,
  typography, VFX, lofi (low-edit, usually no text), story AMV, flow
  (clean beat-sync), cinematic/trailer (dialogue + aspect-ratio play),
  comic:
  https://www.scribd.com/document/933352438/Different-Edit-Style
- Beat-synced manga look: ink lines, screentone, flat accent colours,
  hard cuts locked to music, cut 1–2 frames before the beat, mix 3–6
  frame hits with 1–2 beat holds, glitch/flash frames sparingly:
  https://www.wikiprompt.org/beat-synced-manga-style-music-edit-prompt
- AMV style set (hype, flow, dark, glitch, phonk, sad, clean, cinematic,
  trailer, velocity, manga, retro VHS, dreamscape, romantic) each with
  its own pace; cuts on kicks/snares, hardest shot on the drop:
  https://celcut.com/amv-maker
- Auto-AMV grammar: echo trails, freeze frames, comic-panel splits, whip
  zooms, motion streaks mapped to the song's energy curve; calm scenes
  in quiet intros, fights on drops:
  https://onsetengine.com/use-cases/auto-amv-maker/

---

## 35. Velocity slow-mo ramp
- **Slots:** 1 hero action clip, or 3–6 short clips with 1–3 hero slots.
- **Beat:** long build → burst, e.g. `4,4,2,2,1,1,1,2`; inside a hero
  slot rush ~1.6x, brake to a ~0.45x slow floor centred on a beat, snap
  back on the next hit.
- **Text:** hook title frame 1 only; no captions competing with motion.
- **Our preset:** `capcut-velocity-ramp`.
- **Gap:** true optical-flow slow-mo on low-fps source; velocity on every
  slot (currently hero slots only, joins still xfades).

## 36. Shake-zoom beat sync
- **Slots:** 8–16 impact clips (punches, eye flares, landings).
- **Beat:** 1 beat/slot; shake (<1s, ±offset, ±2° rotation, eased) only
  on drop/downbeat slots, never every cut.
- **Text:** 1–3 word impact words on shake slots, pop 0.2–0.3s.
- **Our preset:** `capcut-beat-sync-shake`.
- **Gap:** per-slot shake amplitude curve; directional shake matched to
  clip motion vector.

## 37. Lyrics word-pop
- **Slots:** 5–10 moving clips, one character, one colour world.
- **Beat:** ~3 beats/slot; each lyric word pops on its sung onset
  (measured vocal onset, not the beat grid alone).
- **Text:** real lyrics only, word-by-word pop low-centre, key word in
  accent colour; never invented/approximate lyrics.
- **Our preset:** `lyrics-pop`.
- **Gap:** automatic lyric alignment for user-supplied audio; per-word
  karaoke fill inside the pop.

## 38. Karaoke line highlight
- **Slots:** 4–8 calm clips (faces, scenery, slow moves).
- **Beat:** 4 beats/slot, cuts on phrase ends, not every drum hit.
- **Text:** full lyric line low on screen, highlighted word-by-word or
  line-by-line in cycling colours.
- **Our preset:** `capcut-karaoke-highlight`.
- **Gap:** true sung-word timing track; duet two-colour lines.

## 39. Ranking Top 5 / Top 10
- **Slots:** exactly 5 (or 10) ordered clips, weakest → strongest.
- **Beat:** `4,4,4,4,8` — #1 held longest; zoom join into each reveal.
- **Text:** timed `#5`…`#1` badges, title asks the ranking question,
  ending invites disagreement (`AGREE?`).
- **Our preset:** `capcut-ranking-top5` (with `--clips-ordered`).
- **Gap:** persistent rank badge/list (simultaneous tier rows shipped
  as `capcut-tier-list` tier4, position only — no labels; unmapped
  in this bank); Top-10 pattern;
  per-rank name cards. "Ranking = guaranteed comments" is folklore [F].

## 40. Guess-who / guess-the-anime reveal
- **Slots:** 2 tease slots (detail, silhouette-by-crop, power effect) +
  1 reveal slot held longest.
- **Beat:** `6,6,8`; thinking time is the format — do not rush it.
- **Text:** question title, timed hint/count lines, answer line on the
  reveal, `DID YOU GUESS?` ending.
- **Our preset:** `capcut-guess-reveal` (with `--clips-ordered`).
- **Gap:** quiz UI (timer bar, A–D options), true silhouette mask —
  concealment is currently clip choice/crop only.

## 41. Duo versus / 1v1
- **Slots:** paired A/B clips trading shot-for-shot, equal weight.
- **Beat:** `4,4` intro pair → 2-beat trades → 1-beat burst pair → `2,2`
  settle; slide L/R joins only, direction = side.
- **Text:** `A VS B` title, `WHO WINS?` ending; no mid captions.
- **Our preset:** `capcut-duo-versus` (with `--duo`).
- **Gap:** split-screen face-off frame, per-side colour grade (one engine
  grade today — clash must be in the clips), health-bar/stat cards.

## 42. Photo dump beat slideshow
- **Slots:** 5–9 stills (character art / frames), strongest first+last.
- **Beat:** 1 beat/slot, push-in on every still so nothing is static.
- **Text:** title only, or one date/place word per slot.
- **Our preset:** `capcut-photo-slideshow-beat`.
- **Gap:** polaroid/scrapbook frames, collage grid slots, flash-photo
  strobe variant (sub-beat flashes) as its own pattern.

## 43. Transformation / glow-up before→after
- **Slots:** before set (weak/young/base form) → after set (awakened).
- **Beat:** slow before (4–6 beats), snap exactly on the drop into fast
  after (1–2 beats); B/W or muted → full colour at the snap.
- **Text:** before label small, after name big on the drop.
- **Our preset:** `transformation-loop` (alt: `outfit-change`).
- **Gap:** matched-pose morph/whip between forms; age-counter variant;
  reverse "fall from grace" ordering preset.

## 44. Countdown 3-2-1 drop
- **Slots:** 3 tease/count slots + 1 drop hero + optional payoff tail.
- **Beat:** one number per beat/bar, drop clip lands on the first beat
  after "1"; zoom/flash joins escalate per number.
- **Text:** huge centre `3` `2` `1`, then character name on the drop.
- **Our preset:** `capcut-countdown-drop`.
- **Gap:** calendar-flip / clock / "X days to go" multi-day variant;
  5-4-3-2-1 long countdown pattern.

## 45. Sad memories / heartbreak
- **Slots:** 4–7 slow clips, smiles first, loss/empty shots last.
- **Beat:** 8 beats/slot, long dissolves; cuts on piano phrase ends.
- **Text:** quiet small lines, one per slot, real lyric or original line.
- **Our preset:** `capcut-sad-piano-memories`.
- **Gap:** rain/window overlay, letter/handwriting text style, B/W→colour
  only on the final memory (partially via grade today).

## 46. Couple love story
- **Slots:** 5–8 two-character moments in story order (meet → payoff).
- **Beat:** 5 beats/slot, fade/dissolve joins, soft warm grade.
- **Text:** two-names title + date subtitle, one payoff line at the end.
- **Our preset:** `capcut-couple-love-story`.
- **Gap:** heart/sparkle overlays, split "his POV / her POV" slots,
  anniversary date-counter card.

## 47. Birthday celebration
- **Slots:** 8–15 photos/clips, clearest portrait first, party/payoff last.
- **Beat:** 2 beats/slot, zoom joins; countdown intro optional (#44).
- **Text:** pop name title + age/date subtitle, short wish lines.
- **Our preset:** `capcut-birthday-celebration` (confetti@0.35
  preset-real, preset JSON checked 2026-12-16; procedural
  rectangles, face-thinned, screen-blend, 0.4 taste cap).
- **Gap:** fireworks/candle overlays, paper-physics confetti
  (rotation/flutter/depth), balloon shapes/sticker library,
  polaroid dump frame, age-counter ticking per photo.
  "Post at 12:00 sharp for reach" [F].

## 48. Month / year recap
- **Slots:** 12–20 short moments, chronological, best moment last.
- **Beat:** 2 beats/slot over ~24–33s, punch-zoom joins.
- **Text:** title + date-range subtitle, small date/month line per slot.
- **Our preset:** `capcut-recap-photo-dump`.
- **Gap:** calendar grid opener, end-credits roll, "big word per beat"
  recap variant, map/places sequence.

## 49. Attitude slow-walk
- **Slots:** 4–6 walk/entrance/look-back clips, same direction of travel.
- **Beat:** 4 beats/slot push-in; same-direction smooth/slide joins so
  the walk never breaks.
- **Text:** sparse bold hook, 2–4 words total; confidence = restraint.
- **Our preset:** `capcut-attitude-slow-walk` (dark-beat heroes `dark{}` 2/0.5 beat/0.5/min-gap 8 checked 2026-12-16 — dip toward black on the incoming beat; see VIRAL-100-A entry 7).
- **Gap:** slow-mo walk retime per slot, dust/smoke floor overlay,
  bass-hit zoom on footfalls.

## 50. Manga panel edit
- **Slots:** 6–12 panel-like shots: close-ups, silhouettes, impact frames.
- **Beat:** hard cuts 1–2 frames before the beat; mix 3–6 frame hits
  with 1–2 beat holds; one breathing hold per phrase.
- **Text:** bold graphic type / vertical accent text, impact marks;
  original text only, no copied manga lettering.
- **Our preset:** `capcut-manga-panel`.
- **Gap:** true screentone/ink-line treatment, panel-split layouts
  (2–3 panels per frame), halftone-dissolve join, speech-bubble text.

## 51. Glitch / RGB split
- **Slots:** 8–16 dark/tech/villain clips.
- **Beat:** 1 beat/slot; glitch bursts on snare/drop, clean frames
  between so the glitch reads as an event.
- **Text:** cyan/magenta pop captions, glitch-in 0.3–0.4s.
- **Our preset:** `capcut-glitch-rgb` (band-slice + true RGB-split
  heroes preset-real: `glitch{}`, `slice=true` fixed 8 horizontal
  bands before `rgbashift`, 3 heroes/0.5 beat/8px; RGB also in
  `fast-beat`/`montagem-phonk` with `slice=false`, true RGB 3 of 49;
  `glitch{}` 4 of 49, `slice=true` 2 of 49 incl. slice-only alt).
- **Gap:** datamosh joins (band-slice is fixed-8-band horizontal
  only, smear edges), VHS tracking
  variant, glitch intensity mapped to audio energy curve.

## 52. Lofi aesthetic
- **Slots:** 4–8 calm scenery/character clips, one pastel colour world.
- **Beat:** long slots (6–8 beats), gentle fades, no hard hits.
- **Text:** small elegant lyrics or none — classic lofi is text-light.
- **Our preset:** `capcut-aesthetic-lofi`.
- **Gap:** film grain/dust, vinyl-crackle bed option, window-frame /
  study-desk composite layout.

## 53. Cinematic slow-zoom / trailer
- **Slots:** 4–7 wide/hero shots in story order.
- **Beat:** 6 beats/slot push-in, muted film grade, letterbox feel;
  dialogue/voice (if any) leads, music under.
- **Text:** minimal — title card + one line; full sentences allowed here.
- **Our preset:** `capcut-cinematic-slow-zoom`.
- **Gap:** true 2.39:1 letterbox bars animating in, trailer title-card
  sequence, dialogue ducking without a voice track.

## 54. Flash glow reveal
- **Slots:** dark/tease build slots → 1 money shot last.
- **Beat:** build 4→2→1 beats, flash-white join into the reveal on the
  drop, reveal held 4–8 beats.
- **Text:** question/tease title, name only after the flash.
- **Our preset:** `capcut-flash-glow-reveal`.
- **Gap:** glow/bloom halo around subject, light-leak joins, strobe
  build variant. Flash frequency must stay photosensitivity-safe.

## 55. Dark villain aura / slowed aura
- **Slots:** 5–9 villain/menace clips, blurred dark opener.
- **Beat:** 2-beat long slots (slowed feel), fadeblack joins; bass hits
  get the eye-flare/aura shots.
- **Text:** quiet red-violet menace lines, few words, low on screen.
- **Our preset:** `capcut-dark-villain-aura` (alt: `capcut-slowed-aura`; dark-beat heroes `dark{}` 2/0.5 beat/0.6/min-gap 8 checked 2026-12-16 — dip toward black on the incoming beat; see VIRAL-100-A entry 7).
- **Gap:** animated aura/smoke overlay, slowed+reverb audio treatment
  of user-supplied track; heartbeat/bass visual pulse is only the
  hero-slot `dark{}` dip above, not an audio-energy-mapped pulse.

## 56. Speed-lines impact
- **Slots:** 8–16 action clips (dash, punch, slash, dodge).
- **Beat:** 1 beat/slot, wind/speed-line joins in the direction of
  motion, push-in, hot grade.
- **Text:** impact words (`BOOM`-style originals) on contact frames.
- **Our preset:** `capcut-speed-lines-anime` (speedlines@0.35
  static white radial-ray overlay, face-clear centre).
- **Gap:** animated/hand-drawn speed-line overlay radiating from
  subject, echo trail, whip-zoom join. Freeze-frame on impact is engine-real
  (preset-real in 7 of 49, e.g. `capcut-velocity-ramp`; opt-in via
  `--freeze-beats`/`--freeze-slots` here — this preset does not
  ship it).

## 57. Text-hook / POV story
- **Slots:** 5–10 clips illustrating one written hook line by line.
- **Beat:** 2–3 beats/slot; a text change at least every slot so the
  story never stalls (the "change every few seconds" rule [F] as
  pacing guidance, not a measured law).
- **Text:** big hook frame 1 (`POV: …` / `He waited 10 years…`),
  captions carry the story, payoff line last.
- **Our preset:** `capcut-text-hook`.
- **Gap:** typewriter/word-reveal text animation, comment-reply card
  opener, part-number badge system.

## 58. Shayari two-line / quote portrait
- **Slots:** 3–5 portrait clips, mostly still-feeling slow moves.
- **Beat:** 8 beats/slot, long fades; line 1 lands early, line 2 is the
  payoff — exactly two lines carry the reel.
- **Text:** small centred lines; quote variant is B/W portraits with a
  colour pop on the final slot.
- **Our preset:** `capcut-shayari-two-line` (alt: `quote-portrait`).
- **Gap:** Urdu/Hindi script text rendering check, handwriting reveal,
  author-attribution card for original quotes only.

## 59. Outfit / form change snap
- **Slots:** base look slots → changed look slots, matched framing.
- **Beat:** 2–3 beats/slot, change snaps on a beat/lyric word; blur or
  whip join hides the swap.
- **Text:** lyric captions or look name per form; frame/border colour
  can flip with the form.
- **Our preset:** `outfit-change`.
- **Gap:** matched-pose jump-cut alignment assist, spinning transition,
  multi-form (3+) escalating pattern.

## 60. Best-moments montage
- **Slots:** 6–12 strongest clips, energy arc: strong open, peak late.
- **Beat:** long slots (4–6 beats), crossfades; calm, confident pacing.
- **Text:** title only.
- **Our preset:** `best-moments-montage`.
- **Gap:** auto "hardest shot on the drop" ordering from clip motion
  scoring; chapter markers for long montages.

## 61. Montagem phonk mass edit
- **Slots:** 8–16 hard clips, one character, dark colour world.
- **Beat:** 2 beats/slot (1 on drops), hard transitions centred on the
  measured beat, heavy bass; user-supplied track only.
- **Text:** hook words only, exciting pop, no lyric captions.
- **Our preset:** `montagem-phonk`.
- **Gap:** cowbell-hit micro-cuts, bass-reactive zoom, distorted-bass
  visual shake synced to sub hits (see #36).

## 62. Fast-beat 1-beat montage
- **Slots:** 12–24 clips, maximum variety, no repeats back-to-back.
- **Beat:** 1 beat/slot throughout, zoom/whip joins, brief breathing
  hold before the final burst.
- **Text:** hook words flashing per phrase, never full sentences.
- **Our preset:** `fast-beat`.
- **Gap:** sub-beat (half-beat) burst sections, strobe-safe flash
  pattern, auto clip-diversity ordering.

## 63. Slow smooth lyrics
- **Slots:** 4–7 long emotional clips.
- **Beat:** 6 beats/slot, long dissolves, cuts on lyric phrase ends.
- **Text:** centred real lyrics, soft fade/pop, warm grade.
- **Our preset:** `slow-smooth-lyrics`.
- **Gap:** lyric-line timing from alignment, dreamy glow/bloom,
  slow zoom direction matched to gaze.

## 64. Cold voice monologue
- **Slots:** 5–10 controlled, still-powerful clips (genius/villain).
- **Beat:** cuts on voice pauses, not the drum grid; music bed ducked
  under voice, phonk low.
- **Text:** low pop captions timed to spoken phrases.
- **Our preset:** `voice-cold-monologue`.
- **Gap:** emotion/intensity voice direction is a voice-track problem,
  not a template one; echo/reverb tail on final line.

## 65. Motivational voice / story cliffhanger
- **Slots:** 6–10 story-order clips: hook → struggle → turn → cliffhanger.
- **Beat:** voice-led cuts; one beat every 5–8s of story, ending held.
- **Text:** hook title frame 1, caption lines, `PART 2 ?` ending card.
- **Our preset:** `voice-motivational` (alt: `story-cliffhanger`).
- **Gap:** recap card for Part 2, character-consistency is a clip
  selection problem, subscribe-beat card mid-reel.

## 66. Mass dance / festival
- **Slots:** 8–14 celebration/dance/entrance clips, hot warm grade.
- **Beat:** 2 beats/slot, zoom/slide joins on drum hits, gold frame.
- **Text:** big pop hook words, festival/greeting line at the end.
- **Our preset:** `mass-dance-festival` (no overlay in this preset).
- **Gap:** confetti/petal overlay in this preset — engine confetti
  is preset-real only in `capcut-birthday-celebration`
  (confetti@0.35, checked 2026-12-16; procedural rectangles,
  face-thinned, screen-blend, 0.4 taste cap, no paper
  physics/sticker library), so borrow that preset/overlay
  explicitly; petals, group-grid dance slots and dhol-hit
  micro-shake remain gaps.

## 67. Seamless loop / rewind ending
- **Slots:** any set above, arranged so last slot visually rhymes with
  slot 1 (same character, pose, or colour); optional rewind tail.
- **Beat:** final beat = first beat of the loop; ending text withheld
  or placed mid-reel so the restart feels continuous.
- **Text:** hook that reads as both ending and beginning
  (e.g. `…and that's why` → restart).
- **Our preset:** `transformation-loop` (loop-style ending; reuse of
  #43's preset — no dedicated loop preset yet).
- **Gap:** true loop-seam matching (frame/pose/audio tail into head),
  rewind/fast-reverse join, loop-point verify in the render report.
  "Loops double watch time" is folklore [F] — plausible, unmeasured here.

---

## Coverage check

- Entries: **33** (35–67 inclusive).
- Presets mapped: **35 of 49** existing presets appear at least once
  (unmapped: the 4 split-layout + 6 tech-* voice + 2 Batch 47 travel/nature + 2 Batch 49 food/alt presets above)
  (paired alternates: #43/#59 outfit, #55 slowed-aura, #58 quote,
  #65 story-cliffhanger; #67 reuses transformation-loop).
- Biggest shared gaps: overlays (tracked aura rim/matte —
  fixed-violet aura wash ships in `capcut-slowed-aura` aura@0.35,
  face-clear, cap 0.5 warning, not a matte, `../CAPCUT-MASK.md`
  B44-C — and paper-physics/sticker-library confetti — procedural confetti@0.35
  ships in `capcut-birthday-celebration`, face-thinned,
  screen-blend, 0.4 taste cap, and `particles` is engine-real
  preset-real in 2/49 presets (`capcut-nature-scenery-green` particles@0.12, `capcut-food-warm-pop` particles@0.15), preset JSON checked 2026-12-16;
  animated/hand-drawn speed lines — static speedlines@0.35 ships in
  `capcut-speed-lines-anime`, threshold-bloom glow@0.6 ships in
  `capcut-dark-villain-aura` (+ glow@0.35 in alt), overlays preset-real in 13 of 49
  (recap retro@0.35 took 7→8, slowed-aura aura@0.35 took 8→9,
  travel+nature took 9→11, food+alt took 11→13),
  total checked 2026-12-16 and changing — recheck),
  layout systems (labelled tier board, quiz UI; split-screen/panel
  splits + tier4 rows now shipped as the 4 split-layout presets,
  unmapped in this bank; tier4 position only — no labels),
  text animation (typewriter, handwriting, karaoke fill), and
  audio-reactive effects (bass zoom, energy-mapped glitch).
- Folklore flagged [F] wherever a virality/algorithm claim is unmeasured.
