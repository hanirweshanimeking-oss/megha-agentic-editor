# CAPCUT-AUDIO — CapCut audio tools, lessons mapped to our stack

> CapCut Batch 2C, 2026-12-16. **Style/workflow lessons only.** No CapCut
> assets, music, sound effects, fonts, voices or templates copied or
> downloaded; nothing paid, installed or downloaded. CapCut feature
> names/menus/plan gates vary by version, platform and region (sources
> below disagree with each other on free vs Pro for several tools, and
> one notes CapCut is not offered in India) — treat every "CapCut does X"
> below as "some current version does X", never as a promise about an
> app the user can open. Our pipeline stays ffmpeg + measured analysis.

Verified locally this batch (ffmpeg 8.1.2, `ffmpeg -filters`):
`atempo`, `rubberband`, `asetrate`, `aresample`, `afade`,
`sidechaincompress`, `sidechaingate`, `acompressor`, `loudnorm`,
`dynaudnorm`, `speechnorm`, `afftdn`, `arnndn`, `anlmdn`, `aecho`,
`chorus`, `flanger`, `equalizer`, `highpass`, `lowpass`, `bandpass`
all present. Presence ≠ quality — see honest gaps per feature.

Core taste law for all audio (TASTE.md / BEAT-SYNC.md §10.5):
**voice clear above music, pitch behaviour chosen deliberately, never
robotic.** A technically clean mix with a flat voice or buried lyric is
a fail the user has already named ("where is the voice", "sounds
robotic", captions not matching the song).

---

## 1. Auto beats / beat markers / Auto Cut Beat Sync

**CapCut (paraphrased):** select the music track → Beats → Auto
Generate/Auto Beat places yellow markers on the waveform at detected
beats; a sensitivity/density control trades more markers (faster cuts)
for fewer (slower, cinematic). Markers can be added by hand (tap/Add
Beat, desktop `M`) and deleted individually; clip edges snap to
markers. Auto Cut's Beat Sync mode goes further and trims/arranges the
clips onto the markers for you (mobile/desktop; sources say not web).
Guides warn auto markers are rarely perfect — keep strong hits
(drops/snares/accents), delete the rest, check sparse intros by ear.
Sources:
https://editlogic.io/how-to-automatically-sync-video-clips-to-a-music-beat-in-capcut/ ·
https://editatease.com/blogs/how-to-do-beat-sync-edit-in-capcut ·
https://www.muvora.ai/guides/how-to-make-a-music-video-in-capcut ·
https://store.hollyland.com/blogs/creator-hub/sync-audio-to-video-in-capcut

**Our equivalent — already stronger, keep it:** `BEAT-SYNC.md` protocol
is the grown-up version of this feature: BPM + phase + downbeat
measured by two methods and cross-checked (>~20 ms phase disagreement
or half/double octave disagreement = stop and ear-check), audio-start
anchored on a phrase downbeat, transition **centre** on the beat
(CapCut snapping a clip *edge* to a marker is external sync only),
sync map with ≥half internal/lyric sync, per-transition offset
reported in ms on the finished file. CapCut's "sensitivity" slider is
our subdivision choice (BEAT-SYNC §5: 4/2/1/½ beats by section energy)
— a taste decision per section, not one global slider.

**Honest gap:** convenience, not accuracy. CapCut gives a visual
waveform with draggable markers and one-tap Auto Cut draft; we have
numbers and JSON, no GUI. Auto Cut's clip *choice* is exactly what we
must not automate away — clip choice is where taste lives; an auto-cut
draft with wrong moments is the "bad editing" verdict with perfect
markers.

**Taste rules:** markers are candidates, not orders — cut on downbeats
for drops/chorus, let syncopation play inside the clip (phonk);
delete/ignore markers in verses so the energy curve breathes; manual
markers = our sync map (vocal entry, fill, pause, final hit), written
before render, not tapped in after.

## 2. Voice effects / voice changer (filters vs characters)

**CapCut (paraphrased):** two different things share one panel.
*Voice filters* recolour the existing voice — deep/low/high, echo,
electronic/robot, megaphone, lo-fi/vinyl style EQ-and-texture presets,
with pitch/timbre sliders in some versions. *Voice characters*
re-synthesise the performance into a different persona (chipmunk, elf,
robot, cute/deep narrator types), plus a speech-to-song novelty that
turns spoken rhythm into a melody. Effects apply to recorded audio and
to generated TTS alike. Sources:
https://www.capcut.com/tools/voice-filters ·
https://www.capcut.com/resource/audio-extractor-from-mp4 ·
https://discover.oreateai.com/discover/transform-audio-using-capcut-pc-voice-effects-and-ai-modulation ·
https://capcutguide.com/how-to-change-pitch-in-capcut/

**Our equivalent (filters only, partial):**
- Pitch/timbre shift, timing unchanged: `rubberband=pitch=<factor>:formant=preserved`
  (verified present; `formant=preserved` is the option that keeps a
  small shift from turning chipmunk/boomy). Semitones → factor
  `2^(n/12)`; ±2–3 semitones is the believable zone.
- Deep/cold emphasis without pitch tricks: `equalizer` low-shelf
  warmth + `highpass=f=80` cleanup + `acompressor` for density —
  presence, not a new voice.
- Megaphone/telephone: `highpass` + `lowpass` band-limiting
  (~400 Hz–3 kHz) + slight `acompressor` drive. Echo/space: `aecho`
  (discrete echoes — an effect, **not** true reverb; no impulse-response
  asset is in our stack). Robot/electronic: `chorus`/`flanger` give a
  metallic sheen only.

**Honest gap — big:** voice *characters* have no equivalent here.
Rubberband shifts pitch/formants of the same performance; it cannot
re-synthesise a convincing elf/robot/narrator persona, and pushing it
past a few semitones produces exactly the artefacts the user rejects.
The open-source conversion route (RVC / OpenVoice V2, MIT code) is
consent-gated in `GITHUB-HF-TOOLS.md` B3-9: user's own voice or written
permission only, never a voice actor/anime character clone, labelled
AI. Speech-to-song: no equivalent, no need — novelty that fights the
cold-monologue mode.

**Taste rules:** never robotic is the law — a robot/echo filter is a
deliberate joke/horror beat for one line, never the narrator. Ayanokoji
mode = calm, cold, controlled *human* delivery (pauses, final-word
weight), achieved by performance/TTS take choice, not by a "deep"
preset. If a line needs a character we cannot do honestly, say so and
ask for the user's own recording instead of shipping a shifted fake.

## 3. Voice isolation / enhance voice / noise reduction

**CapCut (paraphrased):** desktop Audio → Basic → Isolate voice
(keep-vocal / remove-vocal, §4) sits beside Enhance voice (clarity,
level, echo/click cleanup) and Noise reduction (steady fan/hum/hiss).
Sources distinguish them: isolation separates a voice from a *mix*,
noise reduction attacks *steady* background, enhance polishes a voice
that is already separate. Some surfaces are Pro-gated at export.
Sources:
https://www.capcut.com/resource/voice-isolator ·
https://www.capcut.com/resource/tools-to-separate-speech-from-background-music-in-video-editor-vs-stem-splitter

**Our equivalent (steady-noise + polish only):**
- Steady hiss/hum: `afftdn` (FFT denoise) or `anlmdn` (non-local
  means), mild settings, A/B by ear. `arnndn` (RNN speech denoise) is
  present in the build but needs an external model file we do not have
  / have not license-checked — **not** an available tool until that is
  resolved, do not plan on it.
- Polish: `highpass=f=80..100`, gentle `equalizer` presence,
  `acompressor`, `speechnorm`/`dynaudnorm` for level evenness, then
  mix-level ducking (§8) and `loudnorm` (§8). This is "enhance" as
  engineering, not AI restoration.

**Honest gap:** no AI voice *restoration* — echoey room, mouth clicks,
clipped phone recording stay mostly as recorded; over-denoising with
`afftdn` makes voices watery/robotic, which fails the voice bar
faster than honest room tone. Prevention beats cure: ask for a clean,
close recording; a quiet room take + light polish beats heavy cleanup.

**Taste rules:** denoise until hiss stops distracting, then stop —
consonants first. Never denoise a lyric/music track to "clean" it;
that smears transients and phase (BEAT-SYNC §9.3 family).

## 4. Audio separation (keep vocal / remove vocal; extract audio)

**CapCut (paraphrased):** three confusable actions: *Extract/Separate
audio* merely detaches the intact soundtrack to its own track (still
mixed); *Isolate voice* estimates vocal vs accompaniment inside one
mixed track — keep-vocal for dialogue/acapella, remove-vocal for an
instrumental bed; dedicated stem splitters (multi-instrument) are a
different tool class. Separation is estimation, never recovery of the
original studio stems; check residual music, consonants, lip-sync.
Desktop Pro feature per sources; web/mobile surfaces differ. Sources:
https://www.capcut.com/resource/tools-to-separate-speech-from-background-music-in-video-editor-vs-stem-splitter ·
https://editfixer.com/2026/11/28/how-to-isolate-vocals-in-capcut/

**Our equivalent:** extract/detach = trivial ffmpeg stream copy/map.
True separation = **no clean adopted tool.** Per `GITHUB-HF-TOOLS.md`:
Demucs (Batch 1 #15) is MIT code but its pretrained weights are
flagged not-MIT / scientific-purposes-only (non-commercial training
data), repo unmaintained — personal analysis only with eyes open,
never a pipeline dependency or commercial ship; All-In-One (B2-7)
inherits that flag through its Demucs/madmom stack. Nothing installed;
any adoption needs user approval + license re-check at download time.

**What we do instead (and why it is usually better):** we work from
user-supplied song files and known lyrics, so separation is rarely
needed: vocal *timing* comes from faster-whisper word timestamps +
`vocal_onset.py` on the full mix (BEAT-SYNC §7 two-grid rule), beat
grid from the full mix (Method A spectral-flux, librosa/Beat This!
cross-check candidates). If a bed without vocals is truly needed, the
honest routes are: user supplies the instrumental, or a flagged
personal-analysis separation whose artefacts are auditioned and
disclosed — never silently shipped.

**Taste rules:** a separated vocal with watery artefacts under a cold
line fails "never robotic"; a remove-vocal bed with ghost singing
under new narration is worse than a quieter original mix ducked
properly. Separation output is a hint track for timing analysis first,
a publishable stem only after an ear gate.

## 5. Text-to-speech

**CapCut (paraphrased):** type a script, pick from a large voice
library (male/female/character, languages/accents, emotion/age
filters in some surfaces), generate narration on the timeline, then
optionally run it through voice changer, fades, noise reduction.
Character/novelty voices (robot, chipmunk, deep narrator, echo) are
marketed beside natural ones. Sources:
https://www.capcut.com/tools/tiktok-ai-voice ·
https://www.capcut.com/resource/funny-text-to-speech ·
https://www.capcut.com/resource/best-ai-voice-generator

**Our equivalent (split by language/license, `GITHUB-HF-TOOLS.md`):**
Kokoro-82M (B2-4, Apache-2.0 weights, English-first — the Ayanokoji
candidate); Piper (B2-9, GPL engine, Hindi/Telugu possible but
*per-voice* license — only a named, verified-license voice, never a
research/non-commercial-derived one); Indic Parler-TTS / IndicF5
(B3-8, Apache/MIT but HF-gated, T4-class, quality mixed in reports).
None installed; each needs approval + a one-line A/B before any batch.

**Honest gap:** no one-tap library of dozens of expressive voices, no
emotion dial. Our emotion comes from script punctuation, line breaks
(pauses), take selection and mix — slower, and the reason takes must
be auditioned, not batch-trusted. Hindi/Telugu naturalness is the
weakest link; the user's own recorded voice will beat every option
above for emotion.

**Taste rules:** never robotic, never flat — calm/cold ≠ monotone:
varied pace, a deliberate pause before the cold word, final-word
weight (TASTE voice gate). Short lines beat long paragraphs. Voice
mode only; pure edits get no voice, ever (modes never mixed). Do not
claim a character voice clone; an original narrator timbre, labelled
where required.

## 6. Auto captions / auto lyrics

**CapCut (paraphrased):** Captions → Auto captions → choose audio
source + spoken language → Generate; speech recognition (cloud, in
sources) writes timed caption blocks on their own track, editable in
batch, restylable with templates (incl. word-at-a-time highlight),
translatable, exportable as SRT/TXT on some surfaces. Sibling options:
manual captions, upload caption file, Auto lyrics for songs. Errors
cluster on names/numbers, accents, fast speech, noise; plan gating
(free vs Pro) is inconsistent across CapCut's own pages per sources.
Sources:
http://www.capcut.com/resource/how-to-generate-automatic-captions-and-correct-recognition-errors ·
https://vid-hub.com/blog/how-to-add-auto-captions-in-capcut ·
https://auto-caption.app/guides/capcut-auto-captions

**Our equivalent — stricter by design:** faster-whisper (Batch 1 #2,
MIT, CPU int8, word timestamps) + **real known lyrics force-aligned**
to those times + `vocal_onset.py`; captions authored as ASS
(pysubs2/libass, B2-1) with karaoke `\k`/word-pop on the vocal onset,
one style block per preset (elegant small serif vs energetic pop —
style matched to song, CAPTIONS.md). WhisperX forced alignment is the
optional upgrade if word times prove loose (sung vocals are
out-of-distribution; verify by ear).

**Honest gap:** no cloud recogniser convenience, no auto-translate,
no template gallery — and deliberately so: ASR-guessed lyric text is
the named 20%-verdict failure. Auto lyrics from any tool is a *timing
hint*, never caption text. Unverifiable line → shorten the window to a
verifiable phrase or hook words only (ROUTING non-negotiable).

**Taste rules:** caption grid = vocal onset, cut grid = beat — never
snap a caption to the kick (BEAT-SYNC §7); report caption-vs-vocal
offset in ms, worst line named; max ~2–3 words/line in lyric
templates, no read-ahead, safe-area checked on contact frames.

## 7. Sound-effects library (categories) vs our synthesis

**CapCut (paraphrased):** a built-in browsable/searchable SFX library
sorted by theme/scene/vibe/action/purpose — categories named in
sources include Magic, Laugh, Transition, Fight, Horror (plus
whoosh/pop/ding-style staples in guides); each placed effect can be
adjusted for volume, speed, pitch, fade and reverse; newer surfaces
advertise AI-suggested/generated effects matched to motion/scene.
Library licensing is described as cleared for CapCut-made videos,
with commercial/off-platform terms varying by track/region in guides.
Sources:
https://www.capcut.com/tools/sound-effects ·
https://sfxreels.com/how-to-add-sound-effects-in-capcut/ ·
https://aifordigitalmarketing.com/blog/capcut-music-library-guide

**Our equivalent:** `SFX.md` — 10 original synthesized recipes (whoosh,
impact/sub, riser, downlifter, glitch, sparkle, heartbeat, vinyl bed,
shutter click, bass tail), all ffmpeg lavfi noise/sine math, no
samples, commercially ours, each with peak offset, mix level ladder
(drop ≈ −13 dB, transitions ≈ −20 dB, details −26…−32 dB) and
placement math (`adelay = sync − peak_offset`). Category thinking
transfers: Transition→whoosh/riser/downlifter, Fight→impact/bass
tail, Horror→heartbeat/glitch, Magic→sparkle, texture→vinyl.

**Honest gap:** breadth. No laugh/crowd/anime-voice sting/foley
library, and we must not copy CapCut's — a needed sound outside the
10 recipes is synthesized new, user-supplied, or properly licensed,
in that order. AI-generated SFX models surveyed in B3 are mostly
non-commercial/gated (Tango/AudioLDM/Stable Audio flags) — not
adopted; synthesis is the clean route.

**Taste rules (SFX.md ground rules, unchanged):** sound follows
picture — no visual cause, no SFX; one sound per moment (transient +
body + tail max); riser ends exactly on the drop; never over a
lyric/voice onset (peak ≥80–120 ms clear); density by mode (phonk =
primary hits only, elegant = 2–3 soft details, voice = ticks/whoosh
only where text/action moves); silence before the biggest reveal
beats any riser, once per reel.

## 8. Fade, volume keyframes, ducking, loudness

**CapCut (paraphrased):** per-clip volume, fade-in/out durations
(guides suggest ~0.5–1 s for music), volume keyframes (four per
spoken section: full → ducked → ducked → full) as the dependable
manual ducking route; some versions/Pro add automatic ducking that
lowers music when speech is detected; split-and-lower with short
fades is the quick fallback. Guides warn about pumping when release
is too fast or ducking reacts to every breath — bridge gaps under
~1 s. Sources:
https://www.scientificdev.net/courses/capcut-from-basics-to-professional/music-sfx-and-ducking/ ·
https://blog.tribute.co/capcut-music-editor/ ·
https://sfxreels.com/how-to-add-sound-effects-in-capcut/

**Our equivalent:**
- Fades: `afade=t=in/out` (curve options exist; default linear is
  fine for short fades, use longer ~1.5 s musical fade-out ending on
  a bar line per TASTE §8 — music never cuts abruptly).
- Keyframed volume: `volume='<expr>':eval=frame` with time-based
  expressions (the SFX.md riser swell already uses this pattern), or
  split-and-lower segments with `afade` joins — same shape as
  CapCut's four-keyframe envelope, computed instead of drawn.
- Automatic ducking, better: `sidechaincompress` keyed by the voice
  (or hero SFX) — tested template in SFX.md (threshold/ratio/attack
  5 ms/release ~220 ms), music ducked 3–6 dB under voice, voice
  ~10–17 dB above the bed overall, ~1–4 kHz carved by level/EQ so
  consonants clear. Sidechain hears the actual voice; it cannot be
  fooled by a breath the way a speech detector can, but threshold
  must be calibrated to the key level (see test below).
- Loudness: `loudnorm` to −14 LUFS integrated, true peak ≤ −1 dBTP,
  `alimiter=limit=0.89` on the final mix; pyloudnorm (B2-2) as the
  measuring gate incl. voice-vs-bed gap as a number. Never loudnorm
  a phonk edit so hard the drop's dynamics flatten — report LRA.

**Honest gap:** none functionally; the gap is tactile (drawing
envelopes vs writing expressions). Our numbers are reproducible and
reportable, which the taste gate prefers.

**Taste rules:** levels first, ducking second; pumping you can hear =
ratio/threshold wrong; bridge short pauses (release ~220 ms, don't
chase breaths); fade-out on a phrase/bar end, low end falls away;
phone-speaker check mandatory — voice/lyrics intelligible at normal
volume or the mix fails regardless of LUFS.

## 9. Speed / pitch (three different operations, do not confuse)

**CapCut (paraphrased):** clip Speed slider with a Pitch setting in
the same panel (labels vary: Pitch / Change audio pitch / Keep
pitch): pitch can follow speed (tape-style — slower = deeper,
faster = chipmunk) or stay put while tempo changes; separate pitch
controls in Voice changer shift pitch at unchanged timing, but
without a semitone readout. Slowed+reverb recipe in guides: ~0.8×
speed, pitch dropping with it (≈4 semitones at 0.8×), plus a
reverb/room effect where the version offers one. Sources:
https://terastudio.co/blog/slowed-and-reverb-in-capcut/ ·
https://terastudio.co/blog/change-pitch-in-capcut/ ·
https://slowandreverb.com/vs-capcut ·
https://capcutguide.com/how-to-change-pitch-in-capcut/

**Our equivalent — all three, with exact numbers CapCut hides:**
| Want | Chain | Notes |
|---|---|---|
| Tempo change, pitch preserved | `atempo=<0.5..100>` (chain two for <0.5) or `rubberband=tempo=<f>:pitch=1:formant=preserved` | atempo = WSOLA, fast, fine for small changes; rubberband cleaner on voice/music, slower |
| Tape-style speed+pitch (slowed / nightcore) | `asetrate=<sr*f>,aresample=<sr>` | f=0.8 → pitch ×0.8 ≈ −3.9 semitones, duration ÷0.8; the slowed-aura sound |
| Pitch shift, timing preserved | `rubberband=pitch=2^(n/12):formant=preserved` | exact semitones; believable ±2–3 st on voice |
| Slowed + space | tape chain above + `aecho` (short, low wet) | **gap:** aecho is discrete echo, not hall reverb; keep wet low or skip — smeared lyrics fail taste |

**Honest gap:** true reverb (convolution needs an impulse-response
asset we don't hold/license-check; algorithmic reverb quality in
ffmpeg is limited) and CapCut-style one-slider convenience. Extreme
tempo (≤0.5× pitch-preserved) artefacts on both stacks — commit to
tape-style for slowed aura, where the pitch drop *is* the aesthetic
(BEAT-SYNC §10.4: attack-phase measurement, 2 beats/clip, honest
offsets because transients smear).

**Taste rules:** pitch behaviour is a deliberate choice stated in the
report ("0.8× tape, pitch drops" vs "0.8× pitch-preserved") — never
an accidental chipmunk/deep voice; voice lines are never sped up to
fit a slot (re-record/shorten the line); slowed tracks get fewer,
longer clips, not copied fast presets.

---

## Test results (2026-12-16, ffmpeg 8.1.2, synthetic, /tmp only, deleted)

Two chains, sine sources only (no real audio, nothing kept):

**Chain 1 — pitch-preserved tempo (440 Hz sine, 2.0 s, tempo 0.8):**
- `atempo=0.8` → 2.495 s, dominant frequency in middle second
  **440.0 Hz** (FFT check) — pitch preserved, duration ×1.25 as
  expected (small WSOLA edge trim vs ideal 2.500 s).
- `rubberband=tempo=0.8:pitch=1:formant=preserved` → 2.500 s,
  **440.0 Hz** — pitch preserved, exact duration.
- Verdict: both work in this build; rubberband for voice/music
  quality, atempo for quick/small adjustments.

**Chain 2 — fade + sidechain duck + loudnorm measure:**
220 Hz "music" (afade in 0.5 s, out from 3.5 s) + 880 Hz "voice"
present 1–3 s keying `sidechaincompress=threshold=0.1:ratio=8:attack=5:release=220`,
`alimiter=limit=0.89`. Band-amplitude measurement (Goertzel):
music 220 Hz amplitude 0.562 pre-voice → **0.143 during voice
(−11.9 dB)** → 0.518 post-voice (release recovers); voice 880 Hz
0.562 during its window; fade-out window RMS well below mid RMS.
`loudnorm=I=-14:TP=-1` measured the mix and reported
`output_i=-14.22 LUFS` — filter chain functional end to end.
- **Calibration lesson (the honest part):** −11.9 dB is *more* duck
  than the 3–6 dB taste target — a hot synthetic key + ratio 8
  over-ducks. On real mixes, set threshold from the actual voice
  level and ratio 3–4 for voice (SFX.md), then verify the duck depth
  as a number; do not copy test settings blind. First attempt with a
  quiet key ducked only −1.7 dB — same lesson from the other side:
  sidechain depth is a level-calibration result, not a preset.

All test files were created under `/tmp/capcut-audio-test/` and
deleted after measurement; nothing was added to the workspace except
this file.

## Quick map (feature → ours → gap)

| CapCut feature | Our equivalent | Honest gap |
|---|---|---|
| Auto beats / markers | BEAT-SYNC protocol (two-method, downbeat, ms offsets) | No GUI/Auto Cut draft; clip choice stays human (by design) |
| Voice filters | rubberband pitch/formant, EQ, band-limit, aecho | Texture only; artefacts past ±3 st |
| Voice characters / speech-to-song | — (RVC/OpenVoice consent-gated, B3-9) | No persona re-synthesis; never clone unconsented |
| Enhance / noise reduction | afftdn/anlmdn mild + EQ/comp/speechnorm | No AI restoration; arnndn needs unchecked model file |
| Voice isolation / separation | Extract = ffmpeg; timing via faster-whisper on mix | Demucs weights license-flagged (GITHUB #15); no clean separator adopted |
| Text-to-speech | Kokoro (EN) / Piper / Indic Parler candidates | No voice library/emotion dial; Hindi/Telugu weakest; none installed |
| Auto captions / lyrics | faster-whisper + real-lyrics force-align + ASS | No cloud ASR/translate; ASR text never trusted as lyrics |
| SFX library categories | SFX.md 10 synthesized recipes + level ladder | No breadth (laugh/crowd/foley); synthesize or license, never copy |
| Fade / keyframes / auto-duck | afade, volume expressions, sidechaincompress, loudnorm −14 | None functional; calibrate duck depth, report numbers |
| Speed / pitch / slowed+reverb | atempo, rubberband, asetrate tape chain | No true reverb; extreme stretch artefacts |

Standing rules unchanged: no CapCut assets/music/fonts/voices copied,
no paid tools, no installs/downloads without user approval, named
songs user-supplied, voice clear above music, pitch behaviour
deliberate, never robotic, upload only on the user's yes.

---

## B18-B addendum — 2026-12-16: voice-changer categories, beat markers, audio duck

> Continuous-integration research, **style/workflow lessons only,
> paraphrased**. No CapCut assets, voices, music, effects, templates or
> presets copied/downloaded; nothing paid or installed. Names, menus,
> grouping and free/Pro availability differ across mobile/desktop/web,
> version and region — below is a category map, not a promise that a
> given build exposes every control. This addendum refines §§1, 2 and 8;
> where it adds a number, the number is a starting point to verify by
> ear/measurement on our render, never a preset to copy blind.

### B18-B.1 Voice changer — read it as three families, not one effect

CapCut sources split the panel three ways, and the split is the lesson:

1. **Voice filters — recolour the same performance.** The speaker stays
   recognisably themselves; EQ/texture/space changes. Sub-families in
   sources: pitch/weight (deep, low, high), medium simulation
   (megaphone, telephone, lo-fi/vinyl — mostly band-limiting plus
   distortion/noise), synthetic texture (electronic, robot, synth),
   and space/motion (echo, tremble). Mobile surfaces reportedly group
   the same idea as basic / funny / synth / retro. Some builds add a
   strength/intensity slider: low strength keeps intelligibility with a
   hint of texture, full strength masks the original voice.
2. **Voice characters — re-synthesise into a persona.** Chipmunk/elf
   (high, comic), deep/giant/monster/horror (low, weighty), trickster/
   bestie-style social personas, gender-swap presets. This is model
   work, not a slider on the original timbre — timing and some
   expression carry over, identity does not.
3. **Speech-to-song — rhythm remapped to melody.** A novelty transform
   of spoken cadence; neither narration nor singing we would ship.

**Mapping to our stack (unchanged from §2, sharpened):**
- Filters: partially reproducible — `rubberband` pitch/formant for
  small deliberate shifts (±2–3 semitones believable), EQ + band-limit
  for megaphone/telephone, `aecho` for discrete echo, `chorus`/
  `flanger` for a metallic sheen. Strength-slider thinking transfers
  as **wet/dry discipline**: render the effect, mix it under the dry
  voice, raise only until the beat reads — never 100% wet by default.
- Characters: **no equivalent.** Pitch-shifting harder does not become
  a persona; it becomes the artefact the user already rejects as
  robotic. Consent-gated conversion (RVC/OpenVoice, §2) remains the
  only route and only for the user's own/permissioned voice.
- Speech-to-song: no equivalent, no need; it fights both pure-edit
  mode (no voice) and cold-monologue mode (human delivery).

**Taste gate:** category choice is a story decision stated before
render — filter for a one-line joke/horror/phone beat, character never
faked, narrator always human and clear. If the requested persona
cannot be done honestly, say so and ask for the user's recording
instead of shipping a shifted imitation.

Sources (paraphrased):
https://www.capcut.com/resource/how-to-change-your-voice ·
https://www.capcut.com/tools/voice-filters ·
https://www.capcut.com/resource/best-voice-changer ·
https://discover.oreateai.com/discover/transform-audio-using-capcut-pc-voice-effects-and-ai-modulation

### B18-B.2 Beat markers — candidates with failure modes, not a grid

Refinement of §1 from this batch's sources:

- **Two marker sources, kept separate:** auto-generated markers
  (density/sensitivity trades marker count for pace) vs manual markers
  tapped/pressed (`M` on desktop in some builds) while listening.
  Manual markers encode *intent* — downbeat, drop, fill, vocal entry,
  final hit; auto markers encode *detection* only.
- **Named failure modes:** detection locks onto hi-hats or vocals
  instead of the main pulse; sparse/quiet intros get markers where no
  beat is felt; dense settings mark subdivisions the edit should let
  play inside a clip (phonk syncopation); a marker on a clip *edge*
  still leaves transition-centre alignment unsolved (§1).
- **Curation is the workflow:** keep strong hits, delete the rest,
  vary density by section (every beat at the drop, every 2–4 in calm
  sections), nudge a frame or two early only if the rendered cut
  *feels* late — then report the offset, do not hide it.
- **Auto Cut / Beat Sync** (where offered) additionally trims/arranges
  clips onto markers, with sensitivity/minimum-duration options in
  some builds. That automates clip *choice and duration*, which is
  exactly where taste lives; treat any such draft as raw material to
  re-cut, never as the edit.

**Our equivalent stands:** BEAT-SYNC two-method BPM/phase/downbeat
measurement, sync map written before render, transition centre on the
beat, per-transition ms offsets on the finished file. The transferable
CapCut habit is only the curation loop — generate candidates, delete
aggressively, keep a sparse intentional map.

Sources (paraphrased):
https://editlogic.io/how-to-automatically-sync-video-clips-to-a-music-beat-in-capcut/ ·
https://editatease.com/blogs/how-to-do-beat-sync-edit-in-capcut ·
https://store.hollyland.com/blogs/creator-hub/sync-audio-to-video-in-capcut ·
https://www.asendify.co/blog/how-do-i-use-capcut-beat-sync-for-faster-cuts-on-reels/

### B18-B.3 Audio duck — trigger, baseline, envelope, conflicts

Refinement of §8; four checks, in order:

1. **Trigger direction.** Ducking is applied to the *music* clip and
   keyed by the *voice* track. Applied to the wrong layer, or with no
   designated voice source, it does nothing audible — the most common
   "auto ducking doesn't work" cause in guides. Our analogue:
   `sidechaincompress` key input must be the voice/hero stem, and the
   report should name key, threshold and measured duck depth.
2. **Baseline before ducking.** Ducking is relative; it cannot fix a
   wrong resting balance. Guides converge on music far below voice
   under speech (roughly 10–20% of its own full level, i.e. music
   ~15–20 dB under the voice as a starting region) and allowed back
   up in pauses/montage. Our numbers stay §8's: set levels first,
   duck 3–6 dB from an already-sane bed, voice clearly above music,
   verify on a phone speaker.
3. **Envelope shape.** Manual route = four points per spoken section
   (full → ducked → ducked → full) with ~0.3–0.5 s ramps; instant
   drops sound broken, slow ramps sound muddy. Automatic route needs
   attack fast enough to clear the first consonant and release slow
   enough (~200–300 ms region) to bridge short mid-sentence pauses
   instead of pumping on every breath. Optional refinement from
   guides: duck a high-pass/low-shelf on the music with the volume,
   so bass rumble leaves with the level and returns with it.
4. **Automation conflicts.** Manual volume keyframes and auto ducking
   on the same clip fight each other and pump. One system per clip:
   either the computed envelope (`volume` expression / split-and-lower)
   or the sidechain — never both stacked without measuring the result.

Sources (paraphrased):
https://editlogic.io/capcut-auto-ducking-music-voiceover/ ·
https://editlogic.io/capcut-background-music-too-loud-over-voiceover/ ·
https://capcutguide.com/capcut-audio-mixing/

### B18-B.4 Honest gaps (consolidated, 2026-12-16)

- **Voice characters / speech-to-song:** no persona re-synthesis in
  our stack; filters only, artefacts past a few semitones, never a
  clone of a voice actor/anime character, consent-gated conversion
  only (§2). A "deep narrator" preset is not a substitute for human
  cold delivery with pauses and final-word weight.
- **Beat markers:** no visual waveform GUI, no draggable markers, no
  one-tap Auto Cut draft — numbers, sync map and ms reports instead.
  Accuracy is not the gap; convenience and instant visual feedback
  are. Clip choice remains human by design.
- **Audio duck:** no functional gap — sidechain + computed envelopes
  cover auto and manual routes — but depth is a calibration result,
  not a preset (§8 test: −11.9 dB over-duck from a hot key, −1.7 dB
  from a quiet one). Unmeasured ducking is unfinished work.
- **Platform truth:** feature presence, naming and plan gates vary by
  CapCut surface/version/region, and sources note CapCut is not
  offered in India — nothing above assumes the user can open CapCut;
  every lesson is mapped to ffmpeg/measured analysis before use.
- **Standing rules unchanged:** style lessons only, no CapCut assets/
  voices/music/fonts copied, no paid tools or installs without
  approval, named songs user-supplied, voice clear above music, pitch
  behaviour deliberate, never robotic, upload only on the user's yes.

---

## B42-C addendum — 2026-12-16: beat-marker / auto-beat workflow, operational layer

> Style/workflow lessons only, paraphrased, original guidance. No CapCut
> assets, music, templates or presets copied/downloaded; nothing paid or
> installed. This addendum does **not** restate §1 / B18-B.2 (auto vs
> manual markers, sensitivity, delete-most curation, Auto Cut caution);
> it adds the layer those sections lacked: marker taxonomy, placement
> order, downbeat-vs-beat decisions, a manual-correction diagnostic,
> our measured-grid numbers, marker→cut/hero/caption rules, and
> phonk-octave / swing failure modes. CapCut menus, marker colours,
> density labels and free/Pro gates disagree across sources and
> surfaces — every CapCut claim below is "some version, per guides",
> never a promise about an app the user can open (sources also note
> CapCut is not offered in India).

### B42-C.1 Folklore flags — guide claims to treat as unverified

Flag these wherever they appear in editing advice; none is a measured
fact about CapCut's detector or about perception:

- **"Markers land within a few ms / exactly on the beat."** No source
  publishes CapCut's algorithm, training data or error distribution.
  Onset-based detection in general can be tight on steady drums and
  wrong on syncopated/rubato material — that is a property of the
  method family, not a CapCut accuracy figure. Our substitute: report
  our own deviation in ms (B42-C.5), never borrow a guide's confidence.
- **Density labels** ("Light/Intense", "Beats 1 / Beats 2", a
  sensitivity slider) are named inconsistently across guides, with no
  agreed mapping to markers-per-bar. Treat density as an unlabelled
  knob: judge the resulting marker spacing, not the label.
- **"One marker every 1–3 s is clean/watchable"** and similar spacing
  recipes are taste folklore. At 150 BPM a beat is 0.40 s; a 2-beat
  clip is 0.80 s and can be exactly right for phonk, while 3 s can
  drag. Spacing follows section energy and clip readability
  (BEAT-SYNC §5), not a universal seconds rule.
- **"Cut a frame or two early — it feels more natural."** Sometimes
  true for a specific transition (a long dissolve's perceptual centre
  is not its midpoint), false as a blanket offset: applied blindly it
  manufactures a uniform early bias. Our rule: transition *centre* on
  the beat first, then a named, reported per-transition nudge only if
  playback feels late (§1, B18-B.2) — the nudge is data, not folklore.
- **"Auto grid is 90% there, just clean up."** Percentage is invented.
  The failure rate depends entirely on the track (steady four-on-floor
  vs dembow/slowed phonk); assume nothing, audit start/middle/end.
- **Marker colour/shape as meaning** (yellow dots/diamonds, blue ticks
  in different guides): colour encodes nothing musical. A marker is
  not labelled downbeat vs beat vs accent by the tool in any source —
  that classification is the editor's job (B42-C.3).

### B42-C.2 Marker taxonomy — name every marker before using it

CapCut-style workflows collapse everything into one undifferentiated
dot. Our sync map keeps five kinds separate, because each obeys a
different rule downstream:

| Kind | What it is | Source | May drive |
|---|---|---|---|
| Grid beat | `phase + n·T`, the steady pulse | measured grid (B42-C.5) | structural cuts, clip lengths |
| Downbeat | beat 1 of the bar / phrase reset | grid + bar-phase decision (B42-C.3) | section starts, drop, hero entry, audio-start |
| Accent | a hit that stands out (snare, 808 stab, fill, silence-then-hit) | onset list / ear | internal sync, effect accent, one deliberate off-grid cut |
| Vocal onset | singer actually starts a word/phrase | `vocal_onset.py` word times | captions only — never cuts by default |
| Intent marker | reveal, final hit, pause, lyric punch word | written sync map before render | hero placement, hold length, ending |

Rules: a marker with no kind named does not get a cut; accent and
vocal markers never silently promote themselves to grid beats; if an
accent repeats every bar at the same offset it is groove (B42-C.7),
not a new grid.

### B42-C.3 Downbeat vs beat — the decision CapCut does not make

Guides agree on the workflow shape (generate markers, prune to strong
hits, snap clip edges) and on the blind spot: the detector marks
*pulse*, not *bar position*. Cutting on a beat but the wrong beat of
the bar feels off even with perfect ms numbers — a bar-phase error,
not a BPM error (BEAT-SYNC §0).

Placement order that respects that (original guidance, mapped to us):

1. **Anchor first.** Find one unambiguous downbeat by ear/structure:
   section reset, chord change, kick pattern restart, drop. In our
   stack this is the audio-start decision — `fast_reel.pick_audio_start`
   only considers starts every 4 beats from the measured phase
   (phrase-aligned candidates) and picks the highest-energy window;
   the +20 ms added there puts the kick *peak*, not the grid line, on
   the first cut (verified in nice-edit v2, per code comment). Note
   the assumption inside that: "every 4 beats from phase" presumes
   4/4 and that phase itself sits on a downbeat — write that assumption
   in the report; it is not measured by `measure_beat_grid`.
2. **Grid second.** Beats fill in at period `T = 60/BPM` from the
   anchor. Check markers at start, middle and end of the window —
   agreement at the start only proves the anchor, not the tempo.
3. **Accents third.** Add snare/fill/vocal-stab markers by ear/onset
   list; these decorate the grid, they do not move it.
4. **Prune last, by section.** Downbeats carry drops/chorus/hero;
   plain beats carry verse montage at 2–4 beats/clip; subdivisions
   (½ beat) only where clip action can actually read that fast.

Downbeat test when unsure: count 1-2-3-4 aloud over the window; the
"1" where harmony/kick/section resets is the downbeat. If two
countings both feel plausible (common in looped phonk with no chord
change), the phrase length is ambiguous — choose one, log it, and
keep hero/drop placement consistent with that choice rather than
mixing countings mid-reel.

### B42-C.4 Manual correction — diagnose before nudging

CapCut guides describe correction as delete/add/drag individual
markers. That fixes single markers; it cannot fix a wrong grid, and
dragging markers one by one on a wrong grid produces a map that is
locally plausible and globally incoherent. Diagnose the error shape
first (the DJ beat-grid literature's three-way split transfers
directly):

- **Constant offset** — every marker/cut is early or late by roughly
  the same ms. Cause: phase wrong, anchor on the transient's middle
  instead of its front edge, or an audio-start that is not on the
  grid. Fix: shift phase/anchor once; do not nudge cuts individually.
  In qc terms: deviations all same sign, similar size (B42-C.5).
- **Drift** — aligned at the start, sliding further off toward the
  end. Cause: BPM slightly wrong (even ~0.05 BPM compounds over a
  long window), or a slowed/tape edit whose tempo is not perfectly
  constant. Fix: re-measure tempo on the exact shipping window;
  anchor-then-tempo order matters because changing tempo stretches
  the grid around the anchor. Never "fix" drift with per-cut nudges —
  the next render inherits the lie.
- **Octave** — markers on every other beat, or two per beat; cuts
  feel frantic or sleepy but not off-beat. Fix: halve/double the
  *counting*, keep the anchor (B42-C.7). This is an energy error,
  not a sync error.
- **Bar-phase** — on-beat everywhere, but drops/heroes land on beat
  3-feeling positions. Fix: rotate the downbeat assignment by 1–3
  beats; BPM and phase are untouched.
- **Single-marker error** — one accent/vocal marker misplaced while
  neighbours sit right. Only now is the CapCut move correct: delete,
  re-add by ear, or drag that one marker.

Manual tapping caveat: hand-tapped markers carry human reaction lag
and anticipation bias, so a tapped map tends to sit systematically
late or early as a set. Use taps for *which* moments matter (intent
markers), then snap their times to the measured grid/onset list —
intent from the hand, time from measurement.

### B42-C.5 Our measured-grid workflow (the CapCut substitute, with numbers)

What replaces "Beats → Auto Generate → snap edges" here, end to end:

1. **Measure (`fast_reel.measure_beat_grid`).** Spectral-flux onset
   envelope (hop 256, window 1024 at 22 050 Hz mono), low frequencies
   weighted ×2 because kick/bass carry the beat in phonk/dembow;
   grid search over 75–170 BPM in 0.25 steps × phase at hop
   resolution, maximising mean onset strength on grid points, then a
   local refine (±0.5 BPM at 0.02 steps, phase ±30 ms at 2 ms steps).
   Output is a grid — BPM, period, phase, score — not a dot cloud.
   Known limits, stated plainly: the 75–170 search range *bakes in*
   an octave prior (a true 72 or 180 BPM track will be reported at a
   neighbouring octave or edge); short/silent input falls back to a
   neutral 120 BPM grid with score 0 — a fallback grid must be
   flagged in the report, never cut to silently; one method only, so
   BEAT-SYNC's two-method cross-check (>~20 ms phase disagreement or
   octave disagreement = stop and ear-check) still applies before
   clips are chosen.
2. **Anchor (`pick_audio_start`).** Phrase-aligned (every-4-beats)
   highest-energy window, +20 ms peak allowance (B42-C.3). Window
   first, grid second: measure on the exact shipping window, since
   compilations/slowed edits change tempo between sections.
3. **Cut on transition centre, not clip edge.** CapCut snapping an
   edge to a marker is external sync only; our xfade offset is
   `centre − transition/2` so the perceptual midpoint of the
   transition lands on the beat. A 0.3 s transition edge-snapped to
   a marker is ~150 ms late at its centre — the single most common
   way a "marker-perfect" CapCut-style edit still feels off.
4. **Captions on the vocal grid, not the beat grid
   (`vocal_onset.py`).** Word/phrase onsets from faster-whisper on
   user-supplied audio, rebased to reel time with `--offset
   −<audio_start>`, phrase start = first word's onset. Timed lyrics
   keep their onsets as-is in `fast_reel.schedule_lyrics`; only
   untimed plain lines fall back to a beat-derived step
   (`max(2·period, duration/lines)`) — that fallback is a layout
   convenience, not lyric sync, and must be reported as such.
   ASR text is a timing hint; caption text is the real known lyrics
   (§6). Two grids, two jobs: cuts answer to the beat, captions
   answer to the singer, and they are allowed to disagree.
5. **Verify deviation on the finished file (`qc_probe.py`).**
   `beat_deviations(cuts, bpm, offset)` reports each detected cut's
   *signed* deviation in ms from the nearest grid point
   `offset + k·60/BPM`, with `BEAT_TOLERANCE_MS = 70` as the warning
   threshold; `fast_reel` additionally re-measures the finished
   file's beat phase and reports `beat_offset_ms`. Read the pattern,
   not just the flags (B42-C.4): same-sign cluster = phase/anchor,
   growing magnitude = tempo drift, alternating large/small = octave
   or subdivision confusion, one outlier = that cut. Honest limits:
   `qc_probe` cuts come from ffmpeg `scdet` scene detection, which
   sees hard cuts well and gradual xfades poorly — a transition-centre
   edit may report few or displaced "cuts", so absence of warnings
   is not proof of sync; and the probe measures against the BPM/offset
   it is *given*, so feeding it the same possibly-wrong grid used to
   cut is circular — the independent check is the re-measured output
   phase plus ear playback at full speed on a phone speaker.

### B42-C.6 Marker → cut / hero / caption rules

- **Cut:** structural cuts on downbeats or plain beats per section
  energy (4/2/1/½ beats per clip); transition centre on the marker;
  ≥half of primary hits internal (clip action peak on the hit) or
  lyric sync, not merely external edge sync (TASTE B2.2). A cut on
  every marker is a strobe, not energy — marker density is a menu,
  clip length is the choice.
- **Hero:** the hero moment (reveal, eye-open, transformation) gets a
  downbeat or the drop accent, a longer hold (≥2 beats, often a full
  bar), and internal sync — the action peak, not the clip start, on
  the hit. `qc_probe --hero-at` exists so an intentional freeze hero
  is not misread as a static-span fault; declare hero times rather
  than letting QC guess. One hero per phrase; two heroes on adjacent
  beats cancel each other.
- **Caption:** word-pop on vocal onset (B42-C.5 step 4), never snapped
  to the kick; if a lyric word and a downbeat coincide, that is a
  free accent — use it for the punch word's colour/scale, do not move
  either grid to manufacture the coincidence. Caption-vs-vocal offset
  reported in ms, worst line named (§6).
- **Effect accent** (shake/zoom/flash/glitch): on downbeat/drop
  accents only, sparse; an effect on every beat marker is the flash
  spam the user rejects. Effect peak timing follows the same
  centre-on-hit rule as transitions.
- **Silence/pause marker:** a deliberate gap before the biggest hit
  is an intent marker with no audio onset — auto detection will never
  place it; it must come from the sync map. Protect it during
  pruning.

### B42-C.7 Failure modes — phonk octave and swing/groove

**Octave (half/double) in phonk/Montagem.** Half-time feel is native
to the genre family: sparse kick, snare/clap answering late (beat 3
in half-time counting), dense hats/cowbell subdivisions on top, 808
hits syncopated between grid lines (dembow/tresillo 3+3+2 groupings).
Both counting levels genuinely exist in the audio, so a detector —
CapCut's, ours, anyone's — picking the other level is answering a
different question, not hallucinating. Consequences if unexamined:
double-counting gives frantic sub-0.4 s clips where faces cannot
read; half-counting gives sleepy 2-bar holds where the user expects
dopamine cuts. Resolution is a decision, logged with its reason:
tap test (which level does the body nod at), snare position (every
2nd beat = backbeat counting; only on 3 = half-time feel, scene
usually names the doubled number), hat density (marker on every hat
= too fast), and clip-length sanity (`clip_s ≈ beats × 60/BPM`).
Our 75–170 BPM search range already excludes some octaves — know
that it is doing so, and say which octave was chosen in the report.
Syncopated 808/tamborzão hits between grid lines are groove, not
evidence the BPM is wrong; do not re-fit tempo to chase them.

**Swing and microtiming.** Swing delays every second subdivision
(long–short eighths/sixteenths; straight = 50/50 split, triplet feel
≈ 2:1), applied constantly at grid level, while the beats themselves
stay put. Failure mode: an onset-following marker set (auto beats at
high density, or hand taps) chases the swung offbeats and reports an
uneven "grid"; cutting structural clips to swung subdivisions makes
the edit limp in a way that reads as sloppiness, not groove. Correct
handling: structural cuts stay on the straight beat/downbeat grid;
swing lives *inside* the clip and in accent placement (a shake or
caption pop may sit on a swung hit if that hit is the musical
accent). The same applies to laid-back/pushed microtiming
(~5–30 ms deliberate offsets in funk/lo-fi/phonk top layers): pocket
is not error, and "correcting" markers onto a rigid subdivision grid
destroys exactly the feel the track was chosen for. Diagnostic: if
offbeat markers are consistently late by a similar fraction of the
subdivision while downbeats sit exact, that is swing — keep the
grid, note the groove, cut on beats.

**Other named failures (brief):** beatless/sparse intro → first
marker placed in the intro, whole grid offset (anchor on first full
bar instead); hats-before-kick intro → grid locked half a beat out
(bar-phase fix); tempo change / slowed section mid-track → single
grid drifts (re-measure per window/section); vocal-led section with
weak drums → markers follow the singer (vocal onsets are caption
data, B42-C.2 — do not let them become the cut grid).

Sources (paraphrased; guide claims flagged in B42-C.1):
https://editatease.com/blogs/how-to-do-beat-sync-edit-in-capcut ·
https://purposewithpresence.com/blog/beat-sync-ai-video-editing.html ·
http://socialblaze.ai/capcut-beat-sync/ ·
https://store.hollyland.com/blogs/creator-hub/sync-audio-to-video-in-capcut ·
https://editlogic.io/how-to-automatically-sync-video-clips-to-a-music-beat-in-capcut/ ·
https://cursa.app/en/page/beat-based-editing-in-capcut-syncing-cuts-transitions-and-motion-to-music ·
https://life2film.com/blog/auto-beat-sync-apps/ ·
https://knowledge-arrow.com/capcut-beat-sync-edit-to-music/ ·
https://maru.audio/learn/beat-and-tempo-tracking ·
https://scratchstorage.com/guides/beat-grids-explained ·
https://finder-bpm.org/guides/half-time-double-time-bpm/ ·
https://pianorolltheory.com/lessons/syncopation-swing-groove/

Standing rules unchanged: style lessons only, no CapCut assets/music/
fonts/voices copied, no paid tools or installs without approval, named
songs user-supplied, beat measured never guessed, transition centre on
the beat, deviation reported in ms, captions on vocal onset, upload
only on the user's yes.
