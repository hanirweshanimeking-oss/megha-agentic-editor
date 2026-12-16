# TASTE — editing judgment (GitHub study, 2026-12-16)

User verdict that created this file: "Now I understand what you are lack of.
Is taste." Technical correctness (beat <50ms, captions synced, loudnorm)
is necessary but not sufficient. Taste = clip choice, restraint, energy
curve, and knowing what to leave out. Read this before every reel build,
and run the taste gate (below) before sending.

## Sources studied (GitHub, text only — no code copied/run)
- ClipIt playbook, literally titled "the taste, as rules":
  https://github.com/shasshhaank/clipit/blob/HEAD/skills/clipit/docs/PLAYBOOK.md
- AMV-Tools (shot indexing by motion/intensity/palette, derush):
  https://github.com/leandro-dbb/amv-tools
- Ultimate Video Editing Skills (emotion→motion/color/timing):
  https://github.com/Rajbharti06/Ultimate-Video-Editing-Skills
- claude-video-edit (taste.md learned from approved/rejected reviews;
  "the real power is your eye, your notes, your taste"):
  https://github.com/YildizDikme/claude-video-edit
- CutCraft (taste checkpoint: show visual choices once, before cutting):
  https://github.com/chang416/cutcraft
- MAD/AMV creative direction (cause of an effective moment):
  https://github.com/ginsonko/codex-yinzi-media-workflow/blob/HEAD/codex-yinzi-universal-video-workflow/plugins/codex-yinzi-universal-video-workflow/skills/codex-yinzi-universal-video/references/mad-remix-creative-direction.md
- GhostCut / SupoClip / NovaClip (anti-repetition, hook scoring,
  Director→approve→Editor→Reviewer loop):
  https://github.com/himuvai47/ghostcut-ai/ ·
  https://github.com/FujiwaraChoki/supoclip ·
  https://github.com/samolubukun/NovaClip
- Local already: tasteforge-video skill, SSS-EDITING-LESSONS.md,
  templates/, godmotion skill.

## The core diagnosis of our failures
Our reels were assembled, not directed. Every clip got every effect,
captions filled every second, transitions were a shuffled xfade list.
That reads as machine output. Reference reels feel alive because of
*contrast and restraint*: a dark beat before the drop, one consistent
treatment repeated, best clip saved for the payoff, effects only when
the footage/music motivates them.

## Taste rules (apply in order)

### 1. Picking the moment is the edit
- Best clip/line first (cold open), drop at 2-4s, best shot saved for
  payoff — never spend the money shot in the build-up.
- Derush before editing: score candidate clips on face visibility,
  motion direction, intensity, palette, outfit/look change. Reject
  near-duplicates even if they "match" (GhostCut anti-repetition).
  Same outfit/angle twice in a row = failed variety.
- Every clip must show its lyric/story beat: lyric about eyes → eye
  close-up; "nazdeeki" (closeness) → closest framing of the reel.
  Random pretty clips under random lyrics = the 20% verdict.

### 2. Energy is a curve, not a level
- Structure every reel: hook → build (longer, slower shots) → dark/
  quiet beat → drop/payoff (fast, full colour) → accelerating outro
  (shots shorten: 1 beat → half beat → final hold) → loop frame.
- Constant energy = no energy. If everything shakes/flashes, nothing
  hits. One dark beat before the drop does more than ten effects.
- Edit level 1-10, default clean ~5-6, when in doubt one step cleaner.
  Hyper (9-10) only when reference is hyper. User asked "energy" —
  that means curve + velocity + payoff, not effect spam.

### 3. Consistency reads as style
- ONE velocity treatment copied to every clip (e.g. 200%→60%→200%
  eased, slow point on action peak / beat), ONE push-in, ONE grade,
  ONE caption animation family (max 3 text animations per edit).
  Variety of transitions every cut reads amateur; repetition with
  intent reads designed. (This revises our old "varied xfade" rule:
  vary only at phrase changes / rhythm break, once.)
- Speed is gentler than we used: anchor 100%, slow 20-60%, fast kicks
  150-160% short, rarely 200%+. Our 2.4x ramps were too much.
- Shot life: start zoomed 1.2-1.4x, settle out; start slightly soft,
  snap focus ~0.3s; sink toward dark in last frames so cut blinks;
  small jolt peaks ON the cut.

### 4. Effects must be motivated
- Whip only if subject/camera moves that way; flash only on a real
  flash/drop; zoom only to reveal; shake 0.2 intensity max, on drop.
- Never fill gaps with random transitions. Unmotivated = leave out.
- Transition direction = clip motion direction. Reverse a clip so
  motion lands INTO the beat when needed.

### 5. Nothing stands still >1s
- Real movement every second: head turn, hair, walk, expression.
  Zoom/drift over a calm face = photo, fails. Slow-mo needs motion
  to slow (swing/jump/turn), never a stare.
- Frame sheet alone can't prove this — check motion per segment
  (taste_check.py freeze detection) before sending.

### 6. Text: less, smaller, exactly in time
- Lyric/dialogue text small (~4% frame width tall, 55-70px at 1080w
  for elegant style), soft glow+halo, one key word in accent colour,
  revealed word-by-word at vocal onset, fades before next line.
- Big pop captions only for phonk/hype mode. Elegant lyric reel
  (DdOt/Kalyani) = small serif/handwritten, low-center, thin line.
  Mixing Lilita meme text into an elegant song = taste failure (v2).
- Reference had only 3 lyric hits at the end; user wants full lyrics
  in that style — so full text, but same small elegant treatment,
  phrase builds, never covering the face.

### 7. Colour is emotion
- One colour world; grade shift IS the transition at the drop
  (mono/dark build → full colour payoff, or blue↔orange phrase swap).
- Match grade across clips (copy grade clip→clip) before adding
  saturation. Crushed/oversaturated everything = no hierarchy.
- Looks: enhance/crisp for anime-celebrity, dark/mono villain,
  warm_film nostalgic, bright wholesome. Grain+vignette subtle.

### 8. Sound follows picture, felt not noticed
- Whoosh=zoom/whip, glitch=glitch, riser ends exactly on drop,
  impact on drop only. SFX ~13dB under track (drop), ~20dB
  (transitions), 26-32dB (details). One sound per moment.
- Music never cuts abruptly; muffle→open once for tension; end on
  bar line, low end falls away, 1.5s fade. Duck smoothly under voice.

### 9. Taste checkpoint before rendering (CutCraft/claude-video-edit)
- Before a full render: show/confirm ONE consolidated choice set —
  caption style+place, grade world, edit level, clip variety plan —
  or state defaults chosen and why. Don't re-ask mid-render.
- Learn from verdicts: every user rejection/approval is a taste
  record. Append it to the log below; never repeat a rejected choice.
  (claude-video-edit taste.md model.)

## Taste gate (run before sending any reel)
`python3 taste_check.py <reel.mp4>` in this folder checks: playable
file (moov present), duration, freeze/static spans >1s, scene-cut
count vs duration (cut density), loudness. Then human/eye check:
- [ ] Hook frame 1: best face/quote, readable muted
- [ ] Energy curve present (build → dark beat → payoff → outro)
- [ ] One consistent velocity/grade/caption treatment
- [ ] Every effect motivated; no flash/shake spam
- [ ] Clip variety: look/angle/outfit changes, no near-duplicates
- [ ] Lyrics = actual sung words, onset-synced, style matches song
- [ ] Money shot at payoff, loop ending
- [ ] Beat offset <50ms, loudnorm -14, frame sheet checked

## User taste log (approved / rejected — do not repeat rejected)
- REJECTED: weak/light homemade phonk ("worst I saw"); Montagem heavy
  distorted bass approved. Flash/shake spam; boring captions;
  static portrait "no energy"; robotic emotionless voice.
- APPROVED: Ayanokoji v5 (word-pop captions, varied glitch/zoom/whip,
  Darkside ducked) → uploaded. Beat-fixed Gojo v2 → uploaded.
- REJECTED DdOt v1 (20%): lyrics guessed, repetitive Makima, generic
  transitions. v2: captions not actual lyrics / wrong place+style.
  v3: elegant but low energy. v4: energy better, lyrics only 3 hits
  — user wants FULL lyrics in reference style, full song.
- 2026-12-16: "what you lack is taste" — apply this file, SSS level.


## Reel Dg-e3Wdi_9j — 5 motion repos integrated (2026-12-16)
@mukku.tech Hindi explainer (41.6s, 20,976 plays at lookup): without motion
skill AI output = "AI slop". Repos downloaded/integrated as skills:
cinetic (MIT), motionmaxxing (Apache-2.0), whisperx (BSD-2), beat-synced-edit
(MIT), reanimate (Unlicense) — originals in each `references-original/`.
New taste rules: every beat buys one belief, <=25% beats are the point;
shots hand off (exit = next entrance, carried subject, cut on motion);
land decelerates / leave accelerates; almost nothing fades; arrival from
oversize, ending smaller; no page chrome/HUD counters over anime edits;
end hold <=1.4s; gates before send (exists/moves, proof readable, no empty
frame, one hero, no chrome) on top of taste_check; word timing via forced
alignment when ASR drifts; EDL energy-matching + lead/pin overrides.

## CapCut templates integrated (2026-12-16, share.google/TMiuLTzIH0F5pQASw)
Link = CapCut's generic templates library (slot-fill: preset beat timing,
transitions, effects, text; replace sample clips/music/text). Style only —
no CapCut templates, assets, music, fonts or Pro items copied/downloaded;
original presets in `templates/presets/capcut-*.json` (27 `capcut-*`
presets in the current 45-preset library at the B29-B denominator
sweep, 2026-12-16 — up from 17 when this section was written; the
45th preset is `tech-gaze-attention`, folded into the test set and
inventories, see templates/TRANSITIONS.md audit). Categories mapped: velocity-ramp (slow-on-beat dip → snap,
ONE hero moment per clip; 5 in a row = noise), beat-sync-shake (1-beat
cuts, slide L/R alternation, motion-blur finish; shake/flash on drops
only), flash-glow-reveal (dark build → flash payoff), cinematic-slow-zoom
(push-in, muted grade), aesthetic-lofi (soft warm, grain/light feel, small
lyrics), photo-slideshow-beat (5-9 slots, slow push-ins then fast flash
outro), text-hook (big hook frame 1, captions carry story). Template
rules: match slot count to clips you have; never stretch/shrink a slot
(breaks beat sync — swap content inside slots); under-30s / 3-7 clips is
the viral shape; sameness is the weakness — change ONE thing (song from
user pack, caption font/colour, final clip surprise, clip order) so it
never looks like a copy; lyric templates 2-3 words/line max, readable in
half a second; vertical clips for vertical templates. Route: pick preset
by song energy (phonk→velocity/shake, elegant→lofi/slow-zoom,
lyrics→text-hook/lyrics-pop), render via templates/render_template.py
inside muse-super-studio workflow, taste_check + eye gate before send.

## Taste Batch 2 — AMV craft (2026-12-16 continuous integration)

Style lessons only, paraphrased; no assets/code/music copied. Sources:
Azelify AMV guide https://azelify.com/blog/editing-styles/how-to-make-an-amv ·
sync taxonomy https://violet-skies.dreamwidth.org/tag/sync ·
beat shot-map https://www.magicboat.net/mobile/en/blog/anime-music-video-beat-sync ·
mask transitions https://rotoscope.net/blog/rotoscope-transitions-guide/ ·
AMV tutorials index https://amvtutorial.com/tutorials ·
velocity https://vidova.ai/blog/how-to-make-a-velocity-edit ·
flow https://domer.io/blog/seamless-flow-transitions-professional-video-editing ·
hook/loop/sound https://domer.io/blog/advanced-editing-sound-design-viral-short-form-video ·
colour https://artlist.io/blog/color-theory/ ·
kinetic type https://motiongist.com/guides/kinetic-typography-explained ·
lyric type https://autovj.club/en/guide/kinetic-typography/ ·
SFX layers https://domer.io/blog/free-sound-effects-video-sound-design-workflow ·
sound grammar https://github.com/sahil0052/ai-video-production-tool/blob/HEAD/docs/viral_sound_design_grammar.md

### B2.1 Score first, peak first — then fill
- Choose the song *window* before clips: first peak/drop lands ~2-4s,
  second peak near the end; a window with no peak worth building first
  is the wrong window, however good the clips are.
- Mark the score audio-only before placing footage. Mark 5-12 *primary*
  sync points (vocal entry, fill, pause, chorus/drop, final hit) plus
  secondary accents; do not mark only the kick — sync also to snare,
  vocal onset, riser, bass note change, silence. Primary = new
  composition/action; secondary = gaze/angle/light change in-scene.
- Build order: peak/drop → hook → outro/loop → verse/build filler last.
  Chronological assembly spends the money shots early.
- Modes: phonk = drop window first; elegant lyrics = chorus lyric line
  first, verses are connective tissue; voice = punchline/cold line first,
  build the setup backwards from it.
- Verify: marker list exists before render with primary/secondary tags;
  1-frame grey-flash check (not white) at each primary marker lands on
  the sound; frame sheet shows peak clip at peak marker, not before.

### B2.2 Four syncs, in hierarchy — internal beats external
- External sync = cut on beat (necessary, lowest craft). Internal sync =
  the clip's own action lands on the hit (sword stop, eye open, head
  snap, foot plant, hair flip peak) — this is what reads SSS. Lyric sync
  = picture means the sung word. Lip sync/flap = mouth matches or, more
  often, must be *avoided*.
- Per primary marker pick ONE sync type deliberately; hard-syncing every
  beat numbs flow — let verses breathe, hard-sync only drops/chorus.
- Lyric sync has grades, use in this order: literal (eyes→eye CU) >
  metaphor (falling→descent/rain) > colour word (red lyric→red accent
  returns every chorus) > mood only. Mood-only for a concrete noun =
  mismatch, swap clip. Recontextualise: a shot's original scene meaning
  is irrelevant if the lyric gives it a new one cleanly.
- Lip flap: never leave a talking mouth under singing/voice unless it
  matches. Choose closed-mouth/turned/profile frames, crop, or mask the
  mouth still. Voice mode (Ayanokoji): mouth still or matched, never
  flapping against the line.
- Subdivision is expression: half-beat cuts only in build/drop bursts,
  whole-beat in chorus, hold through half-time/quiet. One deliberate
  syncopated/off-beat cut per phrase maximum, and it must be readable
  as intent (paired with internal action), not lateness.
- Verify: sync map lists type per primary marker; ≥half of primary hits
  are internal or lyric, not bare cuts; frame sheet + waveform check:
  action peak frame within 1 frame of marker; no visible lip flap in
  any sampled frame under vocals/voice.

### B2.3 Flow: the eye must never be thrown backwards
- Flow ≠ beat. Match motion direction, eyeline, and screen position
  across cuts (left→right stays left→right; gaze left → next subject
  placed left). Reverse/flip a clip to fix direction before adding a
  transition to hide the clash.
- Cut 2-4 frames *into* a movement (head turn, step, reach), never
  after it settles — settled-then-cut leaves a dead zone that reads slow.
- Alternate shot scale (wide→medium→ECU or reverse) and change angle
  clearly (~30°+ or big size change); same scale+angle back-to-back
  reads as a jump error, not a cut.
- Phrase rhythm: group shots (e.g. 3 short + 1 hold) instead of metronome
  equal lengths; predictability flattens even fast cutting.
- J/L thinking for voice/lyrics: next line's audio (or breath/riser)
  may start a few frames before picture, or picture lingers after line
  ends — composed, not assembled. Never in phonk drop bursts.
- One dominant motion per shot (character OR camera OR particles);
  everything else supports at lower intensity or it becomes noise.
- Verify: frame sheet annotated with motion arrow + scale (W/M/CU) per
  shot; no arrow reversals without a neutral/reset shot; no two adjacent
  same-scale/same-angle; dominant motion nameable in one word per shot.

### B2.4 Clip prep is where sync is made
- Strip dead/held frames at clip heads/tails (anime holds drawings);
  a clip starts already moving or on the exact anticipation frame.
- Time-remap to *land* the action on the marker: speed the approach,
  ease into the peak. If the action cannot land without ugly speed,
  change clip — do not paper over with flash/shake.
- Trim test: every shot stays only while it delivers new information,
  emotion, or motion; the frame it stops doing so is the out-point,
  even mid-beat (then re-align next primary marker).
- Verify: no frozen head/tail frames in taste_check; each clip's action
  peak timestamp noted in the sync map; removing any shot would lose a
  named beat (else cut it pre-render).

### B2.5 Velocity: rush–brake–moment–exit, heroes only
- A ramp is four parts: rush in → brake (fast, ~0.2-0.3s) → slow moment
  with key frame ON the beat → exit accelerating into the cut. Uneased
  speed jumps read as glitches; curve must be continuous, one direction,
  never stopping dead or reversing unless rewind is the stated trick.
- Ramp only 1-3 hero moments per reel; plain cuts between them. Every
  clip ramped = no contrast = no velocity feel. (Refines §3: one
  treatment *family*, applied to heroes, not literally every clip.)
- Slow floor needs frames: below ~50% without interpolation/optical
  flow anime stutters; ~25% reads true slow-mo, 50-70% often reads as
  stutter — either commit slow with interpolation or stay near 100%.
  Motion blur belongs on fast sections, never on the slow moment;
  never shake the slow part.
- Modes: phonk = full velocity heroes on drops; elegant lyrics = no
  velocity, only gentle ease-in/out on phrase ends; voice = ramp only
  into the cold line's final word, then stillness.
- Verify: ramp list ≤3 with beat timestamps; frame-step the brake for
  stutter/duplicated frames; slow segment passes freeze check as real
  motion (hair/cloth/expression still moving).

### B2.6 Masking / rotoscope: one clean trick beats five seams
- Use masks for exactly three jobs: (a) foreground wipe — subject/object
  passes and fully covers frame at the join, next shot revealed behind;
  (b) text-behind-subject for one hero word; (c) mouth/lip-flap cleanup
  or removing a distracting element. Not as decoration.
- A mask transition must be planned at clip choice: the passing element
  genuinely covers the frame at the cut and edges are clean (feather
  small, hair/edges checked). If coverage or edge quality fails, use a
  match cut (shared shape/motion/eye position) instead — a visible seam
  costs more taste than a plain cut.
- Budget: ≤1 hero mask transition + ≤1 text-behind moment per short
  reel; elegant mode usually zero (dissolve/match only).
