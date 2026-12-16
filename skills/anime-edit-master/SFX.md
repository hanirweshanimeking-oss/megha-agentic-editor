# SFX.md — Original SFX synthesis (ffmpeg lavfi, no downloads)

> Batch 5C, 2026-12-16. Every recipe below was test-rendered to `/tmp`
> and verified with `ffprobe` (duration/codec) + `volumedetect` (peak).
> All SFX are **synthesized from noise/sine math** — no samples, no
> downloads, no paid/copyrighted material. Safe to use commercially.
> Noise-based recipes vary slightly each render; render once, keep the
> WAV, reuse it so the reel is reproducible.

## Ground rules (from TASTE.md §8 + B2.10 — do not break)

- **Sound follows picture, felt not noticed.** Whoosh = zoom/whip,
  glitch = glitch visual, riser **ends exactly on the drop**, impact
  **on the drop only**. No visual cause = no SFX.
- **Loudness under the track** (relative to music bus): drop/impact
  **≈ −13 dB**, transitions **≈ −20 dB**, details **−26 to −32 dB**.
  Recipes are baked hot (peak −3 to −12 dBFS) so you turn them *down*
  in the mix with `volume=-13dB` etc. — never boost a quiet render.
- **One sound per moment.** Hero hit = triad max: transient (click,
  phone-audible) + body (whoosh/thump) + tail (decay). Three clean
  layers beat ten overlapping effects.
- **Lead-ins start 2–3 frames before** the visual lands; the impact
  transient lands **exactly** on the cut/peak frame.
- **Density by mode:** phonk = punctuation on primary hits only;
  elegant/lyrics = 2–3 total, soft; voice = ticks/whoosh only where
  text/action moves. Silence (0.3–0.5 s music+SFX cut before the one
  biggest reveal) is the strongest riser — **once per reel max**.
- **Never SFX over a lyric/voice word onset.** Place the SFX peak
  ≥80–120 ms before the onset (lead-in ending into it) or after the
  word's attack. If it masks the first consonant, move or delete it.
- Sub (40–90 Hz) only on drop/hero hit, mono, max one sub-drop per
  section. Phone speakers can't reproduce it — transient/body must
  carry the hit on phone (see Mixing).

## Placement math (sync point)

Each recipe lists a **peak offset** = seconds from file start to the
moment that must hit the picture. Delay to add in the mix:

```
adelay_ms = round((sync_time_s − peak_offset_s) × 1000)
# e.g. whoosh peak 0.35s must land on a cut at 4.20s → adelay=3850|3850
```

Riser is the exception: `start = drop_time − duration`, it *ends* on
the drop, nothing of it plays after.

## Recipes

All output 48 kHz stereo `pcm_s16le` WAV. Change only the output name
(and duration knobs noted) — filter chains are as tested.

### 1. Whoosh — filtered noise sweep (0.60 s, peak ≈0.35 s, baked −7.9 dBFS)

Two band-passed pink-noise layers crossfading low→high = sweep.
**Gotcha (found in testing):** `bandpass=w=700` (Hz width) renders
~−46 dBFS, near-silent. Always use `width_type=o:w=2` (octaves).

```bash
ffmpeg -y -f lavfi -i "anoisesrc=d=0.6:c=pink:a=0.9:r=48000" \
 -filter_complex "[0:a]asplit=2[a][b];\
[a]bandpass=f=450:width_type=o:w=2,afade=t=out:st=0.15:d=0.4[a2];\
[b]bandpass=f=2400:width_type=o:w=2,afade=t=in:st=0.1:d=0.35,afade=t=out:st=0.35:d=0.25[b2];\
[a2][b2]amix=inputs=2:normalize=0,afade=t=in:d=0.08,afade=t=out:st=0.4:d=0.2,volume=1.6,alimiter=limit=0.89" \
 -ar 48000 -ac 2 -c:a pcm_s16le whoosh.wav
```

- Mix: `volume=-20dB` (transition). Reverse whoosh (zoom-out): add
  `areverse` before the limiter, peak then ≈0.25 s.
