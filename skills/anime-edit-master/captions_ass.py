#!/usr/bin/env python3
"""captions_ass.py — ASS karaoke / typewriter / word-pop caption generator.

Batch 35C. Fills the karaoke-sweep + typewriter gaps noted in
CAPTIONS.md (7 styles) and CAPCUT-TEXT.md (typewriter = gap, Latin
only, ~0.08-0.12s/char) with a generator instead of hand-written ASS.

Input is word-timed JSON supplied by the caller — real lyrics / real
script, force-aligned upstream (e.g. faster-whisper). This module
never invents, completes, or "corrects" lyric text; it only times and
styles the words it is given:

    [{"word": "soft", "start": 0.00, "end": 0.45}, ...]   # seconds
    {"words": [ ... ]}                                     # also accepted

Modes (one animation family per file, CAPTIONS.md global contract):
  karaoke        one event per line, smooth \\kf fill sweep per word
  karaoke-instant  same line, \\k instant colour switch per word
  typewriter     per-character alpha reveal, timed inside each word
  typewriter-word  per-word alpha reveal (the Indic-safe typewriter)
  word-pop       baseline for comparison: accumulating line, one event
                 per word, active word scaled + accent, future words
                 never shown (no read-ahead)

Visual styles are the CAPTIONS.md section 2 blocks verbatim, plus a
Typewriter style (Courier Prime candidate from CAPCUT-TEXT.md — OFL
status/font presence must be verified on the render machine with
fc-match before use; a silent fallback font is a failed render).

Batch 38C adds HorrorHook, closing the top caption-taxonomy gap in
CAPCUT-TEXT.md (horror = hook/title word only, 1-2 words, large;
dialogue/lyrics stay in the mode family). Original design, no dripping
display face: Bebas Neue (already on the CAPTIONS.md section 1 OFL
shelf, tall/condensed Latin capitals) squeezed further with style
ScaleX 82 / ScaleY 112, wide Latin letter-spacing (Spacing 6), bone
white with a blood-red accent (default, or --accent blood-red /
#RRGGBB), thick near-black outline. Per line it slow-fades in/out
(500/350ms, capped to a fraction of short lines so the hook still
reaches full opacity) and creeps 96% -> 104% of its base scale across
the whole line — continuous across word-pop events, inside each
karaoke segment — instead of a pop/slam. Supply hook words in caps
yourself if you want caps; the generator never re-cases text.
fc-match warning: Bebas Neue is NOT installed on every render machine
(it falls back to a default sans here) — generation warns to verify
`fc-match "Bebas Neue"` resolves to Bebas Neue itself; a silent
fallback is a failed render, not a style choice.

Batch 39C adds the two remaining taxonomy styles (CAPCUT-TEXT.md
cute-bubble + luxury rows), both original treatments:
  CuteBubble   rounded letterforms via Fredoka (OFL candidate on the
               taxonomy shelf — Baloo 2 is the heavier alternate;
               verify licence + fc-match before use), cream resting
               words, soft-pink sung/active accent, thick soft
               plum outline, max 4 words/line, and a gentle bounce
               in word-pop (112% -> 97% -> 100% over 200ms, far
               smaller/slower than PhonkPop's 135%/90ms slam).
               HONEST LIMIT: there is NO pill/badge/box background
               shape — BorderStyle stays 1 (outline+shadow); the
               "bubble" is the rounded face + thick soft outline
               only. A rounded pill would need a drawn shape layer
               outside this generator (CAPCUT-TEXT.md shapes); the
               Batch 44A --box option below adds an honest opaque
               RECTANGLE behind the line, never a rounded pill.
  LuxuryTitle  Cinzel (OFL candidate on the taxonomy shelf,
               inscriptional capitals — verify licence + fc-match),
               letterspaced caps (Spacing 8, Latin only), ivory
               resting words, flat gold accent (default, or
               --accent gold / #RRGGBB; no metallic/texture fill),
               thin warm outline, max 3 words/line, slow fade
               600/450ms instead of any pop, title-safe top band
               (Alignment 8, MarginV 260, generous side margins
               inside the safe zone). Title/hook only, not lyrics;
               supply caps yourself — the generator never re-cases.
Both work in karaoke / karaoke-instant / word-pop / typewriter-word
(and Latin typewriter-char). Indic rules apply unchanged: per-char
refused, Spacing forced 0 (LuxuryTitle's letterspacing and
CuteBubble's slight spacing never reach Indic text), size +8%, and
the Latin display face must be swapped via --font for a verified
Indic family — the pink/cream or gold/fade treatment travels, the
display font does not. Neither Fredoka nor Cinzel is installed on
every render machine (both fall back to a default sans here), so
generation warns to verify fc-match resolves to the named face.

Batch 42A adds the handwritten + neutral-minimal taxonomy styles
(CAPCUT-TEXT.md handwritten/minimal rows), both original treatments:
  Handwritten  Caveat (OFL 1.1 on the CAPTIONS.md section 1 shelf —
               verify fc-match before use) at 72px (handwriting
               reads smaller, +15% over ElegantSerif per
               CAPTIONS.md 3.2), warm-ink treatment (warm cream
               resting #FFF1DC, warm amber sung/active #FFB35C,
               warm-brown outline), a slight -2 degree style Angle
               (Latin only — forced back to 0 for Indic text, see
               below), max 5 words/line, and a gentle word-pop
               (106% -> 100% over 180ms, no bounce/slam). Diary /
               lo-fi / romantic personal lines; never mixed with
               the serif family in one reel.
  MinimalSans  Inter (OFL candidate — Manrope is the alternate;
               verify licence + fc-match before use), neutral
               white sung/active on light-grey unsung/resting,
               thin neutral outline, small 56px, slight Latin
               Spacing 1, max 7 words/line, fade only (250/250ms,
               pop_scale 100 — no pop, bounce, creep or scale
               tags in any mode), lower-third-safe band
               (Alignment 2, MarginV 500, text-band bottom
               y=1420, inside the safe zone and clear of the
               bottom platform UI). Clean subtitle / explainer
               register, not a hook face.
Both work in karaoke / karaoke-instant / word-pop / typewriter-word
(and Latin typewriter-char). Indic rules apply unchanged: per-char
refused, whole words intact, Spacing forced 0 (MinimalSans's slight
Latin spacing never reaches Indic text), size +8%, and the Latin
face must be swapped via --font for a verified Indic family — for
Handwritten the Caveat hand and the -2 degree tilt do not travel
(Angle forced 0; keep the warm-ink/gentle-pop treatment), for
MinimalSans the neutral white/fade treatment travels on the Indic
family. Neither Caveat nor Inter is installed on every render
machine (both fall back to a default sans here), so generation
warns to verify fc-match resolves to the named face.

Batch 44A adds the box/pill + hollow-outline caption options
(CAPCUT-TEXT.md shapes/hollow rows), as options on any style plus
one dedicated style:
  --box        ASS BorderStyle 3: an OPAQUE RECTANGLE behind the
               line. Honest limit: it is a sharp-cornered rectangle,
               NOT a rounded pill/badge — libass BorderStyle 3 has
               no corner radius, and this generator draws no shape
               layer. In libass the box colour is the style
               OutlineColour and the Outline value is the box
               padding (Outline 0 draws no box at all, verified by
               render), so --box sets OutlineColour to an opaque
               box colour (default: the style BackColour made
               opaque — near-black for most styles, plum for
               CuteBubble; override with --box-colour #RRGGBB, alpha
               is forced opaque), Outline to padding
               (~15% of Fontsize, 10-20px; --box-padding 4-40), and
               Shadow 0 (a shadow would offset behind the box).
               Compatible with every mode (verified by libass
               render): karaoke shows the full-line box from the
               first frame with the \\kf sweep on top; word-pop's
               box grows as words accumulate; typewriter's box
               spans only the revealed text and grows with it.
               Line grouping shrinks the safe width by 2x padding
               so the box itself stays out of the right rail.
               Flicker dips only the fill alpha (\\1a) so the box
               stays steady instead of flashing.
  HollowOutline / --hollow
               transparent fill, outline only. Primary/Secondary/
               accent alpha is forced to &HFF& (fully transparent),
               shadow is removed (a filled shadow silhouette would
               break the hollow look), and the outline is bumped
               to a readable width (min 3px, capped by Fontsize so
               counters stay open). The resting outline takes the
               style's resting text colour (SecondaryColour made
               opaque); the sung/active word's OUTLINE switches to
               the accent — in karaoke via a \\t transform on \\3c
               at each word onset (the \\kf fill sweep itself is
               transparent, so the outline switch is the progress
               signal), in word-pop via \\3c on the active word.
               Typewriter reveal animates outline alpha only
               (\\3a), never \\alpha (which would restore an opaque
               fill); flicker likewise dips \\3a only. HollowOutline
               is the dedicated style: Montserrat ExtraBold 92px
               (shelf face, no new font), white resting outline,
               yellow accent outline, outline 4, max 4 words/line;
               --hollow applies the same treatment to any style.
               Hollow text needs a dark/contrasting background and
               large type — on a bright frame a light outline
               vanishes, so check the brightest-frame gate.
               --box + --hollow (or --box on HollowOutline) is
               refused: BorderStyle 3 replaces the glyph outline
               with the box, so a transparent fill on an opaque
               box would render the words invisible.
Indic rules apply unchanged to both: per-char typewriter refused,
whole words intact, Spacing/Angle forced 0, size +8%, Latin face
swapped via --font. Neither option changes any legacy output:
without --box/--hollow every style/mode is byte-identical.

--effect flicker (off by default, word-pop/karaoke only): alpha dip
on the ACTIVE word only, taste-capped — dip to \\alpha&H66& (still
~60% visible, never invisible/black/white), 160ms per dip, at most
3 dips per line then steady, first dip >=100ms after the word onset
so the word registers first, and a dip must finish before the word
ends. EPILEPSY / PHOTOSENSITIVITY CAUTION: flicker can trigger
seizures in photosensitive viewers. The rate is hard-capped at
3 flashes/second (--flicker-hz, default 2.0; >3 is refused, and the
scheduler also enforces <=3 dip onsets in any sliding 1s window
across word/line boundaries) — that cap follows the common
"no more than 3 flashes in one second" guidance but is NOT a medical
guarantee: keep flicker off unless the hook truly needs it, never
use it on body captions, and prefer off for unknown audiences.
--size-preset elegant|pop overrides Fontsize to 62 / 96 px at
1080x1920 (3.2% / 5.0% of frame height) when a mode needs the other
register than its default style; default keeps the style's own size.

Safe zone (1080x1920, CAPTIONS.md section 0): text inside
x 64-896 (right rail is platform UI), y 220-1540. Style margins
encode this: MarginR 196 keeps text left of x=884, MarginV 420-470
with Alignment 2 puts the text-band bottom at y 1450-1500. Lines are
grouped by the style's max words/line, an estimated safe-width
character cap, phrase gaps, and a max line span — never auto-wrapped
(WrapStyle 2).

Hindi/Telugu/Malayalam shaping (CAPTIONS.md section 4): Indic words
must be shaped whole by libass/HarfBuzz. Per-character splitting
breaks conjuncts/matras/ottu, so typewriter (char) mode REFUSES
Devanagari (U+0900-097F), Telugu (U+0C00-0C7F) and Malayalam
(U+0D00-0D7F) text with a clear error — use typewriter-word,
karaoke, or word-pop, which are word-level. This applies to
HorrorHook exactly as to every style. For Indic text the
generator also forces Spacing 0 (letter-spacing breaks joining —
so HorrorHook's wide Latin spacing never reaches Indic text),
bumps size +8% (Indic glyphs read smaller), and warns that the
Latin display fonts must be swapped for a verified-coverage family
(Poppins / Mukta / Hind / Noto Sans Devanagari; Noto Sans Telugu /
Hind Guntur) via --font. Other complex scripts (Arabic, Thai, ...)
are not auto-detected: use a word-level mode for them too.

Karaoke timing follows CAPTIONS.md 3.3: each \\k/\\kf value is
(next word onset - this word onset) in centiseconds, the last word
runs to its end, and the values sum to the line duration (rounding
is reconciled onto the largest segment, so the sum is exact).

Known limits: no typewriter cursor (the fixed-layout alpha reveal
cannot place a cursor after the revealed prefix — that needs
successive prefix events); typewriter char pace is derived from the
word timings, so a long-held word types slowly; character-width
line breaking is an estimate, so check the brightest-frame / 120px
gate (CAPTIONS.md section 5) on a contact frame before shipping.

Library:
    from captions_ass import generate_ass, validate_words
    ass = generate_ass(words, mode="karaoke")          # -> str
    ass, warnings = generate_with_warnings(words, mode="typewriter")
    ass = generate_ass(words, mode="word-pop", style="horror-hook")
    ass = generate_ass(words, mode="word-pop", style="horror-hook",
                       effect="flicker", flicker_hz=2.0)  # <=3, see above
    ass = generate_ass(words, mode="word-pop", style="cute-bubble")
    ass = generate_ass(words, mode="karaoke", style="luxury-title",
                       accent="gold")
    ass = generate_ass(words, mode="word-pop", style="handwritten")
    ass = generate_ass(words, mode="karaoke", style="minimal-sans")
    ass = generate_ass(words, mode="karaoke", box=True)   # rectangle
    ass = generate_ass(words, mode="word-pop", box=True,
                       box_colour="#101820", box_padding=14)
    ass = generate_ass(words, mode="word-pop", style="hollow-outline")
    ass = generate_ass(words, mode="karaoke", hollow=True)

CLI:
    python3 captions_ass.py words.json --mode karaoke -o cap.ass
    python3 captions_ass.py words.json --mode typewriter --style elegant-serif
    python3 captions_ass.py words.json --mode word-pop --size-preset pop
    python3 captions_ass.py hook.json --mode word-pop --style horror-hook
    python3 captions_ass.py hook.json --mode karaoke --style horror-hook \
        --effect flicker --flicker-hz 2
    python3 captions_ass.py words.json --mode word-pop --style cute-bubble
    python3 captions_ass.py title.json --mode karaoke --style luxury-title \
        --accent gold
    python3 captions_ass.py diary.json --mode word-pop --style handwritten
    python3 captions_ass.py subs.json --mode karaoke --style minimal-sans
    python3 captions_ass.py words.json --mode karaoke --box
    python3 captions_ass.py words.json --mode word-pop --box \
        --box-colour '#101820' --box-padding 14
    python3 captions_ass.py hook.json --mode word-pop \
        --style hollow-outline
    python3 captions_ass.py words.json --mode karaoke --hollow
    python3 captions_ass.py --list-styles
    cat words.json | python3 captions_ass.py - --mode karaoke-instant

Burn-in (verify libass first: ffmpeg -filters | grep subtitles):
    ffmpeg -i in.mp4 -vf "subtitles=cap.ass" -c:a copy out.mp4
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, replace

__all__ = [
    "STYLES", "MODES", "SIZE_PRESETS", "EFFECTS", "BLOOD_RED_HEX",
    "GOLD_HEX",
    "FLICKER_DEFAULT_HZ", "FLICKER_MAX_HZ", "FLICKER_MAX_DIPS_PER_LINE",
    "CaptionError", "IndicScriptError",
    "validate_words", "detect_indic_script", "group_lines",
    "validate_flicker_hz",
    "generate_ass", "generate_with_warnings", "ass_time", "parse_ass_time",
    "parse_dialogue_events", "karaoke_durations_cs", "strip_tags", "main",
]

PLAY_RES_X, PLAY_RES_Y = 1080, 1920
SAFE_X = (64, 896)          # CAPTIONS.md section 0
SAFE_Y = (220, 1540)
SAFE_WIDTH = SAFE_X[1] - SAFE_X[0]   # 832 px of usable text width

MODES = ("karaoke", "karaoke-instant", "typewriter", "typewriter-word",
         "word-pop")
_MODE_ALIASES = {
    "kf": "karaoke", "karaoke-sweep": "karaoke", "sweep": "karaoke",
    "k": "karaoke-instant", "instant": "karaoke-instant",
    "typewriter-char": "typewriter", "char": "typewriter",
    "word": "typewriter-word", "pop": "word-pop",
}
# elegant = ElegantSerif register, pop = big short-phrase register.
SIZE_PRESETS = {"elegant": 62, "pop": 96}
EFFECTS = ("flicker",)
BLOOD_RED_HEX = "#B3001B"   # HorrorHook accent; --accent blood-red
GOLD_HEX = "#D4AF37"        # LuxuryTitle flat gold; --accent gold
# Flicker taste/safety caps (see module docstring): never >3 flashes/s.
FLICKER_DEFAULT_HZ = 2.0
FLICKER_MAX_HZ = 3.0
FLICKER_MAX_DIPS_PER_LINE = 3
_FLICKER_DIP_S = 0.160          # 70ms down + 90ms back up, then steady
_FLICKER_DIP_ALPHA = "&H66&"    # ~60% visible at the bottom of a dip
_DEFAULT_STYLE = {"karaoke": "KaraokeHighlight",
                  "karaoke-instant": "KaraokeHighlight",
                  "typewriter": "Typewriter",
                  "typewriter-word": "Typewriter",
                  "word-pop": "ColdWordPop"}


class CaptionError(ValueError):
    """Bad input words / options. Message is user-facing."""


class IndicScriptError(CaptionError):
    """Per-character reveal requested for an Indic-script word."""


# --- Indic detection (CAPTIONS.md section 4) -------------------------------
_INDIC_RANGES = (
    ("Devanagari", 0x0900, 0x097F),
    ("Telugu", 0x0C00, 0x0C7F),
    ("Malayalam", 0x0D00, 0x0D7F),
)
# Latin-only until a glyph test proves otherwise (CAPTIONS.md section 4).
_LATIN_ONLY_FONTS = {"Anton", "Bebas Neue", "Montserrat ExtraBold",
                     "Playfair Display", "Cormorant Garamond", "Caveat",
                     "Courier Prime", "Fredoka", "Cinzel",
                     "Inter", "Manrope"}
_INDIC_FONT_HINT = ("Poppins / Mukta / Hind / Noto Sans Devanagari "
                    "(Hindi), Noto Sans Telugu / Hind Guntur (Telugu)")


def detect_indic_script(text: str) -> str | None:
    """Return 'Devanagari'/'Telugu'/'Malayalam' if text uses that block."""
    for ch in text:
        cp = ord(ch)
        for name, lo, hi in _INDIC_RANGES:
            if lo <= cp <= hi:
                return name
    return None


# --- Styles: CAPTIONS.md section 2 verbatim + Typewriter -------------------
@dataclass(frozen=True)
class Style:
    name: str
    font: str
    size: int
    primary: str        # ASS &HAABBGGRR; karaoke: sung/filled colour
    secondary: str      # karaoke: unsung colour
    outline_colour: str
    back_colour: str
    spacing: int
    outline: int
    shadow: int
    margin_l: int
    margin_r: int
    margin_v: int
    max_words: int      # CAPTIONS.md summary table, words/line
    accent: str         # the ONE accent (inline override / active word)
    pop_scale: int      # word-pop baseline entrance scale %
    pop_ms: int
    char_factor: float  # est. mean glyph width as fraction of Fontsize
    scale_x: int = 100  # style ScaleX % (HorrorHook: condensed squeeze)
    scale_y: int = 100  # style ScaleY % (HorrorHook: tall stretch)
    fade_in_ms: int = 0     # slow line fade (0 = legacy per-mode fade)
    fade_out_ms: int = 0
    creep_from_pct: int | None = None   # scale creep across the line,
    creep_to_pct: int | None = None     # % of (scale_x, scale_y) base
    alignment: int = 2      # ASS Alignment (2 bottom, 8 top title band)
    bounce_undershoot_pct: int | None = None  # word-pop bounce settle
    bounce_settle_ms: int = 0                 # (CuteBubble only)
    angle: float = 0        # style Angle deg (Handwritten: -2, Latin)
    border_style: int = 1   # ASS BorderStyle (3 = opaque box, --box)
    bold: int = 0           # ASS Bold flag (all current styles: 0)
    box: bool = False       # Batch 44A --box rectangle behind line
    hollow: bool = False    # Batch 44A transparent fill, outline only
    underline: int = 0      # ASS Underline flag (Batch 50C --underline)

    @property
    def anchor_y(self) -> int:
        """Text-band edge: bottom (Alignment 2) or top (Alignment 8)."""
        if self.alignment == 8:
            return self.margin_v
        return PLAY_RES_Y - self.margin_v

    @property
    def creeps(self) -> bool:
        return self.creep_from_pct is not None

    @property
    def slow_fade(self) -> bool:
        """Slow line fade replaces pop/slam (HorrorHook, LuxuryTitle)."""
        return bool(self.fade_in_ms or self.fade_out_ms)

    def ass_line(self) -> str:
        return (
            f"Style: {self.name},{self.font},{self.size},{self.primary},"
            f"{self.secondary},{self.outline_colour},{self.back_colour},"
            f"{self.bold},0,{self.underline},0,{self.scale_x},{self.scale_y},"
            f"{self.spacing},{self.angle:g},{self.border_style},"
            f"{self.outline},"
            f"{self.shadow},{self.alignment},{self.margin_l},"
            f"{self.margin_r},{self.margin_v},1")


def _s(**kw) -> Style:
    return Style(**kw)


STYLES: dict[str, Style] = {s.name: s for s in (
    _s(name="PhonkPop", font="Anton", size=132,
       primary="&H00FFFFFF", secondary="&H00FFFFFF",
       outline_colour="&H00000000", back_colour="&H96000000",
       spacing=1, outline=7, shadow=3, margin_l=72, margin_r=196,
       margin_v=470, max_words=2, accent="&H00382AFF",
       pop_scale=135, pop_ms=90, char_factor=0.42),
    _s(name="ElegantSerif", font="Playfair Display", size=62,
       primary="&H00FFFFFF", secondary="&H00FFFFFF",
       outline_colour="&H59000000", back_colour="&H73000000",
       spacing=0, outline=2, shadow=2, margin_l=90, margin_r=196,
       margin_v=430, max_words=6, accent="&H004AD5FF",
       pop_scale=108, pop_ms=120, char_factor=0.42),
    _s(name="KaraokeHighlight", font="Montserrat ExtraBold", size=84,
       primary="&H0038E0FF", secondary="&H00FFFFFF",
       outline_colour="&H00000000", back_colour="&H80000000",
       spacing=0, outline=5, shadow=2, margin_l=72, margin_r=196,
       margin_v=440, max_words=5, accent="&H0038E0FF",
       pop_scale=115, pop_ms=90, char_factor=0.46),
    _s(name="ColdWordPop", font="Montserrat ExtraBold", size=78,
       primary="&H00FFFFFF", secondary="&H00FFFFFF",
       outline_colour="&H00000000", back_colour="&H80000000",
       spacing=0, outline=4, shadow=2, margin_l=80, margin_r=196,
       margin_v=460, max_words=4, accent="&H00FFD9B3",
       pop_scale=112, pop_ms=80, char_factor=0.46),
    _s(name="MassFestival", font="Anton", size=124,
       primary="&H00FFFFFF", secondary="&H00FFFFFF",
       outline_colour="&H001A0D3D", back_colour="&H96000000",
       spacing=1, outline=7, shadow=4, margin_l=72, margin_r=196,
       margin_v=470, max_words=3, accent="&H0000C2FF",
       pop_scale=140, pop_ms=110, char_factor=0.42),
    _s(name="SadMinimal", font="Cormorant Garamond", size=58,
       primary="&H00F2E8DC", secondary="&H00F2E8DC",
       outline_colour="&H4D000000", back_colour="&H66000000",
       spacing=0, outline=2, shadow=1, margin_l=96, margin_r=196,
       margin_v=420, max_words=6, accent="&H007FB8E8",
       pop_scale=105, pop_ms=150, char_factor=0.42),
    _s(name="MangaPanel", font="Montserrat ExtraBold", size=88,
       primary="&H00FFFFFF", secondary="&H00FFFFFF",
       outline_colour="&H00000000", back_colour="&H00000000",
       spacing=0, outline=6, shadow=0, margin_l=72, margin_r=196,
       margin_v=450, max_words=4, accent="&H004AD5FF",
       pop_scale=160, pop_ms=70, char_factor=0.46),
    # Gap style (CAPCUT-TEXT.md): monospace, story/quote tension only.
    _s(name="Typewriter", font="Courier Prime", size=64,
       primary="&H00FFFFFF", secondary="&H00FFFFFF",
       outline_colour="&H00000000", back_colour="&H80000000",
       spacing=0, outline=3, shadow=2, margin_l=90, margin_r=196,
       margin_v=440, max_words=5, accent="&H004AD5FF",
       pop_scale=110, pop_ms=80, char_factor=0.60),
    # Batch 38C horror hook (CAPCUT-TEXT.md top gap): hook/title only,
    # 1-2 words. Bebas Neue (CAPTIONS.md s1 shelf, tall condensed
    # Latin) + ScaleX 82/ScaleY 112 squeeze-stretch, wide Latin
    # spacing 6 (forced 0 for Indic), bone white, blood-red accent
    # #B3001B (= primary/sung fill; secondary = unsung bone).
    # char_factor 0.50 is deliberately conservative: it bakes the
    # spacing + squeeze into the safe-width estimate (~14 chars/line
    # at 116px). Slow fade + 96->104% creep replace the pop; verify
    # `fc-match "Bebas Neue"` before rendering (see warnings).
    _s(name="HorrorHook", font="Bebas Neue", size=116,
       primary="&H001B00B3", secondary="&H00DAE6ED",
       outline_colour="&H0005050A", back_colour="&H96000000",
       spacing=6, outline=6, shadow=4, margin_l=72, margin_r=196,
       margin_v=460, max_words=2, accent="&H001B00B3",
       pop_scale=104, pop_ms=500, char_factor=0.50,
       scale_x=82, scale_y=112, fade_in_ms=500, fade_out_ms=350,
       creep_from_pct=96, creep_to_pct=104),
    # Batch 39C cute bubble (CAPCUT-TEXT.md gap): Fredoka rounded
    # letterforms (OFL candidate, taxonomy shelf; Baloo 2 heavier),
    # cream resting #FFF3E4, soft-pink sung/active #FF8FAB, thick
    # soft plum outline #6E2B45 (width 6, opaque for bright frames;
    # softness is the colour, not alpha). NO pill/box background:
    # BorderStyle stays 1. Gentle word-pop bounce 112->97->100 over
    # 130+70ms (vs PhonkPop 135/90 slam). char_factor 0.52 (rounded
    # face is wide) -> ~20 chars/line at 78px. Verify fc-match.
    _s(name="CuteBubble", font="Fredoka", size=78,
       primary="&H00AB8FFF", secondary="&H00E4F3FF",
       outline_colour="&H00452B6E", back_colour="&H80452B6E",
       spacing=1, outline=6, shadow=2, margin_l=80, margin_r=196,
       margin_v=450, max_words=4, accent="&H00AB8FFF",
       pop_scale=112, pop_ms=130, char_factor=0.52,
       bounce_undershoot_pct=97, bounce_settle_ms=70),
    # Batch 39C luxury title (CAPCUT-TEXT.md gap): Cinzel
    # inscriptional caps (OFL candidate, taxonomy shelf), Spacing 8
    # letterspacing (Latin only; forced 0 for Indic), ivory resting
    # #F5EFE0, flat gold sung/active #D4AF37 (no metallic fill),
    # thin warm outline, slow fade 600/450 replacing any pop
    # (pop_scale 100 = no pop), title-safe top band Alignment 8 /
    # MarginV 260 with generous L120/R240 inset inside the safe
    # zone. char_factor 0.72 bakes caps width + spacing into the
    # safe-width estimate (~17 chars/line at 68px). Verify fc-match;
    # supply caps yourself, generator never re-cases.
    _s(name="LuxuryTitle", font="Cinzel", size=68,
       primary="&H0037AFD4", secondary="&H00E0EFF5",
       outline_colour="&H5906121A", back_colour="&H73000000",
       spacing=8, outline=2, shadow=2, margin_l=120, margin_r=240,
       margin_v=260, max_words=3, accent="&H0037AFD4",
       pop_scale=100, pop_ms=600, char_factor=0.72,
       fade_in_ms=600, fade_out_ms=450, alignment=8),
    # Batch 42A handwritten (CAPCUT-TEXT.md gap): Caveat (OFL 1.1,
    # CAPTIONS.md s1 shelf) at 72px (+15% over ElegantSerif, hand
    # reads smaller), warm cream resting #FFF1DC, warm amber
    # sung/active #FFB35C, warm-brown outline #402612, slight -2deg
    # style Angle (Latin only; forced 0 for Indic), Spacing 0
    # (letter-spacing breaks the hand), gentle word-pop 106->100
    # over 180ms with no bounce. char_factor 0.40 (Caveat is
    # narrow) -> ~28 chars/line at 72px. Verify fc-match.
    _s(name="Handwritten", font="Caveat", size=72,
       primary="&H005CB3FF", secondary="&H00DCF1FF",
       outline_colour="&H00122640", back_colour="&H80122640",
       spacing=0, outline=3, shadow=2, margin_l=90, margin_r=196,
       margin_v=430, max_words=5, accent="&H005CB3FF",
       pop_scale=106, pop_ms=180, char_factor=0.40, angle=-2),
    # Batch 42A minimal sans (CAPCUT-TEXT.md gap): Inter neutral
    # sans (OFL candidate; Manrope alternate — verify licence +
    # fc-match), neutral white sung/active #FFFFFF, light-grey
    # unsung/resting #D9D9D9, thin neutral outline, small 56px,
    # slight Latin Spacing 1 (forced 0 for Indic), fade only
    # 250/250ms with pop_scale 100 (no pop/bounce/creep/scale),
    # lower-third-safe band Alignment 2 / MarginV 500 (text-band
    # bottom y=1420, inside safe zone, clear of bottom UI).
    # char_factor 0.48 -> ~30 chars/line at 56px. Verify fc-match.
    _s(name="MinimalSans", font="Inter", size=56,
       primary="&H00FFFFFF", secondary="&H00D9D9D9",
       outline_colour="&H66000000", back_colour="&H66000000",
       spacing=1, outline=2, shadow=1, margin_l=96, margin_r=196,
       margin_v=500, max_words=7, accent="&H00FFFFFF",
       pop_scale=100, pop_ms=250, char_factor=0.48,
       fade_in_ms=250, fade_out_ms=250),
    # Batch 44A hollow outline (CAPCUT-TEXT.md hollow row):
    # transparent fill (Primary/Secondary/accent alpha &HFF&),
    # outline only — white resting outline, yellow #FFE038 accent
    # outline on the sung/active word (karaoke switches \3c at each
    # word onset; word-pop pins \3c on the active word), outline 4
    # (thinner vanishes at this size, verified by render), no
    # shadow (a filled silhouette would break the hollow look),
    # Montserrat ExtraBold 92px (existing shelf face, no new font
    # to verify), max 4 words/line, ColdWordPop-like gentle pop.
    # Needs a dark/contrasting background; --hollow applies the
    # same treatment to any other style. --box is refused with it
    # (BorderStyle 3 replaces the outline with the box, leaving a
    # transparent fill invisible on an opaque rectangle).
    _s(name="HollowOutline", font="Montserrat ExtraBold", size=92,
       primary="&HFF38E0FF", secondary="&HFFFFFFFF",
       outline_colour="&H00FFFFFF", back_colour="&HFF000000",
       spacing=0, outline=4, shadow=0, margin_l=80, margin_r=196,
       margin_v=460, max_words=4, accent="&HFF38E0FF",
       pop_scale=112, pop_ms=80, char_factor=0.46, hollow=True),
)}
_STYLE_ALIASES = {re.sub(r"(?<!^)(?=[A-Z])", "-", n).lower(): n
                  for n in STYLES}


def _resolve_style(style: str | None, mode: str) -> Style:
    if style is None:
        return STYLES[_DEFAULT_STYLE[mode]]
    key = style.strip()
    if key in STYLES:
        return STYLES[key]
    if key.lower() in _STYLE_ALIASES:
        return STYLES[_STYLE_ALIASES[key.lower()]]
    raise CaptionError(
        f"unknown style {style!r}; choose from "
        + ", ".join(sorted(STYLES)) + " (or kebab-case, e.g. elegant-serif)")


def _resolve_mode(mode: str) -> str:
    m = _MODE_ALIASES.get(mode.strip().lower(), mode.strip().lower())
    if m not in MODES:
        raise CaptionError(f"unknown mode {mode!r}; choose from "
                           + ", ".join(MODES))
    return m


def _ass_colour(value: str) -> str:
    """Accept #RRGGBB, &HAABBGGRR, 'blood-red' or 'gold'."""
    v = value.strip()
    if v.lower() in ("blood-red", "blood"):
        v = BLOOD_RED_HEX
    if v.lower() == "gold":
        v = GOLD_HEX
    m = re.fullmatch(r"#([0-9A-Fa-f]{6})", v)
    if m:
        r, g, b = m.group(1)[0:2], m.group(1)[2:4], m.group(1)[4:6]
        return f"&H00{b}{g}{r}".upper()
    if re.fullmatch(r"&H[0-9A-Fa-f]{8}&?", v):
        return ("&H" + v[2:10]).upper()
    raise CaptionError(f"bad colour {value!r}; use #RRGGBB, "
                       "&HAABBGGRR, blood-red or gold")


