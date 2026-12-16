# CAPTIONS — ASS caption style system (Batch 6A, 2026-12-16)

Original parameters for this pipeline. No paid/copyrighted assets, no
installs made or required by this file. Companion rules: `TASTE.md` §6 +
B2.7 (typography is a system) + B3.2/B3.3 (frame-1 / 120px tests),
`templates/HOOKS.md` (words + case rules), `GITHUB-HF-TOOLS.md` B2-1
(pysubs2 MIT + libass ISC candidate), B4-6 (OFL font shelf), B4-7
(Aegisub karaoke conventions — borrow the `\k`/`\kf` model, no GUI
dependency). Lyric text is always the real user-supplied sung words,
force-aligned; voice text is the original script. Examples below use
placeholder original words only — never lyrics, quotes, or canon lines.

## 0. Global contract (every mode)

- **Canvas:** ASS `PlayResX: 1080`, `PlayResY: 1920`, `WrapStyle: 2`
  (no auto-wrap — we break lines ourselves), `ScaledBorderAndShadow: yes`.
  All sizes below are px at 1080×1920; scale linearly for other renders.
  Size is also given as % of frame **height** (1920) — cap height is
  roughly 0.7× Fontsize for the sans faces, less for serif/handwritten.
- **One family, white + ONE accent, ≤3 animation families per reel**
  (B2.7). The accent hex in each style block is a starting value from
  that mode's colour world; swap it for the reel's palette accent
  (B2.8/B3-2 palette extraction), then keep it fixed for the whole reel.
  Cycling rainbow word colours (old `lyrics-pop`/`capcut-karaoke`
  preset `colors[]`) is retired by this system.
- **Emphasis rationed:** ≤1 accent/scale-emphasised word per line, and
  not every line. ALL CAPS only for a 1–2 word phonk/mass payoff
  (HOOKS non-negotiable 5); sentence case for elegant/sad/romantic.
- **Safe zone (1080×1920):** keep text inside x ≈ 64–896 (right rail
  ≈ last 184px is platform UI), y ≈ 220–1540 (top title zone and
  bottom caption/music block ≈ last 380px stay clear). Never over
  eyes/face; if the face sits in the caption band, move the line to
  the mode's alternate anchor or shrink — never cover the face.
  `MarginL/R` in the blocks encode the x-zone; `MarginV` + `Alignment`
  encode the y anchor (Alignment 2 = bottom-centre, so
  baseline-band bottom ≈ 1920 − MarginV).