- Use: zoom punch, whip pan, velocity ramp snap — direction must
  match camera/subject motion. Phonk ✅ primary transitions.
  Elegant ⚠️ soft version only (`volume=-26dB`, lowpass 3 kHz), ≤2.
  Voice ⚠️ only on text/action move, never under the cold line.
- Avoid: on every cut (spam), over lyric onset, with no camera move.

### 2. Impact / sub hit (0.90 s, peak 0.00 s, baked −3.0 dBFS)

Pitch-dropping sine 95→~45 Hz with exponential decay + noise click
transient (the click is what phone speakers hear).

```bash
ffmpeg -y -f lavfi -i "aevalsrc='0.95*sin(2*PI*(95*t-28*t*t))*exp(-5.5*t)':d=0.9:s=48000" \
 -f lavfi -i "anoisesrc=d=0.12:c=white:a=0.7:r=48000" \
 -filter_complex "[1:a]lowpass=f=1800,afade=t=out:st=0.01:d=0.1,apad=whole_dur=0.9[click];\
[0:a][click]amix=inputs=2:normalize=0,alimiter=limit=0.95" \
 -ar 48000 -ac 2 -c:a pcm_s16le impact.wav
```

- Mix: `volume=-13dB` on the drop. Sync: file start = drop frame,
  exactly. Softer: `exp(-8*t)` (shorter) or drop click volume.
- Use: phonk ✅ drop/hero hit only, max one sub per section.
  Elegant ❌ (use sparkle/shutter detail instead; a sub kills the
  romantic world). Voice ⚠️ only under the final-word reveal if the
  reference does it, −20 dB, never over the word itself.
- Avoid: every beat, stacked with bass tail at full level (pick one
  body; tail is the decay of the same moment, see §10).

### 3. Riser (1.50 s, ends on drop, baked −7.2 dBFS)

Sine chirp 180→~1200 Hz (phase = integral of freq) + high-passed
noise, quadratic volume swell. Shorten by scaling `d=` and the
`340*t*t` coefficient together; keep the end abrupt (0.08 s fade).

```bash
ffmpeg -y -f lavfi -i "aevalsrc='0.32*sin(2*PI*(180*t+340*t*t))':d=1.5:s=48000" \
 -f lavfi -i "anoisesrc=d=1.5:c=white:a=0.25:r=48000" \
 -filter_complex "[1:a]highpass=f=1200,afade=t=in:d=1.4[noise];\
[0:a]afade=t=in:d=1.2,afade=t=out:st=1.42:d=0.08[tone];\
[tone][noise]amix=inputs=2:normalize=0,volume='0.15+0.85*pow(t/1.5\,2)':eval=frame,alimiter=limit=0.89" \
 -ar 48000 -ac 2 -c:a pcm_s16le riser.wav
```

- Mix: `volume=-20dB`, start = drop − 1.50 s. If the track already
  has a riser, do not double it — use the silence drop instead.
- Use: phonk ✅ into the one main drop. Elegant ⚠️ noise-only,
  −28 dB, into chorus. Voice ❌ under speech (fights intelligibility);
  ⚠️ before the cold line only if followed by silence.
- Avoid: riser that ends early/late (worse than none), riser into a
  non-drop, two risers in one reel section.

### 4. Downlifter (1.20 s, peak 0.00 s, baked −8.7 dBFS)

Falling chirp 1150→~140 Hz + pink noise closing down. The exhale
after a drop / into a dark beat.

```bash
ffmpeg -y -f lavfi -i "aevalsrc='0.35*sin(2*PI*(1150*t-420*t*t))*exp(-1.1*t)':d=1.2:s=48000" \
 -f lavfi -i "anoisesrc=d=1.2:c=pink:a=0.3:r=48000" \
 -filter_complex "[1:a]lowpass=f=2500,afade=t=out:st=0.2:d=1.0[noise];\
[0:a][noise]amix=inputs=2:normalize=0,afade=t=in:d=0.03,afade=t=out:st=0.95:d=0.25,alimiter=limit=0.89" \
 -ar 48000 -ac 2 -c:a pcm_s16le downlifter.wav
```

- Mix: `volume=-20dB`. Sync: start on the last hit of a phrase /
  grade-shift frame; tail decays into the quiet beat.