def _with_alpha(colour: str, alpha: str) -> str:
    """&HAABBGGRR with the alpha byte replaced ('00' opaque, 'FF' clear)."""
    return f"&H{alpha}{colour[4:]}"


def _opaque(colour: str) -> str:
    return _with_alpha(colour, "00")


def _transparent(colour: str) -> str:
    return _with_alpha(colour, "FF")


def _box_padding_for(size: int) -> int:
    """Default BorderStyle 3 padding: ~15% of Fontsize, 10-20px.

    libass treats the Outline value as box padding and draws NO box
    at Outline 0 (verified by render), so the floor matters.
    """
    return max(10, min(20, int(round(size * 0.15))))


def _apply_box(st: Style, box_colour: str | None,
               box_padding: int | None) -> Style:
    """Batch 44A --box: BorderStyle 3 opaque RECTANGLE behind the line.

    Not a rounded pill — libass has no corner radius here. The box
    colour is the style OutlineColour in libass; default is the
    style BackColour made opaque (near-black for most styles), or
    OutlineColour if BackColour is fully transparent. Shadow is
    removed (it would offset a second rectangle behind the box).
    """
    if box_colour is not None:
        colour = _opaque(_ass_colour(box_colour))
    elif st.back_colour[2:4] != "FF":
        colour = _opaque(st.back_colour)
    else:
        colour = _opaque(st.outline_colour)
    return replace(st, box=True, border_style=3,
                   outline=box_padding if box_padding is not None
                   else _box_padding_for(st.size),
                   outline_colour=colour, back_colour=colour, shadow=0)