- **Timing:** a word/line enters at its vocal onset or 1–2 frames
  before (≈ −33…−67ms at 30fps), never early enough to read ahead of
  the singer/speaker (B2.7). Exit completes before the next line's
  onset; minimum readable hold ≈ 350ms for 1 word, ≈ 120ms/word +
  250ms for a line, even if that means dropping a filler word's pop.
  Word times come from faster-whisper + real-lyrics force-align
  (B2-1/Batch 1 #2) or the known voice script aligned to the take.
- **Authoring:** for karaoke / typewriter / word-pop use the shipped
  generator `captions_ass.py` in this folder (Python stdlib only, no
  install; §7 usage) — it emits the §2 styles plus generator
  `Typewriter`, `HorrorHook` (§3.9), `CuteBubble` (§3.10),
  `LuxuryTitle` (§3.11), `Handwritten` (§3.12), `MinimalSans`
  (§3.13) and `HollowOutline` (§3.14): **14 generator styles** in
  total (7 hand-authored + 7 generator-owned), plus the `--box`
  (BorderStyle 3 rectangle, not a pill) and `--hollow`
  (transparent-fill outline) options on any style (§3.14;
  `--box` + `--hollow` is refused).
  pysubs2 (candidate, MIT, not installed) is only a future option for
  other hand-built events; hand-written ASS is equally valid. Burn
  with FFmpeg `ass=`/`subtitles=` (libass); verify the FFmpeg build
  actually has libass before planning a render, do not assume.
- **ASS colour format:** `&HAABBGGRR` (alpha, blue, green, red).
  White = `&H00FFFFFF`. In karaoke styles, `SecondaryColour` is the
  unsung colour and `PrimaryColour` is the sung/filled colour.

## 1. Font shelf (OFL only — verify before first use)

From `GITHUB-HF-TOOLS.md` B4-6 (SIL OFL 1.1): **Anton / Bebas Neue**
(1–2 punchy words), **Montserrat ExtraBold** (short phrases),
**Poppins Bold/ExtraBold** (Latin + Devanagari in one family),
**Mukta / Hind / Noto Sans Devanagari** (Hindi alternatives).
Serif/handwritten alternatives verified OFL 1.1 by search 2026-12-16:
**Playfair Display** (OFL 1.1, Reserved Font Name — do not rename a
modified copy), **Cormorant Garamond** (OFL 1.1), **Caveat** (OFL 1.1,
handwritten). Telugu verified OFL 1.1 by the same search:
**Noto Sans Telugu**, **Hind Guntur** (Latin + Telugu).

Rules: keep each font's OFL text with the project; check Reserved
Font Name before modifying/renaming; no "free font" sites (personal-
use traps). A style naming a font does **not** mean it is installed —
before rendering, confirm the exact family+weight resolves
(`fc-match "Anton"` / libass fontconfig log) and that it is not
silently falling back to a default sans. Fallback = failed render,
not a style choice. Note ASS `Bold: -1` requests the bold face;
for Montserrat/Poppins prefer naming the weight family as installed
(e.g. `Montserrat ExtraBold`) with `Bold: 0` if that is how the
installed font registers — check with `fc-list`, per machine.
**Bebas Neue is not installed on this machine** (checked 2026-12-16:
`fc-match "Bebas Neue"` falls back to Noto Sans, no Bebas in
`fc-list`) — `HorrorHook` (§3.9) generation warns for exactly this;
install the OFL face (licence kept) or pass `--font` with a verified
tall condensed family before rendering it here. Silent fallback =
failed render. Same truth for the Batch 39C faces: **Fredoka**
(`CuteBubble`, §3.10; rounded, OFL candidate on the taxonomy shelf,
Baloo 2 is the heavier alternate) and **Cinzel** (`LuxuryTitle`,
§3.11; inscriptional capitals, OFL candidate) are **not installed
here** either — `fc-match "Fredoka"` and `fc-match "Cinzel"` both
fall back to Noto Sans (checked 2026-12-16), and generation warns to
verify each resolves to itself on the render machine. Verify
licence + `fc-match` before first use; install the OFL face or pass
`--font` with a verified family. Silent fallback = failed render.
Same truth for the Batch 42A faces: **Caveat** (`Handwritten`, §3.12;
OFL 1.1 on the shelf above) and **Inter** (`MinimalSans`, §3.13; OFL
candidate, Manrope is the alternate — verify licence) are **not
installed here** either — `fc-match "Caveat"` and `fc-match "Inter"`
both fall back to Noto Sans (checked 2026-12-16), and generation
warns to verify each resolves to itself on the render machine.
Install the OFL face or pass `--font` with a verified family; a
silent fallback sans is a failed render, not the style.

## 2. Style blocks (paste-ready `[V4+ Styles]`)

```ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: PhonkPop,Anton,132,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,3,2,72,196,470,1
Style: ElegantSerif,Playfair Display,62,&H00FFFFFF,&H00FFFFFF,&H59000000,&H73000000,0,0,0,0,100,100,0,0,1,2,2,2,90,196,430,1
Style: KaraokeHighlight,Montserrat ExtraBold,84,&H0038E0FF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,72,196,440,1
Style: ColdWordPop,Montserrat ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,4,2,2,80,196,460,1
Style: MassFestival,Anton,124,&H00FFFFFF,&H00FFFFFF,&H001A0D3D,&H96000000,0,0,0,0,100,100,1,0,1,7,4,2,72,196,470,1
Style: SadMinimal,Cormorant Garamond,58,&H00F2E8DC,&H00F2E8DC,&H4D000000,&H66000000,0,0,0,0,100,100,0,0,1,2,1,2,96,196,420,1
Style: MangaPanel,Montserrat ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,0,2,72,196,450,1
```

Accent variants are **inline overrides on the one key word**, not new
styles (keeps the ≤3-families rule honest): phonk red `{\c&H00382AFF&}`,
elegant gold `{\c&H004AD5FF&}`, cold ice `{\c&H00FFD9B3&}` (BGR of a
pale ice blue — recompute per palette), mass gold `{\c&H0000C2FF&}`,
sad amber `{\c&H007FB8E8&}`, manga yellow `{\c&H004AD5FF&}`, horror
blood-red `#B3001B` = `{\c&H001B00B3&}` (generator: `--accent
blood-red`), cute soft-pink `#FF8FAB` = `{\c&H00AB8FFF&}`, luxury
flat gold `#D4AF37` = `{\c&H0037AFD4&}` (generator: `--accent
gold`), handwritten warm amber `#FFB35C` (baked in as the
sung/active colour), minimal neutral white `#FFFFFF` (no accent —
neutrality is the style). Reset
with `{\r}` after the word. KaraokeHighlight's accent is baked in as
PrimaryColour (sung fill) — that *is* its one accent.

Summary (size = Fontsize px @1920h; anchor = bottom of text band):

| Mode | Font | Size | % frame h | Anchor y | Words/line |
|---|---|---|---|---|---|
| Phonk pop | Anton | 132 | 6.9% | ≈1450 (76%) | 1–2 |
| Elegant serif lyrics | Playfair Display | 62 | 3.2% | ≈1490 (78%) | 3–6, 1 line |
| Karaoke highlight | Montserrat ExtraBold | 84 | 4.4% | ≈1480 (77%) | 3–5 |
| Cold voice word-pop | Montserrat ExtraBold | 78 | 4.1% | ≈1460 (76%) | 2–4 shown |
| Mass/festival | Anton | 124 | 6.5% | ≈1450 (76%) | 1–3 |
| Sad minimal | Cormorant Garamond | 58 | 3.0% | ≈1500 (78%) | 3–6, or none |
| Manga panel | Montserrat ExtraBold | 88 | 4.6% | ≈1470 (77%) | 2–4 |
| Typewriter (generator) | Courier Prime (verify OFL + `fc-match`) | 64 | 3.3% | ≈1480 (77%) | ≤5 |
| Horror hook (generator) | Bebas Neue (§1 OFL shelf; **not installed here**, §1) | 116 | 6.0% | ≈1460 (76%) | 1–2, hook only |
| Cute bubble (generator) | Fredoka (OFL candidate; **not installed here**, §1) | 78 | 4.1% | ≈1470 (77%) | ≤4, short phrases |
| Luxury title (generator) | Cinzel (OFL candidate; **not installed here**, §1) | 68 | 3.5% | top band y≈260 (Alignment 8) | 1–3, title/hook only |
| Handwritten (generator) | Caveat (OFL 1.1 shelf; **not installed here**, §1) | 72 | 3.8% | ≈1490 (78%), −2° Latin tilt | ≤5, diary/lo-fi lines |
| Minimal sans (generator) | Inter (OFL candidate; **not installed here**, §1) | 56 | 2.9% | ≈1420 (74%), fade-only | ≤7, clean subtitles |
| Hollow outline (generator) | Montserrat ExtraBold (shelf face) | 92 | 4.8% | ≈1470 (77%), transparent fill | ≤4, hook/display only |

The 7 blocks above are the hand-authored system; `captions_ass.py`
carries those 7 verbatim **plus an 8th `Typewriter` style** (Courier
Prime candidate, 64px, margins L90/R196/V440), **a 9th
`HorrorHook` style** (§3.9, Batch 38C), **a 10th `CuteBubble`
style** (§3.10, Batch 39C), **an 11th `LuxuryTitle` style**
(§3.11, Batch 39C), **a 12th `Handwritten` style** (§3.12, Batch
42A), **a 13th `MinimalSans` style** (§3.13, Batch 42A) **and a
14th `HollowOutline` style** (§3.14, Batch 44A) emitted
by the generator — **14 generator styles** total. Their exact style
lines are generator-owned (`--list-styles`), not pasted here.
Courier Prime licence/presence and Bebas Neue / Fredoka / Cinzel /
Caveat / Inter presence must be verified (§1 rules) before first
use; silent fallback = failed render.

Hook/title text (frame 1, HOOKS.md) reuses the mode's style at
+20–35% size via inline `{\fs...}` at Alignment 8 (top-centre,
MarginV ≈ 260) — same family/accent, not a new system. Elegant/sad:
no hook text or one quiet word (B3.2). The one sanctioned exception
is a dark-villain hook in `HorrorHook` (§3.9) for the hook/title
words only, then back to the mode family for body captions.
`LuxuryTitle` (§3.11) is the other sanctioned title treatment —
top title band, hook/title words only, never body lyrics.

## 3. Per-mode specification

### 3.1 Phonk pop — pure edit, primary-only big words
- **Look:** Anton, white, thick black outline (7) + hard shadow (3),
  no glow (glow softens the slam). One accent word max, red family.
  ALL CAPS allowed here, 1–2 words only; Title Case otherwise.
- **Position:** low-centre band y≈1450, clear of face; payoff word may
  jump to centre (`{\an5}`) for the drop frame only, then back.
- **Animation:** slam entrance, no fade: scale 135%→100% in 90ms with
  slight overshoot settle, exit is a hard cut on the next beat/word.
  `{\fscx135\fscy135\t(0,90,0.6,\fscx100\fscy100)}` — pair kept for
  the whole section (B2.7); strongest slam reserved for the drop.
- **Word timing:** pop lands **on** the beat/vocal chop onset
  (offset 0…−33ms, never late — late reads as off-beat). Hold until
  next word or 1 beat, whichever is shorter; gaps stay empty
  (ambient echo words allowed only if the reference does it, B2.7).
- **Max:** 2 words/line, 1 line. Longer phrase = split across beats.

### 3.2 Elegant serif lyrics — full real lyrics, small and quiet
- **Look:** Playfair Display 62 (sentence case), white, thin outline
  (2, 65% opaque) + soft shadow; optional soft glow via a duplicate
  dialogue line underneath with `{\blur6\bord2}` at 40% alpha — only
  if the brightest-frame test (§5) needs it. One gold accent word on
  chorus lines only. Romantic/lo-fi personal lines route to the
  separate `Handwritten` style (§3.12, Caveat 72px −2° Latin),
  never mixed with serif in one reel.
- **Position:** low-centre y≈1490, thin single line, never over face;
  a short rule line above the text is the one allowed decoration
  (drawn shape or `—` glyph line in a separate event, B2.7 ≤2 decor).
- **Animation:** phrase builds word-by-word at vocal onset with a
  gentle rise+fade, no pop/scale bounce:
  each word `{\fad(120,0)\move(540,1512,540,1490,0,180)}`-style rise
  is per-event; simpler and safer: whole line event with per-word
  alpha reveals `{\alpha&HFF&\t(<onset_ms>,<onset_ms+140>,\alpha&H00&)}`
  timed inside the line. Exit `\fad(0,220)` completing before the
  next phrase. Entrance/exit pair fixed for the whole song.
- **Word timing:** reveal at each sung word's onset (−33…0ms);
  melisma/long notes hold the word, do not re-pop. Full-song reels
  keep this treatment for every line (user rule: full lyrics, same
  elegant style — TASTE §6).
- **Max:** 6 words/line, 1 line (≈34 chars at 62px in safe width);
  break at the singer's breath/phrase, not mid-phrase.

### 3.3 Karaoke highlight — sung fill carries the line
- **Look:** Montserrat ExtraBold 84, unsung white → sung accent fill
  (PrimaryColour), outline 5 + shadow 2. This is the one mode where
  colour change is the animation; no scale pops on top.
- **Animation (Aegisub convention, B4-7):** `\kf<cs>` = smooth fill
  sweep over centiseconds; `\k<cs>` = instant colour switch at the
  syllable/word start. Default `\kf` for sustained singing, `\k` for
  fast/chopped delivery. `\ko` (outline karaoke) only if the fill
  fails the brightest-frame test. Line entrance `\fad(100,0)`, exit
  `\fad(0,150)`; no `\t` scale — stillness is readable (B2.7).
- **Word timing:** `\k` durations are **relative**: each value =
  (next word onset − this word onset) in centiseconds, first word
  includes any lead-in from line start. Sum of `\k` values must equal
  line duration ±2cs; generate from word times, never hand-estimate.
  Syllable-level `\kf` only for Latin script with known syllable
  splits; Indic scripts stay word-level (§4).
- **Max:** 5 words/line, 1 line visible (next line may pre-show at
  45% alpha only in true karaoke/lyric-video mode, not in edits —
  pre-showing is read-ahead, B2.7).
- **Generator:** `captions_ass.py --mode karaoke` (`\kf` sweep) or
  `--mode karaoke-instant` (`\k` switch) from word-timed JSON (§7);
  `\k`/`\kf` values computed from onsets, sum reconciled exact to
  line duration. Box/underline/pill karaoke variants remain a gap
  (drawn shape, CAPCUT-TEXT.md) — the generator does fill/switch only.

### 3.4 Cold voice word-pop — original script, voice carries it
- **Look:** Montserrat ExtraBold 78, white, outline 4 + shadow 2,
  sentence case (HOOKS: cold = Title Case hook, sentence-case body),
  one ice accent word on the cold line's key word only. No bounce,
  no meme styling (B4.1 Ayanokoji row).
- **Position:** low-centre y≈1460; frame-1 hook = first half of the
  cold line at top-centre, second half withheld (B3.2).
- **Animation:** restrained pop: scale 112%→100% in 80ms on the
  spoken word, previous words stay at 100% (accumulating line), whole
  line `\fad(0,160)` out on the pause. Final word of the cold line:
  no pop — stillness + the silence drop (B2.10) is the emphasis.
- **Word timing:** pop at spoken onset from script-aligned take
  (−33…0ms); respect the actor's pauses — a held pause holds the
  partial line, never pre-fill it. Secondary text = nothing.
- **Max:** 4 words visible; longer sentence = new line event at the
  clause break, old line out first.

### 3.5 Mass/festival — warm gold world, entry energy
- **Look:** Anton 124, white + gold accent word, deep warm-brown
  outline (`&H001A0D3D`, not pure black — keeps the warm world),
  shadow 4. Title Case; 1 ALL-CAPS payoff word at the entry/pose.
  Never on a dark villain grade (HOOKS §6).
- **Position:** low-centre y≈1450; entry payoff word may sit centre
  (`{\an5}`) on the pose frame.
- **Animation:** bounce-slam: scale 140%→96%→100% over 160ms
  (`\t(0,110,...\fscx96\fscy96)\t(110,160,...\fscx100\fscy100)`)
  with optional `{\frz-2}`→`{\t(0,160,\frz0)}` tilt settle on the
  payoff word only. Exit hard cut on beat. One family all reel.
- **Word timing:** on the drum/beat hit or sung onset, 0…−33ms;
  chant/repeat words re-pop each repeat (that repetition is the mode).
- **Max:** 3 words/line, 1 line.

### 3.6 Sad minimal — text may be absent; when present, whisper
- **Look:** Cormorant Garamond 58, warm off-white (`&H00F2E8DC`),
  hairline outline 2 at 70% opacity + shadow 1, sentence case, one
  muted amber accent word at most once per section. No glow, no pop.
  Cormorant hairlines vanish small — never below 54px; if the
  brightest-frame test fails, switch to Playfair 60 before adding
  outline weight.
- **Position:** low-centre y≈1500, or lower-third-left
  (`{\an1}` + MarginL 96) for photo/memory shots; consistent per reel.
- **Animation:** slow fade only: `\fad(350,450)`, optional 12px rise
  over the full hold via `\move`. Exit completes on the bar/phrase
  end. Long holds are correct here; empty seconds are correct too.
- **Word timing:** whole phrase at phrase onset (no word-by-word —
  grief doesn't karaoke); hold ≥1.2s or to phrase end.
- **Max:** 6 words/line, 1 line; many beats get no text at all.

### 3.7 Manga panel — speech-hit captions in a panel world
- **Look:** Montserrat ExtraBold 88, white, heavy black outline 6,
  **no shadow** (flat print), one yellow accent word. Pairs with the
  `capcut-manga-panel` border/grade; text stays inside the panel
  frame (add border width to margins if the frame is ≥24px).
- **Position:** low-centre inside panel y≈1470; a reaction word may
  sit top-corner (`{\an7}`/`{\an9}`) like a panel burst, once per
  section max, tilted `{\frz-4}`.
- **Animation:** stamp entrance: scale 160%→100% in 70ms, hard cut
  out; optional 1-frame white outline flash via
  `\t(0,40,\3c&H00FFFFFF&)` then back — payoff hits only, ≤3/reel.
- **Word timing:** on the impact/beat frame exactly (0ms target);
  hold 0.5–1 beat. Sound-effect words are original invented hits
  only (e.g. a generic impact word we write), never copied SFX text
  from a published manga panel.
- **Max:** 4 words/line, 1 line; burst word = 1 word.

### 3.8 Typewriter — generator mode (story/quote tension, short lines)
- **Generator:** `captions_ass.py --mode typewriter` (per-character
  alpha reveal timed inside each word; pace derives from the word
  timings, so a long-held word types slowly — it is not a fixed
  ~0.1s/char) or `--mode typewriter-word` (per-word alpha reveal,
  the Indic-safe form). Default style `Typewriter` (above); another
  §2 style may be chosen with `--style`.
- **Limits (honest):** **no blinking cursor** — the fixed-layout
  alpha reveal cannot place a cursor after the revealed prefix
  (that needs successive prefix events, not implemented). Short
  lines only; one animation family per reel still applies — never
  mix typewriter into a phonk/lyric-pop reel.
- **Indic:** per-character mode **refuses** Devanagari / Telugu /
  Malayalam text with an error (§4); use `typewriter-word`,
  karaoke, or word-pop there.

### 3.9 Horror hook — generator style (dark villain title, hook only)

Shipped in `captions_ass.py` (Batch 38C), closing the top
caption-taxonomy gap in `CAPCUT-TEXT.md`. Original design — no
dripping/jagged display face (Creepster/Nosifer stay unadopted
candidates): the horror read comes from squeeze, spacing, colour
and slow motion, so it stays legible.

- **Look:** Bebas Neue (already on the §1 OFL shelf, tall condensed
  Latin capitals) at 116px, squeezed/stretched by style
  `ScaleX 82 / ScaleY 112`, wide Latin letter-spacing `Spacing 6`,
  bone white `#EDE6DA` (unsung/secondary) with blood-red `#B3001B`
  accent (active word / karaoke sung fill; `--accent blood-red` or
  `#RRGGBB`), thick near-black outline 6 + shadow 4, margins
  L72/R196/V460 (band bottom y≈1460).
- **Animation:** slow fade in/out (500/350ms, capped to a fraction
  of short lines so the hook still reaches full opacity) and a
  scale creep 96%→104% of the 82/112 base across the whole line —
  continuous across word-pop events, inside each karaoke segment —
  instead of a pop/slam. No shake, no glow.
- **Max / warning:** hook/title only, **max 2 words/line**, short
  hook only. The generator warns when `--max-words` > 2 or the
  input runs past 6 words: body dialogue/lyrics belong in the mode
  family, not the horror face. **Caps are not auto-applied** — the
  generator never re-cases text; supply hook words in caps yourself
  if you want caps.
- **Font truth:** Bebas Neue is **not installed on this machine**
  (§1: `fc-match "Bebas Neue"` falls back to Noto Sans, checked
  2026-12-16) and generation warns to verify it resolves to Bebas
  Neue itself on the render machine. Install the OFL face or pass
  `--font` with a verified tall condensed family; a silent fallback
  sans is a failed render, not the style.
- **Flicker (`--effect flicker`, OFF by default):** optional alpha
  dip on the **active word only**, word-pop/karaoke modes only
  (refused with typewriter modes). Dip to ~60% visible
  (`\alpha&H66&`, never invisible/black/white), 160ms per dip,
  **≤3 dips/line** then steady, first dip ≥100ms after word onset,
  dip must finish before the word ends. Rate `--flicker-hz`
  default 2.0, **hard cap 3 flashes/second — above 3 is refused**
  (scheduler also enforces ≤3 dip onsets in any sliding 1s window).
  ⚠️ Photosensitivity/epilepsy caution: the cap follows common
  ≤3-flashes-in-1s guidance but is **not a medical guarantee** —
  keep flicker off unless the hook truly needs it, never on body
  captions, prefer off for unknown audiences.
- **Indic:** §4 rules apply exactly — `Spacing` forced to **0**
  (the wide Latin spacing never reaches Indic text), size +8%,
  Bebas Neue must be swapped via `--font` for a verified-coverage
  family (the condensed look does not travel; keep the
  blood-red/creep treatment on the Indic family, whole words only;
  per-char typewriter still refuses Indic scripts).

### 3.10 Cute bubble — generator style (cute/couple/comedy, short phrases)

Shipped in `captions_ass.py` (Batch 39C), closing the cute-bubble
caption-taxonomy gap in `CAPCUT-TEXT.md`. Original treatment — the
"bubble" is the rounded face + thick soft outline, nothing copied.

- **Look:** Fredoka (rounded letterforms, OFL candidate, §1) at
  78px, cream resting words `#FFF3E4` (unsung/secondary) with
  soft-pink `#FF8FAB` sung/active accent, thick soft-plum outline
  `#6E2B45` (width 6) + shadow 2, slight Latin `Spacing 1`,
  margins L80/R196/V450 (band bottom y≈1470). **No pill/badge
  background shape by default** — `BorderStyle` stays **1**
  (outline+shadow only); `--box` (§3.14) adds an opaque
  sharp-cornered **rectangle** (BorderStyle 3), never a rounded
  pill — a pill would still need a drawn shape layer outside
  this generator (`CAPCUT-TEXT.md` shapes). Never claim a pill.
- **Animation:** gentle bounce in word-pop — active word
  **112%→97%→100% over 200ms** (130ms overshoot + 70ms settle),
  far smaller/slower than PhonkPop's 135%/90ms slam. Karaoke /
  karaoke-instant / typewriter-word (and Latin typewriter-char)
  also work; the pink/cream fill carries those modes.
- **Max / warning:** short phrases, **max 4 words/line**. The
  generator warns when `--max-words` > 4 or the input runs past
  hook/short-phrase length. Never on dark villain/phonk grades.
- **Font truth:** Fredoka is **not installed on this machine**
  (§1: `fc-match "Fredoka"` falls back to Noto Sans, checked
  2026-12-16) and generation warns to verify it resolves to
  Fredoka itself on the render machine. Install the OFL face or
  pass `--font` with a verified rounded family; a silent fallback
  sans is a failed render, not the style.
- **Indic:** §4 rules apply exactly — `Spacing` forced to **0**
  (the slight Latin spacing never reaches Indic text), size +8%,
  Fredoka must be swapped via `--font` for a verified-coverage
  family (the rounded look does not travel; keep the
  cream/pink/bounce treatment on the Indic family, whole words
  only; per-char typewriter still refuses Indic scripts), and
  generation warns for exactly this.

### 3.11 Luxury title — generator style (editorial title/hook only)

Shipped in `captions_ass.py` (Batch 39C), closing the luxury-title
caption-taxonomy gap in `CAPCUT-TEXT.md`. Original treatment —
flat colour only, no metallic/texture fill.

- **Look:** Cinzel (inscriptional capitals, OFL candidate, §1) at
  68px, wide Latin letter-spacing `Spacing 8`, ivory resting words
  `#F5EFE0` (unsung/secondary) with flat gold `#D4AF37`
  sung/active accent (`--accent gold` or `#RRGGBB`; no
  metallic/chrome/texture fill), thin warm outline 2 + shadow 2,
  **title-safe top band**: Alignment 8 (top-centre), MarginV 260,
  generous side margins L120/R240 inside the safe zone.
- **Animation:** slow fade in/out **600/450ms** instead of any
  pop (no scale bounce/slam), capped to a fraction of short lines
  so the title still reaches full opacity. Karaoke /
  karaoke-instant / word-pop / typewriter-word (and Latin
  typewriter-char) also work.
- **Max / warning:** title/hook only, **1–3 words/line**, never
  full lyrics/body captions — those stay in the mode family
  (`ElegantSerif` for elegant lyric lines). The generator warns
  when `--max-words` > 3 or the input runs past title length.
  **Caps are not auto-applied** — the generator never re-cases
  text; supply title words in caps yourself if you want caps.
- **Font truth:** Cinzel is **not installed on this machine**
  (§1: `fc-match "Cinzel"` falls back to Noto Sans, checked
  2026-12-16) and generation warns to verify it resolves to
  Cinzel itself on the render machine. Install the OFL face or
  pass `--font` with a verified inscriptional/serif-caps family;
  a silent fallback sans is a failed render, not the style.
- **Indic:** §4 rules apply exactly — `Spacing` forced to **0**
  (the wide Latin letterspacing never reaches Indic text — it
  would break joining/shaping), size +8%, Cinzel must be swapped
  via `--font` for a verified-coverage family (the caps look does
  not travel; keep the ivory/gold/slow-fade treatment on the
  Indic family, whole words only; per-char typewriter still
  refuses Indic scripts), and generation warns for exactly this.

### 3.12 Handwritten — generator style (diary / lo-fi / romantic lines)

Shipped in `captions_ass.py` (Batch 42A), closing the handwritten
caption-taxonomy gap in `CAPCUT-TEXT.md`. Original treatment.

- **Look:** Caveat (OFL 1.1, §1 shelf) at 72px (handwriting reads
  smaller, +15% over ElegantSerif), warm-ink treatment — warm cream
  resting `#FFF1DC`, warm amber sung/active `#FFB35C`, warm-brown
  outline, Spacing 0 (letter-spacing breaks the hand), and a slight
  **−2° style Angle** (Latin only). Diary / lo-fi / romantic
  personal lines; never mixed with the serif family in one reel.
- **Animation:** gentle word-pop 106% → 100% over 180ms, no
  bounce/slam. Karaoke / karaoke-instant / word-pop /
  typewriter-word (and Latin typewriter-char) also work.
- **Max / warning:** **≤5 words/line**; the generator warns past
  diary-line length. Short personal lines, not dense lyric blocks.
- **Font truth:** Caveat is **not installed on this machine**
  (§1: `fc-match "Caveat"` falls back to Noto Sans, checked
  2026-12-16) and generation warns to verify it resolves to Caveat
  itself on the render machine. Install the OFL face or pass
  `--font` with a verified handwritten family; a silent fallback
  sans is a failed render, not the style.
- **Indic:** §4 rules apply exactly — per-char refused, whole words
  intact, Spacing forced 0, size +8%, and the Caveat hand **and the
  −2° tilt do not travel** (Angle forced 0); swap via `--font` for a
  verified-coverage family and keep the warm-ink/gentle-pop
  treatment. Generation warns for exactly this.

### 3.13 Minimal sans — generator style (clean subtitle / explainer)

Shipped in `captions_ass.py` (Batch 42A), closing the neutral-minimal
caption-taxonomy gap in `CAPCUT-TEXT.md`. Original treatment.

- **Look:** Inter (OFL candidate, Manrope alternate — verify
  licence, §1) at a small 56px, neutral white `#FFFFFF`
  sung/active on light-grey `#D9D9D9` unsung/resting, thin neutral
  outline, slight Latin Spacing 1, lower-third-safe band
  (Alignment 2, MarginV 500, text-band bottom y=1420, inside the
  safe zone and clear of bottom platform UI). Clean subtitle /
  explainer register, **not a hook face** and not `SadMinimal`
  (that stays the serif whisper).
- **Animation:** **fade only** — 250/250ms in/out, pop_scale 100,
  no pop, bounce, creep or scale tags in any mode. Karaoke /
  karaoke-instant / word-pop / typewriter-word (and Latin
  typewriter-char) change only the fill/reveal, never the scale.
- **Max / warning:** **≤7 words/line**; the generator warns past
  clean-subtitle length.
- **Font truth:** Inter is **not installed on this machine**
  (§1: `fc-match "Inter"` falls back to Noto Sans, checked
  2026-12-16) and generation warns to verify it resolves to Inter
  itself on the render machine. Install the OFL face or pass
  `--font` with a verified neutral sans; a silent fallback is a
  failed render, not the style.
- **Indic:** §4 rules apply exactly — per-char refused, whole words
  intact, Spacing forced 0 (the slight Latin spacing never reaches
  Indic text), size +8%, Inter swapped via `--font` for a
  verified-coverage family; the neutral white/fade-only treatment
  travels on the Indic family. Generation warns for exactly this.

### 3.14 Hollow outline + box rectangle — generator style/options (Batch 44A)

Shipped in `captions_ass.py`, closing the karaoke-box/hollow
caption-taxonomy gap in `CAPCUT-TEXT.md` as far as ASS honestly
allows. Original treatments.

- **`HollowOutline` style / `--hollow` option:** transparent fill,
  outline only. Primary/Secondary/accent alpha is forced fully
  transparent (`&HFF&`), shadow is removed (a filled shadow
  silhouette would break the hollow look), and the outline is
  bumped to a readable width (min 3px, capped by Fontsize so
  counters stay open). The resting outline takes the style's
  resting text colour (made opaque); the sung/active word's
  **outline** switches to the accent — in karaoke via a `\t`
  transform on `\3c` at each word onset (the `\kf` fill sweep is
  transparent, so the outline switch is the progress signal), in
  word-pop via `\3c` on the active word. Typewriter reveal and
  flicker animate outline alpha only (`\3a`), never `\alpha`
  (which would restore an opaque fill). `HollowOutline` itself:
  Montserrat ExtraBold 92px (shelf face, no new font), white
  resting outline, yellow accent outline, outline 4, max
  4 words/line; `--hollow` applies the same treatment to any
  style. Needs a dark/contrasting background and large type —
  on a bright frame a light outline vanishes, so the §5
  brightest-frame gate decides. Hook/display only, not body
  lyrics.
- **`--box` option (any filled style):** ASS **BorderStyle 3** —
  an opaque **rectangle** behind the line, sharp-cornered,
  **not a rounded pill/badge** (libass BorderStyle 3 has no
  corner radius and this generator draws no shape layer; never
  claim a pill). In libass the box colour is the style
  OutlineColour and the Outline value is the box padding
  (Outline 0 draws no box), so `--box` sets OutlineColour to an
  opaque box colour (default: the style BackColour made opaque —
  near-black for most styles, plum for `CuteBubble`; override
  `--box-colour #RRGGBB`, alpha forced opaque), Outline to
  padding (~15% of Fontsize, 10–20px; `--box-padding 4-40`), and
  Shadow 0. Every mode works: karaoke shows the full-line box
  from the first frame with the `\kf` sweep on top; word-pop's
  box grows as words accumulate; typewriter's box spans only
  the revealed text. Line grouping shrinks the safe width by
  2× padding so the box stays out of the right rail; flicker
  dips only fill alpha (`\1a`) so the box stays steady.
- **Refused combination:** `--box` + `--hollow` (or `--box` on
  `HollowOutline`) is refused — BorderStyle 3 replaces the glyph
  outline with the box, so a transparent fill on an opaque box
  would render the words invisible. Use `--box` with a filled
  style, or hollow without `--box`.
- **Indic:** §4 rules apply unchanged to both — per-char
  typewriter refused, whole words intact, Spacing/Angle forced
  0, size +8%, Latin face swapped via `--font` (generation warns
  naming `HollowOutline` for Indic text). Without
  `--box`/`--hollow` every legacy style/mode output stays
  byte-identical.

## 4. Hindi Devanagari + Telugu script notes

- **Coverage check is required, per font, before first use** — Latin
  display faces (Anton, Bebas Neue, Fredoka, Cinzel, Montserrat,
  Playfair Display, Cormorant Garamond, Caveat, Inter) must be assumed
  **Latin-only** until a
  glyph test proves otherwise. Devanagari shelf: Poppins (Latin +
  Devanagari, one family — closest match to the Latin pop look),
  Mukta, Hind, Noto Sans Devanagari. Telugu shelf: Noto Sans Telugu,
  Hind Guntur. All OFL 1.1 per B4-6 / §1 search. Keep the mode's
  size/position/animation; swap only the family (Poppins ExtraBold
  stands in for Montserrat/Anton roles; there is no OFL Anton-like
  Devanagari/Telugu on this shelf — do not fake it with fake-bold).
- **Glyph/shaping test (mandatory):** render one test line containing
  conjuncts, matras and a nukta/halant case (Devanagari) or
  ottu/subjoined forms (Telugu) plus digits, and eyeball it at 100%:
  no tofu boxes, no detached matra, no broken conjunct. libass uses
  HarfBuzz shaping — if shaping is broken, the font/build is wrong,
  not the text. Also confirm the *installed* weight exists (a missing
  ExtraBold silently falls back and changes the look).
- **Timing granularity:** word-level only. Never split a word into
  `\k` syllables across a conjunct/matra boundary, and never reveal
  a word character-by-character — shaping must see the whole word.
  Karaoke `\kf` fill sweeps are also word-level for Indic scripts.
  `captions_ass.py` enforces this: per-character `typewriter`
  **refuses** Devanagari (U+0900–097F), Telugu (U+0C00–0C7F) and
  Malayalam (U+0D00–0D7F); word-level modes force `Spacing: 0`,
  bump size **+8%**, and warn that the Latin display font must be
  swapped via `--font` for a verified-coverage family (below).
  Other complex scripts (Arabic, Thai, …) are **not** auto-detected
  — choose a word-level mode for them manually. `HorrorHook`,
  `CuteBubble`, `LuxuryTitle`, `Handwritten`, `MinimalSans` and
  `HollowOutline` are no exceptions: their Latin spacing
  (6 / 1 / 8 / 0 / 1 / 0) is forced to **0**, size +8%,
  `Handwritten`'s −2° Angle forced to **0**, and
  Bebas Neue / Fredoka / Cinzel / Caveat / Inter / Montserrat
  ExtraBold swapped via `--font` (§3.9–§3.14), with a generation
  warning naming the style. `--box`/`--hollow` (§3.14) change
  none of this.
- **Typography adjustments:** `Spacing: 0` always (letter-spacing
  breaks Indic joining/shaping); no ALL-CAPS transform (no case);
  line height +15–25% vs Latin (matras/ottu need headroom — in ASS
  this means larger MarginV clearance and, for 2-line events, `\N`
  with a blank-ish spacing check on the contact frame); size +5–10%
  vs the Latin spec at the same role (Indic glyphs read smaller).
  Accent-word colour override is fine; per-character colour inside
  a shaped word is not.
- **Transliteration fallback:** if no verified-coverage font is
  available on the render machine, fall back to Roman transliteration
  (Hinglish/Tenglish) in the mode's Latin font — **only with the
  user's spelling/register check before first use** (HOOKS
  non-negotiable 6), one spelling system per reel, never mixed
  scripts in one line. Transliteration is a fallback, not a style:
  log it in the reel notes so the native-script version can replace
  it once fonts are verified. Never ship tofu or a mismatched
  default-font fallback instead.

## 5. Verification (caption gate — run before sending)

1. **Brightest/busiest frame contrast (B2.7):** extract the brightest
   frame under each caption band (hook/drop/outro contact frames,
   B2-1), composite the caption, and check white+accent against it —
   not the average frame. Pass = every word legible without squinting;
   fix order: strengthen outline → add soft shadow/glow duplicate →
   darken band with a subtle gradient → move anchor. Never fix by
   adding a second accent colour.
2. **120px test (B3.2/B3.3):** shrink frame 1 and one mid-reel
   caption frame to ≈120px wide. Hook/payoff word readable; body
   captions at least word-shape readable; subject/emotion nameable
   muted. Elegant/sad small text is exempt from full readability at
   120px but must not turn into visual noise over the face.
3. **Onset offset:** report caption onset − vocal/beat onset in ms
   per line (median + worst). Pass: median within −67…+17ms
   (1–2 frames early to half a frame late at 30fps), no line
   readable >100ms before it is sung/spoken (read-ahead check on
   3 spot lines against the waveform, B2.7), karaoke `\k` sum =
   line duration ±2cs.
4. **Safe zone + face:** overlay x 64–896 / y 220–1540 guides on
   contact frames; no text in right rail or bottom UI block, no text
   over eyes, accent words ≤1/line, animation families ≤3, words/
   line within mode max, case rules per HOOKS.
5. **Font truth:** `fc-match` each named family+weight on the render
   machine; Indic lines pass the §4 shaping test frame. A silent
   fallback font = fail, re-render.
6. **Muted phone-width pass:** watch muted at phone size — each line
   readable inside its hold time; if a line can't be read in time,
   split it or drop words, never shrink below the mode floor
   (elegant 56 / sad 54 / others 72px at 1080w).

## 6. Example dialogue lines (placeholder original words only)

Times are illustrative. `\N` = line break (avoid; shown once).
Accent override + reset shown in phonk/cold lines.

```ass
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:02.00,0:00:02.50,PhonkPop,,0,0,0,,{\fscx135\fscy135\t(0,90,0.6,\fscx100\fscy100)}WATCH {\c&H00382AFF&}EYES{\r}
Dialogue: 0,0:00:04.00,0:00:06.40,ElegantSerif,,0,0,0,,{\fad(140,220)}soft light, {\c&H004AD5FF&}slow{\r} evening
Dialogue: 0,0:00:08.00,0:00:10.20,KaraokeHighlight,,0,0,0,,{\fad(100,150)}{\kf45}hold {\kf55}the {\kf60}quiet {\kf60}line
Dialogue: 0,0:00:12.00,0:00:13.60,ColdWordPop,,0,0,0,,{\fscx112\fscy112\t(0,80,0.7,\fscx100\fscy100)}he counted {\c&H00FFD9B3&}every{\r} move
Dialogue: 0,0:00:15.00,0:00:15.60,MassFestival,,0,0,0,,{\fscx140\fscy140\t(0,110,0.6,\fscx96\fscy96)\t(110,160,0.8,\fscx100\fscy100)}{\c&H0000C2FF&}ENTRY{\r} TIME
Dialogue: 0,0:00:18.00,0:00:20.40,SadMinimal,,0,0,0,,{\fad(350,450)}an empty chair, still warm
Dialogue: 0,0:00:22.00,0:00:22.50,MangaPanel,,0,0,0,,{\fscx160\fscy160\t(0,70,0.5,\fscx100\fscy100)}ONE {\c&H004AD5FF&}HIT{\r}
```

Word-by-word elegant reveal (alpha `\t` inside one line event;
offsets are ms from line start, from real word onsets):

```ass
Dialogue: 0,0:00:04.00,0:00:06.40,ElegantSerif,,0,0,0,,{\fad(0,220)}{\alpha&H00&}soft {\alpha&HFF&\t(420,560,\alpha&H00&)}light, {\alpha&HFF&\t(980,1120,\alpha&H00&)}slow {\alpha&HFF&\t(1500,1640,\alpha&H00&)}evening
```

## 7. Integration notes

- Preset mapping: `montagem-phonk`→PhonkPop, `lyrics-pop`/
  `slow-smooth-lyrics`→ElegantSerif or KaraokeHighlight (song decides:
  elegant song = serif, sing-along energy = karaoke),
  `capcut-karaoke-highlight`→KaraokeHighlight (single accent replaces
  its colour cycle), `voice-cold-monologue`→ColdWordPop,
  `mass-dance-festival`→MassFestival, `capcut-sad-piano-memories`→
  SadMinimal, `capcut-manga-panel`→MangaPanel. Preset JSONs are not
  edited by this batch; a later batch can point their `text` blocks
  at these style names.
- **Generator usage (`captions_ass.py`, stdlib only, shipped):**
  input is caller-supplied word-timed JSON — real user-supplied
  lyrics/script only, force-aligned upstream (e.g. faster-whisper
  word JSON); the generator never invents/completes/corrects text.
  ```sh
  # words.json: [{"word":"soft","start":0.00,"end":0.45}, ...]  (s)
  #             or {"words":[...]}; "-" reads stdin
  python3 captions_ass.py words.json --mode karaoke -o cap.ass
  python3 captions_ass.py words.json --mode karaoke-instant -o cap.ass
  python3 captions_ass.py words.json --mode typewriter -o cap.ass
  python3 captions_ass.py words.json --mode typewriter-word -o cap.ass
  python3 captions_ass.py words.json --mode word-pop -o cap.ass
  python3 captions_ass.py hook.json --mode word-pop --style horror-hook
  python3 captions_ass.py hook.json --mode karaoke --style horror-hook \
      --effect flicker --flicker-hz 2   # flicker OFF unless asked; ≤3/s
  python3 captions_ass.py words.json --mode word-pop --style cute-bubble
  python3 captions_ass.py title.json --mode karaoke --style luxury-title \
      --accent gold
  python3 captions_ass.py diary.json --mode word-pop --style handwritten
  python3 captions_ass.py subs.json --mode karaoke --style minimal-sans
  python3 captions_ass.py words.json --mode karaoke --box  # rectangle
  python3 captions_ass.py hook.json --mode word-pop --style hollow-outline
  python3 captions_ass.py words.json --mode karaoke --hollow
  python3 captions_ass.py --list-styles   # 14 generator styles
  ffmpeg -i in.mp4 -vf "subtitles=cap.ass" -c:a copy out.mp4
  ```
  Modes: `karaoke` (`\kf` sweep), `karaoke-instant` (`\k` switch),
  `typewriter` (per-char), `typewriter-word` (Indic-safe per-word),
  `word-pop` (baseline: accumulating line, active word scaled +
  accent, future words never shown — no read-ahead). Options:
  `--style` (incl. `horror-hook` §3.9, `cute-bubble` §3.10,
  `luxury-title` §3.11, `handwritten` §3.12, `minimal-sans` §3.13,
  `hollow-outline` §3.14), `--box` (BorderStyle 3 opaque
  rectangle, not a pill; `--box-colour`/`--box-padding`) and
  `--hollow` (transparent-fill outline; refused with `--box`),
  `--size-preset
  elegant|pop` (62/96px), `--font` (required swap for Indic),
  `--font-size` 40–160, `--accent` (`#RRGGBB` / `&HAABBGGRR` /
  `blood-red` / `gold`), `--effect flicker` (off by default, word-pop/
  karaoke only) + `--flicker-hz` (default 2.0, hard cap 3
  flashes/s, above refused), `--max-words`, `--line-gap`,
  `--hold-ms`. Caps are never auto-applied. Validation is strict
  (bad timings/text/mode/style/flicker-rate fail with an error,
  exit 2; warnings on stderr — incl. the Bebas Neue / Fredoka /
  Cinzel / Caveat / Inter `fc-match` warnings, §1/§3.9–§3.13, and
  the Indic spacing-0/font-swap warnings). **65 tests pass** incl.
  libass renders (Batch 35C + 38C horror/flicker + 39C
  cute-bubble/luxury-title + 42A handwritten/minimal-sans + 44A
  box/hollow, re-run 2026-12-16); legacy
  styles/modes stay **byte-identical** (guard test).
  Limits: no typewriter cursor (§3.8); line breaking uses a
  character-width **estimate** — §5 brightest-frame/120px gate on a
  contact frame is still mandatory; every named font needs
  `fc-match` verification (§1/§5.5). pysubs2 remains an uninstalled
  candidate only if a future need exceeds this generator.
- Log per reel (B3.10): mode/style, font+weight actually resolved,
  accent hex, onset-offset median/worst, brightest-frame + 120px
  pass/fail. A caption style the user rejects stays rejected.