- Verify: zoom 200% on mask-edge frames in frame sheet (no halo/chatter);
  cover frame is 100% covered; muted playback: viewer notices the
  reveal, not the technique.

### B2.7 Typography is a system, not captions pasted on
- Assign roles before animating: primary (read now), secondary (read
  after), ambient (texture, not required reading). One typeface family,
  white + ONE accent colour; decoration ≤2 elements (rule line, side bar)
  placed around text, never over it.
- Emphasis is rationed: ≤1 emphasised word per line, and not every line;
  scale contrast (key word much larger) only for the chorus/cold line.
  If every word pops, nothing pops.
- Pair entrance/exit per section (rise/fade-out, slam/hold) and keep the
  pair for the whole section; strongest move reserved for chorus first
  word / payoff line — never spend it in verse 1. Busy background →
  text holds still after entrance; stillness is the readable choice.
- Timing: enter with or 1-2 frames before vocal onset, hold long enough
  to read at phone size, exit before next line crowds it. Never show a
  full line early enough to read ahead of the singer.
- Safe zone: keep text clear of platform UI (right rail, bottom caption
  block); check brightest/busiest frame for contrast (outline/halo),
  not the average frame.
- Modes: phonk = primary-only big words, ambient echoes allowed;
  elegant = small primary, no ambient, thin rule; voice = word-pop
  primary, secondary = nothing (voice carries it).
- Verify: frame sheet at phone width, muted: each line readable in its
  hold time; count emphasised words and text animations (≤3 families);
  no text over face/eyes; no line readable before it is sung/spoken
  (spot-check 3 lines against vocal waveform).

### B2.8 Colour theory, operationalised
- Palette budget: 1 primary hue + 1 accent + neutrals tinted toward the
  primary. Name the scheme per reel: analogous (harmony — elegant/
  nostalgic), complementary (contrast — phonk/villain, e.g. teal vs
  orange/red accent), monochromatic (elegant/mono build). Triadic only
  for deliberate hyper/cyber looks, never by accident from mixed clips.
- Order: normalise each clip first (exposure, white balance, black/
  white points), THEN one unifying look/split-tone (shadows vs highlights,
  subtle) + vignette. Pasting one correction over un-normalised mixed
  sources is the classic multi-scene failure. Grade continuity before style.
- Accent colour is a sync tool: reserve it for lyric-word hits, eye
  flare, drop frames — if accent appears everywhere it syncs nothing.
  Warm = energy/intimacy, cool = calm/distance; a warm↔cool shift must
  mark a phrase/section change, not drift clip to clip.
- Verify: 3-4 swatches named pre-render; frame sheet squint test — one
  hue family + accent, faces not crushed/orange; adjacent shots look
  like the same world; accent frames coincide with marked hits.

### B2.9 Hook, re-hook, loop — retention is designed
- Hook does three jobs in ≤3s, in order: interrupt (motion/contrast),
  promise (genre/character readable), open loop (unresolved question,
  withheld payoff, mid-action). First frame carries ≥2 of: motion,
  face/clear subject, ≤6 readable words, tension.
- Plan pattern breaks where attention dips (~3s, ~8s, final quarter):
  new angle/scale, text stamp, SFX/silence, lyric turn. A break is a
  *change of information*, not another flash.
- Loop design, pick one: mid-action freeze matched to opening position;
  callback line that re-reads the hook; unanswered question answered
  only by frame 1. Match final→first frame position, colour temperature,
  motion direction; end audio mid-phrase/on the bar before resolution
  when looping, never a full cadence + fade (that signals swipe).
  Full-song elegant reels are exempt from loop-ending; end on last
  strong hit + hold through decay instead.
- Verify: first/last frames side-by-side in frame sheet (position/colour/
  direction match); muted 3s test — genre + subject + open question
  nameable; pattern breaks listed at timestamps; loop playback ×3 with
  no visible/audio seam jolt.

### B2.10 Sound layers: transient + body + tail, silence once
- Build each hero hit as a triad, not one sample: transient (click/snap,
  high freq — phone-audible), body (whoosh/thump midrange), tail
  (reverb/reverse decay into next moment). Three clean layers beat ten
  overlapping effects. Lead-ins (riser/whoosh) start 2-3 frames before
  the visual lands; impact transient exactly on the cut/peak frame.
- Frequency jobs: sub (40-90Hz) only on drop/hero hit, mono, max one
  sub-drop per section — phone speakers can't reproduce it, so the
  transient/body must carry the hit on phone; carve music ~1-4kHz or
  duck 3-6dB under voice/lyric so words stay intelligible; high-pass
  voice ~80-100Hz. Check mix on phone speaker, not only headphones.
- Silence is the strongest riser: cut music+SFX 0.3-0.5s before the one
  biggest reveal/cold line, once per reel (twice = tic). SFX density
  by mode: phonk = punctuation on primary hits only; elegant = 2-3
  total, soft; voice = ticks/whoosh only where text/action moves.
- Verify: SFX list with timestamp+job (lead/impact/tail); no SFX without
  a visual cause; phone-speaker pass — voice/lyrics clear, hits felt
  via transient even with sub inaudible; exactly ≤1 silence drop.

### B2 pre-render checklist (add to taste checkpoint §9)
- [ ] Song window + primary/secondary sync map written; peak built first
- [ ] Sync type per primary hit; ≥half internal/lyric; no lip flap
- [ ] Flow arrows + scale per shot; no direction reversals, no dead heads
- [ ] Velocity heroes ≤3 (phonk) / none (elegant); mask tricks ≤1+1, edges clean
- [ ] Type roles + accent + safe zone set; emphasis rationed; no read-ahead
- [ ] Palette named (primary/accent/neutrals, scheme); clips normalised pre-look
- [ ] Hook interrupt+promise+open loop; breaks ~3s/8s/final quarter; loop pair matched
- [ ] SFX triads listed, ≤1 silence drop, phone-speaker check planned
- [ ] Small playable preview first (faststart/moov) before full render/send

## Taste Batch 3 — retention, cover, caption, iteration (2026-12-16 continuous integration)

Scope: what happens around the edit — first-frame promise, cover,
caption, posting, testing, learning from numbers. Builds on B2.9
(hook/re-hook/loop) and B2.7 (typography); does not repeat them.
Style lessons only, paraphrased; no assets/music copied. Sources:
ranking signals https://www.whattoupload.com/blog/how-the-instagram-algorithm-works ·
https://fypspy.com/en/guides/instagram-reels-algorithm ·
https://getkeyframes.com/blogs/guides/instagram-algorithm-2026 ·
cover https://domer.io/blog/instagram-video-thumbnail-design-best-practices ·
https://meetedgar.com/blog/instagram-reels-cover-guide ·
https://bigfollowers.in/blog/instagram-reels-cover-photo-guide/ ·
caption/SEO https://more.you/blog/keyword-captions-over-hashtags/ ·
https://www.whattoupload.com/blog/instagram-and-tiktok-seo ·
https://creatorflow.so/blog/instagram-seo/ ·
retention https://getreels.in/short-form-video-hook-science-and-retention.html ·
https://brandexvideo.com/blog/anatomy-of-a-60-second-video-hook ·
trial reels https://viralsense.ai/guides/instagram-trial-reels ·
https://postdovo.com/instagram-trial-reels/ ·
insights https://owlstat.io/blog/instagram-reels-analytics/ ·
https://formatfinder.onepeakcreative.com/resources/how-to/read-instagram-reels-insights ·
cadence https://instantdm.com/blog/how-often-to-post-on-instagram ·
https://maevia.de/en/blog/how-often-to-post-on-instagram ·
comments https://socialgrow.app/blog/how-to-get-more-comments-instagram/ ·
https://simpliers.com/en/blog/how-to-get-more-comments-on-instagram

### Official vs folklore — read this first
- OFFICIAL (Meta/Mosseri, via sources above): Reels ranking predicts
  watch behaviour (incl. watching <3s, watching more than most),
  share/send, comment, follow, audio use. Mosseri's named top three:
  watch time, likes per reach, sends per reach — sends weigh more
  with non-followers, likes slightly more with followers. Search
  matches typed text against usernames/bios/captions/hashtags/places;
  hashtags label a post, they do not by themselves raise reach, and
  captions are capped at 5 hashtags (Dec 2025, per @creators reports).
  Trial Reels go to non-followers first, insights in ~24h, reposting
  the same file can limit trial reach. Insights define skip rate
  (% skipping in first 3s), average watch time, retention chart.
  No official posting-frequency number exists.
- FOLKLORE / creator lore (use as hypotheses, test on our account):
  exact "post at 7pm", "3-5 hashtags is optimal" (vs the 5 cap),
  pattern-interrupt every 3-5s, 1.7s decision time, saves/shares
  weighting multipliers (e.g. "sends = 3-5x likes"), comment-in-first-
  hour boosts, caption-length sweet spots. None is a platform rule;
  our own log (B3.10) outranks all of it after ~10 logged reels.
- Verify: any rule below tagged folklore is written in the log as a
  hypothesis with its result, never quoted to user as Instagram law.

### B3.1 Retention is a promise kept, on a schedule
- The hook makes a specific promise (character + feeling + payoff:
  "Gojo loses control", not "best edit ever"); every re-hook must
  pay part of it or raise its stakes. Hook/body mismatch shows as a
  cliff at 4-6s — that is a lying hook, fix the hook, not the body.
- Re-hook = new information at known dip points (extends B2.9):
  ~3s second angle/lyric turn, ~8-10s scale or colour-world change,
  final quarter withheld money shot finally spent. A flash with no
  new information is not a re-hook, it is noise (§4).
- Length is a retention decision: shortest cut that completes the
  promise. Phonk 12-25s loopable; elegant lyrics = one chorus arc
  (full-song only on user request, accept lower completion, judge it
  on sends/saves not completion); voice 30-45s, cold line by 3s.
- Endings: no fade-out + logo/CTA tail (viewers leave during it and
  it kills loop, B2.9). Last frame is either loop-matched or the
  strongest hold; any "follow for part 2" lives in caption/cover.
- Verify: muted watch — promise nameable at 3s, each re-hook listed
  with what new information it adds; no dead tail >0.5s after final
  hit; duration justified in one line vs promise.

### B3.2 First-frame hook text (frame 1 is a poster)
- Frame 1 must work frozen, muted, at grid size: one face/subject
  large, motion already implied, text ≤6 words (phonk/voice) or
  none/one elegant word (lyrics mode — face + colour carry it).
- Hook text ≠ caption ≠ cover text: frame text = tension/question,
  cover = title, caption line 1 = searchable description (B3.4).
  Repeating the same words in all three wastes two surfaces.
- Text sits upper-middle/centre safe zone, clear of right rail and
  bottom caption block (B2.7), readable in one glance; never over
  eyes. If frame 1 needs the audio to make sense, it is not a hook.
- Modes: phonk = character name + one charged word ("GOJO — AWAKENED");
  elegant = no shout text, small serif lyric fragment or nothing;
  voice = the cold line's first half, second half withheld.
- Verify: screenshot frame 1, shrink to ~120px wide — subject,
  emotion, and words (if any) still readable; stranger test: genre
  + character + open question nameable from the still alone.

### B3.3 Cover frame: face, 3 words, safe zones
- Design/export 1080x1920; everything that matters inside the central
  ~1080x1350 (grid crops toward 3:4/4:5); nothing important in top
  or bottom ~300px. Check the profile-grid preview before posting.
- One face, large, expression matching the reel's emotion (smirk,
  shock, cold stare) — not a mid-blink/transition frame. High value
  contrast: bright subject on dark world or reverse; squint test.
- Cover text: ~3 words (3-5 max), heavy sans (phonk/voice) or small
  serif (elegant), cap height ≥4-5% of frame height, one accent word
  max, buffer (gradient/halo) over busy art. Title promises what the
  reel delivers — clickbait the reel doesn't pay = skip-rate damage.
- Series covers share one template (same font/position/accent) with
  only character + part number changing, so the grid reads as a set.
  Prefer a real frame from the reel (honest promise); custom cover
  only when no frame survives the grid crop.
- Verify: cover exported + grid-crop preview checked; 120px shrink
  test passes; face + ≤5 words inside safe zone; cover emotion =
  reel emotion; part number correct if series.