- Use: phonk ✅ drop exit, dark-beat entry. Elegant ⚠️ −28 dB phrase
  ends. Voice ⚠️ after punchline into hold, never under next line.
- Avoid: mid-phrase, over lyric onset, paired with a riser back-to-back.

### 5. Glitch burst (0.45 s, peak 0.00 s, baked −4.3 dBFS)

White noise band-passed and hard-gated in 70 ms slices (32 ms on).
Same bandpass gotcha as whoosh — octave width required.

```bash
ffmpeg -y -f lavfi -i "anoisesrc=d=0.45:c=white:a=0.8:r=48000" \
 -af "bandpass=f=1800:width_type=o:w=1.5,\
volume='if(lt(mod(t\,0.07)\,0.032)\,1.4\,0.1)':eval=frame,\
afade=t=out:st=0.38:d=0.07,alimiter=limit=0.89" \
 -ar 48000 -ac 2 -c:a pcm_s16le glitch.wav
```

- Mix: `volume=-20dB` (detail bursts −26 dB). Sync: first slice on
  the glitch/RGB-split frame; visual glitch must exist.
- Use: phonk ✅ 1–2 pattern breaks (~3 s / ~8 s). Elegant ❌.
  Voice ⚠️ only if picture glitches on a text stamp.
- Avoid: as a generic transition, over faces/lyric words, >0.5 s.

### 6. Sparkle / shine (0.90 s, last ping 0.30 s, baked −10.0 dBFS)

Three decaying sine pings (E7-ish 2637 / 3520 / 5274 Hz) staggered
140/300 ms. Pure tones — keep them quiet, they pierce on phone.

```bash
ffmpeg -y -f lavfi -i "aevalsrc='0.35*sin(2*PI*2637*t)*exp(-9*t)':d=0.9:s=48000" \
 -f lavfi -i "aevalsrc='0.3*sin(2*PI*3520*t)*exp(-9*t)':d=0.75:s=48000" \
 -f lavfi -i "aevalsrc='0.28*sin(2*PI*5274*t)*exp(-10*t)':d=0.6:s=48000" \
 -filter_complex "[1:a]adelay=140|140,apad=whole_dur=0.9[b];\
[2:a]adelay=300|300,apad=whole_dur=0.9[c];\
[0:a][b][c]amix=inputs=3:normalize=0,alimiter=limit=0.89" \
 -ar 48000 -ac 2 -c:a pcm_s16le sparkle.wav
```

- Mix: `volume=-26dB` to `-32dB` (detail). Sync: first ping on eye
  flare / smile / light catch; or align last ping to the lyric word
  *after* its onset (+100 ms), never on the onset.
- Use: elegant ✅ hero detail (Makima smile, eye contact). Phonk ⚠️
  only on a shine/flash frame. Voice ❌ (breaks cold tone) except
  ironic-cute beats.
- Avoid: repeated every phrase, loud (reads cheap/alarm-like).

### 7. Heartbeat (1.60 s, thumps at 0 / 0.26 / 0.80 / 1.06 s, baked −3.6 dBFS)

56 Hz decaying sine, lub-dub ×2, low-passed. Mostly felt on
headphones; on phone it is near-inaudible — pair with a visual pulse
(zoom/grade) or a soft click layer if it must read on phone.

```bash
ffmpeg -y -f lavfi -i "aevalsrc='0.95*sin(2*PI*56*t)*exp(-16*t)':d=0.35:s=48000" \
 -filter_complex "[0:a]asplit=4[a][b][c][d];\
[a]apad=whole_dur=1.6[a2];\
[b]volume=0.65,adelay=260|260,apad=whole_dur=1.6[b2];\
[c]adelay=800|800,apad=whole_dur=1.6[c2];\
[d]volume=0.65,adelay=1060|1060,apad=whole_dur=1.6[d2];\
[a2][b2][c2][d2]amix=inputs=4:normalize=0,lowpass=f=220,alimiter=limit=0.95" \
 -ar 48000 -ac 2 -c:a pcm_s16le heartbeat.wav
```