def _apply_hollow(st: Style) -> Style:
    """Batch 44A hollow: transparent fill, outline only.

    Fill colours keep their RGB but alpha is forced &HFF&; the
    resting outline takes the resting text colour (SecondaryColour
    made opaque) and builders switch the sung/active outline to
    the accent. Outline is bumped to >=3px (thinner vanishes) but
    capped by Fontsize so glyph counters stay open; shadow/back
    are removed so no filled silhouette shows through.
    """
    width = min(max(st.outline, 3), max(3, st.size // 16))
    return replace(st, hollow=True, border_style=1, box=False,
                   primary=_transparent(st.primary),
                   secondary=_transparent(st.secondary),
                   accent=_transparent(st.accent),
                   outline_colour=_opaque(st.secondary),
                   back_colour="&HFF000000", outline=width, shadow=0)


def validate_flicker_hz(hz) -> float:
    """Validate a flicker rate: finite, >0, <=3 flashes/second.

    The 3/s cap is a hard refusal, not a clamp — a faster strobe is
    a photosensitivity hazard (see module docstring), so the caller
    must choose a safe rate explicitly.
    """
    if isinstance(hz, bool) or not isinstance(hz, (int, float)) \
            or not math.isfinite(hz):
        raise CaptionError(f"flicker_hz must be a finite number, got {hz!r}")
    if hz <= 0:
        raise CaptionError("flicker_hz must be > 0 (omit effect='flicker' "
                           "for no flicker)")
    if hz > FLICKER_MAX_HZ:
        raise CaptionError(
            f"flicker_hz {hz} refused: flicker is hard-capped at "
            f"{FLICKER_MAX_HZ:g} flashes/second (epilepsy/"
            "photosensitivity caution — no fast strobe; see "
            "captions_ass.py docstring). Use <=3, default 2.0, or "
            "leave flicker off.")
    return float(hz)


def _resolve_effect(effect, flicker_hz, mode: str):
    """Return (effect|None, rate_hz); validate the combination."""
    if effect is None or (isinstance(effect, str)
                          and effect.strip().lower() in ("", "none")):
        if flicker_hz is not None:
            validate_flicker_hz(flicker_hz)   # cap error wins if unsafe
            raise CaptionError("flicker_hz given without "
                               "effect='flicker' — pass both, or neither")
        return None, FLICKER_DEFAULT_HZ
    eff = effect.strip().lower() if isinstance(effect, str) else effect
    if eff not in EFFECTS:
        raise CaptionError(f"unknown effect {effect!r}; choose from "
                           + ", ".join(EFFECTS) + " (or omit for none)")
    rate = validate_flicker_hz(
        FLICKER_DEFAULT_HZ if flicker_hz is None else flicker_hz)
    if mode in ("typewriter", "typewriter-word"):
        raise CaptionError(
            "effect='flicker' refused with typewriter modes: the "
            "per-character/word alpha reveal already owns \\alpha, so "
            "an active-word flicker would fight the reveal. Use "
            "word-pop or karaoke for flicker.")
    return eff, rate


# --- Input validation --------------------------------------------------------
_FORBIDDEN = set("{}\\")  # would break ASS override parsing; never mangle text


def validate_words(data) -> list[dict]:
    """Validate word-timed input; return [{word,start,end}, ...] floats.

    Raises CaptionError on: empty input, missing/non-numeric fields,
    empty or whitespace/brace/backslash-containing words, negative or
    non-finite times, end <= start, non-monotonic starts, overlaps.
    Gaps between words are fine (phrase breaks). Extra keys (e.g.
    whisper probability) are ignored.
    """
    if isinstance(data, dict) and isinstance(data.get("words"), list):
        data = data["words"]
    if not isinstance(data, list) or not data:
        raise CaptionError(
            "no words: expected a non-empty JSON list "
            '[{"word": ..., "start": s, "end": s}, ...] of real, '
            "user-supplied timed words")
    words: list[dict] = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise CaptionError(f"word {i}: expected an object with "
                               f"word/start/end, got {type(item).__name__}")
        missing = [k for k in ("word", "start", "end") if k not in item]
        if missing:
            raise CaptionError(f"word {i}: missing {', '.join(missing)}")
        word = item["word"]
        if not isinstance(word, str) or not word.strip():
            raise CaptionError(f"word {i}: word must be a non-empty string")
        word = word.strip()
        if any(c.isspace() for c in word):
            raise CaptionError(
                f"word {i} ({word!r}): contains whitespace — supply one "
                "timed token per entry so reveals land on real onsets")
        bad = _FORBIDDEN & set(word)
        if bad or any(ord(c) < 0x20 for c in word):
            raise CaptionError(
                f"word {i} ({word!r}): contains {sorted(bad) or 'control'} "
                "characters that break ASS parsing; fix the source text "
                "rather than letting the generator mangle it")
        start, end = item["start"], item["end"]
        for label, v in (("start", start), ("end", end)):
            if isinstance(v, bool) or not isinstance(v, (int, float)) \
                    or not math.isfinite(v):
                raise CaptionError(f"word {i} ({word!r}): {label} must be "
                                   f"a finite number of seconds, got {v!r}")
        start, end = float(start), float(end)
        if start < 0:
            raise CaptionError(f"word {i} ({word!r}): start {start} < 0")
        if end <= start:
            raise CaptionError(f"word {i} ({word!r}): end {end} must be "
                               f"after start {start}")
        if words:
            prev = words[-1]
            if start < prev["start"]:
                raise CaptionError(
                    f"word {i} ({word!r}): start {start} goes backwards "
                    f"(previous start {prev['start']}) — timings must be "
                    "monotonic")
            if start < prev["end"] - 1e-9:
                raise CaptionError(
                    f"word {i} ({word!r}): starts {start} before previous "
                    f"word {prev['word']!r} ends {prev['end']} — overlapping "
                    "word timings; fix the alignment upstream")
        words.append({"word": word, "start": start, "end": end})
    return words


# --- Line grouping -----------------------------------------------------------
def group_lines(words: list[dict], max_words: int, max_chars: int,
                line_gap_s: float = 0.75,
                max_line_s: float = 6.0) -> list[list[dict]]:
    """Group validated words into caption lines (phrase-aware, no wrap)."""
    lines: list[list[dict]] = []
    cur: list[dict] = []
    cur_chars = 0
    for w in words:
        if cur:
            gap = w["start"] - cur[-1]["end"]
            span = w["end"] - cur[0]["start"]
            if (len(cur) >= max_words or gap > line_gap_s
                    or span > max_line_s
                    or cur_chars + 1 + len(w["word"]) > max_chars):
                lines.append(cur)
                cur, cur_chars = [], 0
        cur.append(w)
        cur_chars += len(w["word"]) + (1 if len(cur) > 1 else 0)
    if cur:
        lines.append(cur)
    return lines


# --- ASS time helpers --------------------------------------------------------
def ass_time(seconds: float) -> str:
    """Seconds -> H:MM:SS.cc (centisecond rounding, ASS event format)."""
    cs = max(0, int(round(seconds * 100)))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def parse_ass_time(text: str) -> float:
    m = re.fullmatch(r"(\d+):(\d{2}):(\d{2})\.(\d{2})", text.strip())
    if not m:
        raise CaptionError(f"bad ASS time {text!r}")
    h, mi, s, cs = (int(x) for x in m.groups())
    return h * 3600 + mi * 60 + s + cs / 100.0


_TAG_RE = re.compile(r"\{[^}]*\}")


def strip_tags(text: str) -> str:
    return _TAG_RE.sub("", text)


def parse_dialogue_events(ass: str) -> list[dict]:
    """Parse Dialogue lines back out (QC / tests): start,end,style,text."""
    events = []
    for line in ass.splitlines():
        if line.startswith("Dialogue:"):
            parts = line[len("Dialogue:"):].split(",", 9)
            if len(parts) != 10:
                raise CaptionError(f"unparseable Dialogue line: {line!r}")
            events.append({
                "layer": int(parts[0]), "start": parse_ass_time(parts[1]),
                "end": parse_ass_time(parts[2]), "style": parts[3].strip(),
                "text": parts[9]})
    return events


def karaoke_durations_cs(text: str) -> list[int]:
    """All \\k/\\kf/\\ko centisecond values in an event text, in order."""
    return [int(v) for v in re.findall(r"\\k[fo]?(\d+)", text)]


# --- Event builders ----------------------------------------------------------
def _event(start: float, end: float, style: Style, text: str) -> str:
    if end <= start:            # centisecond rounding guard
        end = start + 0.01
    return (f"Dialogue: 0,{ass_time(start)},{ass_time(end)},"
            f"{style.name},,0,0,0,,{text}")


def _creep_tag(style: Style, start_ms: int, end_ms: int,
               total_ms: int) -> str:
    """Scale-creep tags for one segment of a creeping (HorrorHook) line.

    The segment's event covers [start_ms, end_ms] of a line lasting
    total_ms; scale interpolates creep_from_pct -> creep_to_pct of the
    style's (scale_x, scale_y) base across the WHOLE line, so word-pop
    events join without a scale jump at word boundaries. Inline
    \\fscx/\\fscy override the style ScaleX/ScaleY, hence values are
    computed from that base (82/112 for HorrorHook), not from 100.
    """
    total = max(1, total_ms)
    dur = max(1, end_ms - start_ms)

    def at(ms: int) -> tuple[int, int]:
        pct = style.creep_from_pct + (style.creep_to_pct
                                      - style.creep_from_pct) \
            * min(1.0, max(0.0, ms / total))
        return (round(style.scale_x * pct / 100),
                round(style.scale_y * pct / 100))

    x0, y0 = at(start_ms)
    x1, y1 = at(end_ms)
    return (r"\fscx%d\fscy%d\t(0,%d,\fscx%d\fscy%d)"
            % (x0, y0, dur, x1, y1))


class _FlickerScheduler:
    """Schedules taste-capped alpha dips on active words.

    Guarantees, across word AND line boundaries: dip onsets at least
    1/rate apart, at most 3 onsets in any sliding 1s window (so even
    exactly 3Hz cannot put 4 onsets inside one second), at most
    FLICKER_MAX_DIPS_PER_LINE dips per line, first dip >=100ms after
    the word onset, and every dip fully returns to opaque >=50ms
    before the word ends. Words too short for a complete dip get none.
    """

    def __init__(self, rate_hz: float):
        self.rate_hz = rate_hz
        # Ceil to whole ms: ASS transform times are integer ms, and
        # 1000/3 = 333.33ms rounded down to 333ms would emit dips at
        # 3.003Hz — over the cap in the file even if floats were not.
        self.period_s = math.ceil(1000.0 / rate_hz) / 1000.0
        self.dip_starts: list[float] = []
        self.line_dips = 0

    def reset_line(self) -> None:
        self.line_dips = 0

    def schedule(self, active_start: float,
                 active_end: float) -> list[float]:
        """Dip start times (absolute seconds) inside one active word."""
        latest = active_end - 0.05 - _FLICKER_DIP_S
        candidate = active_start + 0.10
        out: list[float] = []
        while self.line_dips < FLICKER_MAX_DIPS_PER_LINE \
                and candidate <= latest:
            earliest = candidate
            if self.dip_starts:
                earliest = max(earliest,
                               self.dip_starts[-1] + self.period_s)
            if len(self.dip_starts) >= 3:
                earliest = max(earliest, self.dip_starts[-3] + 1.001)
            earliest = math.ceil(earliest * 1000) / 1000.0  # ASS ms grid
            if earliest > latest:
                break
            self.dip_starts.append(earliest)
            self.line_dips += 1
            out.append(earliest)
            candidate = earliest + self.period_s
        return out


def _flicker_channel(style: Style) -> str:
    """Which alpha channel a flicker dip may touch (Batch 44A).

    Legacy styles dip \\alpha (whole glyph). With --box that would
    flash the box segment too, so only the fill (\\1a) dips and the
    rectangle stays steady; hollow dips only the outline (\\3a),
    since \\alpha would restore a visible fill mid-dip. Both
    verified by libass render.
    """
    if style.box:
        return "1a"
    if style.hollow:
        return "3a"
    return "alpha"


def _flicker_tag(dip_starts: list[float], event_start: float,
                 channel: str = "alpha") -> str:
    """Alpha-dip transforms for dips, times relative to the event."""
    if not dip_starts:
        return ""
    parts = [rf"\{channel}&H00&"]
    for dip in dip_starts:
        t0 = int(round((dip - event_start) * 1000))
        parts.append(r"\t(%d,%d,\%s%s)" % (t0, t0 + 70, channel,
                                           _FLICKER_DIP_ALPHA))
        parts.append(r"\t(%d,%d,\%s&H00&)" % (t0 + 70, t0 + 160,
                                              channel))
    return "".join(parts)


def _karaoke_events(lines, style: Style, instant: bool,
                    flicker: _FlickerScheduler | None = None) -> list[str]:
    tag = "k" if instant else "kf"
    out = []
    for line in lines:
        t0, t1 = line[0]["start"], line[-1]["end"]
        # CAPTIONS 3.3: duration = next onset - this onset; last to its end.
        bounds = [w["start"] for w in line] + [t1]
        raw = [(bounds[i + 1] - bounds[i]) * 100 for i in range(len(line))]
        cs = [max(0, int(round(v))) for v in raw]
        diff = int(round((t1 - t0) * 100)) - sum(cs)
        if diff and cs:         # reconcile rounding on the largest segment
            j = max(range(len(cs)), key=lambda i: cs[i])
            cs[j] = max(0, cs[j] + diff)
        line_ms = int(round((t1 - t0) * 1000))
        if flicker is not None:
            flicker.reset_line()
        segments = []
        for c, w in zip(cs, line):
            extra = ""
            if style.creeps:    # creep inside each segment (see helper)
                extra += _creep_tag(style, 0, line_ms, line_ms)
            if style.hollow:
                # Fill sweep is transparent, so progress is the
                # outline switching resting -> accent at word onset
                # (\t on \3c, verified in libass). \1a/\2a pinned
                # clear so no fill can show.
                onset_ms = int(round((w["start"] - t0) * 1000))
                extra += (r"\1a&HFF&\2a&HFF&\3c%s&"
                          r"\t(%d,%d,\3c%s&)" % (
                              _opaque(style.outline_colour),
                              onset_ms, onset_ms + 1,
                              _opaque(style.accent)))
            if flicker is not None:
                extra += _flicker_tag(
                    flicker.schedule(w["start"], w["end"]), t0,
                    _flicker_channel(style))
            segments.append(r"{\%s%d%s}%s" % (tag, c, extra, w["word"]))
        if style.slow_fade:
            # Slow fade (HorrorHook/LuxuryTitle), capped so a short
            # line still reaches full opacity and the last word is
            # not faded away entirely.
            fade = r"{\fad(%d,%d)}" % (
                min(style.fade_in_ms, int(round(line_ms * 0.40))),
                min(style.fade_out_ms, int(round(line_ms * 0.30))))
        else:
            fade = r"{\fad(100,150)}"
        out.append(_event(t0, t1, style, fade + " ".join(segments)))
    return out


def _alpha_reveal(text: str, onset_ms: int, extra: str = "",
                  hollow: bool = False) -> str:
    """Invisible until onset_ms (from event start), then snap visible.

    Hollow reveals outline alpha only (\\3a): a plain \\alpha reveal
    would restore an opaque fill. With --box the plain \\alpha
    reveal is correct — libass draws the box only around revealed
    text, so the rectangle grows with the typewriter (verified).
    """
    if hollow:
        return (r"{\1a&HFF&\2a&HFF&\3a&HFF&\4a&HFF&"
                r"\t(%d,%d,\3a&H00&)%s}%s"
                % (onset_ms, onset_ms + 1, extra, text))
    return (r"{\alpha&HFF&\t(%d,%d,\alpha&H00&)%s}%s"
            % (onset_ms, onset_ms + 1, extra, text))


def _typewriter_events(lines, style: Style, per_char: bool,
                       hold_ms: int, next_starts) -> list[str]:
    out = []
    for li, line in enumerate(lines):
        t0 = line[0]["start"]
        end = _line_end(line, hold_ms, next_starts[li])
        event_ms = int(round((end - t0) * 1000))
        # HorrorHook in a typewriter mode: creep rides in every reveal
        # segment; flicker is refused upstream (alpha already owned).
        extra = _creep_tag(style, 0, event_ms, event_ms) \
            if style.creeps else ""
        parts = []
        for wi, w in enumerate(line):
            if wi:
                parts.append(" ")
            onset = int(round((w["start"] - t0) * 1000))
            if per_char:
                step = (w["end"] - w["start"]) * 1000 / len(w["word"])
                parts.append("".join(
                    _alpha_reveal(ch, onset + int(round(j * step)), extra,
                                  hollow=style.hollow)
                    for j, ch in enumerate(w["word"])))
            else:
                parts.append(_alpha_reveal(w["word"], onset, extra,
                                           hollow=style.hollow))
        if style.slow_fade:
            fade = r"{\fad(%d,%d)}" % (
                min(style.fade_in_ms, int(round(event_ms * 0.40))),
                min(style.fade_out_ms, int(round(event_ms * 0.30))))
        else:
            fade = r"{\fad(0,180)}"
        out.append(_event(t0, end, style, fade + "".join(parts)))
    return out


def _line_end(line, hold_ms: int, next_start: float | None) -> float:
    end = line[-1]["end"] + hold_ms / 1000.0
    if next_start is not None:
        end = min(end, next_start)
    return max(end, line[-1]["end"])   # never cut the last word short


def _word_pop_events(lines, style: Style, hold_ms: int,
                     next_starts,
                     flicker: _FlickerScheduler | None = None) -> list[str]:
    out = []
    for li, line in enumerate(lines):
        line_end = _line_end(line, hold_ms, next_starts[li])
        line_start = line[0]["start"]
        total_ms = int(round((line_end - line_start) * 1000))
        if flicker is not None:
            flicker.reset_line()
        for wi, w in enumerate(line):
            end = line[wi + 1]["start"] if wi + 1 < len(line) else line_end
            # Creep window for this event, as offsets into the line.
            creep = _creep_tag(
                style,
                int(round((w["start"] - line_start) * 1000)),
                int(round((end - line_start) * 1000)),
                total_ms) if style.creeps else ""
            dips = flicker.schedule(w["start"], w["end"]) \
                if flicker is not None else []
            # Hollow: fill pinned clear, colour lives in the outline
            # (resting outline for previous words, accent outline
            # for the active word). Legacy: accent/resting fill.
            if style.hollow:
                rest_tag = r"\1a&HFF&\2a&HFF&\3c%s&" % _opaque(
                    style.outline_colour)
                active_tag = r"\1a&HFF&\2a&HFF&\3c%s&" % _opaque(
                    style.accent)
            else:
                rest_tag = r"\1c%s&" % style.secondary
                active_tag = r"\1c%s&" % style.accent
            shown = []
            for pj, prev in enumerate(line[:wi + 1]):
                if pj:
                    shown.append(" ")
                if pj < wi:
                    # Previous words at rest, in the resting colour (for
                    # KaraokeHighlight primary is the accent, so pin white).
                    shown.append(r"{%s%s}%s" % (creep, rest_tag,
                                                prev["word"]))
                elif style.slow_fade:
                    # No pop (HorrorHook creep / LuxuryTitle minimal):
                    # accent active word only; optional flicker dips
                    # on the active word only.
                    shown.append(r"{%s%s%s}%s" % (
                        creep,
                        _flicker_tag(dips, w["start"],
                                     _flicker_channel(style)),
                        active_tag, w["word"]))
                else:
                    if style.name == "MassFestival":   # bounce-slam, 3.5
                        pop = (r"{\fscx140\fscy140\t(0,110,0.6,\fscx96"
                               r"\fscy96)\t(110,160,0.8,\fscx100\fscy100)}")
                    elif style.bounce_undershoot_pct is not None:
                        # CuteBubble gentle bounce: small overshoot,
                        # slight undershoot, settle (200ms total).
                        pop = (r"{\fscx%d\fscy%d\t(0,%d,0.6,\fscx%d"
                               r"\fscy%d)\t(%d,%d,0.8,\fscx100"
                               r"\fscy100)}" % (
                                   style.pop_scale, style.pop_scale,
                                   style.pop_ms,
                                   style.bounce_undershoot_pct,
                                   style.bounce_undershoot_pct,
                                   style.pop_ms,
                                   style.pop_ms
                                   + style.bounce_settle_ms))
                    else:
                        pop = (r"{\fscx%d\fscy%d\t(0,%d,0.6,\fscx100"
                               r"\fscy100)}" % (style.pop_scale,
                                                style.pop_scale,
                                                style.pop_ms))
                    shown.append(r"%s{%s%s}%s" % (
                        pop,
                        _flicker_tag(dips, w["start"],
                                     _flicker_channel(style)),
                        active_tag, w["word"]))
            if style.slow_fade:
                # Slow fade per LINE: in on the first event (capped to
                # that event so it completes before the word switch),
                # out on the last (capped to the post-word hold, so it
                # does not eat the last word; 0 if there is no hold).
                event_ms = int(round((end - w["start"]) * 1000))
                fade_in = min(style.fade_in_ms, event_ms) if wi == 0 else 0
                if wi == 0 and len(line) == 1:
                    fade_in = min(fade_in, int(round(event_ms * 0.40)))
                fade_out = 0
                if wi + 1 == len(line):
                    hold_avail = int(round((end - w["end"]) * 1000))
                    fade_out = min(style.fade_out_ms, max(0, hold_avail))
                fade = r"{\fad(%d,%d)}" % (fade_in, fade_out) \
                    if fade_in or fade_out else ""
            else:
                fade = r"{\fad(0,160)}" if wi + 1 == len(line) else ""
            out.append(_event(w["start"], end, style,
                              fade + "".join(shown)))
    return out


# --- Generator ---------------------------------------------------------------
def generate_with_warnings(words, mode: str = "karaoke",
                           style: str | None = None, *,
                           size_preset: str | None = None,
                           font: str | None = None,
                           font_size: int | None = None,
                           accent: str | None = None,
                           max_words: int | None = None,
                           line_gap_s: float = 0.75,
                           hold_ms: int = 250,
                           effect: str | None = None,
                           flicker_hz: float | None = None,
                           box: bool = False,
                           box_colour: str | None = None,
                           box_padding: int | None = None,
                           hollow: bool = False,
                           underline: bool = False,
                           pill: bool = False,
                           ) -> tuple[str, list[str]]:
    """Generate ASS text + non-fatal warnings. See module docstring."""
    mode = _resolve_mode(mode)
    effect, flicker_rate = _resolve_effect(effect, flicker_hz, mode)
    st = _resolve_style(style, mode)
    words = validate_words(words)
    warnings: list[str] = []

    if size_preset is not None and size_preset not in SIZE_PRESETS:
        raise CaptionError(f"unknown size preset {size_preset!r}; "
                           f"choose from {', '.join(SIZE_PRESETS)}")
    if font_size is not None and not (40 <= font_size <= 160):
        raise CaptionError("font_size must be 40-160 px at 1080x1920 "
                           "(CAPTIONS.md floors: elegant 56, sad 54, "
                           "others 72; hook words may go larger)")
    if max_words is not None and max_words < 1:
        raise CaptionError("max_words must be >= 1")
    if line_gap_s < 0 or hold_ms < 0:
        raise CaptionError("line_gap_s and hold_ms must be >= 0")
    # Batch 44A box/hollow combination rules. BorderStyle 3 replaces
    # the glyph outline with the box, so hollow (transparent fill,
    # outline only) on a box would render the words invisible.
    if pill:
        raise CaptionError(
            "rounded pill refused: ASS/libass has no corner-radius "
            "background (BorderStyle 3 is a sharp rectangle). Use "
            "--box for an honest rectangle, or draw a pill as a "
            "separate overlay layer in the renderer — never label "
            "a rectangle a pill.")
    if box and (hollow or st.hollow):
        raise CaptionError(
            "box + hollow refused: BorderStyle 3 replaces the glyph "
            "outline with the opaque box, so a transparent hollow "
            "fill would be invisible on the rectangle. Use --box "
            "with a filled style, or hollow without --box.")
    if not box and (box_colour is not None or box_padding is not None):
        raise CaptionError("box_colour/box_padding given without "
                           "box=True — pass box=True (CLI --box), or "
                           "neither")
    if box_padding is not None and (isinstance(box_padding, bool)
                                    or not isinstance(box_padding, int)
                                    or not 4 <= box_padding <= 40):
        raise CaptionError("box_padding must be an int 4-40px "
                           "(BorderStyle 3 padding; 0 would draw no "
                           "box at all in libass)")

    # Indic shaping gate: refuse per-character splitting, whole-word only.
    indic = [(w, detect_indic_script(w["word"])) for w in words]
    indic_scripts = sorted({s for _, s in indic if s})
    if mode == "typewriter" and indic_scripts:
        bad = next(w["word"] for w, s in indic if s)
        raise IndicScriptError(
            f"typewriter (per-character) refused: {bad!r} is "
            f"{'/'.join(indic_scripts)} script — splitting a word "
            "character-by-character breaks conjuncts/matras shaping "
            "(CAPTIONS.md section 4). Use --mode typewriter-word "
            "(word-level reveal), karaoke, or word-pop instead; the "
            "word itself is never split.")
    if indic_scripts:
        # Letter-spacing breaks joining; Handwritten's -2deg tilt is
        # a Latin diary treatment and must not skew Indic shaping.
        st = replace(st, spacing=0, angle=0)
        if font is None and st.font in _LATIN_ONLY_FONTS:
            warnings.append(
                f"{'/'.join(indic_scripts)} text with Latin-only font "
                f"{st.font!r}: swap via --font to a verified-coverage "
                f"family ({_INDIC_FONT_HINT}) and run the CAPTIONS.md "
                "section 4 glyph/shaping test before rendering; "
                "Spacing forced to 0")
        if st.name == "HorrorHook":
            warnings.append(
                "HorrorHook with Indic text: wide Latin spacing is "
                "forced to 0 and the Bebas Neue condensed look does "
                "not travel — keep the blood-red/creep treatment on a "
                "verified Indic family, whole words only")
        if st.name == "CuteBubble":
            warnings.append(
                "CuteBubble with Indic text: spacing is forced to 0 "
                "and the Fredoka rounded look does not travel — keep "
                "the pink/cream + gentle bounce treatment on a "
                "verified Indic family, whole words only")
        if st.name == "LuxuryTitle":
            warnings.append(
                "LuxuryTitle with Indic text: letterspacing is "
                "forced to 0 and the Cinzel caps look does not "
                "travel (no caps transform on Indic script) — keep "
                "the gold/slow-fade treatment on a verified Indic "
                "family, whole words only")
        if st.name == "Handwritten":
            warnings.append(
                "Handwritten with Indic text: spacing is forced "
                "to 0, the -2 degree Latin tilt is forced to 0, "
                "and the Caveat hand does not travel — keep the "
                "warm-ink/gentle-pop treatment on a verified "
                "Indic family, whole words only")
        if st.name == "MinimalSans":
            warnings.append(
                "MinimalSans with Indic text: spacing is forced "
                "to 0 and the Inter face does not travel — keep "
                "the neutral white/fade-only treatment on a "
                "verified Indic family, whole words only")
        if st.name == "HollowOutline":
            warnings.append(
                "HollowOutline with Indic text: spacing is "
                "forced to 0 and the Montserrat face does not "
                "travel — keep the transparent-fill/outline-only "
                "treatment on a verified Indic family, whole "
                "words only, and check the outline does not "
                "close up conjunct counters")
        if font_size is None and size_preset is None:
            st = replace(st, size=int(round(st.size * 1.08)))

    if size_preset is not None:
        st = replace(st, size=SIZE_PRESETS[size_preset])
    if font_size is not None:
        st = replace(st, size=font_size)
    if font is not None:
        if not font.strip() or "," in font:
            raise CaptionError("font must be a single family name")
        st = replace(st, font=font.strip())
    if accent is not None:
        acc = _ass_colour(accent)
        st = replace(st, accent=acc)
        if mode.startswith("karaoke"):
            st = replace(st, primary=acc)   # sung fill IS the accent

    # Batch 44A transforms run last, on the final size/colours, so
    # an --accent override cannot re-opaque a hollow fill and box
    # padding scales with the final Fontsize. HollowOutline carries
    # hollow=True in the style table; --hollow applies it anywhere.
    if box:
        st = _apply_box(st, box_colour, box_padding)
        warnings.append(
            "box ON: opaque RECTANGLE behind the line (ASS "
            "BorderStyle 3, padding "
            f"{st.outline}px, colour {st.outline_colour}) — sharp "
            "corners, NOT a rounded pill/badge (libass has no "
            "corner radius here). Karaoke boxes the full line from "
            "frame one; word-pop/typewriter boxes grow as words "
            "appear. Check a contact frame for safe-zone/rail "
            "clearance.")
    if underline:
        st = replace(st, underline=1)
        warnings.append(
            "underline ON: ASS style Underline flag, whole line "
            "(not accent-word only); check descenders/Indic "
            "matras on a contact frame before shipping.")
    if hollow or st.hollow:
        st = _apply_hollow(st)
        warnings.append(
            "hollow ON: transparent fill, outline only "
            f"(outline {st.outline}px, resting outline "
            f"{st.outline_colour}, sung/active outline "
            f"{_opaque(st.accent)}). Needs a dark/contrasting "
            "background and large type — a light outline vanishes "
            "on bright frames, so check the brightest-frame gate "
            "before shipping.")

    if st.name == "HorrorHook":
        if font is None and not indic_scripts:
            warnings.append(
                'HorrorHook font "Bebas Neue": verify on the render '
                'machine with fc-match "Bebas Neue" that it resolves '
                "to Bebas Neue itself, not a fallback sans (fallback "
                "= failed render); install the OFL face or pass "
                "--font with a verified tall condensed family")
        if (max_words or st.max_words) > 2 or len(words) > 6:
            warnings.append(
                "HorrorHook is a hook/title style (1-2 words/line, "
                "short hook only — CAPCUT-TEXT.md): body dialogue/"
                "lyrics belong in the mode family, not the horror face")
    if st.name == "CuteBubble":
        if font is None and not indic_scripts:
            warnings.append(
                'CuteBubble font "Fredoka": verify on the render '
                'machine with fc-match "Fredoka" that it resolves '
                "to Fredoka itself, not a fallback sans (fallback "
                "= failed render); install the OFL face or pass "
                "--font with a verified rounded family. "
                + ("The --box rectangle behind it is sharp-cornered, "
                   "not a rounded pill."
                   if st.box else
                   "No pill/box background is drawn (BorderStyle 1 "
                   "outline only); --box adds an opaque rectangle, "
                   "never a rounded pill"))
        if (max_words or st.max_words) > 4:
            warnings.append(
                "CuteBubble is a short-phrase style (max 4 "
                "words/line — CAPCUT-TEXT.md): longer lines lose "
                "the bubble feel and crowd the safe width")
    if st.name == "LuxuryTitle":
        if font is None and not indic_scripts:
            warnings.append(
                'LuxuryTitle font "Cinzel": verify on the render '
                'machine with fc-match "Cinzel" that it resolves '
                "to Cinzel itself, not a fallback sans (fallback "
                "= failed render); install the OFL face or pass "
                "--font with a verified elegant serif family")
        if (max_words or st.max_words) > 3 or len(words) > 6:
            warnings.append(
                "LuxuryTitle is a title/hook style (1-3 words/line, "
                "short title only — CAPCUT-TEXT.md): body dialogue/"
                "lyrics belong in ElegantSerif or the mode family, "
                "not letterspaced caps")
    if st.name == "Handwritten":
        if font is None and not indic_scripts:
            warnings.append(
                'Handwritten font "Caveat": verify on the render '
                'machine with fc-match "Caveat" that it resolves '
                "to Caveat itself, not a fallback sans (fallback "
                "= failed render); install the OFL face or pass "
                "--font with a verified handwritten family")
        if (max_words or st.max_words) > 5:
            warnings.append(
                "Handwritten is a diary/lo-fi short-line style "
                "(max 5 words/line — CAPCUT-TEXT.md): longer lines "
                "lose the personal-note feel and crowd the safe "
                "width; do not mix it with the serif family in "
                "one reel")
    if st.name == "MinimalSans":
        if font is None and not indic_scripts:
            warnings.append(
                'MinimalSans font "Inter": verify on the render '
                'machine with fc-match "Inter" that it resolves '
                "to Inter itself, not a fallback sans (fallback "
                "= failed render); install the OFL face or pass "
                "--font with a verified neutral sans family "
                "(e.g. Manrope, also verify its licence/fc-match)")
        if (max_words or st.max_words) > 7:
            warnings.append(
                "MinimalSans is a clean subtitle style (max 7 "
                "words/line — CAPCUT-TEXT.md): longer lines stop "
                "reading as minimal and crowd the safe width")
    if st.name == "HollowOutline":
        if (max_words or st.max_words) > 4:
            warnings.append(
                "HollowOutline is a short-phrase display style "
                "(max 4 words/line — CAPCUT-TEXT.md): longer "
                "hollow lines stop reading at a glance")
    if effect == "flicker":
        warnings.append(
            f"flicker ON at {flicker_rate:g} flashes/s (hard cap "
            f"{FLICKER_MAX_HZ:g}/s, <=3 dips/line, active word only): "
            "photosensitivity/epilepsy caution — keep off for unknown "
            "audiences and never on body captions")

    # With --box the rectangle extends padding beyond the text on
    # both sides, so grouping uses the safe width minus 2x padding.
    usable_width = SAFE_WIDTH - (2 * st.outline if st.box else 0)
    max_chars = max(4, int(usable_width / (st.size * st.char_factor)))
    for w in words:
        if len(w["word"]) > max_chars:
            warnings.append(
                f"word {w['word']!r} alone exceeds the safe-width "
                f"estimate ({max_chars} chars at {st.size}px); it will "
                "sit on its own line and may enter the right rail — "
                "shrink the font or check a contact frame")
        if w["end"] - w["start"] < 0.08:
            warnings.append(
                f"word {w['word']!r} is only "
                f"{int(round((w['end'] - w['start']) * 1000))}ms — "
                "below readable hold (CAPTIONS.md: ~350ms/word); "
                "check the alignment")

    lines = group_lines(words, max_words or st.max_words, max_chars,
                        line_gap_s)
    next_starts = [lines[i + 1][0]["start"] if i + 1 < len(lines) else None
                   for i in range(len(lines))]

    flicker = _FlickerScheduler(flicker_rate) \
        if effect == "flicker" else None
    if mode in ("karaoke", "karaoke-instant"):
        events = _karaoke_events(lines, st,
                                 instant=mode == "karaoke-instant",
                                 flicker=flicker)
    elif mode in ("typewriter", "typewriter-word"):
        events = _typewriter_events(lines, st, per_char=mode == "typewriter",
                                    hold_ms=hold_ms,
                                    next_starts=next_starts)
    else:
        events = _word_pop_events(lines, st, hold_ms, next_starts,
                                  flicker=flicker)

    # [Script Info] must be first: ffmpeg's subtitles= filter probes
    # the format and rejects leading ';' comments (ass= tolerates them).
    band = "title-band top" if st.alignment == 8 else "text-band bottom"
    header = [
        "[Script Info]",
        "; Generated by captions_ass.py (Batch 35C) - words/timings are",
        "; caller-supplied real text; nothing here was invented.",
        f"; mode={mode} style={st.name} font={st.font} size={st.size}px"
        f" @1080x1920, safe zone x{SAFE_X[0]}-{SAFE_X[1]} "
        f"y{SAFE_Y[0]}-{SAFE_Y[1]}, {band} y={st.anchor_y}"
        + (f" spacing={st.spacing} scale={st.scale_x}x{st.scale_y}"
           f" creep={st.creep_from_pct}->{st.creep_to_pct}%"
           if st.creeps else "")
        + (f" spacing={st.spacing} fade={st.fade_in_ms}/"
           f"{st.fade_out_ms}ms alignment={st.alignment}"
           if st.name == "LuxuryTitle" else "")
        + (f" bounce={st.pop_scale}->{st.bounce_undershoot_pct}->100%"
           f" over {st.pop_ms + st.bounce_settle_ms}ms"
           + ("" if st.box else ", no pill/box")
           if st.name == "CuteBubble" else "")
        + (f" angle={st.angle:g}deg spacing={st.spacing}"
           f" gentle-pop={st.pop_scale}%/{st.pop_ms}ms"
           if st.name == "Handwritten" else "")
        + (f" spacing={st.spacing} fade={st.fade_in_ms}/"
           f"{st.fade_out_ms}ms fade-only lower-third-safe"
           if st.name == "MinimalSans" else "")
        + (f" box=BorderStyle3 opaque-rectangle padding={st.outline}px"
           f" colour={st.outline_colour} (not a rounded pill)"
           if st.box else "")
        + (f" hollow=transparent-fill outline={st.outline}px"
           f" resting-outline={st.outline_colour}"
           f" active-outline={_opaque(st.accent)}"
           if st.hollow else "")
        + (f" effect=flicker@{flicker_rate:g}Hz"
           f" (cap {FLICKER_MAX_HZ:g}/s, <=3 dips/line)"
           if effect == "flicker" else ""),
        "Title: captions_ass",
        "ScriptType: v4.00+",
        f"PlayResX: {PLAY_RES_X}",
        f"PlayResY: {PLAY_RES_Y}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        ("Format: Name, Fontname, Fontsize, PrimaryColour, "
         "SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
         "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
         "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
         "MarginV, Encoding"),
        st.ass_line(),
        "",
        "[Events]",
        ("Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
         "MarginV, Effect, Text"),
    ]
    return "\n".join(header + events) + "\n", warnings


def generate_ass(words, mode: str = "karaoke", style: str | None = None,
                 **kwargs) -> str:
    """Generate ASS text (warnings dropped; see generate_with_warnings)."""
    return generate_with_warnings(words, mode, style, **kwargs)[0]


# --- CLI ---------------------------------------------------------------------
def _list_styles() -> str:
    rows = ["mode defaults: " + ", ".join(
        f"{m}->{s}" for m, s in _DEFAULT_STYLE.items()),
        "size presets: " + ", ".join(
            f"{k}={v}px" for k, v in SIZE_PRESETS.items()),
        f"safe zone 1080x1920: x {SAFE_X[0]}-{SAFE_X[1]}, "
        f"y {SAFE_Y[0]}-{SAFE_Y[1]}", ""]
    for s in STYLES.values():
        rows.append(
            f"{s.name:<18} {s.font:<22} {s.size:>3}px "
            f"({s.size / PLAY_RES_Y:.1%} of frame h)  "
            f"max {s.max_words} words/line  "
            f"{'band-top' if s.alignment == 8 else 'band-bottom'} "
            f"y={s.anchor_y}  "
            f"margins L{s.margin_l}/R{s.margin_r}/V{s.margin_v}"
            + (f"  spacing {s.spacing} scale {s.scale_x}x{s.scale_y}"
               f" creep {s.creep_from_pct}->{s.creep_to_pct}%"
               f" fade {s.fade_in_ms}/{s.fade_out_ms}ms"
               if s.creeps else "")
            + (f"  spacing {s.spacing} fade {s.fade_in_ms}/"
               f"{s.fade_out_ms}ms alignment {s.alignment}"
               if s.name == "LuxuryTitle" else "")
            + (f"  bounce {s.pop_scale}->{s.bounce_undershoot_pct}"
               f"->100% over {s.pop_ms + s.bounce_settle_ms}ms"
               if s.name == "CuteBubble" else "")
            + (f"  angle {s.angle:g}deg gentle-pop "
               f"{s.pop_scale}%/{s.pop_ms}ms"
               if s.name == "Handwritten" else "")
            + (f"  spacing {s.spacing} fade "
               f"{s.fade_in_ms}/{s.fade_out_ms}ms fade-only "
               "lower-third-safe"
               if s.name == "MinimalSans" else "")
            + (f"  transparent fill, outline {s.outline}px only"
               if s.hollow else ""))
    rows += ["",
             "HorrorHook: hook/title only (1-2 words), blood-red "
             "accent (--accent blood-red), verify fc-match "
             '"Bebas Neue" before rendering; Indic spacing forced 0.',
             "CuteBubble: rounded Fredoka, pink/cream, gentle "
             "bounce, max 4 words/line, verify fc-match \"Fredoka\"; "
             "NO pill/box background (BorderStyle 1 outline only); "
             "Indic spacing forced 0.",
             "LuxuryTitle: letterspaced Cinzel caps, flat gold "
             "accent (--accent gold), slow fade, title-safe top "
             "band, max 3 words/line, verify fc-match \"Cinzel\"; "
             "Indic spacing forced 0.",
             "Handwritten: Caveat warm ink, -2deg Latin tilt, "
             "gentle word-pop, max 5 words/line, verify fc-match "
             "\"Caveat\"; Indic spacing/angle forced 0.",
             "MinimalSans: Inter neutral white (Manrope "
             "alternate), small, fade only, lower-third-safe, "
             "max 7 words/line, verify fc-match \"Inter\"; "
             "Indic spacing forced 0.",
             "HollowOutline: transparent fill, white resting "
             "outline, yellow accent outline on sung/active word, "
             "max 4 words/line, needs dark/contrasting background; "
             "--hollow applies it to any style; Indic spacing "
             "forced 0.",
             "--underline: whole-line underline (ASS style flag). "
             "--pill: refused, libass has no rounded pill.",
             "--box: opaque RECTANGLE behind the line (ASS "
             "BorderStyle 3; --box-colour/--box-padding to tune), "
             "sharp corners, NOT a rounded pill; karaoke/"
             "word-pop/typewriter compatible; refused with "
             "--hollow/HollowOutline.",
             "effects: --effect flicker (off by default, word-pop/"
             "karaoke only, active word, <=3 dips/line); "
             "--flicker-hz default 2.0, hard cap 3 flashes/s "
             "(photosensitivity caution, no fast strobe)."]
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Word-timed JSON -> ASS karaoke/typewriter/word-pop "
                    "captions (1080x1920 safe zone). Words must be real "
                    "user-supplied text with measured timings.")
    p.add_argument("input", nargs="?",
                   help='JSON file [{word,start,end},...] or "-" for stdin')
    p.add_argument("-o", "--output", help="output .ass (default stdout)")
    p.add_argument("--mode", default="karaoke",
                   help="karaoke | karaoke-instant | typewriter | "
                        "typewriter-word | word-pop (default karaoke)")
    p.add_argument("--style", default=None,
                   help="visual style, e.g. KaraokeHighlight, "
                        "elegant-serif, typewriter, horror-hook, "
                        "cute-bubble, luxury-title, handwritten, "
                        "minimal-sans, hollow-outline "
                        "(default per mode; see --list-styles)")
    p.add_argument("--size-preset", choices=sorted(SIZE_PRESETS),
                   help="elegant=62px, pop=96px (default: style's size)")
    p.add_argument("--font", help="font family override (verify with "
                                  "fc-match; required swap for Indic text)")
    p.add_argument("--font-size", type=int, help="Fontsize px, 40-160")
    p.add_argument("--accent", help="accent colour #RRGGBB, &HAABBGGRR, "
                                    "blood-red or gold")
    p.add_argument("--effect", choices=["none", *EFFECTS], default=None,
                   help="flicker = alpha dip on the active word "
                        "(word-pop/karaoke only; OFF by default; "
                        "photosensitivity caution)")
    p.add_argument("--flicker-hz", type=float, default=None,
                   help="flicker flashes/second, default 2.0, "
                        "hard cap 3 (no fast strobe); requires "
                        "--effect flicker")
    p.add_argument("--box", action="store_true",
                   help="opaque RECTANGLE behind the line (ASS "
                        "BorderStyle 3, sharp corners, NOT a rounded "
                        "pill); karaoke/word-pop/typewriter; refused "
                        "with --hollow")
    p.add_argument("--box-colour", "--box-color", dest="box_colour",
                   default=None,
                   help="box colour #RRGGBB (alpha forced opaque; "
                        "default: style back colour made opaque); "
                        "requires --box")
    p.add_argument("--box-padding", type=int, default=None,
                   help="box padding px 4-40 (default ~15%% of "
                        "Fontsize, 10-20); requires --box")
    p.add_argument("--hollow", action="store_true",
                   help="transparent fill, outline only (resting "
                        "outline = resting text colour, sung/active "
                        "outline = accent); needs dark/contrasting "
                        "background; refused with --box")
    p.add_argument("--underline", action="store_true",
                   help="underline the whole caption line (ASS "
                        "style flag; not accent-word only)")
    p.add_argument("--pill", action="store_true",
                   help="refused: libass has no rounded pill; "
                        "use --box rectangle instead")
    p.add_argument("--max-words", type=int, help="max words per line")
    p.add_argument("--line-gap", type=float, default=0.75,
                   help="phrase gap (s) that forces a new line")
    p.add_argument("--hold-ms", type=int, default=250,
                   help="hold after a line's last word (typewriter/"
                        "word-pop; karaoke ends on the last word so "
                        "\\kf sums stay exact)")
    p.add_argument("--list-styles", action="store_true",
                   help="print styles/sizes/safe zone and exit")
    args = p.parse_args(argv)

    if args.list_styles:
        print(_list_styles())
        return 0
    if not args.input:
        p.error("input JSON is required (or --list-styles)")
    try:
        raw = sys.stdin.read() if args.input == "-" else \
            open(args.input, encoding="utf-8").read()
        data = json.loads(raw)
        ass, warnings = generate_with_warnings(
            data, mode=args.mode, style=args.style,
            size_preset=args.size_preset, font=args.font,
            font_size=args.font_size, accent=args.accent,
            max_words=args.max_words, line_gap_s=args.line_gap,
            hold_ms=args.hold_ms, effect=args.effect,
            flicker_hz=args.flicker_hz, box=args.box,
            box_colour=args.box_colour, box_padding=args.box_padding,
            hollow=args.hollow, underline=args.underline,
            pill=args.pill)
    except (CaptionError, json.JSONDecodeError, OSError) as e:
        print(f"captions_ass: error: {e}", file=sys.stderr)
        return 2
    for w in warnings:
        print(f"captions_ass: warning: {w}", file=sys.stderr)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(ass)
    else:
        sys.stdout.write(ass)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
