# BEAT-SYNC — mastery protocol (2026-12-16, Batch 4A)

Trigger verdict: after the 10-reel test batch the user said **"This editing
is bad"** and asked for beat sync using all skills. This file is the
end-to-end protocol that must be followed *before* any render, alongside
`SKILL.md` (pipeline), `TASTE.md` (judgment, esp. Batch-2 sync rules
B2.1–B2.5), `templates/ROUTING.md` (beats-per-clip sanity, song routing),
and `GITHUB-HF-TOOLS.md` (beat tools). Documentation/protocol only — it
changes no render code. No paid/copyrighted downloads, no installs
without user approval (standing rules).

Core law, restated: **beat is measured, never guessed; transition
CENTRE on the beat; report offset in ms; taste outranks technical
correctness** — a grid-perfect reel with wrong moments still reads
"bad". Beat sync is necessary, not sufficient (TASTE.md opening).

---

## 0. Vocabulary (use these words exactly in reports)

- **Beat** — the steady pulse you tap to. Period `T = 60 / BPM` seconds.
- **Downbeat** — beat 1 of the bar, strongest accent; in 4/4 every
  4th beat. Phrase/section changes, drops and chorus entries land here.
  Cutting on *a* beat but the wrong beat of the bar still feels off —
  that is a downbeat (phase-of-bar) error, not a BPM error.
- **Phase** — where the grid sits in time: `beat_time(n) = phase + n·T`.
  BPM can be right and phase wrong; every cut is then uniformly late.
- **Phrase** — a run of bars that sounds like one sentence (usually
  2/4/8 bars). Count by ear/structure; never assume.
- **Subdivision** — fractions of a beat: ½ beat (eighth), ¼ beat
  (sixteenth). Accents may snap to the eighth grid; structural cuts
  stay on beat/bar.
- **Syncopation** — a deliberate accent *off* the expected beat
  (dembow/Montagem patterns live here). One deliberate off-beat cut per
  phrase maximum, paired with internal action, or it reads as lateness
  (TASTE B2.2).
- **External sync** — the cut/transition lands on the hit.
- **Internal sync** — the clip's own action peak lands on the hit
  (sword stop, eye open, head snap, foot plant). Internal > external;
  ≥half of primary hits must be internal or lyric sync (TASTE B2.2).

Craft references (paraphrased, style only):
https://rushilo.com/blog/sync-video-to-beat ·
https://skilvault.com/skills/beat-sync-editing.html ·
https://www.muvora.ai/guides/how-to-edit-a-music-video-to-the-beat ·
https://hellothematic.com/how-to-sync-music-to-video/

---

## 1. Measure: BPM + phase + downbeat, two methods, cross-checked

Never trust one number. Every song/window gets **two independent
methods** and they must agree before clips are chosen.

### Method A — current engine (works today, no install)
Spectral-flux / low-frequency onset grid (numpy/scipy) as used by
`fast_reel.py`: tempo + phase grid search over the chosen window.
Record: BPM, period T, phase (first beat time), onset list, energy
curve. This is the baseline every reel already reports.