- Mix: `volume=-20dB` under a quiet/dark beat (music ducked or cut).
  Faster fear: move 2nd pair to 600/860 ms and shorten file to 1.2 s.
- Use: voice ✅ tension before cold line (then silence). Elegant ⚠️
  one pair only, −26 dB, closeness beat. Phonk ❌ over the drop;
  ⚠️ in the dark beat before it.
- Avoid: under full music (inaudible mud), looped through a reel.

### 8. Vinyl / lofi crackle bed (3.00 s, bed — no peak, baked −12.4 dBFS)

Generated random pops (`random()` impulses, high-passed) over low
pink hiss. Loop with crossfade; fades are baked for a single use —
remove fades and `aloop` + 0.3 s `acrossfade` for a long bed.

```bash
ffmpeg -y -f lavfi -i "aevalsrc='(random(0)-0.5)*0.03+if(lt(random(1)\,0.0012)\,0.55*(random(2)-0.5)\,0)':d=3:s=48000" \
 -f lavfi -i "anoisesrc=d=3:c=pink:a=0.12:r=48000" \
 -filter_complex "[1:a]lowpass=f=900,volume=0.35[hiss];\
[0:a]highpass=f=1800[pops];\
[pops][hiss]amix=inputs=2:normalize=0,afade=t=in:d=0.2,afade=t=out:st=2.8:d=0.2,alimiter=limit=0.7" \
 -ar 48000 -ac 2 -c:a pcm_s16le vinyl.wav
```

- Mix: `volume=-30dB` to `-36dB` — texture, not an event. Pops must
  never compete with lyric consonants; if a pop lands on a word
  onset, shift the bed by 0.5 s.
- Use: elegant/lofi ✅ whole-reel bed at detail level. Voice ⚠️ only
  if the world is lofi/retro. Phonk ❌ (fights distorted bass clarity).
- Avoid: audible hiss on phone at normal volume = too loud; crackle
  as a substitute for a motivated transition sound.

### 9. Camera shutter-like click (0.25 s, clicks at 0 / 0.095 s, baked −3.0 dBFS)

Two high-passed noise bursts (open/close). Synthesized, not a sample.

```bash
ffmpeg -y -f lavfi -i "anoisesrc=d=0.05:c=white:a=0.9:r=48000" \
 -filter_complex "[0:a]highpass=f=1600,afade=t=out:st=0.005:d=0.04,asplit=2[a][b];\
[a]apad=whole_dur=0.25[a2];\
[b]volume=0.7,adelay=95|95,apad=whole_dur=0.25[b2];\
[a2][b2]amix=inputs=2:normalize=0,alimiter=limit=0.89" \
 -ar 48000 -ac 2 -c:a pcm_s16le shutter.wav
```

- Mix: `volume=-26dB` (detail), −20 dB if it *is* the transition.
  Sync: first click on freeze/flash/photo frame.
- Use: elegant ✅ photo/freeze moments, slideshow slots. Voice ✅
  text stamp / evidence reveal. Phonk ⚠️ flash frame only.
- Avoid: on moving clips with no freeze, repeated per caption word.

### 10. Bass drop tail (2.00 s, peak 0.00 s, baked −3.0 dBFS)

Sine gliding 118→~34 Hz over 2 s + quiet octave harmonic (harmonic
is what survives phone speakers), slow decay. This is the *tail* of
the drop moment — layer under impact at lower level, or use alone
for a long payoff hold.

```bash
ffmpeg -y -f lavfi -i "aevalsrc='0.9*sin(2*PI*(118*t-21*t*t))*exp(-1.35*t)+0.22*sin(2*PI*(236*t-42*t*t))*exp(-2.2*t)':d=2:s=48000" \
 -af "lowpass=f=420,afade=t=in:d=0.01,afade=t=out:st=1.7:d=0.3,alimiter=limit=0.95" \
 -ar 48000 -ac 2 -c:a pcm_s16le bass_tail.wav
```

- Mix: `volume=-16dB` alone, `-20dB` under an impact. Sync: start
  on drop frame. End on bar line; do not let the tail smear into
  the next phrase's lyric.