### B3.4 Caption: first line searchable, rest human
- Template (all modes, adapt tone):
  Line 1 — hook + searchable plain words: character, anime, song/
  mode in a natural sentence a fan would type ("Makima edit on
  Kalyani — full lyrics version"). This line shows before the "more"
  cut and is what search reads; no hashtags, no emoji wall here.
  Line 2 — one human line: feeling/story beat, not a repeat of
  on-screen text ("she smiles like she already won").
  Line 3 — credit, user-supplied only: song title/artist as the user
  gave it, "audio: supplied by me / Instagram library" honestly;
  never invent a credit or claim rights we don't have.
  Line 4 — ONE comment prompt (B3.6). Then hashtags (B3.5).
- Keywords in sentences, once or twice naturally (character, anime,
  edit type); keyword stuffing reads spam and helps nothing.
- Elegant mode: caption stays quiet/short, lyric fragment allowed
  (user-supplied song); phonk: punchy, caps sparingly; voice: quote
  the cold line once. Caption never explains the whole reel.
- Verify: line 1 contains character + searchable noun phrase and
  reads as a sentence; credit matches user-supplied source exactly;
  exactly one prompt; caption adds something the video doesn't say.

### B3.5 Hashtags: labels, max 5, no spam
- Cap is 5 per caption (official, Dec 2025 reports) — use 3-5
  specific labels: character, anime, niche ("#gojoedit #jjkedit
  #animeedit"), not 30 broad tags, not unrelated trending tags.
- Hashtags categorise; they do not lift reach (Mosseri). Discovery
  work is done by caption keywords + watch/sends. Never put the
  important words only in hashtags.
- Rotate the niche tag by mode (#phonkedit / lyric-edit / voice-edit
  equivalents in fans' real vocabulary); keep character+anime tags
  stable so the series is findable as a set.
- Verify: ≤5 tags, each literally true of this reel; removing all
  tags still leaves line 1 fully searchable.

### B3.6 Comment prompt: one easy, specific choice
- One prompt per reel, answerable in ≤3 words, tied to this reel:
  this-or-that ("Gojo or Sukuna — who wins?"), pick-a-side, rate the
  moment ("that eye flare — 1 to 10?"), next-part vote ("Part 2:
  Makima or Power?"). Generic "what do you think?" earns nothing.
- Prompt lives in caption line 4 and optionally as final-frame small
  text (never a long end card, B3.1); pin our own prompt comment if
  posting manually. Reply to early comments with a follow-up
  question, not just thanks (folklore on timing; replies are craft).
- Never beg ("like/share/follow please" stacks), never fake a debate
  the reel doesn't support, never comment-bait with a wrong claim
  about the character just to farm corrections.
- Verify: prompt is one question, ≤3-word answer possible, specific
  to this character/moment; no CTA stack anywhere in caption/frame.

### B3.7 Series & Part 2 design
- Every part must stand alone (most viewers meet Part 2 first):
  own hook, own payoff, then one open thread. "Part 2" is a promise
  of a specific withheld thing (named character/line/reveal), not
  "to be continued" over a cut-off middle.
- Series identity: same cover template + caption line-1 pattern +
  one recurring motif/colour world; part number on cover, not
  shouted in frame 1. Next part answers the thread Part 1 opened
  in its first 3s (callback), then opens a new one.
- Cadence inside a series beats cadence in general: Part 2 while
  Part 1 comments are still asking (days, not weeks); if Part 1
  flops on skip rate, fix hook before making Part 2 the same way.
- Verify: Part N watched cold makes sense; withheld thread named in
  caption/cover; template matches previous part; callback planned.

### B3.8 Posting cadence & testing (A/B hooks honestly)
- No official frequency. Sustainable > maximal: pick a cadence the
  user can hold with SSS quality (starting hypothesis 3-4/week,
  folklore/Buffer-style data), batch-render, never fill a slot with
  a below-bar reel — a weak reel's skip rate is a real signal.
  Scheduling/upload only on user's yes per reel or agreed schedule
  (standing rule; unanswered scheduling question ≠ consent).
- A/B hooks via Trial Reels when available (non-followers first,
  ~24h insights): 2-3 genuinely different openings (first shot /
  first line / hook text), ONE variable changed, body identical.
  Never repost the identical file as a "test" (limited reach) and
  never judge before ~24h. Winner gets shared to everyone / becomes
  the template; loser opening is logged, not re-tried unchanged.
- Test order (one variable per test): hook frame → length → cover
  text → caption prompt → posting time (last, weakest, folklore).
- Verify: test written before posting (variable, variants, judge
  metric, judge time); cadence sustainable at current quality;
  upload approval explicit.

### B3.9 Analytics: read in order, compare to ourselves
- Read order: skip rate vs our typical (hook) → retention chart
  cliff timestamps (where/why they left) → average watch time ÷
  length (body) → sends per reach (travels to non-followers) →
  likes per reach (followers) → saves/comments/follows (depth).
  Views alone = distribution size, not quality; replays inflate it.
- Diagnose by shape: 0-3s cliff = frame-1/hook failure; 4-6s cliff
  = promise mismatch; steady bleed = monotony/no re-hooks; final-
  seconds cliff = dead tail/CTA; flat + high sends = replicate
  this exact structure next reel. Retention chart may vanish after
  ~90 days (per sources) — screenshot/log numbers early.
- No universal target numbers are official; every judgement is vs
  our last ~10 reels of the same mode/length. A 4-min full-song
  reel is never compared with a 15s phonk loop on completion.
- Verify: numbers logged at ~24h and ~7d with mode/length noted;
  one named diagnosis + one change for next reel, not five.

### B3.10 Verdict / iteration log (learn from every published reel)
- Append one entry per published reel (here or linked log) within
  24h, update at 7d. User verdict and audience numbers are separate
  columns — SSS taste approval and algorithm performance can differ,
  and both matter; never let a viral-but-rejected style back in.
- Format:
  ```
  ## YYYY-MM-DD | <character> <mode> <length>s | Part N?
  Hook: <frame1 + text> | Cover: <3 words> | Caption L1: <...>
  Prompt: <question> | Tags: <≤5>
  User verdict: <approved/rejected + exact words>
  24h: views _ skip _% (typical _%) avg-watch _s sends/reach _%
       likes/reach _% saves _ comments _ follows _
  Retention cliff: <timestamp + what was on screen>
  Diagnosis: <one cause> | Next change: <ONE variable>
  7d update: <same metrics> | Hypothesis result: confirmed/dead
  ```
- Rules: one change per iteration; a style the user rejected stays
  rejected even if it performed; a hook/cover/prompt that wins 2-3
  times becomes template, loses twice gets retired; review the log
  before each new reel (extends §9 taste checkpoint).
- Verify: entry exists for every published reel; metrics are from
  Insights (not guessed); next reel's plan cites the last diagnosis.

### B3 pre-post checklist (add to taste gate)
- [ ] Frame 1 frozen/muted/grid-size test; promise specific, kept by body
- [ ] Re-hooks = new information at ~3s / ~8-10s / final quarter; no dead tail
- [ ] Cover 1080x1920, face + ~3 words in central safe zone, grid preview checked
- [ ] Caption template: searchable line 1, human line, honest credit, one prompt
- [ ] ≤5 true hashtags; keywords in sentences, not stuffed
- [ ] Series: stands alone, named withheld thread, template consistent
- [ ] Test (if any) one variable, judge metric/time written; upload approved by user
- [ ] Log entry started; 24h/7d numbers + diagnosis scheduled

## Taste Batch 4 — character edit grammar (2026-12-16 continuous integration)

Original archetype lessons only; no copied quotes/lyrics. Character =
grammar, not just clips: colour, scale, motion, caption voice and song
must all say the same personality. If two rows could swap without loss,
the edit has no character. Verify (all rows): muted frame sheet —
name the archetype from colour+face+caption alone, before audio.

### B4.1 Visual grammar per archetype

| Archetype | Colour world | Shot scale progression | Motion type | Caption voice / case |
|---|---|---|---|---|
| Gojo — cold playful strongest | Ice blue/cyan + black, white hair pop; purple only at payoff | Playful medium → eye ECU → wide power reveal | Loose sway/tease, then sudden stillness → explosive release | Mixed case, cocky short pops; one ALL-CAPS word at reveal |
| Makima — elegant control | Warm cream/red hair accent, soft gold, muted office tones | Calm medium → slow push to face → extreme eye close-up | Minimal: head tilt, smile, walk toward camera; others move, she doesn't | Small serif/handwritten, sentence case, low-centre, never shouting |
| Ayanokoji — cold genius voice | Desaturated blue-grey, flat school light, one cold accent | Static medium → profile → eye ECU on cold line | Near-still, small gaze shifts; motion withheld until final word | Word-pop, plain sans, sentence case; key word accent, no meme bounce |
| Naruto — hero emotion | Warm orange/blue sky, sunrise gold at payoff | Wide lonely → medium effort → face CU tears/grin → wide triumph | Run, fall, get up, charge forward; direction always forward | Bold warm pops, ALL-CAPS only on resolve words |
| Sasuke — dark rival | Deep indigo/black, electric blue or red eye accent | Back/profile wide → eye ECU → clash medium | Sharp turns, sword/stance snaps, abrupt stops | Sharp sans, ALL-CAPS sparse, wide letter-spacing, cold |
| Tanjiro — kind sad | Soft teal/green + warm amber memory light | Face CU grief → medium kindness act → wide dawn | Gentle reach, bow, breath, slow sword arc | Soft sentence case, small, warm accent word; no hype pops |
| Rengoku — fire hero | Flame orange/red on night blue, ember particles | Medium smile → stance wide → flame-filled wide → calm face CU | Big committed swings, forward step, cape/hair flare | Bold ALL-CAPS resolve lines, flame accent, few words |
| Luffy — joy freedom | Saturated sky blue, sea teal, straw yellow, sun white | Wide freedom → grin CU → stretch/action wide → crew/sky wide | Bounce, stretch, laugh, leap; elastic, never stiff | Playful rounded bold, mixed case, exclamation rationed |
| Yuji — pain hero | Bruised red/black, sickly teal shadows, skin-tone warmth in grief | Face CU pain → medium fight → collapsed wide → standing medium | Stumble, clutch, endure, rise; impact felt in body | Raw plain sans, sentence case breaking to ALL-CAPS on refusal |
| Marin — cute fashion | Pastel pink/cream, bright daylight, glossy accents | Outfit medium → face CU wink/smile → full look wide → detail CUs | Spin, pose change, hair flip, playful step to camera | Cute rounded, mixed case, pink accent word, small sparkle only |

Verify per row: one colour world holds (accent reserved for payoff,
B2.8); scale changes every cut (B2.3); motion type matches personality
— stillness for control/cold, elasticity for joy, forward drive for
heroes; caption case/voice never borrowed from another row (elegant
serif on phonk hype, or meme caps on Makima/Tanjiro, = instant fail).

### B4.2 Song, hook, money shot, ending, failure per archetype

| Archetype | Song fit / misfit | Hook promise (frame 1) | Money shot (payoff only) | Ending | Common taste failure |
|---|---|---|---|---|---|
| Gojo | Fit: heavy Montagem phonk, cold synth. Misfit: sad piano, cute pop | Blindfold/eye tease + charged word: strongest is playing | Eyes revealed / domain-scale power, full colour | Smirk hold, loop to tease frame | All power, no play — reads generic strong guy; or all jokes, no threat |
| Makima | Fit: elegant romantic/lyric, slow strings, soft vocal. Misfit: phonk drops, hype EDM | Calm smile close, closeness lyric matched to closest framing | Eye contact + control gesture, everyone else small/still | Quiet smile hold through decay; no loop shout | Fast cuts/shake destroy control; repetitive same smile clips (DdOt v1) |
| Ayanokoji | Fit: low dark underscore + human cold voice on top. Misfit: loud phonk over voice, emotional ballad | Half cold line on still face, second half withheld | Eye ECU on final word + silence drop before it (B2.10) | Still stare, line re-reads hook; loop | Robotic/flat voice, static portrait no energy, lip flap (B2.2) |
| Naruto | Fit: emotional build → triumphant chorus, Hindi/hero vocal. Misfit: cold phonk, ironic meme audio | Alone/hurt face, promise he gets up | Sunrise charge / grin through tears, warm grade shift | Wide triumph → grin loop frame | Only fight clips, no loneliness→resolve arc; crying without payoff |
| Sasuke | Fit: dark phonk, minor-key synth, sparse piano→drop. Misfit: warm romantic, comedy | Back turned / eye flare, rival tension named | Eye power + clash impact on drop | Profile walk-away, unresolved | Edgy effects spam; no rival/goal, just dark clips |
| Tanjiro | Fit: soft piano/strings, sad vocal, gentle chorus. Misfit: phonk, aggressive EDM | Grief face CU, kind act promised | Dawn + gentle smile after pain, amber returns | Breath + calm hold, fade on bar | Making him hype/cold; sadness with no kindness beat |
| Rengoku | Fit: epic orchestral build, fire chorus, heroic vocal. Misfit: lofi, cute, cold minimal | Warm smile in dark, flame accent | Full flame stance/swing, embers, widest shot | Calm proud face CU after fire; hold | Fire effects over weak clips; no warmth — reads villain |
| Luffy | Fit: upbeat adventure, sunny pop/rock, joyful chorus. Misfit: dark phonk, sad ballad | Grin CU mid-leap, freedom readable muted | Sky/sea wide laugh or stretch payoff, sun flare | Leap/laugh loop to opening grin | Dark grade/shake kills joy; stiff poses, no elasticity |
| Yuji | Fit: raw emotional rock/vocal, pain→resolve build. Misfit: cute pop, cocky phonk | Hurt face, still standing — endurance promised | Rise from collapse / refusal hit, red accent once | Standing medium, breathing, loop to hurt frame | Only gore/fight, no pain→endurance; or misery with no rise |
| Marin | Fit: cute pop, fashion/romantic lyric, bright vocal. Misfit: dark phonk, sad piano | Face + outfit both readable, pose mid-change | Full-look reveal spin, pastel grade peak | Wink/pose hold, loop to first pose | Face-only (loses fashion) or outfit-only (loses charm); oversaturated skin |

Verify per row: song window chosen for this archetype's peak (B2.1);
hook promise is the row's promise, paid by money shot (B3.1); money
shot absent from build; ending matches row (loop vs decay-hold);
failure column checked explicitly on frame sheet before send.

### B4.3 Low clip count = short reel rule
- Verified counts can be tiny (e.g. Luffy/Yuji ~2). Rule: reel length
  follows distinct verified clips, never the song. <4 distinct clips →
  7-12s loop only: hook clip → one build beat → money shot → loop
  frame. 4-6 clips → 12-18s. Full chorus/full song needs enough
  distinct looks to change angle/outfit/scale every cut (§1, B2.3).
- Never pad scarcity with near-duplicates, repeated smiles, freeze
  zooms >1s (§5), or other characters' clips. Reusing one clip is
  allowed once only as a deliberate loop/callback with changed scale
  or grade — labelled in plan, not hidden filler.
- Scarcity shape that works: split one strong clip at its action peak
  (approach = hook, peak = payoff, reaction = ending) + one contrasting
  clip between. If even that fails variety, ship the shorter reel or
  wait for more clips — a tight 8s loop beats a padded 30s repeat.
- Verify: distinct-clip count written in plan; duration justified by
  it; frame sheet shows no same outfit+angle twice except loop pair.

### B4.4 Cross-character rules
- Never mix characters in one reel unless the stated story is versus
  (rival clash: two colour worlds collide, winner gets final frame)
  or duet (shared emotion/lyric, matched scale/motion, alternating
  phrases). Montage-of-everyone = no promise, no money shot owner.
  Versus verify: each side gets hook + one hit, payoff is the clash,
  not a third character. Duet verify: same caption system, grades
  harmonised, neither reduced to filler between the other's beats.
- Outfit/look consistency: one look era per reel (hair, outfit,
  blindfold/eyes state, injury state). A look change is allowed once,
  at the payoff, as the transformation — random outfit jumps read as
  compilation, not edit. Verify: look noted per shot in frame sheet;
  ≤1 deliberate change, placed at drop.
- Face-first framing: character reels open and pay off on face/eyes;
  wide/action shots earn their place between face beats. Crop vertical
  to keep face in upper-middle safe zone, captions never over eyes
  (B2.7/B3.2). Back-of-head/wide-only openings fail unless mystery is
  the hook and face lands by ~3s. Verify: frame 1 + payoff frame are
  face-readable at 120px; ≥half of shots show face clearly.
- One archetype owns caption voice, grade and motion (§3): borrowing
  another row's treatment mid-reel (Makima reel suddenly phonk-caps)
  breaks character even if each clip is good. Verify: treatment named
  from B4.1 row in pre-render checkpoint (§9); no second system.

### B4 pre-render checklist (add to taste checkpoint §9)
- [ ] Archetype row named; colour/scale/motion/caption from that row
- [ ] Song fit checked against row; misfit songs rejected, not forced
- [ ] Hook = row promise; money shot saved for payoff; ending per row
- [ ] Distinct verified clip count → duration per B4.3, no padding
- [ ] Single character (or stated versus/duet); one look era; face-first
- [ ] Row's common failure checked on frame sheet; muted archetype test

## Taste Batch 5 — failure autopsy and ship/no-ship gates (2026-12-16 continuous integration)

Every row below already happened and was rejected. This is not theory:
if detection trips, do not send hoping user won't notice — they notice
first, in one word. Cross-refs: § = core rules, B2/B3/B4 = batches above.

### B5.1 Failure autopsy table

| Failure (user words) | Root cause | Detection check (number / eye) | Fix | Ship / no-ship threshold |
|---|---|---|---|---|
| Weak phonk ("worst I saw") | Homemade/light phonk substituted for Montagem; no distorted bass, no drop weight (§8, taste log) | Eye/ear: phone-speaker pass — drop must hit via transient+body (B2.10); compare RMS/bass energy vs approved Montagem reference, not vs silence | Use user-supplied/approved heavy Montagem track only; never synthesise a "phonk-style" bed and call it phonk; muffle→open + impact on drop | NO-SHIP if track is not the named/approved heavy track, or drop inaudible on phone speaker |
| Robotic voice ("sounds robotic", "no emotions", "50% robotic") | Flat TTS: even pace, no pauses/breath, no intensity arc; music competing with voice | Ear: listen start→end, mark pauses — natural line has varied pace, ≥1 deliberate pause before cold word, pitch/energy change; voice clearly above bed (duck 3-6dB, B2.10) | Re-voice with emotion direction (calm/cold ≠ flat: controlled, pauses, final-word weight); shorten lines; duck bed; silence drop before cold line once (B2.10) | NO-SHIP if any line reads metronome-flat, or voice not intelligible on phone speaker. "Less robotic" is still robotic |
| Static portrait ("no energy") | Zoom/drift over calm face; slow-mo with no motion to slow (§5) | Number: `taste_check.py` freeze/static span >1s; eye: frame sheet shows same expression/angle consecutive shots | Replace with moving clip (head turn, walk, hair, expression change); split clip at action peak (B4.3); stillness only as deliberate cold/control beat ≤1s before hit | NO-SHIP if any static span >1s outside deliberate hold, or hook/payoff frame is a stare with no motion |
| Guessed lyrics (DdOt v1/v2, 20%) | Captions invented/approximated instead of actual sung words; wrong place/style compounded it (§6) | Number/eye: spot-check ≥3 lines word-for-word vs vocal onset/waveform (B2.7); every caption traceable to user-supplied lyric/audio, zero invented words | Real lyrics only, onset-synced word-by-word, style per mode (elegant small serif vs phonk pop); if lyrics unknown, ask user / use hook words, never guess | NO-SHIP on a single guessed/wrong lyric word, or caption readable before it is sung |
| Repetitive character (DdOt v1 Makima) | Near-duplicates padded duration; scarcity hidden instead of shortening reel (§1, B4.3) | Eye: frame sheet — same outfit+angle+expression twice (loop pair excepted); count distinct verified clips vs duration | Derush/score variety (face, motion, palette, look); shorten to B4.3 length (<4 clips → 7-12s); reuse once only as labelled loop/callback | NO-SHIP if same look/angle repeats non-loop, or duration exceeds distinct-clip budget |
| Generic transitions ("transactions boring") | Shuffled xfade list, unmotivated flash/shake/whip (§3-4) | Eye/count: >1 transition family per section, flash/shake off-drop, direction ≠ clip motion; muted watch — viewer notices technique not reveal (B2.6) | ONE treatment family, vary once at phrase/rhythm break; whip/flash/shake only when footage/music motivates; match direction, flip clip first (B2.3) | NO-SHIP if transitions cycle randomly, or any flash/shake lands off a real hit/drop |
| Boring captions ("captions way too boring") | Same size/place/animation every line; emphasis everywhere = nowhere; or meme text in elegant mode (§6, B2.7) | Count: ≤3 text-animation families, ≤1 emphasised word/line, not every line; eye at phone width: readable in hold time, never over eyes/face | Type system with roles (primary/secondary/ambient), accent rationed to chorus/cold line, entrance/exit paired per section, style from archetype row (B4.1) | NO-SHIP if every word pops, text covers face, or caption voice belongs to another archetype/mode |
| Beat mismatch ("best does not match" = beat) | Beat guessed, audio start unanchored (~242ms error once), transition start on beat instead of centre | Number: re-measure finished file — cut/transition-centre offset <50ms per primary hit; action peak within 1 frame of marker (B2.2) | Measured beat grid, anchor start to phrase downbeat, centre transitions on beat, time-remap clip so internal action lands; if can't land, change clip | NO-SHIP if any primary hit offset ≥50ms, or only external cuts sync (≥half must be internal/lyric, B2.2) |
| Unplayable file | moov atom at end / no faststart; sent full render before small preview (B2 checklist) | Number: `taste_check.py` — moov present/faststart, duration, loudness -14 LUFS; file opens/plays start→end before send | Faststart encode; small playable preview first, verify, then full render; never send untested file | NO-SHIP absolute: unplayable, truncated, or untested file never leaves. No exceptions, no "try this one" |
| Template copy | Slot-fill preset shipped unchanged: same song shape, captions, clip order, final clip (CapCut batch) | Eye: could a viewer name the template? Check ≥1 deliberate change present; slot count matches clips, no stretched slots | Change ONE thing minimum — user-pack song, caption font/colour, final-clip surprise, clip order; preset is style only, never copied assets/music/fonts | NO-SHIP if preset recognisable unchanged, or slot stretched/shrunk breaking beat sync |
| Mixed modes (story voice vs pure edit) | Story-voice reel sent when pure edit asked ("I want edit not like that story"); elegant + phonk treatments blended | Eye: name mode in one word (phonk / elegant-lyrics / voice) — every element (song, captions, motion, grade) must belong to it (B4.4) | Confirm mode before render (§9 checkpoint); rebuild in correct mode, don't patch hybrid; archetype row owns caption/grade/motion | NO-SHIP if mode unnameable, voice over pure edit, or two caption/grade systems in one reel |

Pattern across all rows: assembled, not directed (core diagnosis).
Each failure = a skipped gate, not bad luck. Fix the gate, not just
the reel, and log the verdict (§9, B3.10).

### B5.2 SSS ship gate — ALL must pass, no partial credit
One fail = no-ship. Fix and re-check the whole gate, not only the fail.
- [ ] Playable: faststart/moov, plays start→end, loudnorm -14, phone-speaker pass
- [ ] Mode named (phonk/elegant/voice) + archetype row named; song, captions, grade, motion all from that mode/row (B4)
- [ ] Hook frame 1: best face, promise readable muted at 120px, ≤6 words or elegant-none; money shot saved for payoff (B2.9, B3.2)
- [ ] Beat: measured grid, primary-hit offset <50ms on finished file, ≥half internal/lyric sync, no lip flap (B2.1-B2.2)
- [ ] Motion: no static span >1s (taste_check), flow arrows no reversals, scale/angle changes every cut (B2.3)
- [ ] Variety: distinct-clip count justifies duration (B4.3), no near-duplicates, one look era (≤1 payoff change)
- [ ] Energy curve: build → dark/quiet beat → payoff → accelerating outro → loop/decay-hold per mode; effects motivated, velocity heroes ≤3 (B2.5)
- [ ] Text: real lyrics/dialogue only, onset-synced, ≤3 animation families, emphasis rationed, safe zone, never over eyes (B2.7)
- [ ] Voice (if any): human emotion/pauses, clear above ducked bed; phonk (if any): approved heavy track, drop felt on phone
- [ ] Colour: one world, palette named, clips normalised before look, accent reserved for hits (B2.8)
- [ ] Template (if any): ≥1 deliberate change, slots unstretched; cover + caption + ≤5 tags ready, upload only on user yes (B3.3-B3.5)
- [ ] Frame sheet + taste_check viewed by eye before send — numbers alone never ship a reel

### B5.3 "Bad edit" recovery protocol (user rejects)
1. Stop. Do not defend, do not re-send same file, do not batch-fix five
   things. Quote user's exact words into taste log (§9/B3.10) first.
2. Diagnose ONE cause: map their words to B5.1 row (e.g. "no energy" →
   static portrait or flat curve; "boring" → captions/transitions;
   "robotic" → voice). If ambiguous, ask ONE short either/or — never a
   questionnaire, never guess silently.
3. Change ONE variable only (that row's fix). Everything else frozen, so
   the next verdict teaches something (B3.8/B3.10 one-variable rule).
4. Re-render SMALL preview first: short window around the fixed moment
   (hook/drop/cold line), faststart, taste_check + frame sheet. Full
   re-render only after preview direction is right — or if fix is global
   (track/voice/lyrics), preview the worst 10s.
5. Compare before sending: old vs new side by side (frame sheet, offset
   ms, freeze spans) and state in one line what changed and the number/
   eye proof. Never claim "fixed" without that comparison.
6. Send preview, get verdict, then full render + full SSS gate (B5.2).
   If rejected again on same row, escalate fix depth (new clip/track/
   voice, shorter reel) — never repeat same tweak louder. Two rejections
   on one row = retire that choice permanently, log it.

## Taste Batch 6 — viral structure per style (2026-12-16 continuous integration)

Scope: structure, not effects. Synthesised in own words from the
VIRAL-100 catalogue (A transitions 1-34, B templates 35-67, C effects
68-100) and the CAPCUT-STYLES matrix. "Top" means the format families
that recur across those files, not a measured platform ranking — no
such public chart was found, so any reach multiplier for a format,
loop, or prompt stays folklore until our own log (B3.10) proves it.
B3 already owns generic retention/cover/caption rules; below is only
what changes *by style*. If a row conflicts with B5 ship gate, B5 wins.

### B6.1 Per-style structure map

Read each row as: promise in the first half-second → how tension is
paid → how it can restart → one honest conversation opener.
Cover/series/spam notes follow in B6.4-B6.6.

| Style family (VIRAL-100 refs) | First 0.5s | Arc that earns the watch | Loop / ending | Ethical comment prompt |
|---|---|---|---|---|
| Montagem phonk, fast-beat, shake-zoom (61, 62, 36) | Face already moving into camera or mid-impact; bass world obvious muted via dark grade + one charged word. No logo, no slow fade-in. | Short build, drop spends the second-best hit, middle trades angles every beat, best hit saved near the end, final burst faster than the opening. | Last impact pose/colour rhymes with frame 1; cut on a beat that could be beat 1. No end card. | Ask about a real choice in the edit: which of two shown forms/moments hit harder. Both options must actually appear. |
| Velocity, speed-lines, glitch/RGB (35, 56, 51) | Subject already travelling in one clear direction; viewer knows where the eye goes before any effect fires. | Race, brake on the hero action, snap out; glitch/speed-lines only mark power or contact, clean frames between so each burst reads as an event. | Exit direction matches entry direction of frame 1, or a brief rewind lands exactly on the opening pose. | Ask which single moment deserved the slow-down — invites rewatch opinions, not empty agreement. |
| Dark villain aura, slowed aura, attitude walk, black-gold luxury (55, 49) | Stillness with intent: controlled stare or walk already underway, one hot accent (eye/rim/gold) against a dark world. Menace, not murk — face readable. | Withhold, push in slowly, spend accent on bass hits, one reveal of full power, then return to control. Restraint is the escalation. | Final controlled stare matches opening stare; the loop implies he never lost control. | Ask what the character is holding back, or cold-vs-cruel reading of the same scene. No fake moral outrage bait. |
| Lyrics word-pop, karaoke, slow-smooth, lofi/aesthetic (37, 38, 63, 52) | Elegant face + colour world + first real lyric word arriving on its sung onset. No shout text fighting the song. | One chorus-shaped emotional arc; clip emotion tracks lyric meaning line by line; quietest clip before the strongest lyric, not random pretty shots. | Last lyric phrase resolves into the first phrase musically, or final gaze/colour matches the opening frame. Full-song versions accept a clean end instead of forcing a loop. | Ask which lyric line stayed with them — only if captions are the real, verified lyrics (B5). Never prompt about words we guessed. |
| Cold voice, motivational/story cliffhanger, text-hook/POV, shayari/quote (64, 65, 57, 58) | First half of the cold line or the written hook is already legible; the withheld half is the open question. Voice starts immediately, bed low. | One idea, escalating proof in pictures, deliberate pause before the coldest word/line 2, payoff line held. Story mode: hook → struggle → turn → unresolved beat. | Quote/shayari: line 2 reframes line 1, restart deepens it. Story: end on the question the next part genuinely answers; standalone value still delivered. | Ask viewers to complete the thought from their own experience, or pick between two readings of the line. Do not demand agreement with a fake-deep claim. |
| Transformation, outfit/form snap, countdown, flash reveal (43, 59, 44, 54) | Before-state is unmistakable in one glance (weak/base/covered), with the drop visibly coming. If before needs explaining, the format fails. | Slow or muted before, snap exactly on drop/lyric word into colour/speed, after-state gets the longest hold and the best clips. Countdown numbers must escalate, not just count. | After-state final pose cuts back to before-state same framing — the contrast itself restarts curiosity. | Ask before-or-after preference, or which form should get its own edit next — and actually make the winner if promised. |
| Ranking, versus, guess-reveal (39, 40, 41) | The question and the stakes are readable instantly: ranked what, who vs who, guess who. Contestants/options visible or clearly teased. | Weakest-to-strongest, equal weight per side in versus, thinking time protected in guess formats; #1/reveal/winner held longest. Suspense comes from order, not stalling. | Reveal frame can restart as the tease only if it does not spoil frame 1 for a fresh viewer; otherwise end clean on the answer. | Disagreement is the honest engine here: ask for their #1, their winner, or whether they guessed before the reveal. Publish our criteria in caption so debate is about taste, not confusion. |
| Manga panel, mono/B&W (50) | High-contrast close-up or impact frame that reads as print at thumbnail size; one accent colour survives the mono. | Panel-like beats: detail, reaction, impact, breathing hold; hard joins slightly ahead of the beat feel printed, colour returns only as payoff if used. | Final panel composition mirrors the opening panel; page-turn feel on restart. | Ask which panel/moment they would print as a poster. Original lettering only — never prompt around copied manga text/art we did not make. |
| Sad memories, couple, cinematic slow-zoom, best-moments (45, 46, 53, 60) | A specific emotional image, not generic scenery: smile that will be lost, two faces with a relationship readable, or a hero wide shot with story in it. | Chronology or emotional order (meet → warmth → loss/payoff); long holds are earned by expression change; strongest moment late, quietest beat before it. | Final empty/memory frame rhymes with the opening happy frame; loop turns nostalgia into the point. Cinematic may end on a held title line instead. | Ask for the moment that hurt/healed most, in their words. No trauma-mining, no asking for personal disclosures for engagement. |
| Photo dump, recap, birthday, mass festival (42, 48, 47, 66) | Clearest portrait or biggest celebration pose first; occasion readable without caption (age/date/festival energy). | Chronological or escalating set, every still pushed-in so nothing freezes, best/group moment last; date/place words sparse. | Last group/party frame matches opening portrait energy; recap can restart as a new cycle. Birthday/date content usually ends clean — occasion beats loop. | Ask which memory/photo they would keep, or a genuine wish for the person. No tag-begging, no "wish or bad luck" pressure. |

### B6.2 First 0.5s — the half-second contract

- Frame 1 is mid-action or mid-emotion, never a fade from black, a
  title card alone, or a clip warming up. Motion direction, face, and
  colour world must all be nameable from a frozen, muted screenshot.
- Promise type matches style: phonk/velocity promise impact, aura
  promises withheld power, lyrics promise a feeling in a real line,
  voice/text promise an unfinished thought, ranking/versus/guess
  promise an answer, transformation promises a contrast. A hook that
  promises another style's payoff is clickbait even if the edit is good.
- Text budget by energy: high-energy styles get a name plus one
  charged word; elegant/sad/quote styles get little or none; question
  formats spend their words on the question itself. If text needs a
  second read, it is not a half-second hook.
- Verify: freeze frame 1, shrink it, mute it. Stranger can say who,
  what feeling, and what is still unresolved. If not, change clip
  before touching effects.

### B6.3 Loop design — restart as a feature, not a trick

- Design the seam before rendering: pick opening and closing frames
  together (same pose, gaze, colour, text position, or matched motion
  direction), then build the middle. A loop bolted on afterwards
  almost never matches.
- Three honest loop types: pose rhyme (aura, transformation, manga),
  motion rhyme (velocity/phonk exit direction = entry direction),
  meaning rhyme (quote line 2 reframes line 1; sad final frame
  re-reads the opening smile). Pick one; stacking all three muddies it.
- Audio seam matters as much as picture: final beat should be able to
  be beat 1, lyric phrase should resolve or deliberately reopen, voice
  tail must not clip. Watch the exported file looped twice; a visible
  jump, grade shift, or caption pop at the seam means it is not a loop
  yet — call it a clean ending instead of claiming seamless.
- Never loop by withholding the promised answer (ranking #1, guess
  reveal, transformation after-state). Rewatch must come from pleasure
  or new meaning, not from being denied the payoff.

### B6.4 Comment prompts — ethical, specific, answerable

- One prompt per reel, placed where the viewer has just seen the
  evidence (end line or caption), asking about a choice, memory, or
  reading that the reel genuinely contains. Easy to answer in a few
  words, impossible to answer well without watching.
- Allowed engines: preference between shown options, personal #1,
  guessed-it-or-not, which line/moment stayed, what happens next in a
  real series. Each invites a different answer per viewer.
- Banned engines: like/follow/share/tag demands, comment-a-word
  funnels with no real payoff, fake controversy or rage bait, spoiling
  another creator's work, asking for personal pain stories, promising
  a part 2 / winner edit / reply we will not deliver, and repeating
  the identical prompt across every upload until it reads as a script.
- Close the loop ourselves: reply to early thoughtful answers, pin a
  genuinely useful one, and if a prompt promised a follow-up edit,
  log it as a commitment. A prompt we ignore teaches viewers to ignore
  the next one.

### B6.5 Series design — each part stands alone, together they compound

- Series only when the format has a renewable variable: new character
  in same ranking/versus frame, next form in transformation set, next
  lyric chapter, next story beat. If nothing changes but the clips,
  it is a repeat, not a series.
- Every part delivers its own payoff (answer, reveal, cold line,
  chorus) and opens exactly one new question. Recap for newcomers is
  one line or one frame, never a 10-second summary tax.
- Number honestly, keep the promised order, and do not label a reel
  Part 2 to borrow urgency for an unrelated edit. If a series stops,
  say so in the final part's caption instead of leaving a cliffhanger
  dangling forever.
- Cadence serves completion: finish a short arc (3-5 parts) before
  starting a second series in the same style, so the grid reads as
  sets a new viewer can binge in order.

### B6.6 Cover system per style

- One cover template per series/style: same type position, accent, and
  face scale; only character, part number, or question changes. The
  grid should read as a shelf of related covers at a glance (extends
  B3.3, does not replace its safe-zone rules).
- Face/emotion matches the style promise: impact or smirk for phonk,
  controlled stare for aura/cold voice, soft gaze for lyrics/romance,
  before/after split only when both states stay readable small,
  versus covers show both sides at equal size, ranking covers show
  the question not the #1 answer, guess covers tease without spoiling.
- Cover words do a different job from frame-1 words and caption line 1
  (B3.2): cover = shelf title, frame 1 = tension, caption = searchable
  description. Same words in all three places wastes two surfaces.
- Prefer a real frame from the reel. A cover promising a form, scene,
  or expression the reel never shows is a skip-rate loan we repay with
  distrust.

### B6.7 Avoid spam — structure-level traps

- Template spam: same song window, clip order, captions, and final
  clip as the reference/preset with only the character swapped.
  Change structure plus at least two of audio window, text, look, and
  order (CAPCUT-STYLES rule 6); if a viewer can name the template,
  rebuild (B5 template-copy row).
- Volume spam: near-identical variants uploaded back-to-back to farm
  the same hook. Test one variable per upload and log it (B3.8/B3.10);
  untested duplicates teach us nothing and train viewers to skip.
- Text spam: hashtag walls, keyword-stuffed captions, identical
  comment prompt + caption pasted across styles, cover/frame/caption
  repeating one phrase. Labels describe; they do not multiply reach.
- Effect spam: flash/shake/glitch on every beat, strobe builds,
  caption pop on every word in elegant mode. Effects spent everywhere
  signal template, not taste, and flash frequency stays
  photosensitivity-safe regardless of style.
- Promise spam: fake Part 2, withheld answers, countdowns to nothing,
  "wait for end" with no end payoff, birthday/recap urgency claims.
  One broken promise costs more than one quiet reel earns.
- Verify before posting: mode named, promise paid inside the reel,
  loop seam watched twice or clean ending admitted, one honest prompt,
  cover honest at grid size, and at least one deliberate structural
  difference from any reference. Then upload only on user yes.

### Reference DgQej4AsHeb @video.repos tech-tool reel (2026-12-16, style only)
- 28.9s screen-capture promo, 1,464 plays vs 317 followers (~4.6x),
  27 likes, 0 comments: discovery works, conversation does not.
- Formula: pain question hook (frame 1, viewer's exact frustration)
  -> tool name as answer in same breath -> "free open source" trust
  line -> exactly 3 benefits, one sentence each -> proof number
  (GitHub stars) -> series follow CTA ("new repo every day").
- Captions: ALL-CAPS chunks of 2-4 words stacked, synced to voice,
  readable muted; background is the real product/GitHub page, proof
  visible not claimed. Caption text: benefit line 1, repo link,
  3 feature lines, proof, question prompt, follow line, 3 hashtags.
- Apply to our tech reels: Hindi pain hook, tool name by second 3,
  show the tool working (our own screen/render), 3 benefits max,
  one proof number, daily-series follow promise. Question in caption
  alone got 0 comments — put the question on screen + pinned-style
  first line, or end with a choice (A or B), not open question.
- PySceneDetect itself: already on adopt-now list (GITHUB-HF-TOOLS);
  scene-cut detection for clip library splitting. No install without
  user approval.

### Reference DgSTt4MH665 @hexnadeem tech-skill reel (2026-12-16, style only)
- 18.0s screen-recorded GitHub walkthrough, 30,367 plays vs 11,177
  followers (~2.7x discovery), 41 likes, 4 comments: reach strong,
  like-rate weak (~0.1% of plays) — useful/save content, not
  emotional content. Judge tech reels by saves/shares, not likes.
- Formula: pain command hook frame 1 ("STOP getting broken,
  off-beat renders...") naming the exact failure -> solution in
  same breath (open-source skill, 7-stage pipeline, quality gates)
  -> compatibility line (works with Codex/Remotion/HyperFrames)
  -> "link in caption" close. No CTA beyond caption; caption does
  the work: what it is, 3 bullet standouts, save prompt, repo link,
  5 hashtags.
- Captions: ALL-CAPS 2-4 word chunks stacked centre, voice-synced,
  muted-readable over scrolling GitHub page (proof visible: stars,
  license, stage table, install command). Voice = plain informative
  English, no music bed needed.
- Apply to our tech reels: name the failure we fixed (off-beat cuts,
  robotic voice, broken renders) as hook, show our own gate/table
  as proof, 3 bullets max in caption, save prompt + link, keep
  under 20s. Hindi version: pain line in Hinglish, tool name by 3s.
- Tool itself (motion-video-skill, MIT): 7 gated stages
  reference->story->character->keyframes->clips->audio->edit,
  gate script blocks next stage until checks pass, final verify
  table (cuts/loudness/fps/beat sync) + human frame-strip review.
  Mirrors our taste gate; candidate to study/integrate only with
  user approval, no install yet.

### Reference DgDFKkfjmT0 @video.repos OpenReel reel (2026-12-16, style only)
- 29.3s screen-recorded GitHub scroll, 936 plays vs 318 followers
  (~2.9x discovery), 20 likes, 0 comments: same save/useful lane
  as other tech reels; open question in caption again got 0 comments.
- Formula: money-pain hook frame 1 ("paying monthly just to edit
  reels?") -> free answer by 3s (OpenReel, browser, no upload) ->
  3 feature benefits (multi-track/transitions/word subtitles,
  noise reduction + ducking, 4K no watermark) -> proof number
  (6K+ stars) -> daily-series follow CTA.
- Captions: ALL-CAPS 2-4 word chunks, voice-synced, muted-readable
  over scrolling repo page (features/license visible = proof).
- Apply: Hinglish money/pain hook, tool name by 3s, show our own
  editor/timeline as proof, max 3 benefits, one proof number,
  A/B choice on screen instead of open caption question.
- Tool itself: Augani/openreel-video, MIT, browser CapCut
  alternative (WebGPU/WebCodecs, multi-track, keyframes, karaoke
  subtitles, ducking, 4K export). Candidate manual timeline
  editor alongside our ffmpeg pipeline; see openreel-video skill.

### Reference Df-votpt2vg @tahasaqib_pathionai 5-skills listicle (2026-12-16, style only)
- 47s talking-head listicle, 58,962 plays vs 14,749 followers
  (~4x discovery), 1,319 likes, 1,270 comments: comment-keyword
  CTA is the engine (comments ~= likes), not likes/saves.
- Formula: frame-1 list hook + curiosity gap ("5 skills that turn
  Claude into a real video editor, number 3 is my favourite") ->
  1-line credibility ("save 10 hours a week") -> 5 numbered items,
  each name + repo + stars on screen, ONE benefit sentence each,
  favourite flagged at #3 to hold retention -> comment EDIT close.
- Layout: face bottom, GitHub/proof screen above, numbered badge
  01/05, 2-4 word caption chunks clear of face, muted-readable.
  Caption = one line only (comment keyword); all detail on screen.
- Apply to our tech reels: Hinglish "5 free tools jo Muse ko
  editor bana denge, number 3 mera favourite", our own screen as
  proof, stars as proof number, comment-keyword (EDIT/TOOLS) CTA
  + reply automation, 40-50s listicle vs <20s single-tool format.
- Tools named (verified 2026-12-16): kurbaitaev/ghost-editor
  MIT 1.4k stars (talking-head to reel, face-safe captions);
  kajisho5/ffmpeg-skill MIT 17.1k (42 ffmpeg tools, probe-edit-
  verify, mirrors taste gate); Higgsfield editorial-motion-
  graphics (paid/API, not authorized); AgriciDaniel/claude-shorts
  MIT 857 (long-to-short, 5-dimension segment scoring, Remotion
  captions); OpenMontageInc/OpenMontage AGPL-3.0 88.9k
  (reference-reel breakdown to new video, structure only).
  Candidates to integrate on user yes; nothing installed yet.

### Reference Df3wiXJB9SU @aiguruji97 model-demo (2026-12-16, style only)
- 39.7s Hindi-voice model promo, 14,313 plays vs 1,884 followers
  (~7.6x discovery), 281 likes (~2% of plays), 12 comments:
  discovery strong, engagement thin - no comment CTA, empty caption.
- Formula: DEMO FIRST (hear actual output frame 1, pain in Hindi
  "text ko insano jaisi awaz") -> model name -> "not just X" twist
  (also clones from one clip) -> actual-output proof slide labelled
  not-a-mockup -> one number per slide (800M/100M active, ~1GB,
  #1 open ranking vs known names) -> controls list (accent/age/
  emotion/style) -> runs-on (GPU/Apple/CPU) -> open-source close.
- Visual: dark minimalist slides, orange waveform motif, eyebrow
  label + huge claim + proof graphic, one idea per slide, no face,
  muted-readable. Hindi voice, no music bed needed.
- Apply: our tech/model reels demo the real output first (real
  voice, real render) before naming tool; label actual output;
  one proof number per slide; ranking vs names viewer knows;
  Hinglish pain hook; ADD comment-keyword CTA + filled caption
  (this reel's missing piece). 35-45s model-demo format.
- Tool itself: Zyphra ZONOS3-Mini, weights Apache 2.0 / code MIT
  (github.com/Zyphra/ZONOS3-Mini, HF Zyphra/ZONOS3-Mini), 800M
  total / 100M active MoE, 43 languages incl Hindi, zero-shot
  voice cloning + emotion/accent/age/style controls, CPU/GPU/
  browser runtimes. Directly relevant to robotic-voice complaint:
  candidate human Hindi/Ayanokoji-style voice (original designed
  voice, never clone a real person without consent). Not installed
  yet - weights/runtime are a large download, needs user yes.

### Reference DgNw9-ixid- @whyysanskar Orion gaze model (2026-12-16, style only)
- 27s talking-head tech promo, 3,690 plays vs 6,198 followers
  (~0.6x, no discovery breakout), 34 likes, 5 comments: format is
  clean but caption was only emojis - no benefit line/link/hashtags,
  comment-keyword CTA alone did not convert at this size.
- Formula: impossible capability hook frame 1 (AI predicts where
  people look on screen) + model name same breath -> trained-on-
  real-eye-tracking trust line -> exactly 2 proof numbers (2x UX
  bugs, -31% latency, creator claims - attribute, never state as
  our fact) -> audience pivot (designers/marketers) -> 3 uses
  (visual hierarchy, overlooked elements, pre-launch usability)
  -> comment ORION DM close + logo/URL end card.
- Layout: face bottom half holding mic, proof graphic top half
  whole reel (gaze heatmap over real website, code/prompt shots),
  2-5 word caption chunks voice-synced, muted-readable.
- Apply to our reels: gaze/attention angle for hook testing -
  predict first-3s look on cover/hook frame, is hook text the
  hottest spot, what gets overlooked; Hinglish pain hook
  (log reel par dekhte kahan hain, AI pehle bata dega), show
  heatmap proof, 2 numbers max, comment-keyword CTA PLUS filled
  caption (benefit, link, 3 uses, max 5 hashtags).
- Tool itself: Orion by Paradigm Machines, verified 2026-12-16
  docs.paradigmmachines.ai - gaze API/MCP predict_gaze, models
  gaze-hr/base/live, screenshot/video/live input, API key
  required (paid/API, not authorized, nothing integrated).
  Open-source companions exist (orion-gaze-live MIT macOS,
  orion-posthog skills) but still need Orion API key.


## Taste Batch 7 — sound-design taste (2026-12-16 continuous integration)

Scope: judgment only — when a sound earns its place, how many, and
where. Recipes/levels/placement math stay in `SFX.md` (§8 ladder
−13/−20/−26…−32 dB, triad, peak offsets); sync hierarchy stays B2.2,
layers/silence/frequency jobs stay B2.10. This batch adds budgets,
the transition-vs-action choice, dip variants, hero alignment,
ducking taste, lyric restraint, loop audio, and the loudness gate.
All counts below are starting budgets, not laws — break one only for
a named moment, and log it if the user verdict proves it.

Sources (paraphrased, style only; no sounds/assets copied):
whoosh/impact/riser placement + not-every-cut
https://zellahq.com/blog/sound-design-at-cuts-whoosh-impact-riser/ ·
whoosh peak-on-cut, fatigue by 3rd repeat, HP/notch
https://stradal-audio.com/en/tutorials/sound-design/how-to-make-a-whoosh/ ·
https://nfxprod.dev/blog/cinematic-whoosh-sound-effects-transitions ·
transition spine/automation https://sonusgearflow.com/musicproduction/transitions-design-for-motion-graphics ·
CapCut SFX/ducking practice https://www.scientificdev.net/courses/capcut-from-basics-to-professional/music-sfx-and-ducking/ ·
https://youtubesfx.com/guides/how-to-add-sound-effects-in-capcut/ ·
pre-drop silence/contrast https://www.pointblankmusicschool.com/blog/how-to-make-your-drops-hit-harder-tips-for-edm-producers/ ·
https://www.virzyguns.com/blog/how-silence-becomes-a-production-weapon ·
voice ducking levels https://voicefinder.io/en/blog/audio-ducking ·
https://zellahq.com/blog/music-ducking-explained/ ·
loop seam/tail https://beatsync-psi.vercel.app/guides/loop-music-seamlessly ·
https://www.colabloop.com/guides/how-to-make-seamless-loops ·
loudness https://www.splycerai.com/guides/audio-loudness-lufs ·
https://marxx.ai/guides/how-to-normalize-audio-for-instagram ·
local: `SFX.md`, `CAPCUT-AUDIO.md` §7–8, `GITHUB-HF-TOOLS.md` B6-12.

### Official vs folklore — sound edition
- MEASURED/STANDARD: LUFS/true-peak are defined meters (BS.1770 /
  EBU R128 family); `ebur128=peak=true` reports integrated I, LRA,
  true peak. WCAG 1.4.7 asks background ≥20 dB below speech
  (accessibility guidance, via ducking sources) — a floor for
  intelligibility thinking, not a reel mixing law.
- FOLKLORE / creator lore (hypotheses, test on our reels): "−14 LUFS
  is Instagram's target" (Meta publishes no Reels loudness target;
  −14 is a streaming convention editors reuse), any exact AGC/
  normalizer behaviour claimed for Reels, CapCut volume-% recipes
  (whoosh 30–50% etc. — % of what varies by clip), "SFX every 3s
  keeps retention", exact whoosh counts. Our phone-speaker pass +
  user verdicts outrank all of it.
- Verify: never quote −14 or a count to the user as a platform rule;
  report it as our delivery preset and show the measured numbers.

### B7.1 SFX budget per 15s — help vs spam
Count audible SFX events (a triad on one hit = 1 event, B2.10).
Starting budgets per 15s; scale by phrase, not by multiplying blindly
(a 60s elegant reel does not get 4× the sparkle).

| Mode / presets | Whoosh | Impact/sub | Riser/downlifter | Detail (sparkle/shutter/tick/glitch) | Total events |
|---|---|---|---|---|---|
| Pure-edit Montagem (`montagem-phonk`, `capcut-beat-sync-shake`, `fast-beat`) | 2–4 | 1–2 (drop + maybe final) | 0–1 riser into main drop; 0–1 downlifter out | 0–2 | ~4–7 |
| Velocity/glitch (`capcut-velocity-ramp`, `capcut-glitch-rgb`, `capcut-speed-lines-anime`) | 2–3, only on ramp heroes | 1 | 0–1 | 1–2 glitch max | ~4–6 |
| Dark/flash hero (`capcut-dark-villain-aura`, `capcut-slowed-aura`, `capcut-flash-glow-reveal`, `capcut-attitude-slow-walk`) | 0–1, soft/deep | 1–2 bass hits, spaced | 0–1 | 0–1 | ~2–4 |
| Lyrics elegant (`slow-smooth-lyrics`, `capcut-aesthetic-lofi`, `capcut-cinematic-slow-zoom`) | 0–1 soft, phrase change only | 0 | 0 (noise swell −28 dB into chorus at most, SFX.md) | 1–2 sparkle/shutter total per chorus | ~1–3 |
| Lyrics pop/karaoke (`lyrics-pop`, `capcut-karaoke-highlight`) | 1–2 | 0–1 on chorus hit only | 0–1 | 0–1, never per word | ~2–4 |
| Voice cold (`voice-cold-monologue`, `voice-motivational`, `quote-portrait`) | 0–2, text/action only | 0–1 under final word only | 0 under speech | 0–2 ticks/shutter on stamps | ~1–4, none over onsets |

- Spam test (any mode): mute the SFX bus. If nothing feels lost,
  they were decoration — delete half. If the drop/cold line feels
  naked, the remaining ones are earning. Second test: can you name
  each event's visual cause in 3 words? Unnameable = delete (§4).
- Same-sound fatigue: the identical whoosh is noticeable by ~3rd
  use (sources above). Vary pitch/length/direction within one family
  (reverse for zoom-out, SFX.md) or spend fewer. A family, not a
  sample pack shuffle (§3 consistency).
- Density follows the energy curve (§2): build sparse, drop gets
  the one full triad, outro thins. Even spacing = metronome spam.
- Verify: SFX list counted against budget before render; every
  event has timestamp + cause + level rung; mute-bus test done.

### B7.2 SFX on transition vs on action — pick the owner
Every hero moment has two candidate owners: the join (cut/whip/
zoom) or the deed inside the shot (sword stop, eye flare, foot
plant, head snap — internal sync, B2.2). Sound ONE owner per moment.
- Sound the TRANSITION when the camera/edit is the motion: whip,
  velocity snap, zoom punch, mask wipe, text stamp arrival.
  Whoosh peak on the cut/transition centre, shape follows the move
  (approach longer than departure; direction = screen direction,
  pan/flip to match B2.3). Plain hard cuts between beats get NO
  whoosh — the beat is already the sound.
- Sound the ACTION when the character is the motion: impact
  transient on the action-peak frame even if it sits mid-shot,
  no whoosh on the surrounding cuts. This is the SSS choice;
  transition-sounding everything is the CapCut-template tell.
- Never both at full level on the same frame (whoosh peak +
  impact + flash + shake = mush, B5 generic-transitions row).
  If both truly coincide (whip INTO impact pose), whoosh leads
  and melts into the impact tail at transition level, impact
  owns the frame at drop level — one peak, not two.
- Text: tick/pop only when text arrival IS the event (stamp,
  evidence, countdown). Lyric/voice captions arriving on vocal
  onset get no tick — the voice is the arrival (B7.6).
- Verify: per primary marker, owner named (transition/action/
  none); ≥half of sounded primaries are action-owned in phonk/
  aura modes; no frame carries two SFX peaks.

### B7.3 Silence / dip before the drop — three sizes, choose one
Extends B2.10 (0.3–0.5s full cut, once). Impact is contrast: the
drop hits by how much smaller the moment before it is (sources).
Pick the smallest dip that works; bigger is not better.
- MICRO-DIP (default, repeatable): music −4 to −8 dB and/or bass
  removed (high-pass/muffle) for the last ~0.5–1 beat before a
  secondary hit. Keeps pulse, clears masking/compressor, no
  drama spent. Use before phrase hits, flash heroes, chorus 2.
- FULL SILENCE (once per reel, biggest reveal/cold line only):
  music + SFX cut 0.3–0.5s (≈1 beat at phonk tempos), tails
  included — a reverb/bass tail bleeding through ruins it.
  Picture holds or darkens through the gap (§2 dark beat);
  do not fill it with a riser (silence OR riser, not both).
- BASS-ONLY DIP (elegant/aura): low end falls away, vocal/pad
  stays; return of bass = the hit. For `capcut-dark-villain-aura`
  / slowed aura where full silence would break the spell, and
  lyric chorus entries where the sung word must not be cut.
- Anti-patterns: dip before every drop (becomes the tic B2.10
  warns of), dip so long the beat is lost (>~1 beat without a
  visual pulse), riser + silence + flash stacked, dip under a
  lyric onset so the word lands in a hole.
- Verify: dip type + duration written per drop; exactly ≤1 full
  silence; waveform shows the gap actually empty (tails cut);
  looped listen — drop feels bigger with dip than without, else
  remove it.

### B7.4 Bass-hit alignment with dark/flash heroes
Dark beat → flash/eye-flare/aura reveal is our hero shape
(B6.1 aura/flash rows). Sound must land with the light, not near it.
- One bass owner: track's own drop OR synthesized impact/bass
  tail (SFX.md §2/§10), never both full — pick, then season at
  −20 dB if layering. Two subs = mud + true-peak trouble (B7.8).
- Alignment: impact transient exactly on first full-bright frame
  (flash peak / eye fully open / aura ignites), not on the dark
  frame before it and not a frame late. Precede with B7.3 dip so
  the hit has contrast; a soft/deep whoosh may lead INTO it
  (peak melts into impact, B7.2), nothing competes after.
- Dark hero (no flash): hit on the accent igniting (eye/rim/
  gold, B4) or on the first step of the walk; slower attack
  acceptable (bass tail alone, −16 dB), click layer quieter —
  menace is weight, not crack. Flash hero: click/transient
  present so phone hears it (B2.10), tail short so next beat
  stays clean.
- Spacing: bass hits need recovery — starting budget ≥2s apart,
  max 2 per 15s (B7.1); back-to-back sub hits read as one long
  rumble and flatten the curve. Shake (≤0.2, §4) only on the
  same frame as the hit, decaying with the tail.
- Verify: frame-step hero — transient frame = bright/accent
  frame; mono fold-down still hits; phone speaker feels click/
  body with sub inaudible; no second sub at full level.

### B7.5 Voice-mode ducking taste (cold voice on top, always)
Two numbers people confuse (sources): DUCK DEPTH (how far music
dips when voice starts) vs LEVEL UNDER VOICE (where music ends
up relative to voice). Taste is set by the second; the first is
just arithmetic. Our SFX.md sidechain (3–6 dB dip) assumes the
bed already sits low — if the bed starts loud, 3–6 dB is not
enough and "ducked" still buries words.
- Starting target: music ~12–18 dB below voice while speaking
  (denser/brighter bed → deeper end; sparse dark drone → shallower
  end is fine and keeps cold mood). Below ~10 dB gap words fight;
  beyond ~20 dB bed vanishes and gaps feel broken — unless the
  silence is the deliberate B7.3 moment before the cold line.
- Shape: dip starts just before first syllable (look-ahead /
  keyframe ~100–200ms early, or fast sidechain attack), bridges
  pauses <~1s (stay ducked through breaths — pumping between
  phrases is the amateur tell, CAPCUT-AUDIO §8), releases
  ~400–800ms after line end so music breathes back, not snaps.
  Swell in real gaps (intro, pause before punchline, outro) is
  where the bed earns its place — flat-low whole reel = dead.
- Carve before crushing: gentle 2–4 dB cut ~1–4 kHz on music
  under voice + voice high-pass 80–100 Hz (B2.10) buys clarity
  without deeper ducking. Sung/lyric bed under spoken voice:
  prefer instrumental/drone; ducking a vocal track pumps and
  two voices always fight — change bed, don't duck harder.
- SFX in voice mode sit between bed and voice, short, and never
  over onsets (SFX.md ≥80–120ms clear). Cold line itself gets
  the quietest bed of the reel + optional B7.3 silence before
  it; final word may take one soft impact under it, never on it.
- Verify: measure/report voice-vs-bed gap in 2–3 speech windows
  (before loudnorm, B6-12); phone speaker at low volume, every
  word effortless; no audible pumping on breaths; bed swell in
  gaps present but not seesawing.

### B7.6 Lyric-mode restraint — the song is already sound-designed
A supplied song already has risers, drops, fills, breaths. Added
SFX compete with a finished mix; default answer is none.
- Elegant (`slow-smooth-lyrics`, lofi, cinematic): 1–3 soft
  details per chorus max (B7.1), placed BETWEEN phrases or
  ≥100ms after a word onset (sparkle on smile/eye contact,
  shutter on freeze), −26 dB or quieter. No impact, no riser
  over the track's own build, no whoosh on lyric cuts — dissolve/
  match cuts are silent by design (B2.6). Vinyl bed only if the
  world is lofi, inaudible-as-hiss (SFX.md §8).
- Pop/karaoke (`lyrics-pop`): chorus hit may take ONE impact if
  the track's hit is weak on phone; ticks never per word/line
  (caption pop is visual rhythm, adding audio pop doubles it
  into spam). Whoosh only on a real camera move between phrases.
- Never mask the first consonant of a sung word, never SFX over
  the emotional peak lyric (that word IS the money shot, B4),
  never add a drop the song didn't write. If a moment feels
  empty, fix clip/lyric sync (B2.2) before adding sound.
- Full-song elegant reels: restraint scales — details at chorus
  peaks only, verses clean; judge on sends/saves (B3.1), not on
  SFX density. Loop/ending per B7.7/B2.9 decay-hold.
- Verify: SFX list vs lyric sheet — zero events on onsets/peak
  word; mute-bus test: song alone still feels complete (added
  sounds are seasoning, removing them breaks nothing structural).

### B7.7 Loop-point audio — seam is a sound decision
Extends B2.9/B6.3 (picture rhyme). Audio seam fails three ways:
click, rhythm hiccup, chopped tail (sources). Design with picture.
- Cut downbeat→downbeat, whole bars/phrases: final beat must be
  able to be beat 1 (same tempo, same bass note family, lyric
  phrase resolved or deliberately reopened). Mid-phrase/mid-word
  loop = clean ending instead, admit it (B6.3).
- Tail wrap: reverb/bass/riser tail from the end should ring
  OVER the start as it would live — fold the ~0.3–0.5s after
  the loop point onto the head at decaying level, or choose a
  loop point where the tail naturally decays inside the reel.
  Chopped tail = audible "dry restart" every loop.
- No fade-out/in at the seam (that signals swipe, B2.9), no
  1.5s musical fade on a loop reel — §8 fade belongs to clean
  endings/full-song. Micro-crossfade 5–20ms only to kill a
  click at the join, inaudible as a fade.
- SFX at seam: no riser/impact straddling the join unless it
  is the designed beat-1 hit; a whoosh tail crossing the seam
  must be tail-wrapped like music. Voice loop: last word tail
  complete, first word onset not clipped, breath pattern
  plausible on repeat.
- Verify: exported file looped ×3 back-to-back, eyes closed —
  no click, hiccup, dry restart, or level jump; then ×3 muted
  for picture rhyme (B6.3). Either fails = not a loop yet.

### B7.8 Loudness targets + ebur128 true-peak gate (B6-12 integrated)
Delivery preset (our choice, folklore-flagged above — not a
platform law): integrated ≈−14 LUFS, true peak ≤−1 dBTP
(−1.5 dBTP starting ceiling for bass-heavy Montagem, where AAC
re-encode overshoot bites hardest), LRA reported, not forced.
- Gate, every reel, on the FINISHED file (post-AAC encode if
  possible): `ffmpeg -i reel.mp4 -af ebur128=peak=true -f null -`
  → record I / LRA / true peak in the report. Sample peak
  (volumedetect) is NOT true peak; phonk drop + AAC can clip
  inter-sample while sample peak looks safe (B6-12).
- Fix order: mix balance first (B7.5 gap, SFX ladder), limiter
  ceiling second (`alimiter=limit=0.89` ≈ −1 dBFS, SFX.md),
  loudness last via two-pass `loudnorm` linear gain to preset
  (pin `-ar 48000`; check `normalization_type` didn't silently
  fall back to dynamic — B6-12 traps). Never loudnorm a voice
  reel before measuring voice/bed gap; normalise the sum only.
- Taste limits: chasing exactly −14.0 by crushing dynamics is
  failure — if LRA collapses / drop stops hitting / voice pumps
  to hit the number, ship −15…−13 with dynamics intact and say
  so. Quiet elegant reel slightly under preset beats a flattened
  loud one; distorted/clipping true peak never ships (B5 gate).
  Broadcast −23 LUFS defaults in tools are wrong for reels —
  always pass explicit targets.
- Verify: I within ~±1 LU of preset (or deviation justified),
  TP ≤ ceiling on finished file, LRA sane for mode (phonk
  tighter, elegant/voice wider), phone-speaker pass after
  normalisation (loudness numbers never replace ears, B5.2).

### B7 pre-render sound checklist (add to taste checkpoint §9)
- [ ] Mode/preset named; SFX count vs B7.1 budget per 15s, causes named
- [ ] Owner per primary marker (transition/action/none); no double peaks
- [ ] Dip chosen per drop (micro/full-once/bass-only); tails cut in gap
- [ ] Bass owner single; transient on bright/accent frame; hits spaced
- [ ] Voice: level-under-voice target + bridge/release shape; carve set
- [ ] Lyrics: zero SFX on onsets/peak word; song-complete mute-bus test
- [ ] Loop: downbeat seam + tail wrap, no seam fade; or clean ending admitted
- [ ] Loudness plan: −14 LUFS preset / TP ceiling, ebur128 gate on finished file
- [ ] Phone-speaker pass planned (sub inaudible, words clear, hits felt)

## Taste Batch 8 — energy-curve / section pacing (2026-12-16 continuous integration)

Scope: how fast, how bright, how much text, and where the heroes go
*per song section*. §2 says energy is a curve; B2.1/B2.2 own sync
points and subdivision, B2.5 velocity heroes, B3.1 length, B6.1
per-style arcs, B7 SFX/dip/loop-audio. This batch is the section
budget table those rules lacked. Every number is a starting budget
to argue with by ear, not a law — break one for a named moment and
log the verdict (B3.10) if it proves out.

Sources (paraphrased, style only; no assets/music copied):
section→shot-length in bars https://www.muvora.ai/guides/how-to-edit-a-music-video-to-the-beat ·
https://www.skyroketproductions.com/articles/cut-music-video-edit-lands-on-beat ·
https://www.hanna-eng.com/guides/monter-un-clip-musical/ ·
section map in bars https://dreamini.ai/visuals-to-music/?query-2-page=6 ·
ASL per section https://googleflowai.com/tutorial-music-video-pacing-plan ·
CapCut section cutting https://knowledge-arrow.com/capcut-beat-sync-edit-to-music/ ·
velocity build/drop/run shape https://vidova.ai/blog/how-to-make-a-velocity-edit ·
kinetic lyric size by section https://www.videotto.com/blog/how-to-make-a-kinetic-lyric-video ·
https://kinetix.video/blog-kinetic-typography-lyric-video ·
pacing folklore audit https://libi.nagellabs.com/blog/cut-every-1-4-seconds-pacing-science-folklore ·
https://creatorlanehq.com/blog/pattern-interrupts-when-they-backfire-2026
Local: `templates/presets/*.json`, `templates/render_template.py`
(beats_pattern semantics), B2–B7 above.

### Official vs folklore — pacing edition
- MEASURED (arithmetic only): one beat = 60/BPM s; a 4/4 bar =
  4 beats; beats in a reel = duration × BPM / 60. Section starts
  land on downbeats/phrase boundaries in most produced songs —
  verify on the actual waveform, never assume bar 1 = second 0.
- FOLKLORE / blog lore (hypotheses): every beats-per-clip range
  below (full-length music-video guides quote 2–4 *bars*/shot in
  verses, ~1 bar chorus, ½–1 bar drop; reels compress that to
  beats, which is our adaptation, not their claim), "cut/change
  every 1.4–3s", "pattern interrupt every 3–5s", any retention
  % attached to a cut rate. Sources themselves flag these as
  symptoms/correlations, and constant interrupts habituate.
  Our energy scores (1–10) are an internal planning scale
  invented here — useful for comparing sections of one reel,
  meaningless across reels. User verdicts outrank all of it.

### B8.1 Map the song first, in beats — then spend
- Before clips: write the section map of the *chosen window*
  (B2.1), in beats from window start, e.g.
  `intro 0–4 · build 4–12 · DROP 12 · chorus 12–28 · bridge
  28–36 · outro 36–44`. A reel window usually starts mid-song:
  "intro" here means the reel's opening section, whatever the
  song calls it. If the window has no section change at all
  (one flat loop of track), pacing must be manufactured by clip
  energy/grade/caption ramps below — or pick a better window.
- Engine honesty: `render_template.py` cycles ONE beats_pattern
  and ONE grade/overlay for the whole reel; there is no
  per-section pattern or grade ramp in the engine today. Three
  honest ways to get section pacing anyway, in preference order:
  (1) one long custom `--beats-pattern` encoding the whole arc
  (≤128 slots, entries 0.5–16 in 0.5 steps) whose sum ≈ total
  beats, so it never visibly cycles; (2) align the preset
  cycle's phase to the song by choosing the window start, so
  its long slot falls on the build/dark beat and its 1-beat
  burst falls on the drop/chorus; (3) clip order + hero
  placement + dark/flash heroes simulate the ramp over a uniform
  pattern. Claiming a section ramp the render doesn't have =
  B5 template-copy failure. A true per-section grade/overlay
  ramp is an engine change — flag it, don't fake it in reports.
- Phase check is mandatory with cyclic presets: `montagem-phonk`
  4,2,2,1,1,2 sums to 12 beats (3 bars at 4/4). If the drop
  lands on the 4, the money shot gets a long dark hold (good
  for a velocity hero, B2.5) but the 1,1 burst then falls 6
  beats later, mid-chorus — fine only if planned. If the drop
  lands mid-2, nothing marks it. Compute drop-beat mod cycle
  length before rendering; shift the window by whole beats
  (keeping the downbeat anchor) until phase matches intent.

### B8.2 Section table — cut rate, energy, job
Starting ranges, beats per clip (bpc). Chorus ASL ≈ half the
build ASL is the one ratio to protect; absolute values flex
with BPM (at 160+ BPM count in 2-beat units, i.e. half-time
feel; at ≤90 BPM a 1-beat slot is ≥0.67s and reads calm).

| Section | Energy 1–10 | Beats/clip start | Pattern fragments | Job |
|---|---|---|---|---|
| Intro / hook | 4–6 (tease, not peak) | 2–4 phonk/voice; 4–8 elegant/villain | `4` or `2,2` | Promise + face (B6.2); second-best material, money shot withheld |
| Build / verse / pre-chorus | 5→7 rising | 4→2 shortening | `4,2,2` then `2,2,1,1` | Escalate by shortening slots AND tightening scale; last ½–1 beat = dip/dark (B7.3) |
| Drop (the instant) | 10 | HOLD 2–4 on the hero, then burst | `4(hero),1,1,1,1` or `2(hero),1,1,2` | Impact needs dwell: fastest cutting *at* the drop buries it; hold the reveal, spam after |
| Chorus | 8–9 sustained | 1–2, grouped not metronome | `1,1,2,1,1,2` / `2,1,1,2` | Peak *sustained*, one notch under drop so drop stays special; internal sync carries (B2.2) |
| Bridge / breakdown | 3–5 | 4–8 | `4,4` / `8` with motion inside | Texture change: new scale, palette shift, mask/text hero lives here; rest before final chorus |
| Outro — loop | 6→ match intro | accelerate then rhyme-hold | `2,1,1,2(loop frame)` | Final burst, last slot rhymes frame 1 (B8.6) |
| Outro — clean/full-song | 6→2 falling | lengthen | `2,4,8` | Decay-hold, no loop claim (B2.9/B7.7) |

- Verse in a 60s/full-song reel = build row at the low end
  (4–8 bpc elegant, lyric phrase boundaries override beats);
  second chorus starts +1 energy vs first (one extra 1-beat
  group, brighter grade step, or the saved hero) — identical
  choruses read as a loop of the edit, not escalation.
- Verify: section map written with beat ranges; each section's
  mean bpc computed from the pattern (not eyeballed); chorus
  mean ≤ ~0.6× build mean; drop slot is a hold, not a 1.

### B8.3 Hero placement budget per section
Hero = velocity/shake/flash/freeze/glitch/dark/mask moment
(B2.5/B2.6/B7.1 budgets still cap totals). This batch only
allocates them. Share of total hero *value*, any length:
intro ≤15% (one teaser accent max, never the money shot) ·
build 0% (dark/dip only — a hero in the build taxes the drop) ·
drop 40–50% (the one main hero, on the held slot) · chorus
20–25% (one secondary, mid-chorus, ≥8 beats from drop hero) ·
bridge ≤15% (texture hero: mask/text-behind/colour reveal) ·
outro/final 15–20% (loop-rhyme hero or final-word hit).
Counts that fall out: 15s = 2 heroes (drop + final), 30s = 3
(+ chorus), 60s = 4–5 (+ bridge, + final chorus), spaced
≥8 beats apart (matches preset min_gap_beats defaults).
- Preset reality: `montagem-phonk` allows shake×3 + velocity×2
  + freeze×2 + glitch×2 — that is a ceiling across types, not a
  shopping list; spending all 9 in 15s is the spam B5 rejects.
  Pick the 2–3 the section map calls for (hero counts live in
  the preset JSON — trim via a `--preset-file` copy; freeze
  placement can be pinned with `--freeze-slots`), place by
  ordered clips so they land in their sections, and check the
  dry-run/report slot list — auto-placement by longest slot
  can drop a hero in the build.
- Verify: hero list with section + beat each; none in build;
  drop hero is the strongest; gaps ≥8 beats; total within
  B2.5/B7.1 caps for the mode.

### B8.4 Grade / overlay intensity ramp
Relative to the preset's own grade as 100% (e.g. villain glow
overlay 0.6, montagem contrast 1.16/sat 1.25, elegant
`slow-smooth-lyrics` sat 1.14 warm). Starting ramp of *visual*
intensity (saturation/contrast/brightness/overlay together —
move them as one dial, not independently):
intro 65–75% · build 75→90% · pre-drop dip 50–60% (dark beat,
§2) · drop 100% (+accent colour appears, B2.8) · chorus
90–95% · bridge 65–75% with a temperature/hue *shift* (change,
not just dimmer) · loop outro returns to intro value ±5% ·
clean outro 70% and falling.
- Since the engine grade is fixed (B8.1), simulate the ramp
  with clip choice: darker/muted clips early, brightest/most
  saturated at drop, accent-colour clip only at/after drop;
  dark heroes (villain `dark` 0.5–0.6 strength) for the dip;
  overlay-heavy presets (glow/lightleak/grain) chosen when the
  whole reel sits high on the ramp, never as a build-up crutch.
  Order clips deliberately (`--clips-ordered`) — a shuffled
  pick flattens the ramp no matter what the pattern does.
- One dial, one direction per section; grade flickering
  clip-to-clip inside a chorus reads as unnormalised sources
  (B2.8), not energy. Steps happen ON section boundaries.
- Verify: frame sheet squint test per section — intro visibly
  quieter than chorus, dip frame darkest, drop frame brightest/
  most accent, bridge hue-shifted; loop pair matched (B8.6).

### B8.5 Caption density per section
Density = share of section time with text on screen + words
per appearance. Lyrics/voice modes cannot drop words (B5:
real lyrics, full text when asked) — there, ramp *size, accent
and motion*, not word count. Starting budgets:
- Phonk/pure-edit: intro 1 hook stamp (≤6 words, B3.2) ·
  build 0–1 short stamp · drop 0 (picture is the event; text
  on the hero frame steals it) or 1 charged word *after* the
  hold · chorus 1 stamp per 2 bars max, on phrase starts ·
  bridge 0–1 · outro ending word only if it rhymes the hook.
  Text-on-screen ≤ ~30% of runtime.
- Lyrics elegant: density follows the vocal (often 70–90%
  on-screen in chorus, gaps in intro/bridge are the song's);
  ramp = verse small/soft → chorus +20–40% size or accent
  word + thin rule appears → bridge back to verse size.
  Never chorus-size text in verse 1 (B2.7 emphasis rationing).
- Voice cold: density follows speech; stamps only on the
  cold line's key words (≤1 per sentence, B7.5); build/setup
  lines plain word-pop, final line gets the accent + hold.
  Silence before the cold line = zero text too (B7.3).
- Verify: text timeline vs section map; drop hero frame
  text-free (phonk) or peak-word-only (lyrics); chorus text
  visibly bigger/accented than verse; no section exceeds its
  stamp budget; readability gates B2.7 unchanged.

### B8.6 Hold long vs 1-beat spam — the decision
Hold long (4–8 beats, motion inside the clip, §5) when the
*inside* of the shot is the event: expression change, eye
flare igniting, aura/walk, lyric meaning landing, cold line,
transformation reveal, bridge texture. A hold with no internal
change is a freeze, not a hold — cut it or shorten the reel
(B4.3). 1-beat spam when the *beat itself* is the event and
each clip reads in one glance: clear silhouette/face, scale or
angle change every cut (B2.3), motion direction consistent.
- Spam limits (starting): ≤8 consecutive 1-beat slots
  (≈2 bars), then a 2–4 beat reset hold or scale jump;
  half-beat slots only as a ≤4-slot burst in the final bar
  before a hold/section change (preset `capcut-beat-sync-shake`
  0.5,0.5 catch-up is the shape, not a default pace).
  Elegant/villain/voice modes: 1-beat slots are the exception
  (≤2 in a row, chorus/final only) — their energy is withheld
  motion, and spam spends it (B4/B6 aura rows).
- Fatigue test: mute and watch the chorus twice. If second
  watch can't name what changed shot-to-shot, it's spam —
  insert holds / widen scale contrast. If a hold makes you
  reach for the phone, it has no internal event — shorten.
- Verify: longest 1-beat run counted; every ≥4-beat hold
  names its internal event; half-beats ≤4 and placed;
  mode exception respected.

### B8.7 Loop energy match (extends B2.9/B6.3/B7.7)
A loop fails on energy before it fails on pixels: outro at 9
restarting into intro at 4 feels like a drop *backwards* and
reads as an ending. Starting match tolerances, last ~2s vs
first ~2s: energy score within ±1 · mean bpc ratio 0.75–1.33 ·
grade brightness/saturation within ~10% (frame-sheet compare) ·
caption presence same state (both stamped or both clean) ·
motion direction/pose rhyme per B6.3, audio seam per B7.7.
- Fix direction: prefer raising the intro (teaser hero, hotter
  first clip, hook stamp) over cooling the outro — the outro
  burst is the rewatch engine; cool it only if intro can't
  rise without spending the money shot. If neither can match
  (full-song, story payoff), ship a clean ending and say so.
- Verify: loop ×3 muted + ×3 eyes-closed (B6.3/B7.7) plus the
  five numbers above written in the plan; seam jolt = fix
  energy first, pixels second.

### B8.8 Templates — 15s / 30s / 60s
Beat budgets at 120 BPM (2 beats/s); scale beats =
duration × BPM / 60, keep the proportions. Sections may merge
at 15s (no real bridge) — never stretch a section to fill a
template the song window doesn't have (B4.3 clip budget wins).

15s ≈ 30 beats — one peak, loop-first (phonk/villain default):
intro/hook 4b (2s, energy 5) · build 4b (4,2,2 → dip) ·
drop hold 2–4b + chorus 10–12b (1,1,2 groups, heroes: drop) ·
variation 4b (scale/angle change, mini-bridge) · outro 4b
(2,1,1 + loop rhyme, hero: final). Example arc pattern
summing to 30: `4,2,2,1,1,2,1,1,2,1,1,2,4,2,2,2` — read as
hold-build, burst-settle ×2, variation hold, outro settle;
phase-shift it so a 1,1 group starts the chorus.
Elegant 15s: one chorus phrase only, 4–6 bpc, no spam,
decay or gaze-rhyme ending. Voice 15s: hook half-line,
setup, pause, cold line held — beats serve sentences.

30s ≈ 60 beats — two peaks (lyrics chorus / voice / phonk+):
intro 4b · build 8b · drop+chorus 16b (hero 1) · bridge 8b
(4,4, texture/grade shift, hero 2 optional) · chorus 2 16b
(+1 energy vs chorus 1, hero 3) · outro 8b (burst→loop rhyme
or lengthen→clean). Caption: chorus text system repeats
exactly (recognition), bridge text drops a size.
Villain 30s: same skeleton, bpc doubled in intro/bridge
(4–8), heroes = dark/flash only, chorus = aura reveal hold
+ 2-beat trades, never 1-beat runs >2 (B8.6).

60s ≈ 120 beats — full arc (full chorus pair / story-voice):
intro 8b · verse/build 24b (4–8 bpc, lyric/voice-led) ·
pre-chorus tighten 8b (2,2,1,1…) · chorus 24b (hero 1 at
entry hold) · bridge 16b (longest holds, palette shift,
texture hero) · build 8b · final chorus 24b (hottest grade,
hero 2–3, half-beat burst once) · outro 8b. Heroes 4–5
total, SFX per B7.1 scaled by section not ×4. Full-song
elegant (user-requested) follows the song's real sections
instead of this skeleton; judge on sends/saves (B3.1).
- Verify per template: beat budget sums to duration×BPM/60
  (±half the last slot, engine stopping rule B8.1); heroes
  and caption budgets per B8.3/B8.5; distinct-clip count
  covers slot count without repeats (B4.3) — if not, drop a
  template size, don't pad.

### B8 pre-render energy checklist (add to taste checkpoint §9)
- [ ] Section map in beats written; window has a real section change or manufactured ramp named
- [ ] Pattern chosen: long arc pattern, or preset cycle phase computed vs drop beat (mod cycle)
- [ ] Mean bpc per section; chorus ≤~0.6× build; drop = hold then burst, not 1-beat at impact
- [ ] Heroes allocated by section (none in build, main at drop, ≤15% intro), gaps ≥8 beats, dry-run slots checked
- [ ] Grade/overlay ramp simulated by clip order; dip darkest, drop brightest/accent, bridge hue-shifted
- [ ] Caption density per section; drop frame clean (phonk) / size-accent ramp only (lyrics/voice)
- [ ] Longest 1-beat run ≤8 (≤2 elegant/villain/voice); half-beats ≤4 in final bar; every long hold has an internal event
- [ ] Loop match numbers (energy ±1, bpc ratio, grade ±10%, caption state) or clean ending admitted
- [ ] Template size justified by song window + distinct clips; numbers treated as budgets, folklore not quoted as law

## Taste Batch 9 — clip-selection / moment grading (2026-12-16 continuous integration)

Scope: grading the *moment inside a file* before it earns a slot.
§1 says derush and score; B2.4 owns trim/peak placement, B4.3 clip
count vs length, B4.4 one look era + face-first, B8.3 where heroes
sit in sections. This batch is the rubric those rules lacked: five
axes, hero vs filler tiers, hard rejects that no score overrides,
adjacent-shot contrast, and era tagging — sized to our actual
library, not an imaginary clean one.

Sources (paraphrased, style only; no assets/music copied):
dérushage keep/maybe/reject + in/out selects
https://www.hanna-eng.com/guides/derushage/ ·
selects sequence, brief notes over bare scores, technical limits
https://nightfirefilms.net/article/how-to-build-a-selects-sequence-before-editing-a-film-scene-16734/ ·
candidate pass then written scoring, cold-audience test
https://www.cliptica.com/blog/clipping-workflow/ ·
relevant/clear-subject/sharp/varied/long-enough B-roll checks
https://www.asendify.co/blog/what-is-high-quality-b-roll/ ·
composition/motion-direction selection criteria
https://videointelligen.com/posts/composition-analysis-for-b-roll-selection ·
automated technical/continuity signals and their limits
https://domer.io/blog/ai-video-analytics-best-shot-selection-workflow ·
slot-first selection (job before shot)
https://orelon.ai/blog/b-roll-ai-video-editing-workflow ·
continuity of costume/hair/eyeline/screen direction
https://flashboards.yaroflasher.com/learn/filmmaking-process/continuity/ ·
https://wolfcrow.com/the-15-essential-rules-of-film-continuity/ ·
costume plot / look-change logging
https://creativehut.org/library/costume-and-make-up-for-film/
Local: `~/workspace/your_files/reels-separated/catalog.csv` +
`SUMMARY.md` (counts below), B2–B8 above.

### Official vs folklore — selection edition
- MEASURED (our files only): library = 2,929 clips (folder1 1,903,
  folder2 1,026); anime identified 721, unknown-anime 2,208;
  confidence high 181 / medium 539 / unknown 2,203 / no-frame 5 /
  low-cluster 1. Top identified bins: Naruto 122, Demon Slayer 120,
  Jujutsu Kaisen 97, One Piece 55; top characters Gojo 39, Naruto
  Uzumaki 27, Tanjiro 24, Luffy 23, Sasuke 20, Makima 12, Rengoku
  11, Yuji 10, Marin 8 (catalog counts, 2026-12-16 — recount before
  quoting; a catalog row is a *claim*, not a verified usable clip).
- FOLKLORE / internal invention: every score, threshold, ratio and
  percentage below (0–2 axes, hero ≥8, 3× candidate pool, ≥80% one
  era, "about a third survive rejects"). No source above validates
  a numeric rubric for anime reels; derushage/selects practice is
  keep/maybe/reject + short notes. Our numbers are a forcing device
  so two passes grade the same clip the same way — if the user's
  verdict disagrees with a score, the verdict wins and the anchor
  gets rewritten (B3.10), not the other way round.
- Automated signals (sharpness, face size, freeze, duplicate
  cluster) triage; they never grade taste. A sharp, well-exposed
  clip of the wrong moment is still the wrong moment.

### B9.1 Grade the moment, not the file
- A file is a container; the grade belongs to a named moment:
  `clip + in–out + peak frame/time + one-line note` (e.g. "eye
  flare ignites, peak 1.8s"). One long file can hold a hero moment
  and three rejects; grading the file averages them into filler.
  No peak named = not graded = not selectable (B2.4 then trims it).
- Handles: a moment needs usable frames before the peak (approach/
  anticipation) and after it (reaction/settle) to survive velocity
  and transition-centring. Peak hard against file start/end =
  downgrade one tier unless the slot is a 1-beat flash cut.
- Cold test per moment: muted, phone width, no context — can a
  stranger name who, what emotion/action, and why it matters in
  the slot's duration? Moments that only work if you know the
  episode (in-joke, callback, "this is the famous scene") grade
  down; the feed audience arrives cold.
- Note beats number: every graded moment carries ≤6 words of why
  ("smirk lands, hair moves, clean bg"). A score with no note
  cannot be argued with later and will be re-graded from scratch.

### B9.2 Five-axis score — hook / face / action / clarity / loop
Score each axis 0 / 1 / 2 against the anchors; total /10. Score
for the *intended slot*, not in the abstract — the same moment is
a 2-hook opener and a 0-hook bridge texture.

| Axis | 2 | 1 | 0 |
|---|---|---|---|
| Hook (stops scroll / opens a question) | Face/emotion/power readable in first frames, something unresolved | Pretty or intense but generic; needs caption to explain | Establishing, back-of-head, mid-action blur, "wait for it" |
| Face (identity + emotion) | Eyes + expression clear at 120px, emotion named in one word | Face present but small/profile/partially covered | No face, face covered/turned, expression unreadable |
| Action (internal event, §5) | Clear change inside the moment: turn, strike, flare, smile breaks | Movement present but loopable/ambient (hair, aura, walk cycle) | Static, freeze, zoom-over-still, motion only from camera drift |
| Clarity (reads at speed, clean source) | One subject, sharp, clean bg, survives 9:16 crop + grade | Busy bg, soft, dark, or crop loses context but subject holds | Blurry/pixelated, cluttered, subject lost, text/watermark competing |
| Loop (rhymes an opening/ending) | Pose/gaze/motion direction can rhyme frame 1 or end clean | Neutral start/end pose, cuttable anywhere | Starts/ends mid-gesture awkwardly, direction fights both neighbours |

- Role thresholds (starting budgets, folklore per above): hero
  moment ≥8 with no 0 in face or clarity; hook slot additionally
  hook=2; payoff slot action=2; loop/ending slot loop=2. Filler
  5–7 with no 0 in clarity. Below 5 = reject bin, whatever the
  character scarcity (B4.3: shorten, never pad).
- A 0 is information, not just arithmetic: face=0 moments only
  earn slots as deliberate texture/detail (hands, weapon, aura,
  wide power) between face beats (B4.4) — never as hook/payoff.
  Clarity=0 never earns a slot; effects cannot un-blur a moment,
  they only draw the eye to the flaw.
- Tie-break equal totals by the slot's axis first (hook slot →
  higher hook wins), then by note quality, then by era fit (B9.5).
  Never tie-break by "we have lots of this character."

### B9.3 Hero vs filler — tiers, ratios, promotion rules
- HERO (≥8, role axis =2): hook, drop/payoff, final/loop, cover
  candidate. Scarce by definition — if everything graded hero,
  grading failed; re-grade against the single best moment as the
  10-anchor and demote. Budget heroes per B8.3; surplus heroes are
  next reel's bank, not this reel's spam.
- SUPPORT (6–7): build/chorus beats with a named job (escalate,
  contrast scale, lyric-literal match §1). Support must still pass
  cold test; "fills the beat" is not a job.
- FILLER (5, or 6 with a 0 outside clarity): texture, bridge,
  half-beat burst material only, ≤~1 in 4 slots and never two in
  a row, never adjacent to the drop (weak neighbours tax heroes).
  If the plan needs more filler than that, the reel is too long
  for its pool — cut length (B4.3), don't promote filler.
- Promotion: a filler moment is promoted only by re-grading a
  *different moment* in the file or a tighter in–out that changes
  an axis (crop finds the face, trim finds the peak) — never by
  adding shake/flash/velocity. Effects amplify a grade; they do
  not raise it (§4, B2.5 heroes-only).
- Demotion: any hero that duplicates another hero's outfit+angle+
  expression is demoted to support/filler for this reel (§1
  anti-repetition) — variety is a sequence property, not a clip
  property, so the second copy is worth less than the first.

### B9.4 Hard rejects — no score overrides
Reject on sight, log the reason in the note, move on. Rescuing a
hard reject costs more time than grading three replacements.
- ROTATED / sideways: picture rotated 90°/180°, faces lying on
  their side, horizon vertical. Check pixels, not metadata — a
  rotation flag some players honour and our renderer may not is
  still a reject until a test frame proves upright. Deliberate
  Dutch tilt (small angle, action-motivated) is not rotation;
  sideways gravity is.
- SUBTITLED / burned-in text: dialogue subtitles, lyric text,
  captions, watermark/logo, channel bug, letterbox bars baked in,
  phone UI. Our captions must be the only text system (B2.7);
  burned text also breaks era/grade and reads as re-upload.
  Exception: none for hero/hook/payoff; a subtitled moment may
  only be re-graded if a clean crop removes *all* text without
  amputating the subject — then it is a new moment, graded fresh.
- WRONG CHARACTER: not the named character, lookalike/sibling/
  same-uniform other person, group shot where the hero is not the
  dominant readable subject, back-only/unidentifiable figure
  claimed as the hero. Catalog `unknown-character` rows and
  medium-confidence rows are *unverified claims* — visually
  confirm identity on the peak frame before grading; never grade
  from the filename/folder alone. One wrong-character frame in a
  character reel fails the whole reel (B5), however good the cut.
- Also hard-reject: duplicate/near-duplicate of an already-selected
  moment (same cluster, same peak), corrupted/no-frame files,
  aspect so cropped that 9:16 leaves no subject, strobing/
  flashing source that fights the beat, and any moment whose only
  appeal is a different character's reaction.
- Reject ≠ delete: rejects stay in the library with reason logged
  (rotated/subtitled/wrong-char/soft/dup). The log stops the next
  session re-grading the same 2,208 unknowns from zero.

### B9.5 Character era consistency — tag it, then sequence it
Extends B4.4 (one look era, ≤1 payoff transformation) with the
tagging that makes it checkable. Era = age/build + hair (length/
colour/style) + outfit + accessories (blindfold, glasses, hat,
earrings) + injury/dirt state + power state (eyes normal/flared,
aura on/off) + art style/season/movie look. Two clips of the same
character from different eras are, for sequencing, two characters.
- Tag every graded moment with a short era code in the note
  (e.g. `Gojo-blindfold-teacher`, `Naruto-kid-orange`,
  `Makima-office`); untagged = ungraded. Era is judged on the
  peak frame, not the file's first frame.
- One dominant era ≥~80% of slots (internal budget); the ≤1
  deliberate change sits at drop/payoff as transformation
  (blindfold off, eyes flare, outfit reveal) and is *prepared* —
  the before-era must be established first or the change reads as
  a mistake. Random era jumps in build/chorus = compilation.
- Mixed-era pools are normal in our library (long-running shows):
  sort candidates by era *before* scoring, pick the era with the
  strongest hero, and grade only that era's pool for this reel.
  The other era is a different reel/Part (B3.7), not spare filler.
- Art-style jump counts as era jump even in identical outfit
  (old season vs movie vs remake shading/line weight): grade
  clarity down if the style shift will read as a quality drop
  next to neighbours, and never place the weakest-style clip at
  hook/payoff.
- Verify: era code per slot in the plan; dominant era share
  counted; any second era is the single named transformation;
  frame sheet squint — same silhouette/hair/outfit family
  throughout except that one beat.

### B9.6 Sequence contrast — change two things, anchor one
Grading picks moments; contrast orders them. Adjacent slots are
compared on six dials: scale (ECU/CU/medium/wide), angle/gaze,
luminance/palette temperature, motion direction, motion speed/
energy, emotion. Starting rule (folklore): each cut changes
≥2 dials and keeps ≥1 anchor (same character/era, palette family,
motion direction, or gaze line) so the sequence feels directed,
not shuffled.
- Change 0–1 dials = near-duplicate/jump-cut stutter (same outfit
  + angle + scale twice, §1) — swap in a different scale or move
  it ≥2 slots away. Change 5–6 dials = whiplash: every cut a new
  world, eye re-orients instead of riding flow (B2.3). Both fail;
  contrast lives in the middle.
- Contrast is spent, not constant: build = small deltas (scale
  tightens, energy rises one notch), drop = largest delta of the
  reel (dark→bright, still→explosive, wide→ECU or reverse),
  chorus = alternating deltas around the hero, bridge = palette/
  scale delta with energy *down*. If build cuts already max every
  dial, the drop has nowhere to go (B8.2/B8.4).
- Direction anchor: keep dominant motion/gaze direction through a
  phrase; a reversal is a deliberate beat (rival enters, turn,
  loop rhyme) placed on a phrase boundary, never mid-phrase by
  accident. Flip a clip only if era markers (scar, parting,
  accessory side) survive the flip unnoticed.
- Emotion contrast pairs that work: calm→flare, hurt→resolve,
  tease→threat, grief→kindness (B4.2 arcs). Same emotion at same
  intensity for 4+ slots reads flat however fast the cuts —
  re-grade for an emotion change, not another angle of the same.
- Verify: slot list with scale + era + emotion per slot; count
  dials changed per cut on the frame sheet; largest delta at the
  drop; no 0-dial adjacencies; direction reversals named.

### B9.7 Grading workflow for the 2,929-clip library
Never grade the library; grade a pool. Per reel:
1. Filter catalog first: named character bin (e.g. Gojo 39,
   Makima 12, Marin 8) — that bin size, after hard rejects, caps
   reel length before any song is chosen (B4.3). Bins under ~8
   catalog rows plan as short loops until grading proves more.
2. Unknown pool (2,208 unknown-anime / 2,203 unknown-confidence)
   is discovery only: it may *supply* a character after visual
   identity + era verification on peak frames, but an unverified
   unknown never fills a named-character slot, and unknowns are
   never renamed by guess. Montage/versus reels may draw on
   unknowns only if identity is not the promise.
3. Candidate pool ≈3× slot count from the chosen era (folklore
   ratio): enough to reject a third and still choose; grading
   10× slots burns the session, grading 1× forces filler in.
   Medium-confidence rows enter the pool only with visual ID
   check (B9.4); high-confidence still gets peak-frame eyeball.
4. Pass 1 hard rejects (rotated/subtitled/wrong-char/dup) —
   fastest pass, no scoring. Pass 2 five-axis grade + era tag +
   note on survivors. Pass 3 sequence by contrast (B9.6) against
   the section map (B8.1), heroes placed first (B8.3), support
   around them, filler last and counted.
5. Bank the surplus: graded-but-unused heroes/supports with notes
   are next reel's pool (Part 2, B3.7) — grading is an asset only
   if the notes persist with clip + in–out + peak + era + score.
   A grade that lives only in chat will be paid for again.
- Verify: pool source + bin count written in plan; rejects logged
  with reasons; graded list has moment/peak/era/note per clip;
  slot count ≤ graded survivors; unknowns used = 0 unverified.

### B9 pre-render selection checklist (add to taste checkpoint §9)
- [ ] Pool filtered from catalog (character bin + era), ~3× slots; library 2,929 / identified 721 / unknown 2,208 not hand-waved
- [ ] Every selected clip is a graded moment: in–out, peak, era code, ≤6-word note, five-axis score
- [ ] Heroes ≥8, role axis =2, no face/clarity 0; filler ≤1 in 4 slots, none adjacent to drop, none promoted by effects
- [ ] Hard rejects out and logged: rotated, subtitled/watermarked, wrong/unverified character, duplicates
- [ ] Identity visually confirmed on peak frame (medium/unknown-confidence catalog rows never trusted by filename)
- [ ] One dominant era ≥~80%; ≤1 transformation at payoff, prepared; art-style jumps treated as era jumps
- [ ] Adjacent cuts change ≥2 contrast dials, keep ≥1 anchor; largest delta at drop; reversals deliberate
- [ ] Cold test passed muted at phone width; surplus graded moments banked with notes for Part 2

## Taste Batch 10 — cover / thumbnail design, measured (2026-12-16 continuous integration)

Scope: the cover as a designed sign at grid size. B3.3 owns the
basics (1080x1920, central crop, one face, ~3 words, honest frame),
B3.2 frame-1 vs cover vs caption jobs, B6.6 per-style cover emotion,
B3.8/B3.10 testing + logging. This batch does not repeat them; it
adds the measurements, word grammar, contrast checks, locked/
variable series system, and cover-specific A/B axes those rules
lacked. Anime covers are graded like B9 moments: identity + era
verified on the actual frame, never from filename.

Sources (paraphrased, style only; no assets copied; B3 cover URLs
not reused): Reels crop geometry / two-zone safe area
https://lainagency.com/resources/instagram-reels-covers-templates ·
player UI overlay vs grid/feed crop, Meta ad margins
https://www.creobee.com/tools/instagram-reel-cover-safe-zone ·
face scale / text size / safe corner numbers
https://www.j-a-b.net/how-to-design-a-youtube-thumbnail-that-gets-clicks-size-text-and-contrast-rules/ ·
promise-first, weak face-causation evidence
https://tubemind.io/blog/youtube-thumbnail-best-practices ·
hierarchy, size ladder, no ties
https://thumbnailbench.com/resources/thumbnail-design-principles ·
layers, complementary pairs, interface colours
https://fatthumb.klaas.pro/posts/thumbnail-design-principles ·
series system fixed vs variable
https://mahsan.app/library/design/thumbnail-series-system/ ·
series marker + mixed-grid check
https://www.thumbnailcreator.com/blog/consistent-thumbnails-across-series-checklist ·
official YouTube A/B mechanics (long-form only, see B10.7)
https://support.google.com/youtube/answer/16391400?hl=en ·
WCAG contrast thresholds summarised
http://accessibleornot.com/blog/wcag-color-contrast/

### Official vs folklore — cover edition
- GEOMETRY (arithmetic, trustworthy): a centred crop keeps the
  middle. On 1080x1920, 3:4 grid keeps 1080x1440 (240px off top
  and bottom), 4:5 feed keeps 1080x1350 (285px off), a square grid
  would keep 1080x1080 (420px off). Which shape a given account
  shows today is NOT officially published by Instagram and guides
  disagree (3:4 current per most, square still reported) — design
  for the overlap, verify on our own profile grid.
- OFFICIAL (YouTube Help, long-form): A/B test up to 3 titles/
  thumbnails in desktop Studio, winner = highest watch-time share
  (not CTR), up to ~2 weeks, Shorts excluded, changing title/
  thumbnail mid-test stops it, no clear winner = first option
  stays. This is a mechanics lesson for us, not an Instagram
  feature — Reels have no equivalent cover A/B (B10.7).
- STANDARD BORROWED, NOT PLATFORM LAW: WCAG 2.2 AA asks 4.5:1
  luminance contrast for normal text, 3:1 for large text. Covers
  are not web text; we borrow 4.5:1 as a floor for cover words
  because grid size + compression only make reading harder.
- FOLKLORE / internal budgets: every % below (face 35-55% of
  safe-zone height, cap height, palette cap, eye-line position),
  "faces cause clicks" (controlled evidence is weak — faces are
  common on breakouts and on flops; expression + scale + honesty
  are the controllable parts), warm-colour-wins, yellow-text-wins,
  any CTR target. Hypotheses for the B3.10 log, never quoted as
  platform law; user verdict outranks a winning cover style.

### B10.1 Face scale — measure it, don't eyeball it
B3.3 says "one face, large". Measured version, on the 1080x1350
subject zone (y 285-1635), not the full canvas:
- Face height (chin to hairline, hair mass included if it carries
  silhouette) ≈35-55% of subject-zone height for a solo cover
  (~470-740px). Under ~30% the expression dies at grid size and
  the cover reads as a scene still; over ~60% there is no room
  for words without covering eyes — then words shrink or go.
  Versus covers: each face ≈25-35%, equal height, eye-lines level
  (unequal = winner already declared, spoils the question, B6.6).
- Eyes are the anchor: both eyes visible, unobstructed, on or
  above the subject-zone upper third; eye-line roughly level
  unless tilt is the emotion. One-eye / profile / back-of-head
  covers only when mystery IS the promise and words carry identity.
- Gaze direction is layout: gaze toward the words pulls the read
  face→words; gaze at camera stops the scroll; gaze off-frame
  away from words leaks attention out of the tile. Pick one,
  on purpose. Never text over eyes/forehead (B3.2), never a
  mid-blink, mid-mouth, or transition-blur frame (B9.4 rejects
  apply: rotated, subtitled, watermarked, wrong character = out).
- Crop honesty: enlarging a soft/small face to hit scale trades
  clarity for size — upscale artefacts at grid size read as
  low quality. If no frame gives face scale + sharpness, change
  layout (face + object, split, silhouette + word) instead of
  blowing up a weak frame; log the missing hero for next grading.
- Verify: face height measured in px ÷ 1350 written in plan;
  120px-wide shrink — character + one-word emotion nameable;
  grayscale shrink — eyes/expression still separate from bg.

### B10.2 The 3 words — grammar, not just count
B3.3 caps words; this is how to choose them. Cover words are a
shelf title (B6.6), so each word must earn its slot:
- Formulae that work: `NAME + STATE` (GOJO AWAKENED — 2 words,
  name does search/identity, state does tension), `STATE + OBJECT`
  (EYES FLARE), `QUESTION FRAGMENT` (WHO WINS?), `NUMBER + STAKES`
  (PART 2 / 3 FORMS), `ONE WORD` for elegant/lyrics (a name or a
  lyric fragment, small serif, face carries it). Character name
  counts as a word; if the face is unmistakable to fans, spending
  a word on the name may waste the tension slot — test, don't assume.
- Delete-test every word: remove it — if promise unchanged, it
  was decoration. Adjectives first to go ("BEST", "EPIC", "AMAZING"
  promise nothing checkable); verbs/states stay. No word repeats
  frame-1 text or caption line 1 (B3.2); no word the reel doesn't
  pay (form/scene/line absent = broken promise, B3.3/B6.7).
- Type scale: main word cap height ≥~90-140px on 1080 wide
  (≈7-10% of subject-zone height; B3.3's 4-5% of full height is
  the floor, not the target). One accent word max, accent =
  colour OR size, not both. Line breaks at phrase joints, ≤2
  lines, left-aligned block or centred — pick per series (B10.6)
  and keep it. Heavy sans for phonk/voice, serif only elegant;
  thin/condensed/decorative faces vanish at grid size.
- Verify: words listed with formula named; delete-test passed;
  cap height measured; read aloud at shrink size in <1s.

### B10.3 Contrast — three separations, checked separately
"High contrast" (B3.3) fails when only hue differs. Check three:
1. Luminance (light vs dark): the load-bearing one. Grayscale
   test — face, words, background must still read as three
   values. Cover words ≥4.5:1 vs their immediate background
   (borrowed WCAG floor, above); if art behind words varies,
   measure against the worst patch or add buffer (scrim/gradient/
   stroke) until it passes everywhere, not on average.
2. Hue (complementary separation): subject vs background on
   opposing hues (warm face/aura on blue-purple world, gold on
   deep navy — our Ike/Veer worlds already do this) OR same-hue
   with big luminance gap. Same hue + same luminance = camouflage,
   however pretty full-screen. Palette cap: ≤3 dominant colours
   + neutrals; a fourth colour must be the accent word or go.
3. Edge (sharp vs soft): subject sharp, background pushed back
   (darken/blur/desaturate 1 step, vignette, rim/aura edge).
   Background detail at subject sharpness competes at grid size;
   busy bg + busy face + words = tie, and ties lose (hierarchy:
   face first, words second, object third, background last —
   three different sizes/brightnesses, never two elements equal).
- Against neighbours, not just itself: pure white blends into
  light-mode UI, near-black into dark-mode, red words sit near
  platform UI reds. Preview the cover in a mock 3-across grid
  with our last 8 covers, light and dark — it must separate
  from its own series siblings, not only from strangers.
- Verify: grayscale shrink passed; word contrast ratio noted;
  palette counted; mock-grid preview checked both themes.

### B10.4 Safe zone — three zones, two different enemies
B3.3's central box, split by what actually threatens each part.
Crops remove top/bottom; player UI covers, but does not remove.
- BLEED zone (full 1080x1920): background, aura, hair mass,
  atmosphere only. Anything meaningful here is a gamble.
- SUBJECT zone (y 285-1635, middle 1080x1350): face, hands, main
  object. Survives 3:4 grid + 4:5 feed; may lose top/bottom on
  a square grid — keep eyes well inside, not at the boundary.
- TITLE zone (y 420-1500, middle 1080x1080): words, part number,
  series marker. Survives every reported crop incl. square.
  Words outside title zone = words some viewers never see.
- Player UI (when cover frame = frame 1 or reel plays): top
  ~250px and bottom ~420px covered by username/caption/audio,
  right ~130px strip in lower half behind like/comment/share
  (approximations, not published spec; Meta's stricter Reels-ad
  margins — 14% top, 35% bottom, 6% sides — are the safe bound
  if a cover might ever run as an ad). So: words in title zone
  AND left of right rail AND above bottom block when the same
  art serves as frame 1; a pure grid cover only needs crop zones.
- Side margins: ≥60px (≈6% width) clear each side for words/
  marker; face may bleed one side edge deliberately (scale,
  B10.1) but eyes/nose/mouth never clipped by crop or edge.
- Verify: guides at y 240/285/420/1500/1635 drawn on export;
  words inside title zone, eyes inside subject zone; profile-grid
  preview screenshotted before posting (B3.3), not assumed.

### B10.5 Layouts — pick by promise, one focal point
Four layouts cover our modes; layout is chosen before frame hunt:
- FACE + WORD (default phonk/voice): face one side/third, words
  opposite, gaze bridging them. Words never centred over face.
- FACE ONLY (elegant/lyrics, iconic smirk/stare): no words or
  one small word; contrast + expression carry; series marker
  still present (B10.6) or grid recognition is lost.
- VERSUS / SPLIT: two equal faces, divider = accent line/word
  (VS), question unanswered on cover (B6.6); both eras/outfits
  verified, neither face subtitled/rotated (B9.4).
- OBJECT / DETAIL (weapon, eye ECU, kite, hand): only when the
  object is the mystery and character is named in words; detail
  covers underperform identity covers as series openers — use
  mid-series, not Part 1. Before/after split only if both states
  read at 120px, else it is two tiny unreadable halves.
- One focal point rule across all: if a stranger's eye lands on
  background/aura/texture first at shrink size, hierarchy failed
  regardless of layout name. Negative/calm space ≈1/3 of tile is
  a feature (isolation), not emptiness to fill with effects.
- Verify: layout named in plan vs mode/promise; first-fixation
  at shrink size = face (or named object); no equal-size ties.

### B10.6 Series consistency — locked vs variable, written down
Extends B3.3/B6.6 template rule into a spec two sessions can
follow identically. Fix 2-3 elements hard; free the idea:
- LOCKED per series: layout (B10.5), word position + alignment,
  typeface/weight/case, accent colour (exact hex noted), marker
  (part-number chip / series label: exact wording, size, corner,
  padding), background treatment (darken/blur/grade recipe),
  face-scale band (B10.1). Locked = same px positions, not
  "roughly similar" — drift is how a grid stops reading as a set.
- VARIABLE per part: character/face, state word, object, palette
  temperature within the series world, part number. If only the
  face swaps and words/palette/composition repeat, that is
  template spam (B6.7) — variable must include the tension.
- Marker pairs colour with a non-colour cue (label text or chip
  shape), so series still group in grayscale / colour-vision
  deficiency; check mixed-series mock grid small + grayscale:
  can parts be sorted by series without reading captions?
- Channel level vs series level: type family + marker style stay
  channel-wide; accent colour + layout may differ per series
  (phonk heavy sans vs elegant serif is a series difference,
  not inconsistency). One-page spec per series kept with covers;
  exception (special/finale) breaks ONE locked element, named
  in log — breaking all of them is a new series, label it so.
- Verify: locked list + hex + marker spec on file; new cover
  overlaid on previous part — locked elements align; mock grid
  of last 9 reads as sets; variable tension differs from last part.

### B10.7 Cover A/B — honest tests without a cover A/B tool
Reels offer no thumbnail A/B; YouTube's tool (above) excludes
Shorts and judges watch-time share. So cover learning here is
sequential + logged (B3.8/B3.10), designed to not lie to ourselves:
- Testable axes, ONE per test: face scale (35% vs 55%), word
  formula (NAME+STATE vs STATE only), accent colour, layout
  (face-left vs face-centre), expression (smirk vs stare).
  Changing face + words + colour together teaches nothing.
- Method in order of honesty: (1) Trial Reel variants when
  available (B3.8 — different opening/cover, same body, judge
  ~24h, never identical repost); (2) sequential series parts
  (Part N vs N+1, same template, one axis changed — confounded
  by part/topic, so needs 2-3 repeats before it becomes a rule);
  (3) cover swap on a live reel only if user approves and log
  notes date + metrics before/after — weakest evidence (age/
  traffic confounds), never quoted as a test result.
- Judge metric named before posting: profile taps / follows per
  reach for grid covers, skip rate + sends per reach for frame-1
  covers (B3.9 read order) — not raw views, not likes alone.
  A cover that wins taps but raises skip rate is overpromising;
  watch-time logic (YouTube lesson) beats click logic.
- Keep both variants exported + logged even when loser is never
  posted; a variant that loses twice on same axis retires
  (B3.10), wins 2-3 times becomes locked spec (B10.6).
- Verify: axis + variants + metric + judge time written pre-post;
  one variable only; result + confounds logged; upload/swap only
  on user yes (standing rule).

### B10 pre-post cover checklist (add to taste gate)
- [ ] Layout named (face+word / face-only / versus / object); one focal point, no size/brightness ties at 120px shrink
- [ ] Face height 35-55% of subject zone (versus 25-35% each, level eye-lines), eyes visible/unobstructed, gaze direction deliberate, identity+era verified, no rotated/subtitled/watermarked frame
- [ ] Words ≤3 by formula (name+state / state+object / question / number+stakes / one elegant word), delete-test passed, no repeat of frame-1/caption words, promise paid in reel
- [ ] Cap height ≥90px, one accent word (colour OR size), heavy sans / elegant serif only
- [ ] Contrast: grayscale shrink reads face/words/bg as three values; words ≥4.5:1 vs worst background patch (buffer if needed); ≤3 dominant colours; separates in mock grid, light + dark
- [ ] Zones: words/marker in title zone y420-1500, eyes in subject zone y285-1635, bleed zone carries atmosphere only; side margins ≥60px; grid preview screenshotted
- [ ] Series: locked layout/type/accent hex/marker align with previous part; variable tension actually differs; grayscale mock grid sorts by series
- [ ] A/B if any: one axis, variants exported, judge metric/time pre-written, confounds logged; no identical repost as "test"
- [ ] Cover honest vs reel content; log entry (B3.10) records formula, face %, contrast, layout for iteration

## Taste Batch 11 — caption & text taste in the frame (2026-12-16 continuous integration)

Style/structure only; no copied quotes, lyrics, fonts or templates.
Companion: CAPTIONS.md (7 styles, safe zones), CAPCUT-TEXT.md
(taxonomy), captions_ass.py (14 generator styles). This batch is
judgment: where text sits, how much, and when none.

### Official vs folklore — text edition
- Measured/ours: safe zones (top ~15%, bottom ~25% covered by UI),
  face-clear placement, onset timing from vocal/beat measurement.
- Folklore: "big yellow text always retains", "every word must pop",
  a magic font size. Treat as starting points, judge on served frames.

### B11.1 One text idea at a time
Hook OR lyric OR label — never two competing lines. If the viewer
must choose what to read, both lose. Title leaves before lyrics enter.

### B11.2 Face first, text second
Text never covers eyes/mouth. Default lyric band is lower-third
above UI; move up only when action owns the bottom. Check the
worst frame, not the average frame.

### B11.3 Size hierarchy
Hook largest, lyric medium, label smallest — one step apart, not
three sizes fighting. Elegant songs: small serif, generous spacing.
Phonk pure-edit: chunky, few words, hard pop. Never swap the two.

### B11.4 Text is rhythm
Word-pop lands on vocal onset (lyrics) or beat centre (pure edit),
never mid-word, never early to "get ahead". A late caption reads
as a mistake; an early one reads as a spoiler.

### B11.5 Restraint budget
Pure edit: hook + at most a few hit words. Lyrics: real sung words
only, timed from the supplied audio. Voice: captions support the
voice, never transcribe a different sentence. Silence in text is
a beat too — let hero frames breathe text-free.

### B11.6 Contrast discipline
One outline/shadow system per reel, one accent colour max.
Outline exists to separate from the clip, not to decorate.
Check text on the brightest and busiest frame in the reel.

### B11.7 Amateur tells (reject on sight)
Text over face; 3+ fonts; rainbow per-word colours; full
sentences in a pure edit; captions in UI zones; stretched type;
lyric text that is not the real lyric; meme chunk on an elegant song.

### B11 pre-render text checklist
- [ ] One text idea per moment; title exits before lyrics
- [ ] No text over eyes/mouth on worst frame; outside UI zones
- [ ] Size hierarchy hook > lyric > label; style matches mode
- [ ] Every pop on measured onset/beat; real lyrics only
- [ ] One font system + one accent; readable on brightest frame
- [ ] At least the hero beat breathes text-free where mode allows

## Taste Batch 51 — sports/neon/pastel/horror presets (2026-12-16)
- Sports: result frame1, effort→payoff pattern, freeze+velocity heroes, score words as lines only (no scorebug).
- Neon: one neon hue owns reel, glow blooms existing highlights, dark stays dark.
- Pastel/cute: bright lifted grade, identity colours separate, no copied stickers.
- Horror: explicit ask only, withheld reveal, long dread holds, no strobe; villain menace ≠ horror.
- Presets 49→53 (pure-edit 35/lyrics 9/voice 9), overlays 13→16/53. Tests OK.

## Taste Batch 52-55 — life/ambition/commerce/culture presets (2026-12-16)
- B52 wedding/festival/family/pet: names/date/face first, elegant holds vs bouncy cuts, text never covers face.
- B53 gym/study/business/exam: proof real only, never fake stats/marks/income; withheld reveal for result.
- B54 fashion/car/product/real-estate: direction-matched motion, offer/price user-supplied true only.
- B55 comedy/gaming/devotional/patriotic: punch timing, HUD clear, respectful calm/pride, original text/footage only.
- Presets 53→69. Validated render_template --list = 69.

## User verdict 2026-12-16 (Arlecchino creator edit)
Clips were A1/nice — captions were unwanted ("why are they there").
LESSON: Pure edits = NO captions by default. Captions only if user asks
or lyric/story-voice mode. Do not add pop captions to fill energy.