### Method B — second opinion (pick one available; none = ear/waveform)
- **librosa** `beat_track` (Ellis DP) + onset envelope — canonical
  CPU-fast second opinion; SKILL.md notes its analyzer needs a venv
  install first, so it is *not* assumed present. ISC license.
  (GITHUB-HF-TOOLS Batch 1 #4.)
- **Beat This!** (CPJKU, ISMIR 2024, MIT) — neural beat **and
  downbeat** tracker, stronger on syncopated/dembow/phonk; downbeats
  are the missing piece for phrase-aligned starts instead of assuming
  every-4-beats. Candidate behind a flag, fallback stays Method A.
  Re-verify weight license at download time. (Batch 1 #5.)
- **All-In-One** (mir-aidj, MIT model) — sections + downbeats for
  full-song lyric reels / drop placement; stack depends on
  Demucs/madmom (license-flagged), so Later/optional only, and only
  via a clean inference path. Beat This! covers beats/downbeats with
  a cleaner stack. (Batch 2 B2-7.)
- **Basic Pitch** (Spotify, Apache-2.0) — **not** a beat tracker.
  Note onsets/pitch contour only as a phrasing hint: vocal melody
  starts sanity-check lyric onsets; phonk bassline hits are extra
  transition-centre *candidates* when they coincide with downbeats.
  Dense distorted phonk is out-of-distribution — hints, never truth.
  Never use transcription to recreate a copyrighted melody. (B3-3.)
- **Ear + waveform tap test** (always available, always required as
  sanity): tap/count 1-2-3-4 over the window; the "1" that feels
  locked, where kick/chord/section resets, is the downbeat. Waveform
  peaks alone do not tell beat 1 from beats 2–4.

### Cross-check gate (stop conditions)
- Methods disagree **>~20 ms in phase** or disagree on **octave**
  (half/double BPM) → flag, do ear check, do **not** silently cut
  (GITHUB-HF-TOOLS #4 rule).
- BPM agreement within ~0.5% and phase within 20 ms → proceed, log both.
- Downbeat: confirm bar phase separately from beat phase. If Method A
  only gives beats, derive downbeat by ear/structure (section start,
  chord reset, kick pattern) and write the assumption in the report.
  "Every 4 beats from audio start" is an assumption, never a fact.

### Octave (half/double) check — mandatory for phonk
Phonk/Montagem and dembow rhythms routinely fool trackers into
half- or double-time. Before locking BPM:
1. Compute both candidates: `BPM`, `BPM/2`, `BPM×2`.
2. Sanity by clip length: `clip_s ≈ beats × 60 / BPM` (ROUTING).
   160 BPM at 1 beat/clip = 0.38 s — too fast to read a face → the
   *cutting* grid is probably 2 beats, or BPM is doubled. A slowed
   ~90 BPM track needs only 2 beats for a 1.3 s clip.
3. Tap test: can you comfortably tap every reported beat? If tapping
   every *other* beat feels natural, you are at double-time; if you
   want to tap between beats, half-time.
4. Kick pattern: Montagem tamborzão/808 hits should sit on a
   musically sensible subset of the grid, not on every grid line
   with equal weight. Syncopated hits between grid lines are normal
   — do not "fix" BPM to chase them.
5. Log chosen octave + reason in the reel JSON/report. An octave
   error does not make cuts off-beat — it makes the *energy* wrong
   (frantic or sleepy), which the user reads as "bad editing".

### Window first, grid second
Measure on the **exact window that will ship** (audio-start →
audio-start+duration), not the whole file, whenever the source is a
compilation, playlist, slowed edit, or full song. ROUTING: compilations
contain many tempos; pick one 12–20 s window, `--audio-start` on a
downbeat just before a drop, measure BPM on that window. A whole-file
BPM averaged across tracks is meaningless.

---

## 2. Anchor: audio-start on a downbeat

The single most expensive known failure: Magenta Riddim v1, audio
start ~242 ms after a beat (SKILL.md §3) — every cut inherited the
error. Rules:

1. `--audio-start` = a **phrase downbeat** (section/drop/chorus
   entry), or a deliberate counted pickup before it — never "highest
   energy sample" alone, never a round second, never mid-phrase.
   Highest-energy auto-start is a search hint; the anchor is then
   snapped **back** to the nearest preceding phrase downbeat.
2. For lyrics, `--audio-start` anchors the captioned phrase itself;
   auto start will not match lyrics (SKILL.md templates section).
   End on phrase/lyric end, not mid-word, not the clock.
3. Hook exception: frame 1 must hook muted (TASTE B2.9). If the
   downbeat anchor makes frame 1 dead, move the *window* one phrase
   earlier/later or put the hook clip over the pickup — do not shift
   audio off-grid to save a clip.
4. Count-in check: after anchoring, beat times in reel time are
   `t(n) = n·T` (n = 0,1,2…) for downbeat-anchored starts, or
   `t(n) = pickup_offset + n·T` with the offset written down.
   If you cannot state beat 0's reel time in one number, you are
   not anchored.
5. Loop ending: last clip echoes first pose/colour and the loop
   point lands on a downbeat, so the restart is on-grid.

---

## 3. Transition centre on the beat — the math

For a transition of duration `D` whose centre must equal beat time `B`:

```
transition_start = B − D/2
transition_end   = B + D/2
clip_A_visible_until = B + D/2   (xfade overlap region)
clip_B_visible_from  = B − D/2
```

- Hard cut: `D = 0`, cut frame = nearest frame to `B`.
- Frame quantization: at 30 fps one frame = 33.3 ms; nearest-frame
  error ≤16.7 ms is the floor (SKILL.md §7). Compute every cut from
  **absolute beat time** (`phase + n·T`, rounded to nearest frame),
  never by adding rounded clip lengths — rounding must not accumulate
  (drift, §7.1).
- Frames per beat `= fps × 60 / BPM` (e.g. 120 BPM @30 fps = 15
  frames; 102 BPM Magenta ≈ 17.6 frames — non-integer is normal,
  which is exactly why absolute-time rounding matters).
- Transition duration by mode: phonk/fast 0.2–0.35 s, elegant/lyrics
  0.35–0.6 s dissolves, voice minimal. A transition longer than the
  beat period swallows the grid — at 150 BPM (T=0.40 s) a 0.42 s
  xfade means no clip is ever fully present; shorten D or cut on
  every 2 beats.
- One consistent transition family, varied only at phrase change
  (TASTE §3, revising old "varied xfade" rule). Direction = clip
  motion direction; reverse a clip so motion lands INTO the beat.

---

## 4. Internal sync beats external cut

External sync is the floor. SSS is internal (TASTE B2.2, B2.4):

1. **Sync map before render** (TASTE B2.1): mark audio-only first —
   5–12 primary sync points (vocal entry, fill, pause, chorus/drop,
   final hit) + secondary accents. Sync also to snare, vocal onset,
   riser, bass note change, silence — not only the kick.
   Primary = new composition/action; secondary = gaze/angle/light
   change in-scene.
2. Per primary marker pick **one** sync type deliberately:
   internal / lyric / external. ≥half internal or lyric.
3. Clip prep is where sync is made: strip dead/held head/tail frames
   (anime holds drawings); clip starts already moving or on the exact
   anticipation frame; note each clip's **action-peak timestamp**
   in the sync map; time-remap so the peak frame lands within
   1 frame of the marker (speed the approach, ease into the peak).
   If the action cannot land without ugly speed, change the clip —
   never paper over with flash/shake.
4. Cut 2–4 frames **into** a movement, never after it settles
   (TASTE B2.3). Flow: motion direction/eyeline/screen position
   matched across cuts; alternate shot scale; ~30°+ angle change.
5. Build order: peak/drop → hook → outro/loop → verse/build filler
   last. Chronological assembly spends money shots early (B2.1).
6. Lip flap: no talking mouth under singing/voice unless matched —
   closed-mouth/profile frames, crop, or mask (B2.2).

---

## 5. Subdivision by energy (1 / 2 / 4 beats)

Cut rate is expression, not a constant (TASTE §2, B2.2; ROUTING
beats-per-clip sanity). Aim clip lengths: fast pure-edit 0.7–1.2 s,
aura/mass 1.2–2.5 s, lyrics 2–4 s, sad/cinematic 4 s+ — then convert
to beats at the measured BPM, never copy a preset's beat count onto
a different tempo.

| Section energy | Grid | Use |
|---|---|---|
| Dark/quiet beat, verse build | 4 beats (1 bar) or hold through | longer slower shots, tension |
| Chorus / main body | 2 beats | lively, readable — default montage rate |
| Drop / payoff burst | 1 beat, briefly | only for a few seconds; exhausting if sustained |
| Outro acceleration | 2 → 1 → ½ beat → final hold | shots shorten, then hold money/loop frame |
| Accent flash / stutter | ½ beat (eighth grid) | accents only, structural cuts stay on beat/bar |
| Syncopated cut | off-beat | ≤1 per phrase, internal-action paired, readable as intent |

Rules:
- Energy is a curve: hook → build → dark beat → drop/payoff →
  accelerating outro → loop (TASTE §2). Constant 1-beat cutting =
  no energy. Hard-sync drops/chorus; let verses breathe.
- Under ~0.4 s a picture cannot be read — 1-beat cuts above ~150 BPM
  need a face already known from the hook, or use 2 beats.
- Template slots: never stretch/shrink a slot to fit a clip (breaks
  sync); swap content inside slots (TASTE CapCut rules).
- `--energy-curve` style sequences (build long → drop short →
  accelerating outro → final hold) keep every centre on a beat —
  subdivision changes *which* beats, never *off* beats.

---

## 6. Velocity: slow point ON the beat

- Curve shape: rush in → brake (~0.2–0.3 s) → **slow moment with key
  frame ON the beat** → exit accelerating into the cut (TASTE B2.5).
  Slow point = transition centre = beat time; three names, one instant.
- Numbers: anchor 100%, slow 20–60% (0.1–0.5× on hero hits), fast
  kicks 150–160% short, rarely 200%+; old 2.4× ramps were too much
  (TASTE §3). Curve continuous, one direction, monotonic time-remap
  (the fixed `fast_reel.velocity_expr` family) — uneased speed jumps
  read as glitches; never stop dead or reverse unless rewind is the
  stated trick.
- Heroes only: ramp 1–3 moments per reel (phonk drops); plain cuts
  between. Every clip ramped = no contrast = no velocity feel.
  Elegant lyrics: no velocity, gentle phrase-end ease only. Voice:
  ramp only into the cold line's final word, then stillness.
- Slow floor needs frames: below ~50% without interpolation anime
  stutters; 50–70% often reads as stutter — commit slow (with
  interpolation on the slow point only, if available/approved) or
  stay near 100%. Slow-mo needs motion to slow (swing/jump/turn),
  never a stare; nothing still >1 s (TASTE §5).
- Verify: ramp list ≤3 with beat timestamps; frame-step the brake
  for duplicated frames; slow segment still visibly moving.

---

## 7. Lyrics: vocal onset vs beat — do not force lyrics onto the kick

Two grids coexist in a lyric reel and they are **not** the same grid:

- **Caption grid = vocal onset.** Real sung words, timed to measured
  vocal onsets (`vocal_onset.py` / faster-whisper word timestamps;
  WhisperX forced alignment optional upgrade — sung vocals are
  out-of-distribution for speech aligners, verify by ear). Report
  caption-word onset vs vocal onset offset in ms, like beat offset.
  Guessed lyrics = the 20% verdict (DdOt v1); never invent lines —
  unverifiable line → shorten window to a verifiable phrase or use
  hook words only (ROUTING non-negotiable 1).
- **Cut grid = beat/downbeat.** Picture cuts and transition centres
  stay on beats; lyric *meaning* syncs picture to word (eyes lyric →
  eye close-up; literal > metaphor > colour word > mood, TASTE B2.2).
- Singers phrase ahead/behind the kick by design (pickups, held
  notes, melisma). Snapping a caption to the nearest kick when the
  voice enters 150 ms early makes the caption *late against the
  voice* — the viewer hears the word, then reads it. That reads as
  bad sync even with perfect beat numbers.
- Priority when grids collide at a primary marker: drop/chorus entry
  → downbeat wins for the cut, caption still on vocal onset (they
  may legitimately differ by <½ beat). Verse line → vocal onset wins
  for caption and clip meaning; keep the cut on the nearest beat.
- Style follows song: elegant (Kalyani) = small serif low-centre,
  full lyrics, no pop spam; energetic lyric = word-pop low-centre,
  key word colour. Max ~2–3 words/line in lyric templates, readable
  in half a second; no read-ahead (TASTE B2.7/B2.8 family).
- `--lyrics-song-time` shifts song-time lines by −audio-start;
  re-verify after any audio-start change — changing the anchor
  invalidates every lyric timestamp until re-shifted and re-checked.

---

## 8. Verification numbers (no number, no send)

Re-measure the **finished file**, not the plan (SKILL.md §7):

1. **Per-transition beat offset**: for every transition centre,
   `offset_ms = (centre_time − nearest_intended_beat_time) × 1000`.
   Target **|offset| < 50 ms per transition**; report the full list
   (or min/median/max + worst offender), not one averaged number
   that hides a bad cut. 30 fps floor ≤16.7 ms — offsets of 20–40 ms
   usually mean phase error, not quantization; investigate.
   Reference good result: Gojo/Magenta fast_reel test, finished-file
   offset −23.3 ms at 102.00 BPM (SKILL.md).
2. **Phase re-check**: re-run onset-phase on the rendered audio;
   rendered phase vs planned phase difference reported in ms.
   Catches encoder delay / audio-start slip / loudnorm padding.
3. **Downbeat check**: drop/chorus/section cuts listed with bar
   position (beat 1 of bar?) — a cut 0 ms from beat 3 at a drop is
   a fail with a perfect offset number.
4. **Internal-sync check**: action-peak frame vs marker, within
   1 frame at primary hits (frame sheet + waveform).
5. **Lyric offset**: caption onset vs vocal onset per line, ms,
   target <50 ms, worst line named.
6. **Velocity check**: slow-point timestamps vs beat times, ms.
7. Plus the standing gates: `taste_check.py` (playable, static >1 s,
   cut density, loudness −14 LUFS), studio QC, eye gate frame sheet
   (correct character, upright, no burned subs), hook muted-readable.
8. Report format per reel: BPM (both methods + octave call), phase,
   audio-start + downbeat justification, beats-per-clip sequence,
   per-transition offsets, lyric offsets if any, taste gate result.
   "Beat synced" without numbers is a claim, not verification.

---

## 9. Failure modes that made edits feel "bad" — and fixes

### 9.1 Phase drift over a long song
BPM slightly wrong (e.g. 102.0 vs true 102.4) is invisible at 5 s and
~120 ms late at 60 s; full-song lyric reels (248 s Kalyani) drift
catastrophically under a fixed grid. Also: accumulating rounded clip
lengths drifts even with correct BPM.
**Fix:** measure BPM to ≥2 decimals on the shipped window; compute
all cuts from absolute beat times; for long/full-song reels re-anchor
phase per section (verse/chorus boundaries snapped to downbeats,
All-In-One-style structure map when available) and report offset at
start/middle/end, not only at the first cut. If end offset >50 ms,
the grid — not the clips — is rebuilt.

### 9.2 Compilation windows
1-hour phonk / Top-10 aura / playlist files contain many songs,
tempos, voice tags and watermarks. Whole-file BPM, or a window
straddling a track change, guarantees off-beat cuts somewhere.
**Fix:** one 12–20 s window inside one track (ROUTING), audio-start
on a downbeat just before a drop, BPM measured on that window only,
skip voice-tag/watermark windows, never both copies of a duplicated
song in one batch.

### 9.3 Slowed + reverb smearing transients
Slowed/reverb edits smear kick transients over 100+ ms; onset
detectors fire late or on the reverb tail, phase reads soft, and
cuts that are numerically "on" feel behind the hit. Tempo is already
slow — copying 6–8-beat sad presets makes clips lifeless.
**Fix:** measure phase on the *attack* (earliest consistent rise,
low-frequency onset), cross-check by ear tap; prefer 2 beats/clip
(long clip already); longer dissolves, velocity heroes rarer;
accept wider honest offset reporting rather than fake precision —
state the smear. Heavy bass is the point; don't over-cut it.

### 9.4 BPM octave error (half/double)
See §1. Symptom: cuts technically on-grid but energy frantic/sleepy,
faces unreadable or shots dragging; common in phonk/dembow.
**Fix:** mandatory octave check, clip-length sanity, tap test,
log the call. Changing octave = changing beats-per-clip, re-verify.

### 9.5 Clips starting mid-action / dead heads
Clip window starts after the action began, or on held/still frames:
the cut lands on the beat but nothing *happens* on the beat — reads
as no energy / bad sync. Same family: static portrait, zoom-pan over
a calm face, near-duplicate shots, same outfit/angle twice.
**Fix:** verified clip lists (`verified/<character>.json`) over blind
folder picks; strip dead heads/tails; start on anticipation or
already-moving frame; action peak noted and landed on marker (§4);
variety every cut (look/angle/outfit); taste_check freeze gate.
If the library has no clip whose action can land, say so — swap
moment/song window, don't flash/shake over it.

### 9.6 Audio-start off the downbeat (the 242 ms failure)
Uniform lateness on every cut; offset numbers all similar sign/size.
**Fix:** §2 anchor discipline; snap to phrase downbeat; re-verify
rendered phase (§8.2).

### 9.7 Cutting on every beat / constant energy
Frantic, exhausting, nothing hits; flash/shake spam on top.
**Fix:** §5 subdivision curve, dark beat before drop, effects only
when motivated, shake ≤0.2 on drops only (TASTE §2/§4).

### 9.8 Lyrics forced onto kick / guessed lyrics
Captions late against voice, wrong words, wrong style/place — the
20% verdict family.
**Fix:** §7 two-grid rule, measured vocal onsets, real lyrics only,
style matched to song (elegant small vs pop).

### 9.9 Transition longer than the beat / varied-every-cut
No clip ever fully present; shuffled xfade list reads machine-made.
**Fix:** §3 duration-vs-period check; one transition family, vary
once at phrase change; direction = motion direction.

### 9.10 Voice buried / robotic (voice mode)
Music grid perfect, voice flat or under the bed — user verdict
"where is the voice" / "sounds robotic".
**Fix:** voice clear above music (duck 3–6 dB, carve ~1–4 kHz,
loudnorm −14), emotional delivery or flag and ask for user's
recording; cuts follow voice pauses/punchline, music is a bed (§10.5).

---

## 10. Per-mode recipes

### 10.1 Montagem phonk (energy 5)
Heavy distorted 808/tamborzão, chopped vocal loop; never light/generic
phonk. Presets: `montagem-phonk`, `fast-beat`, `capcut-beat-sync-shake`,
`capcut-velocity-ramp` (ROUTING).
- Octave check mandatory; expect syncopated hits between grid lines —
  cut on downbeats/2-beat grid, let syncopation play inside the clip.
- Build 2 beats/clip → drop 1 beat burst → outro 2→1→½→hold.
- Velocity heroes ≤3 on drops, slow point on beat; shake/flash on
  drops only, ≤0.2. Hook words only (no sung line to caption).
- Anchor just before drop; money shot on drop downbeat; loop pose end.

### 10.2 Elegant Kalyani (energy 3, lyrics)
Reference style: real lyrics, warm grade, elegant character.
Presets: `lyrics-pop` / `outfit-change` / `capcut-karaoke-highlight`,
lyric style `elegant` (small serif low-centre) when taste calls for it.
- Two-grid rule (§7) is the whole game: captions on vocal onset,
  cuts on beats, picture means the sung word (literal first).
- 3–4 beats/clip (lyrics 2–4 s); full lyrics when user asks full
  song — then per-section phase re-anchor (§9.1), chorus built first.
- No velocity, no shake/flash spam; gentle dissolves 0.35–0.6 s,
  centres still on beats. End on phrase end, dissolve out.
- Character-consistent clips only; repetitive same-look shots were a
  named rejection — variety gate strict.

### 10.3 Telugu mass (energy 4)
Bright warm world, entry pose hook, big pop hook words.
Presets: `mass-dance-festival`, `capcut-speed-lines-anime`,
`lyrics-pop` only with verified real lines.
- 2 beats/clip default; dance/folk accents often syncopated — mark
  primary hits by ear (dhol/folk hits, vocal shouts), not kick only.
- Entry/mass pose on phrase downbeat; accelerating outro to pose hold.
- Telugu captions: check glyphs render; if font breaks, consistent
  transliteration, never mixed (ROUTING). Unverified lines → hook
  words only.
- Avoid dark villain/phonk grades — wrong colour world = wrong reel.

### 10.4 Slowed aura (energy 3, slowed+reverb)
Presets: `capcut-slowed-aura`, `capcut-dark-villain-aura` (beats→2).
- §9.3 protocol: attack-phase, ear cross-check, honest offsets.
- 2 beats/clip is already long; blurred/dark open resolving to stare;
  sparse menace words; heavy bass carries, cuts breathe.
- Velocity: at most 1–2 slow heroes; slow point on the (soft) hit;
  commit slow or stay near 100% — stutter zone is the enemy.
- Money shot last, hold it longest; loop on downbeat.

### 10.5 Voice (cold / motivational / story)
Presets: `voice-cold-monologue`, `voice-motivational`,
`story-cliffhanger`. Music = ducked bed (slowed phonk/cinematic, low).
- **Voice grid outranks beat grid.** Build backwards from punchline/
  cold line (TASTE B2.1); cuts on voice pauses and emphasis, caption
  lines timed to real pauses, voice ~10–17 dB above music bed,
  loudnorm −14 LUFS.
- Beat sync still applies to the bed's structure: bed anchored on a
  downbeat, section changes under line changes, final word + stare
  hold on a downbeat if the bed allows — never chop a word to hit a
  kick.
- Mouth still or matched, never lip-flapping against the line.
- Robotic/flat TTS = failure: flag, try another delivery, or ask for
  user's own recording. Pure-edit and story-voice modes never mixed.

---

## 11. Pre-send beat checklist (all boxes, every reel)

Measurement
- [ ] Window chosen inside one track/phrase; compilations windowed
- [ ] BPM + phase measured by two methods; agreement logged
      (phase ≤~20 ms, no octave disagreement) or ear-check flagged
- [ ] Octave (half/double) check done and logged — phonk mandatory
- [ ] Downbeat/bar phase identified (not assumed every-4 from start)

Anchor & grid
- [ ] `--audio-start` on phrase downbeat (or counted pickup, offset
      written); lyrics anchor = captioned phrase
- [ ] Beat 0 reel-time stated in one number; cuts computed from
      absolute beat times (no accumulated rounding)
- [ ] Beats-per-clip sequence follows energy curve (build/dark/drop/
      accelerating outro/hold); clip lengths sane for BPM (ROUTING)
- [ ] Transition duration < beat period; centre = beat (math §3);
      one transition family, direction = motion direction

Sync craft
- [ ] Sync map written pre-render: 5–12 primary + secondary markers,
      one sync type each, ≥half internal/lyric
- [ ] Action peaks noted per clip, land within 1 frame of markers;
      dead heads/tails stripped; no mid-action starts
- [ ] Flow: motion/eyeline/scale matched; variety every cut;
      no lip flap; ≤1 syncopated cut per phrase
- [ ] Velocity heroes ≤3 (phonk) / none (elegant); slow points on
      beats; no stutter-zone ramps; nothing still >1 s
- [ ] Lyrics (if any): real words, vocal-onset timed, NOT snapped to
      kick; style matches song; end on phrase end

Verification (numbers in report)
- [ ] Per-transition offset list, |offset| <50 ms each, worst named
- [ ] Rendered-file phase re-measured; drift checked start/mid/end
      (long songs: per-section re-anchor)
- [ ] Drop/section cuts confirmed on downbeats (bar position listed)
- [ ] Lyric onset offsets <50 ms (if lyrics); velocity slow-point
      offsets listed (if ramps)
- [ ] taste_check.py + studio QC + frame sheet eye gate passed;
      hook muted-readable; loudnorm −14; small faststart preview first
- [ ] Report states BPM (both methods + octave), phase, anchor,
      subdivision sequence, offsets — no bare "beat synced" claim
- [ ] Upload only on user's explicit yes for that file + caption

---

## Sources / cross-references
- Internal: `SKILL.md` §3/§7, SSS + 100x sections; `TASTE.md` §2–§5,
  Batch-2 B2.1–B2.5 + pre-render checklist; `templates/ROUTING.md`
  beats-per-clip sanity + music-pack routing; `GITHUB-HF-TOOLS.md`
  Batch 1 #4 librosa, #5 Beat This!, Batch 2 B2-7 All-In-One,
  Batch 3 B3-3 Basic Pitch (licenses/install gates as noted there).
- External craft (paraphrased only, URLs verbatim):
  https://rushilo.com/blog/sync-video-to-beat ·
  https://skilvault.com/skills/beat-sync-editing.html ·
  https://www.muvora.ai/guides/how-to-edit-a-music-video-to-the-beat ·
  https://hellothematic.com/how-to-sync-music-to-video/
- No code copied, nothing installed, no paid/copyrighted material.
  Tool adoption (librosa/Beat This!/All-In-One/Basic Pitch) still
  needs user approval before any install, per standing rule.