- Use: phonk ✅ payoff hold / final hit. Elegant ❌. Voice ❌ under
  speech; ⚠️ after final word into loop frame.
- Avoid: two sub sources at full level (impact + tail + track bass
  = mud/clipping), tail under a quiet verse.

## Mixing rules

**Levels first, ducking second.** Set SFX bus by the −13/−20/−26…−32
ladder above. Then duck music only where SFX/voice must clear:
sidechain the music from the SFX (or voice) key, 3–6 dB, fast attack,
~220 ms release — pumping you can hear = ratio too high.

Tested sidechain template (music = input 0, impact placed at 1.0 s;
generalize: `asplit` the placed SFX into audible + key):

```bash
ffmpeg -y -i music.wav -i impact.wav \
 -filter_complex "[1:a]adelay=1000|1000,apad=whole_dur=3,volume=-13dB,asplit=2[sfx][key];\
[0:a][key]sidechaincompress=threshold=0.08:ratio=6:attack=5:release=220[ducked];\
[ducked][sfx]amix=inputs=2:normalize=0,alimiter=limit=0.89[out]" \
 -map "[out]" -ar 48000 -ac 2 -c:a pcm_s16le mix.wav
```

- Voice mode: duck music smoothly under voice (sidechain from voice,
  ratio 3–4), high-pass voice ~80–100 Hz, carve/duck music 1–4 kHz
  region by level, not by adding SFX. SFX never over word onsets.
- Elegant/lyrics: almost no ducking; SFX are details at −26 dB or
  quieter, placed between lyric phrases.
- Phonk: duck only on the drop hit; the track's own bass is the body,
  synthesized sub is seasoning. Check mono fold-down — sub mono,
  whoosh/glitch must not vanish or phase out.
- Master: `alimiter=limit=0.89` (−1 dBFS) on the final mix; music
  never cuts abruptly — muffle→open once for tension, end on bar
  line, low end falls away, ~1.5 s fade (TASTE §8).

**Phone-speaker check (mandatory before send):** play the mix on a
phone speaker at normal volume, not only headphones. Pass = voice/
lyrics fully intelligible, drop hit felt via click/body transient
even with sub inaudible, sparkle/shutter audible but not piercing,
vinyl bed inaudible-as-hiss, no SFX masking a lyric onset. Fail =
fix levels/placement, do not add more layers.

## Test results (2026-12-16, ffmpeg 8.1.2, rendered to /tmp only)

| Recipe | Duration (ffprobe) | Codec | Peak (volumedetect) | Result |
|---|---|---|---|---|
| whoosh | 0.600 s | pcm_s16le 48k stereo | −7.9 dBFS | ✅ after bandpass fix* |
| impact | 0.900 s | pcm_s16le 48k stereo | −3.0 dBFS | ✅ |
| riser | 1.500 s | pcm_s16le 48k stereo | −7.2 dBFS | ✅ |
| downlifter | 1.200 s | pcm_s16le 48k stereo | −8.7 dBFS | ✅ |
| glitch | 0.450 s | pcm_s16le 48k stereo | −4.3 dBFS | ✅ after bandpass fix* |
| sparkle | 0.900 s | pcm_s16le 48k stereo | −10.0 dBFS | ✅ |
| heartbeat | 1.600 s | pcm_s16le 48k stereo | −3.6 dBFS | ✅ |
| vinyl | 3.000 s | pcm_s16le 48k stereo | −12.4 dBFS | ✅ |
| shutter | 0.250 s | pcm_s16le 48k stereo | −3.0 dBFS | ✅ |
| bass_tail | 2.000 s | pcm_s16le 48k stereo | −3.0 dBFS | ✅ |
| sidechain duck mix | 3.000 s | pcm_s16le 48k stereo | — | ✅ |

\* First renders of whoosh/glitch used `bandpass=w=<Hz>` and came out
near-silent (−46/−47 dBFS peak) despite correct duration/codec —
caught by `volumedetect`, fixed to `width_type=o:w=2` / `w=1.5`,
re-rendered and re-verified. Lesson: **ffprobe alone does not verify
an SFX; always check peak level.** No test files kept in workspace.
