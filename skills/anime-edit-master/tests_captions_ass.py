#!/usr/bin/env python3
"""Tests for captions_ass.py — synthetic placeholder words only (no
lyrics), ASS parsed back and tag sums asserted; optional 2s ffmpeg
libass render proving frames change as the karaoke sweep advances.
Run: python3 -m unittest tests_captions_ass -v  (from this directory)"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import captions_ass as ca

HERE = Path(__file__).resolve().parent

# Placeholder original words (CAPTIONS.md example), 0.45/0.55/0.60/0.60s
# with a small intra-line gap before "slow".
WORDS = [
    {"word": "soft", "start": 0.00, "end": 0.45},
    {"word": "light", "start": 0.45, "end": 1.00},
    {"word": "slow", "start": 1.10, "end": 1.70},
    {"word": "night", "start": 1.70, "end": 2.30},
]
HINDI = [{"word": "नमस्ते", "start": 0.0, "end": 0.6},
         {"word": "दुनिया", "start": 0.6, "end": 1.2}]
TELUGU = [{"word": "హలో", "start": 0.0, "end": 0.6}]
MALAYALAM = [{"word": "ഹലോ", "start": 0.0, "end": 0.6}]


def style_fields(ass):
    line = next(l for l in ass.splitlines() if l.startswith("Style:"))
    return line[len("Style:"):].strip().split(",")


class Validation(unittest.TestCase):
    def test_empty_and_shape(self):
        for bad in ([], None, "soft", [{"word": "soft"}],
                    [{"word": " ", "start": 0, "end": 1}],
                    [{"word": "two words", "start": 0, "end": 1}],
                    [{"word": "a{b}", "start": 0, "end": 1}],
                    [{"word": "ok", "start": True, "end": 1}],
                    [{"word": "ok", "start": "0", "end": 1}]):
            with self.assertRaises(ca.CaptionError, msg=repr(bad)):
                ca.validate_words(bad)

    def test_timing_rules(self):
        cases = [
            [{"word": "a", "start": -0.1, "end": 0.5}],                 # neg
            [{"word": "a", "start": 0.5, "end": 0.5}],                  # end<=start
            [{"word": "a", "start": 1.0, "end": 1.5},
             {"word": "b", "start": 0.5, "end": 0.9}],                  # backwards
            [{"word": "a", "start": 0.0, "end": 1.0},
             {"word": "b", "start": 0.9, "end": 1.4}],                  # overlap
            [{"word": "a", "start": 0.0, "end": float("inf")}],
        ]
        for bad in cases:
            with self.assertRaises(ca.CaptionError, msg=repr(bad)):
                ca.validate_words(bad)

    def test_gaps_and_wrapper_ok(self):
        words = ca.validate_words({"words": [
            {"word": " a ", "start": 0, "end": 1, "probability": 0.9},
            {"word": "b", "start": 2.5, "end": 3}]})
        self.assertEqual([w["word"] for w in words], ["a", "b"])


class Karaoke(unittest.TestCase):
    def test_kf_sweep_sums_to_line_duration(self):
        ass = ca.generate_ass(WORDS, mode="karaoke")
        [ev] = ca.parse_dialogue_events(ass)
        self.assertEqual((ev["start"], ev["end"], ev["style"]),
                         (0.0, 2.30, "KaraokeHighlight"))
        # next-onset durations: 45, 65 (incl. 10cs gap), 60, 60
        self.assertEqual(ca.karaoke_durations_cs(ev["text"]),
                         [45, 65, 60, 60])
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])),
                         round((ev["end"] - ev["start"]) * 100))
        self.assertIn(r"{\kf45}soft", ev["text"])
        self.assertEqual(ca.strip_tags(ev["text"]),
                         "soft light slow night")

    def test_instant_k_and_accent_is_sung_fill(self):
        ass = ca.generate_ass(WORDS, mode="karaoke-instant",
                              accent="#FFD54A")
        [ev] = ca.parse_dialogue_events(ass)
        self.assertIn(r"{\k45}soft", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])
        fields = style_fields(ass)
        self.assertEqual(fields[3], "&H004AD5FF")   # Primary = sung accent
        self.assertEqual(fields[4], "&H00FFFFFF")   # Secondary = unsung

    def test_rounding_reconciled(self):
        words = [{"word": w, "start": i / 3, "end": (i + 1) / 3}
                 for i, w in enumerate(("aa", "bb", "cc"))]
        [ev] = ca.parse_dialogue_events(ca.generate_ass(words))
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])), 100)

    def test_header_and_safe_zone(self):
        ass = ca.generate_ass(WORDS)
        for needle in ("PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2"):
            self.assertIn(needle, ass)
        f = style_fields(ass)   # KaraokeHighlight CAPTIONS.md block
        self.assertEqual((f[1], f[2]), ("Montserrat ExtraBold", "84"))
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        self.assertTrue(ca.SAFE_Y[0] <= 1920 - margin_v <= ca.SAFE_Y[1])


class Typewriter(unittest.TestCase):
    def test_char_reveal_times(self):
        words = WORDS[:3]
        ass = ca.generate_ass(words, mode="typewriter")
        [ev] = ca.parse_dialogue_events(ass)
        self.assertEqual(ev["style"], "Typewriter")
        onsets = [int(m) for m in
                  re.findall(r"\\alpha&HFF&\\t\((\d+),", ev["text"])]
        self.assertEqual(len(onsets), sum(len(w["word"]) for w in words))
        self.assertEqual(onsets, sorted(onsets))
        self.assertEqual(onsets[0], 0)
        # "slow" starts at 1.10s -> its first char reveals at 1100ms
        self.assertIn(1100, onsets)
        self.assertEqual(ca.strip_tags(ev["text"]), "soft light slow")
        self.assertAlmostEqual(ev["end"], 1.70 + 0.25)   # hold
        # A longer phrase exceeds the monospace safe-width cap
        # (~21 chars at 64px) and splits instead of entering the rail.
        long_words = WORDS + [{"word": "again", "start": 2.30,
                               "end": 2.80}]
        self.assertEqual(
            len(ca.parse_dialogue_events(
                ca.generate_ass(long_words, mode="typewriter"))), 2)

    def test_word_reveal_is_one_tag_per_word(self):
        ass = ca.generate_ass(WORDS, mode="typewriter-word",
                              style="elegant-serif")
        [ev] = ca.parse_dialogue_events(ass)
        self.assertEqual(ev["style"], "ElegantSerif")
        self.assertEqual(ev["text"].count(r"\alpha&HFF&"), len(WORDS))
        for w in WORDS:      # whole words survive intact, unsplit
            self.assertIn("}" + w["word"], ev["text"])

    def test_indic_char_mode_refused_word_mode_ok(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            self.assertEqual(ca.detect_indic_script(words[0]["word"]),
                             script)
            with self.assertRaises(ca.IndicScriptError) as cm:
                ca.generate_ass(words, mode="typewriter")
            self.assertIn(script, str(cm.exception))
            self.assertIn("typewriter-word", str(cm.exception))
            for mode in ("typewriter-word", "karaoke", "word-pop"):
                ass, warnings = ca.generate_with_warnings(words, mode=mode)
                self.assertIn(words[0]["word"], ass)     # never split
                self.assertEqual(style_fields(ass)[13], "0")  # Spacing 0
                self.assertTrue(any("font" in w for w in warnings))


class WordPop(unittest.TestCase):
    def test_accumulating_no_read_ahead(self):
        ass = ca.generate_ass(WORDS, mode="word-pop")
        events = ca.parse_dialogue_events(ass)
        self.assertEqual(len(events), len(WORDS))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["soft", "soft light", "soft light slow",
                          "soft light slow night"])
        for e, w in zip(events, WORDS):
            self.assertEqual(e["start"], w["start"])
            self.assertIn(r"\fscx112\fscy112", e["text"])   # ColdWordPop
            self.assertIn(r"{\1c&H00FFD9B3&}" + w["word"], e["text"])


class GroupingAndSizes(unittest.TestCase):
    def test_max_words_and_gap_split_lines(self):
        many = [{"word": f"w{i}", "start": i * 0.5, "end": i * 0.5 + 0.4}
                for i in range(7)]
        events = ca.parse_dialogue_events(ca.generate_ass(many))
        self.assertEqual(len(events), 2)          # KaraokeHighlight max 5
        gapped = [dict(WORDS[0]), {"word": "later", "start": 3.0,
                                   "end": 3.5}]
        self.assertEqual(
            len(ca.parse_dialogue_events(ca.generate_ass(gapped))), 2)

    def test_elegant_vs_pop_size_presets(self):
        elegant = ca.generate_ass(WORDS, size_preset="elegant")
        pop = ca.generate_ass(WORDS, size_preset="pop")
        self.assertEqual(style_fields(elegant)[2], "62")
        self.assertEqual(style_fields(pop)[2], "96")
        with self.assertRaises(ca.CaptionError):
            ca.generate_ass(WORDS, size_preset="huge")
        with self.assertRaises(ca.CaptionError):
            ca.generate_ass(WORDS, style="Nope")
        with self.assertRaises(ca.CaptionError):
            ca.generate_ass(WORDS, mode="sparkle")


def dip_starts(events):
    """Absolute flicker dip onsets parsed back from ASS events."""
    out = []
    for ev in events:
        for ms in re.findall(r"\\t\((\d+),\d+,\\alpha&H66&\)", ev["text"]):
            out.append(ev["start"] + int(ms) / 1000.0)
    return sorted(out)


HOOK = [{"word": "BEHIND", "start": 0.0, "end": 0.9},
        {"word": "YOU", "start": 0.9, "end": 2.2}]


class HorrorHook(unittest.TestCase):
    def test_style_fields_and_fc_match_warning(self):
        self.assertIn("HorrorHook", ca.STYLES)
        ass, warnings = ca.generate_with_warnings(
            HOOK, mode="karaoke", style="horror-hook")   # kebab alias
        f = style_fields(ass)
        self.assertEqual((f[0], f[1], f[2]),
                         ("HorrorHook", "Bebas Neue", "116"))
        self.assertEqual(f[3], "&H001B00B3")   # primary/sung = blood red
        self.assertEqual(f[4], "&H00DAE6ED")   # secondary/unsung = bone
        self.assertEqual((f[11], f[12], f[13]), ("82", "112", "6"))
        # ScaleX/ScaleY/Spacing: condensed squeeze, tall, wide Latin
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        self.assertTrue(ca.SAFE_Y[0] <= 1920 - margin_v <= ca.SAFE_Y[1])
        self.assertTrue(any('fc-match "Bebas Neue"' in w
                            for w in warnings))
        # A verified --font override silences the fc-match warning.
        _, warnings = ca.generate_with_warnings(
            HOOK, mode="karaoke", style="HorrorHook",
            font="DejaVu Sans")
        self.assertFalse(any("fc-match" in w for w in warnings))

    def test_karaoke_creep_slow_fade_and_kf_sums(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(WORDS, mode="karaoke", style="HorrorHook"))
        self.assertEqual(len(events), 2)       # hook: max 2 words/line
        for ev in events:
            self.assertEqual(ev["style"], "HorrorHook")
            self.assertEqual(
                sum(ca.karaoke_durations_cs(ev["text"])),
                round((ev["end"] - ev["start"]) * 100))
            # Creep 96->104% of the 82x112 base, in every segment.
            self.assertIn(r"\fscx79\fscy108", ev["text"])
            self.assertIn(r"\fscx85\fscy116", ev["text"])
            self.assertNotIn(r"\alpha&H66&", ev["text"])  # flicker off
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["soft light", "slow night"])
        # 1.0s line: slow fade capped to 40%/30% so it reaches opaque.
        self.assertIn(r"{\fad(400,300)}", events[0]["text"])
        # A held hook gets the full slow fade.
        [ev] = ca.parse_dialogue_events(
            ca.generate_ass(HOOK, mode="karaoke", style="HorrorHook"))
        self.assertIn(r"{\fad(500,350)}", ev["text"])

    def test_word_pop_creep_continuous_blood_accent(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(WORDS, mode="word-pop", style="HorrorHook"))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["soft", "soft light", "slow", "slow night"])
        for ev, w in zip(events, WORDS):
            self.assertIn(r"\1c&H001B00B3&}" + w["word"], ev["text"])
            self.assertNotIn(r"\alpha", ev["text"])       # flicker off
        self.assertIn(r"\1c&H00DAE6ED&}soft", events[1]["text"])  # bone
        # Creep starts at 79 on each line and only grows within it.
        starts = [int(re.search(r"\\fscx(\d+)", e["text"]).group(1))
                  for e in events]
        self.assertEqual(starts[0], 79)
        self.assertGreater(starts[1], starts[0])   # continuous, no jump
        self.assertEqual(starts[2], 79)            # reset on new line
        self.assertGreater(starts[3], starts[2])
        # Slow fade in per line (capped to first event), out on the
        # last event capped to the post-word hold (100ms before the
        # next line, then the full 250ms hold).
        self.assertIn(r"{\fad(450,0)}", events[0]["text"])
        self.assertIn(r"{\fad(0,100)}", events[1]["text"])
        self.assertIn(r"{\fad(500,0)}", events[2]["text"])
        self.assertIn(r"{\fad(0,250)}", events[3]["text"])

    def test_blood_red_accent_option_and_override(self):
        ass = ca.generate_ass(WORDS, mode="word-pop",
                              accent="blood-red")
        self.assertIn(r"{\1c&H001B00B3&}soft", ass)
        ass = ca.generate_ass(HOOK, mode="karaoke", style="HorrorHook",
                              accent="blood-red")
        self.assertEqual(style_fields(ass)[3], "&H001B00B3")
        ass = ca.generate_ass(HOOK, mode="karaoke", style="HorrorHook",
                              accent="#FF0000")
        self.assertEqual(style_fields(ass)[3], "&H000000FF")
        with self.assertRaises(ca.CaptionError):
            ca.generate_ass(HOOK, accent="crimson-ish")

    def test_hook_only_warning(self):
        _, warnings = ca.generate_with_warnings(
            WORDS, mode="karaoke", style="HorrorHook", max_words=4)
        self.assertTrue(any("hook/title" in w for w in warnings))
        many = [{"word": f"w{i}", "start": i * 0.6, "end": i * 0.6 + 0.5}
                for i in range(8)]
        _, warnings = ca.generate_with_warnings(
            many, mode="word-pop", style="HorrorHook")
        self.assertTrue(any("hook/title" in w for w in warnings))

    def test_indic_horror_spacing_zero_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError) as cm:
                ca.generate_ass(words, mode="typewriter",
                                style="HorrorHook")
            self.assertIn(script, str(cm.exception))
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, style="HorrorHook")
                self.assertIn(words[0]["word"], ass)    # never split
                # Wide Latin spacing must not reach Indic text.
                self.assertEqual(style_fields(ass)[13], "0")
                self.assertTrue(any("font" in w for w in warnings))
                self.assertTrue(any("Spacing forced to 0" in w
                                    or "spacing is" in w
                                    for w in warnings))
            # Flicker is whole-word alpha: Indic-safe in word-pop.
            ass = ca.generate_ass(words, mode="word-pop",
                                  style="HorrorHook", effect="flicker")
            self.assertIn(words[0]["word"], ass)
            self.assertEqual(style_fields(ass)[13], "0")


CUTE = [{"word": "you", "start": 0.0, "end": 0.5},
        {"word": "and", "start": 0.5, "end": 1.0},
        {"word": "me", "start": 1.0, "end": 1.5},
        {"word": "always", "start": 1.5, "end": 2.2}]
TITLE = [{"word": "THE", "start": 0.0, "end": 0.8},
         {"word": "GOLDEN", "start": 0.8, "end": 1.7},
         {"word": "HOUR", "start": 1.7, "end": 2.8}]


class CuteBubble(unittest.TestCase):
    def test_style_fields_no_pill_and_fc_match_warning(self):
        self.assertIn("CuteBubble", ca.STYLES)
        ass, warnings = ca.generate_with_warnings(
            CUTE, mode="karaoke", style="cute-bubble")  # kebab alias
        f = style_fields(ass)
        self.assertEqual((f[0], f[1], f[2]), ("CuteBubble", "Fredoka", "78"))
        self.assertEqual(f[3], "&H00AB8FFF")   # primary/sung = soft pink
        self.assertEqual(f[4], "&H00E4F3FF")   # secondary/unsung = cream
        self.assertEqual(f[5], "&H00452B6E")   # thick soft plum outline
        self.assertEqual((f[13], f[15], f[16]), ("1", "1", "6"))
        # Spacing 1, BorderStyle 1 (outline only, NO pill/box), outline 6
        self.assertEqual(f[18], "2")           # bottom-centre band
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        self.assertTrue(ca.SAFE_Y[0] <= 1920 - margin_v <= ca.SAFE_Y[1])
        self.assertIn("no pill/box", ass)
        self.assertTrue(any('fc-match "Fredoka"' in w for w in warnings))
        self.assertTrue(any("No pill/box" in w for w in warnings))
        _, warnings = ca.generate_with_warnings(
            CUTE, mode="karaoke", style="CuteBubble", font="DejaVu Sans")
        self.assertFalse(any("fc-match" in w for w in warnings))

    def test_word_pop_gentle_bounce_smaller_than_phonk(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(CUTE, mode="word-pop", style="CuteBubble"))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["you", "you and", "you and me",
                          "you and me always"])   # max 4, one line
        bounce = (r"{\fscx112\fscy112\t(0,130,0.6,\fscx97\fscy97)"
                  r"\t(130,200,0.8,\fscx100\fscy100)}")
        for ev, w in zip(events, CUTE):
            self.assertIn(bounce, ev["text"])
            self.assertIn(r"{\1c&H00AB8FFF&}" + w["word"], ev["text"])
            self.assertNotIn(r"\fscx135", ev["text"])   # not phonk slam
        self.assertIn(r"{\1c&H00E4F3FF&}you", events[1]["text"])  # cream
        cute, phonk = ca.STYLES["CuteBubble"], ca.STYLES["PhonkPop"]
        self.assertLess(cute.pop_scale, phonk.pop_scale)
        self.assertGreater(cute.pop_ms + cute.bounce_settle_ms,
                           phonk.pop_ms)

    def test_karaoke_and_typewriter_word_compatible(self):
        [ev] = ca.parse_dialogue_events(
            ca.generate_ass(CUTE, mode="karaoke", style="CuteBubble"))
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])),
                         round((ev["end"] - ev["start"]) * 100))
        self.assertEqual(ca.strip_tags(ev["text"]), "you and me always")
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE, mode="karaoke-instant", style="CuteBubble"))
        self.assertIn(r"{\k50}you", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE, mode="typewriter-word", style="CuteBubble"))
        self.assertEqual(ev["text"].count(r"\alpha&HFF&"), len(CUTE))
        for w in CUTE:
            self.assertIn("}" + w["word"], ev["text"])   # whole words
        # Latin per-char typewriter is allowed (Indic is refused below).
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE[:1], mode="typewriter", style="CuteBubble"))
        self.assertEqual(ca.strip_tags(ev["text"]), "you")

    def test_max_words_accent_and_flicker(self):
        five = CUTE + [{"word": "now", "start": 2.2, "end": 2.7}]
        events = ca.parse_dialogue_events(
            ca.generate_ass(five, mode="karaoke", style="CuteBubble"))
        self.assertEqual(len(events), 2)          # 4 + 1, never 5/line
        _, warnings = ca.generate_with_warnings(
            CUTE, mode="karaoke", style="CuteBubble", max_words=6)
        self.assertTrue(any("short-phrase" in w for w in warnings))
        ass = ca.generate_ass(CUTE, mode="karaoke", style="CuteBubble",
                              accent="#7C4DFF")
        self.assertEqual(style_fields(ass)[3], "&H00FF4D7C")
        ass = ca.generate_ass(CUTE, mode="word-pop", style="CuteBubble",
                              effect="flicker")
        self.assertIn(r"\alpha&H66&", ass)        # bounce + dip stack
        self.assertIn(r"\fscx112", ass)

    def test_indic_spacing_zero_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError) as cm:
                ca.generate_ass(words, mode="typewriter",
                                style="CuteBubble")
            self.assertIn(script, str(cm.exception))
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, style="CuteBubble")
                self.assertIn(words[0]["word"], ass)    # never split
                self.assertEqual(style_fields(ass)[13], "0")  # Spacing 0
                self.assertTrue(any("font" in w for w in warnings))
                self.assertTrue(any("CuteBubble with Indic" in w
                                    for w in warnings))
        ass = ca.generate_ass(HINDI, mode="word-pop", style="CuteBubble")
        self.assertEqual(style_fields(ass)[2], "84")    # 78px +8% Indic


class LuxuryTitle(unittest.TestCase):
    def test_style_fields_title_safe_and_fc_match_warning(self):
        self.assertIn("LuxuryTitle", ca.STYLES)
        ass, warnings = ca.generate_with_warnings(
            TITLE, mode="karaoke", style="luxury-title")  # kebab alias
        f = style_fields(ass)
        self.assertEqual((f[0], f[1], f[2]), ("LuxuryTitle", "Cinzel", "68"))
        self.assertEqual(f[3], "&H0037AFD4")   # primary/sung = flat gold
        self.assertEqual(f[4], "&H00E0EFF5")   # secondary/unsung = ivory
        self.assertEqual((f[13], f[15], f[16]), ("8", "1", "2"))
        # Letterspacing 8, BorderStyle 1 (no box), thin outline 2
        self.assertEqual(f[18], "8")           # top title band
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        self.assertTrue(ca.SAFE_Y[0] <= margin_v <= ca.SAFE_Y[1])
        self.assertIn("title-band top y=260", ass)
        self.assertTrue(any('fc-match "Cinzel"' in w for w in warnings))
        _, warnings = ca.generate_with_warnings(
            TITLE, mode="karaoke", style="LuxuryTitle",
            font="DejaVu Sans")
        self.assertFalse(any("fc-match" in w for w in warnings))
        # Generator never re-cases: supply caps yourself for the look.
        ass = ca.generate_ass(
            [{"word": "quiet", "start": 0.0, "end": 1.0}],
            mode="karaoke", style="LuxuryTitle")
        self.assertIn("quiet", ass)
        self.assertNotIn("QUIET", ass)

    def test_karaoke_slow_fade_and_kf_sums(self):
        [ev] = ca.parse_dialogue_events(
            ca.generate_ass(TITLE, mode="karaoke", style="LuxuryTitle"))
        self.assertEqual(ca.strip_tags(ev["text"]), "THE GOLDEN HOUR")
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])), 280)
        self.assertIn(r"{\fad(600,450)}", ev["text"])   # full slow fade
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            TITLE, mode="karaoke-instant", style="LuxuryTitle"))
        self.assertIn(r"{\k80}THE", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])
        # Short line: fade capped so the title still reaches opaque.
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            [{"word": "ONE", "start": 0.0, "end": 0.6}],
            mode="karaoke", style="LuxuryTitle"))
        self.assertIn(r"{\fad(240,180)}", ev["text"])

    def test_word_pop_no_pop_slow_fade_gold_accent(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(TITLE, mode="word-pop", style="LuxuryTitle"))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["THE", "THE GOLDEN", "THE GOLDEN HOUR"])
        for ev, w in zip(events, TITLE):
            self.assertNotIn(r"\fscx", ev["text"])      # minimal, no pop
            self.assertIn(r"\1c&H0037AFD4&}" + w["word"], ev["text"])
        self.assertIn(r"{\1c&H00E0EFF5&}THE", events[1]["text"])  # ivory
        self.assertIn(r"{\fad(600,0)}", events[0]["text"])
        self.assertNotIn(r"\fad", events[1]["text"])
        self.assertIn(r"{\fad(0,250)}", events[2]["text"])  # hold-capped

    def test_typewriter_word_and_gold_accent_option(self):
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            TITLE, mode="typewriter-word", style="LuxuryTitle"))
        self.assertEqual(ev["text"].count(r"\alpha&HFF&"), len(TITLE))
        self.assertIn(r"{\fad(600,450)}", ev["text"])
        for w in TITLE:
            self.assertIn("}" + w["word"], ev["text"])   # whole words
        # --accent gold is the named flat-gold option, any style.
        self.assertEqual(ca.GOLD_HEX, "#D4AF37")
        ass = ca.generate_ass(WORDS, mode="word-pop", accent="gold")
        self.assertIn(r"{\1c&H0037AFD4&}soft", ass)
        ass = ca.generate_ass(TITLE, mode="karaoke", style="LuxuryTitle",
                              accent="gold")
        self.assertEqual(style_fields(ass)[3], "&H0037AFD4")
        ass = ca.generate_ass(TITLE, mode="karaoke", style="LuxuryTitle",
                              accent="#FFFFFF")
        self.assertEqual(style_fields(ass)[3], "&H00FFFFFF")
        with self.assertRaises(ca.CaptionError) as cm:
            ca.generate_ass(TITLE, accent="champagne-ish")
        self.assertIn("gold", str(cm.exception))

    def test_title_only_warning_and_max_words(self):
        many = [{"word": f"w{i}", "start": i * 0.6, "end": i * 0.6 + 0.5}
                for i in range(8)]
        events = ca.parse_dialogue_events(
            ca.generate_ass(many, mode="karaoke", style="LuxuryTitle"))
        self.assertGreaterEqual(len(events), 3)   # max 3 words/line
        _, warnings = ca.generate_with_warnings(
            many, mode="karaoke", style="LuxuryTitle")
        self.assertTrue(any("title/hook" in w for w in warnings))
        _, warnings = ca.generate_with_warnings(
            TITLE, mode="karaoke", style="LuxuryTitle", max_words=5)
        self.assertTrue(any("title/hook" in w for w in warnings))
        _, warnings = ca.generate_with_warnings(
            TITLE, mode="karaoke", style="LuxuryTitle")
        self.assertFalse(any("title/hook" in w for w in warnings))

    def test_indic_spacing_zero_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError) as cm:
                ca.generate_ass(words, mode="typewriter",
                                style="LuxuryTitle")
            self.assertIn(script, str(cm.exception))
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, style="LuxuryTitle")
                self.assertIn(words[0]["word"], ass)    # never split
                # Letterspacing 8 must not reach Indic text.
                self.assertEqual(style_fields(ass)[13], "0")
                self.assertTrue(any("font" in w for w in warnings))
                self.assertTrue(any("LuxuryTitle with Indic" in w
                                    for w in warnings))
        ass = ca.generate_ass(HINDI, mode="word-pop", style="LuxuryTitle")
        self.assertEqual(style_fields(ass)[2], "73")    # 68px +8% Indic


DIARY = [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.5}
         for i, w in enumerate("dear diary today felt warm".split())]
SUBS = [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.5}
        for i, w in enumerate("we can read this with ease now".split())]


class Handwritten(unittest.TestCase):
    def test_style_fields_tilt_and_fc_match_warning(self):
        self.assertIn("Handwritten", ca.STYLES)
        ass, warnings = ca.generate_with_warnings(
            DIARY, mode="word-pop", style="handwritten")  # kebab alias
        f = style_fields(ass)
        self.assertEqual((f[0], f[1], f[2]), ("Handwritten", "Caveat", "72"))
        self.assertEqual(f[3], "&H005CB3FF")   # primary/sung = warm amber
        self.assertEqual(f[4], "&H00DCF1FF")   # secondary/unsung = warm cream
        self.assertEqual(f[5], "&H00122640")   # warm-brown outline
        self.assertEqual((f[13], f[14], f[15]), ("0", "-2", "1"))
        # Spacing 0 (hand stays joined), Angle -2deg Latin tilt,
        # BorderStyle 1 (outline only, no box)
        self.assertEqual(f[18], "2")           # bottom-centre band
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        self.assertTrue(ca.SAFE_Y[0] <= 1920 - margin_v <= ca.SAFE_Y[1])
        self.assertIn("angle=-2deg", ass)
        self.assertTrue(any('fc-match "Caveat"' in w for w in warnings))
        _, warnings = ca.generate_with_warnings(
            DIARY, mode="word-pop", style="Handwritten",
            font="DejaVu Sans")
        self.assertFalse(any("fc-match" in w for w in warnings))

    def test_word_pop_gentle_smaller_and_slower_than_pop_styles(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(DIARY, mode="word-pop", style="Handwritten"))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["dear", "dear diary", "dear diary today",
                          "dear diary today felt",
                          "dear diary today felt warm"])  # max 5, one line
        gentle = r"{\fscx106\fscy106\t(0,180,0.6,\fscx100\fscy100)}"
        for ev, w in zip(events, DIARY):
            self.assertIn(gentle, ev["text"])
            self.assertIn(r"{\1c&H005CB3FF&}" + w["word"], ev["text"])
            self.assertNotIn(r"\fscx112", ev["text"])   # not cute/cold pop
            self.assertNotIn(r"\fscx135", ev["text"])   # not phonk slam
        self.assertIn(r"{\1c&H00DCF1FF&}dear", events[1]["text"])  # cream
        hand = ca.STYLES["Handwritten"]
        for other in ("CuteBubble", "ColdWordPop", "PhonkPop"):
            self.assertLess(hand.pop_scale, ca.STYLES[other].pop_scale)
            self.assertGreater(hand.pop_ms, ca.STYLES[other].pop_ms)
        self.assertIsNone(hand.bounce_undershoot_pct)   # no bounce

    def test_karaoke_typewriter_word_max_words_and_accent(self):
        [ev] = ca.parse_dialogue_events(
            ca.generate_ass(DIARY, mode="karaoke", style="Handwritten"))
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])),
                         round((ev["end"] - ev["start"]) * 100))
        self.assertEqual(ca.strip_tags(ev["text"]),
                         "dear diary today felt warm")
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            DIARY, mode="karaoke-instant", style="Handwritten"))
        self.assertIn(r"{\k50}dear", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            DIARY, mode="typewriter-word", style="Handwritten"))
        self.assertEqual(ev["text"].count(r"\alpha&HFF&"), len(DIARY))
        for w in DIARY:
            self.assertIn("}" + w["word"], ev["text"])   # whole words
        six = DIARY + [{"word": "again", "start": 2.5, "end": 3.0}]
        events = ca.parse_dialogue_events(
            ca.generate_ass(six, mode="karaoke", style="Handwritten"))
        self.assertEqual(len(events), 2)          # 5 + 1, never 6/line
        _, warnings = ca.generate_with_warnings(
            DIARY, mode="karaoke", style="Handwritten", max_words=8)
        self.assertTrue(any("diary/lo-fi" in w for w in warnings))
        ass = ca.generate_ass(DIARY, mode="karaoke", style="Handwritten",
                              accent="#FF8A3D")
        self.assertEqual(style_fields(ass)[3], "&H003D8AFF")

    def test_indic_spacing_angle_zero_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError) as cm:
                ca.generate_ass(words, mode="typewriter",
                                style="Handwritten")
            self.assertIn(script, str(cm.exception))
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, style="Handwritten")
                self.assertIn(words[0]["word"], ass)    # never split
                f = style_fields(ass)
                self.assertEqual(f[13], "0")   # Spacing 0
                self.assertEqual(f[14], "0")   # -2deg tilt is Latin only
                self.assertTrue(any("font" in w for w in warnings))
                self.assertTrue(any("Handwritten with Indic" in w
                                    for w in warnings))
        ass = ca.generate_ass(HINDI, mode="word-pop", style="Handwritten")
        self.assertEqual(style_fields(ass)[2], "78")    # 72px +8% Indic
        self.assertIn("angle=0deg", ass)


class MinimalSans(unittest.TestCase):
    def test_style_fields_lower_third_and_fc_match_warning(self):
        self.assertIn("MinimalSans", ca.STYLES)
        ass, warnings = ca.generate_with_warnings(
            SUBS, mode="karaoke", style="minimal-sans")  # kebab alias
        f = style_fields(ass)
        self.assertEqual((f[0], f[1], f[2]), ("MinimalSans", "Inter", "56"))
        self.assertEqual(f[3], "&H00FFFFFF")   # primary/sung = neutral white
        self.assertEqual(f[4], "&H00D9D9D9")   # secondary/unsung = light grey
        self.assertEqual((f[13], f[14], f[15], f[16]), ("1", "0", "1", "2"))
        # Slight Latin spacing, no tilt, BorderStyle 1, thin outline
        self.assertEqual(f[18], "2")           # bottom-centre band
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        anchor = 1920 - margin_v
        self.assertEqual(anchor, 1420)         # lower-third-safe band
        self.assertTrue(1280 <= anchor <= ca.SAFE_Y[1])
        self.assertIn("fade-only lower-third-safe", ass)
        self.assertTrue(any('fc-match "Inter"' in w for w in warnings))
        self.assertTrue(any("Manrope" in w for w in warnings))
        # A verified alternate (Manrope) silences the fc-match warning.
        _, warnings = ca.generate_with_warnings(
            SUBS, mode="karaoke", style="MinimalSans", font="Manrope")
        self.assertFalse(any("fc-match" in w for w in warnings))
        # Small register: below elegant/sad/cute, well below pop sizes.
        self.assertLess(ca.STYLES["MinimalSans"].size,
                        ca.STYLES["SadMinimal"].size)

    def test_fade_only_no_pop_in_any_mode(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(SUBS, mode="word-pop", style="MinimalSans"))
        self.assertEqual(len(events), len(SUBS))   # max 7, one line
        self.assertEqual(ca.strip_tags(events[-1]["text"]),
                         "we can read this with ease now")
        for ev in events:
            self.assertNotIn(r"\fscx", ev["text"])      # no pop/scale
            self.assertNotIn(r"\alpha&H66&", ev["text"])  # flicker off
        for ev, w in zip(events, SUBS):
            self.assertIn(r"\1c&H00FFFFFF&}" + w["word"], ev["text"])
        self.assertIn(r"{\1c&H00D9D9D9&}we", events[1]["text"])  # grey rest
        self.assertIn(r"{\fad(250,0)}", events[0]["text"])
        self.assertNotIn(r"\fad", events[1]["text"])
        self.assertIn(r"{\fad(0,250)}", events[-1]["text"])  # hold-capped
        [ev] = ca.parse_dialogue_events(
            ca.generate_ass(SUBS, mode="karaoke", style="MinimalSans"))
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])), 350)
        self.assertIn(r"{\fad(250,250)}", ev["text"])
        self.assertNotIn(r"\fscx", ev["text"])
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            SUBS, mode="karaoke-instant", style="MinimalSans"))
        self.assertIn(r"{\k50}we", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            SUBS, mode="typewriter-word", style="MinimalSans"))
        self.assertEqual(ev["text"].count(r"\alpha&HFF&"), len(SUBS))
        self.assertIn(r"{\fad(250,250)}", ev["text"])
        self.assertNotIn(r"\fscx", ev["text"])
        for w in SUBS:
            self.assertIn("}" + w["word"], ev["text"])   # whole words
        self.assertEqual(ca.STYLES["MinimalSans"].pop_scale, 100)

    def test_max_words_accent_and_warning(self):
        eight = SUBS + [{"word": "today", "start": 3.5, "end": 4.0}]
        events = ca.parse_dialogue_events(
            ca.generate_ass(eight, mode="karaoke", style="MinimalSans"))
        self.assertEqual(len(events), 2)          # 7 + 1, never 8/line
        _, warnings = ca.generate_with_warnings(
            SUBS, mode="karaoke", style="MinimalSans", max_words=10)
        self.assertTrue(any("clean subtitle" in w for w in warnings))
        ass = ca.generate_ass(SUBS, mode="karaoke", style="MinimalSans",
                              accent="#FFFFFF")
        self.assertEqual(style_fields(ass)[3], "&H00FFFFFF")

    def test_indic_spacing_zero_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError) as cm:
                ca.generate_ass(words, mode="typewriter",
                                style="MinimalSans")
            self.assertIn(script, str(cm.exception))
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, style="MinimalSans")
                self.assertIn(words[0]["word"], ass)    # never split
                # Slight Latin spacing must not reach Indic text.
                self.assertEqual(style_fields(ass)[13], "0")
                self.assertTrue(any("font" in w for w in warnings))
                self.assertTrue(any("MinimalSans with Indic" in w
                                    for w in warnings))
        ass = ca.generate_ass(HINDI, mode="word-pop", style="MinimalSans")
        self.assertEqual(style_fields(ass)[2], "60")    # 56px +8% Indic


class BoxOption(unittest.TestCase):
    """Batch 44A --box: BorderStyle 3 opaque rectangle, not a pill."""

    def test_karaoke_box_fields_sums_and_honest_warning(self):
        ass, warnings = ca.generate_with_warnings(
            WORDS, mode="karaoke", box=True)
        f = style_fields(ass)
        self.assertEqual(f[15], "3")            # BorderStyle 3 = box
        self.assertEqual(f[16], "13")           # Outline = padding
        # Box colour is OutlineColour in libass: style back colour
        # (&H80000000) made opaque; shadow removed.
        self.assertEqual((f[5], f[6], f[17]),
                         ("&H00000000", "&H00000000", "0"))
        # Fill colours untouched: sung accent / unsung white.
        self.assertEqual((f[3], f[4]), ("&H0038E0FF", "&H00FFFFFF"))
        self.assertIn("box=BorderStyle3 opaque-rectangle", ass)
        self.assertIn("not a rounded pill", ass)
        self.assertTrue(any("RECTANGLE" in w and "NOT a rounded pill"
                            in w for w in warnings))
        events = ca.parse_dialogue_events(ass)
        for ev in events:                       # \kf sums stay exact
            self.assertEqual(
                sum(ca.karaoke_durations_cs(ev["text"])),
                round((ev["end"] - ev["start"]) * 100))
        # Grouping shrinks by 2x padding so the box stays out of the
        # right rail: the plain line fits, the boxed line splits.
        self.assertEqual(len(ca.parse_dialogue_events(
            ca.generate_ass(WORDS, mode="karaoke"))), 1)
        self.assertEqual(len(events), 2)
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            WORDS[:2], mode="karaoke-instant", box=True))
        self.assertIn(r"{\k45}soft", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])

    def test_word_pop_and_typewriter_box_compatible(self):
        events = ca.parse_dialogue_events(
            ca.generate_ass(WORDS, mode="word-pop", box=True))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["soft", "soft light", "soft light slow",
                          "soft light slow night"])   # box grows
        for ev, w in zip(events, WORDS):
            self.assertIn(r"\fscx112\fscy112", ev["text"])   # pop kept
            self.assertIn(r"{\1c&H00FFD9B3&}" + w["word"], ev["text"])
        ass = ca.generate_ass(WORDS, mode="typewriter-word", box=True)
        self.assertEqual(style_fields(ass)[15], "3")
        [ev] = ca.parse_dialogue_events(ass)
        self.assertEqual(ev["text"].count(r"\alpha&HFF&"), len(WORDS))
        # Latin per-char typewriter + box: box spans revealed text.
        ass = ca.generate_ass(CUTE[:1], mode="typewriter", box=True)
        self.assertEqual(style_fields(ass)[15], "3")

    def test_box_colour_padding_and_validation(self):
        ass = ca.generate_ass(WORDS, mode="word-pop", box=True,
                              box_colour="#101820", box_padding=14)
        f = style_fields(ass)
        self.assertEqual((f[5], f[16]), ("&H00201810", "14"))
        # Alpha in a box colour is forced opaque (opaque box).
        ass = ca.generate_ass(WORDS, box=True,
                              box_colour="&H80101820")
        self.assertEqual(style_fields(ass)[5], "&H00101820")
        # Default box colour follows the style: CuteBubble plum,
        # and its no-pill warning now names the rectangle instead.
        ass, warnings = ca.generate_with_warnings(
            CUTE, mode="word-pop", style="CuteBubble", box=True)
        self.assertEqual(style_fields(ass)[5], "&H00452B6E")
        self.assertFalse(any("No pill/box background is drawn" in w
                             for w in warnings))
        self.assertTrue(any("sharp-cornered" in w for w in warnings))
        self.assertNotIn("no pill/box", ass)
        for bad in (dict(box_colour="#101820"),      # colour, no box
                    dict(box_padding=14),            # padding, no box
                    dict(box=True, box_padding=0),   # 0 = no box drawn
                    dict(box=True, box_padding=41),
                    dict(box=True, box_padding=True),
                    dict(box=True, box_colour="plum-ish")):
            with self.assertRaises(ca.CaptionError, msg=repr(bad)):
                ca.generate_ass(WORDS, **bad)

    def test_box_flicker_dips_fill_only_box_steady(self):
        ass = ca.generate_ass(HOOK, mode="word-pop",
                              style="HorrorHook", box=True,
                              effect="flicker")
        self.assertIn(r"\1a&H66&", ass)         # fill dip only
        self.assertNotIn(r"\alpha&H66&", ass)   # box never flashes
        self.assertEqual(style_fields(ass)[15], "3")

    def test_indic_box_intact_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError):
                ca.generate_ass(words, mode="typewriter", box=True)
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, box=True)
                self.assertIn(words[0]["word"], ass)    # never split
                f = style_fields(ass)
                self.assertEqual(f[13], "0")    # Spacing 0
                self.assertEqual(f[15], "3")    # BorderStyle 3 box
                self.assertTrue(any("RECTANGLE" in w
                                    for w in warnings))


class HollowOutline(unittest.TestCase):
    """Batch 44A HollowOutline style + --hollow: outline only."""

    def test_style_fields_transparent_fill(self):
        self.assertIn("HollowOutline", ca.STYLES)
        ass, warnings = ca.generate_with_warnings(
            CUTE, mode="karaoke", style="hollow-outline")  # kebab
        f = style_fields(ass)
        self.assertEqual((f[0], f[1], f[2]),
                         ("HollowOutline", "Montserrat ExtraBold", "92"))
        # Primary/Secondary alpha &HFF& = fully transparent fill;
        # outline colour opaque white; BorderStyle 1; outline 4;
        # no shadow silhouette.
        self.assertEqual((f[3], f[4]), ("&HFF38E0FF", "&HFFFFFFFF"))
        self.assertEqual((f[5], f[15], f[16], f[17]),
                         ("&H00FFFFFF", "1", "4", "0"))
        margin_l, margin_r, margin_v = int(f[19]), int(f[20]), int(f[21])
        self.assertGreaterEqual(margin_l, ca.SAFE_X[0])
        self.assertLessEqual(1080 - margin_r, ca.SAFE_X[1])
        self.assertTrue(ca.SAFE_Y[0] <= 1920 - margin_v <= ca.SAFE_Y[1])
        self.assertIn("hollow=transparent-fill", ass)
        self.assertTrue(any("transparent fill, outline only" in w
                            for w in warnings))
        self.assertTrue(any("bright" in w for w in warnings))

    def test_karaoke_outline_switches_at_word_onset(self):
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE, mode="karaoke", style="HollowOutline"))
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])),
                         round((ev["end"] - ev["start"]) * 100))
        self.assertEqual(ca.strip_tags(ev["text"]), "you and me always")
        # Fill pinned clear; resting white outline switches to the
        # yellow accent outline at each word onset (0/500/1000/1500).
        self.assertIn(r"\1a&HFF&\2a&HFF&", ev["text"])
        self.assertNotIn(r"\1c", ev["text"])
        for onset in (0, 500, 1000, 1500):
            self.assertIn(r"\3c&H00FFFFFF&\t(%d,%d,\3c&H0038E0FF&)"
                          % (onset, onset + 1), ev["text"])
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE, mode="karaoke-instant", style="HollowOutline"))
        self.assertIn(r"{\k50", ev["text"])
        self.assertNotIn(r"\kf", ev["text"])

    def test_word_pop_active_accent_outline_resting_white(self):
        events = ca.parse_dialogue_events(ca.generate_ass(
            CUTE, mode="word-pop", style="HollowOutline"))
        self.assertEqual([ca.strip_tags(e["text"]) for e in events],
                         ["you", "you and", "you and me",
                          "you and me always"])   # max 4, one line
        for ev, w in zip(events, CUTE):
            self.assertIn(r"\fscx112\fscy112", ev["text"])   # pop kept
            self.assertIn(r"{\1a&HFF&\2a&HFF&\3c&H0038E0FF&}"
                          + w["word"], ev["text"])
            self.assertNotIn(r"\1c", ev["text"])   # no fill colour
        self.assertIn(r"\3c&H00FFFFFF&}you", events[1]["text"])
        five = CUTE + [{"word": "now", "start": 2.2, "end": 2.7}]
        self.assertEqual(len(ca.parse_dialogue_events(ca.generate_ass(
            five, mode="karaoke", style="HollowOutline"))), 2)
        _, warnings = ca.generate_with_warnings(
            CUTE, mode="karaoke", style="HollowOutline", max_words=6)
        self.assertTrue(any("short-phrase" in w for w in warnings))

    def test_hollow_option_on_any_style_and_accent(self):
        ass = ca.generate_ass(WORDS, mode="karaoke", hollow=True)
        f = style_fields(ass)
        self.assertEqual((f[3], f[4]), ("&HFF38E0FF", "&HFFFFFFFF"))
        self.assertEqual((f[5], f[16], f[17]),
                         ("&H00FFFFFF", "5", "0"))  # resting=white
        # --accent cannot re-opaque the fill; it recolours the
        # sung outline instead.
        ass = ca.generate_ass(WORDS, mode="karaoke", hollow=True,
                              accent="#FF0000")
        self.assertEqual(style_fields(ass)[3], "&HFF0000FF")
        self.assertIn(r"\t(0,1,\3c&H000000FF&)", ass)
        # Fade-only style stays fade-only, outline bumped to 3px,
        # resting outline = its light-grey resting colour.
        events = ca.parse_dialogue_events(ca.generate_ass(
            SUBS, mode="word-pop", style="MinimalSans", hollow=True))
        for ev in events:
            self.assertNotIn(r"\fscx", ev["text"])
        self.assertIn(r"\3c&H00FFFFFF&}we", events[0]["text"])
        self.assertIn(r"\3c&H00D9D9D9&}we", events[1]["text"])
        ass = ca.generate_ass(SUBS, mode="karaoke",
                              style="MinimalSans", hollow=True)
        self.assertEqual(style_fields(ass)[16], "3")

    def test_hollow_typewriter_reveals_outline_only(self):
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE, mode="typewriter-word", style="HollowOutline"))
        self.assertEqual(ev["text"].count(r"\3a&HFF&"), len(CUTE))
        self.assertNotIn(r"\alpha", ev["text"])  # never restores fill
        for w in CUTE:
            self.assertIn("}" + w["word"], ev["text"])   # whole words
        [ev] = ca.parse_dialogue_events(ca.generate_ass(
            CUTE[:1], mode="typewriter", style="HollowOutline"))
        self.assertEqual(ev["text"].count(r"\3a&HFF&"), 3)  # per char
        self.assertEqual(ca.strip_tags(ev["text"]), "you")

    def test_hollow_flicker_dips_outline_only_and_box_refused(self):
        ass = ca.generate_ass(HOOK, mode="word-pop",
                              style="HollowOutline", effect="flicker")
        self.assertIn(r"\3a&H66&", ass)         # outline dip only
        self.assertNotIn(r"\alpha&H66&", ass)   # fill stays clear
        for bad in (dict(box=True, hollow=True),
                    dict(style="HollowOutline", box=True),
                    dict(style="hollow-outline", box=True,
                         box_colour="#101820")):
            with self.assertRaises(ca.CaptionError, msg=repr(bad)) as cm:
                ca.generate_ass(WORDS, **bad)
            self.assertIn("invisible", str(cm.exception))

    def test_indic_hollow_intact_and_char_refused(self):
        for words, script in ((HINDI, "Devanagari"), (TELUGU, "Telugu"),
                              (MALAYALAM, "Malayalam")):
            with self.assertRaises(ca.IndicScriptError):
                ca.generate_ass(words, mode="typewriter",
                                style="HollowOutline")
            with self.assertRaises(ca.IndicScriptError):
                ca.generate_ass(words, mode="typewriter", hollow=True)
            for mode in ("word-pop", "karaoke", "typewriter-word"):
                ass, warnings = ca.generate_with_warnings(
                    words, mode=mode, style="HollowOutline")
                self.assertIn(words[0]["word"], ass)    # never split
                f = style_fields(ass)
                self.assertEqual(f[13], "0")    # Spacing 0
                self.assertEqual(f[3][:4], "&HFF")   # fill clear
                self.assertTrue(any("HollowOutline with Indic" in w
                                    for w in warnings))
        ass = ca.generate_ass(HINDI, mode="word-pop",
                              style="HollowOutline")
        self.assertEqual(style_fields(ass)[2], "99")  # 92px +8% Indic


class LegacyGolden(unittest.TestCase):
    """Existing styles/modes stay byte-identical (Batch 42A guard).

    Hashes pinned from the pre-39C generator for the WORDS/HINDI
    fixtures above; a diff here means a legacy output changed.
    """

    PINNED = {
        ("karaoke", None):
            "5d9b6f0313fda1de72505584f4e1b9b1237f388e1eb01b91075454ac1b00afde",
        ("karaoke", "HorrorHook"):
            "a7f09802d8fa716eec91e71de993ae6658a27337e1c2ff0dbdde42a10d70ab49",
        ("typewriter", None):
            "b6f52734b31d0691cb529d34df4fe4d0208f0f889914b3765c5413a31a46394d",
        ("typewriter-word", "ElegantSerif"):
            "9ca492a670fb37700ac2206e7980879928d04fb3364cbe92fb6a607af370dd58",
        ("word-pop", "PhonkPop"):
            "2cbf4dc599e1f5ee35df0ed9decd79fad79cfa9f99bf7ae73c89dccf56855df9",
        ("word-pop", "MassFestival"):
            "e174971caf2812094be5482113e10b87b30341bad5ab99df5fc8e460d149d5fb",
    }

    def test_legacy_outputs_byte_identical(self):
        for (mode, style), digest in self.PINNED.items():
            ass = ca.generate_ass(WORDS, mode=mode, style=style)
            self.assertEqual(
                hashlib.sha256(ass.encode()).hexdigest(), digest,
                f"legacy output changed: {mode}/{style}")
        ass = ca.generate_ass(HINDI, mode="karaoke")
        self.assertEqual(
            hashlib.sha256(ass.encode()).hexdigest(),
            "18cd31290c7863803de401ebea1e5a3363d2a3260acb26047814f53776c05875")
        # Batch 39C styles, pinned pre-42A on their own fixtures.
        for words, mode, style, digest in (
                (CUTE, "word-pop", "CuteBubble",
                 "5241069c3d5a8781cdb21d3406f4557d29c2938768bac78b7b85f24328ececbe"),
                (TITLE, "karaoke", "LuxuryTitle",
                 "eb902e7c813814a6b2525b38f9456f49f4be716b11935b126bfa0d42a7f123d8"),
                # Batch 42A styles, pinned pre-44A (box/hollow must
                # not change any output that does not opt in).
                (DIARY, "word-pop", "Handwritten",
                 "644f46ae7b5a2dd03f07c60b9c2139a4ff51872c174685aa1b729eb76a1ff4ec"),
                (SUBS, "karaoke", "MinimalSans",
                 "663c44588ee265150093da9c2fc7388b8863c3455f6cfd1b470d2fe31bcb4c54")):
            ass = ca.generate_ass(words, mode=mode, style=style)
            self.assertEqual(
                hashlib.sha256(ass.encode()).hexdigest(), digest,
                f"legacy output changed: {mode}/{style}")


class Flicker(unittest.TestCase):
    def test_word_pop_dips_capped_and_active_only(self):
        ass, warnings = ca.generate_with_warnings(
            HOOK, mode="word-pop", style="HorrorHook",
            effect="flicker")
        events = ca.parse_dialogue_events(ass)
        # 2Hz default: dips at 0.1/0.6 on BEHIND, 1.1 on YOU, then the
        # 3-dips-per-line cap makes the rest of the line steady.
        self.assertEqual(dip_starts(events), [0.1, 0.6, 1.1])
        self.assertIn("effect=flicker@2Hz", ass)
        self.assertTrue(any("photosensitivity" in w for w in warnings))
        for ev in events:
            alphas = set(re.findall(r"\\alpha(&H[0-9A-F]+&)", ev["text"]))
            self.assertLessEqual(alphas, {"&H00&", "&H66&"})  # never gone
        # Previous (inactive) word carries no alpha dip: the only dip
        # in the second event is on the active word YOU.
        self.assertEqual(events[1]["text"].count(r"\alpha&H66&"), 1)
        self.assertLess(events[1]["text"].index("BEHIND"),
                        events[1]["text"].index(r"\alpha&H66&"))
        # Off by default.
        plain = ca.generate_ass(HOOK, mode="word-pop",
                                style="HorrorHook")
        self.assertNotIn(r"\alpha&H66&", plain)

    def test_karaoke_flicker_keeps_kf_sums(self):
        ass = ca.generate_ass(HOOK, mode="karaoke", style="HorrorHook",
                              effect="flicker", flicker_hz=3.0)
        [ev] = ca.parse_dialogue_events(ass)
        self.assertEqual(sum(ca.karaoke_durations_cs(ev["text"])), 220)
        dips = dip_starts([ev])
        self.assertLessEqual(len(dips), ca.FLICKER_MAX_DIPS_PER_LINE)
        for a, b in zip(dips, dips[1:]):
            self.assertGreaterEqual(b - a, 1 / 3.0 - 1e-6)

    def test_rate_cap_validation(self):
        self.assertEqual(ca.validate_flicker_hz(3.0), 3.0)
        self.assertEqual(ca.validate_flicker_hz(2), 2.0)
        for bad in (3.01, 10, 0, -1, float("nan"), float("inf"),
                    "2", True):
            with self.assertRaises(ca.CaptionError, msg=repr(bad)):
                ca.validate_flicker_hz(bad)
        with self.assertRaises(ca.CaptionError) as cm:
            ca.generate_ass(HOOK, mode="word-pop", style="HorrorHook",
                            effect="flicker", flicker_hz=10)
        self.assertIn("3 flashes/second", str(cm.exception))
        with self.assertRaises(ca.CaptionError):
            ca.generate_ass(HOOK, effect="strobe")
        with self.assertRaises(ca.CaptionError):
            ca.generate_ass(HOOK, flicker_hz=2.0)   # rate without effect
        for mode in ("typewriter", "typewriter-word"):
            with self.assertRaises(ca.CaptionError):
                ca.generate_ass(HOOK, mode=mode, effect="flicker")

    def test_global_rate_cap_across_short_words(self):
        # 0.31s words at 3Hz: a dip needs 0.31s of word, so naive
        # per-word dips would strobe; the scheduler must skip/push
        # so onsets stay >=1/3s apart and <=3 in any sliding 1s.
        words = [{"word": f"w{i}", "start": i * 0.31,
                  "end": i * 0.31 + 0.31} for i in range(10)]
        ass = ca.generate_ass(words, mode="word-pop", max_words=10,
                              effect="flicker", flicker_hz=3.0)
        dips = dip_starts(ca.parse_dialogue_events(ass))
        self.assertTrue(dips)
        self.assertLess(len(dips), len(words))
        for a, b in zip(dips, dips[1:]):
            self.assertGreaterEqual(b - a, 1 / 3.0 - 1e-6)
        for t in dips:
            self.assertLessEqual(
                sum(1 for d in dips if t <= d < t + 1.0), 3)


class Cli(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(HERE / "captions_ass.py"), *args],
            input=stdin, capture_output=True, text=True, cwd=HERE)

    def test_cli_file_stdin_and_errors(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "words.json", Path(d) / "cap.ass"
            src.write_text(json.dumps(WORDS), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "typewriter",
                             "-o", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Typewriter", out.read_text(encoding="utf-8"))
            r = self.run_cli("-", "--mode", "word-pop",
                             stdin=json.dumps(WORDS))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("ColdWordPop", r.stdout)
            src.write_text(json.dumps(HINDI), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "typewriter")
            self.assertEqual(r.returncode, 2)
            self.assertIn("Devanagari", r.stderr)
            self.assertIn("typewriter-word", r.stderr)
            r = self.run_cli("--list-styles")
            self.assertEqual(r.returncode, 0)
            self.assertIn("KaraokeHighlight", r.stdout)
            self.assertIn("safe zone", r.stdout)
            self.assertIn("HorrorHook", r.stdout)
            self.assertIn("Bebas Neue", r.stdout)
            self.assertIn("blood-red", r.stdout)
            self.assertIn("hard cap 3", r.stdout)
            self.assertIn("CuteBubble", r.stdout)
            self.assertIn("Fredoka", r.stdout)
            self.assertIn("NO pill/box", r.stdout)
            self.assertIn("LuxuryTitle", r.stdout)
            self.assertIn("Cinzel", r.stdout)
            self.assertIn("--accent gold", r.stdout)
            self.assertIn("Handwritten", r.stdout)
            self.assertIn("Caveat", r.stdout)
            self.assertIn("-2deg", r.stdout)
            self.assertIn("MinimalSans", r.stdout)
            self.assertIn("Inter", r.stdout)
            self.assertIn("fade-only", r.stdout)
            self.assertIn("HollowOutline", r.stdout)
            self.assertIn("transparent fill", r.stdout)
            self.assertIn("--box", r.stdout)
            self.assertIn("NOT a rounded pill", r.stdout)
            # Horror hook + flicker via CLI; fc-match warning on stderr.
            src.write_text(json.dumps(HOOK), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "word-pop",
                             "--style", "horror-hook",
                             "--effect", "flicker", "--flicker-hz", "2")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("HorrorHook", r.stdout)
            self.assertIn(r"\alpha&H66&", r.stdout)
            self.assertIn('fc-match "Bebas Neue"', r.stderr)
            # Rate above the 3/s cap is refused, not clamped.
            r = self.run_cli(str(src), "--mode", "word-pop",
                             "--style", "horror-hook",
                             "--effect", "flicker", "--flicker-hz", "10")
            self.assertEqual(r.returncode, 2)
            self.assertIn("3 flashes/second", r.stderr)

    def test_cli_cute_bubble_and_luxury_title(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "words.json"
            src.write_text(json.dumps(CUTE), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "word-pop",
                             "--style", "cute-bubble")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("CuteBubble", r.stdout)
            self.assertIn(r"\fscx112", r.stdout)
            self.assertIn('fc-match "Fredoka"', r.stderr)
            src.write_text(json.dumps(TITLE), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "karaoke",
                             "--style", "luxury-title",
                             "--accent", "gold")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("LuxuryTitle", r.stdout)
            self.assertIn(r"{\fad(600,450)}", r.stdout)
            self.assertIn('fc-match "Cinzel"', r.stderr)

    def test_cli_handwritten_and_minimal_sans(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "words.json"
            src.write_text(json.dumps(DIARY), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "word-pop",
                             "--style", "handwritten")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Handwritten", r.stdout)
            self.assertIn(r"\fscx106", r.stdout)
            self.assertIn('fc-match "Caveat"', r.stderr)
            src.write_text(json.dumps(SUBS), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "karaoke",
                             "--style", "minimal-sans")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("MinimalSans", r.stdout)
            self.assertIn(r"{\fad(250,250)}", r.stdout)
            self.assertNotIn(r"\fscx", r.stdout)   # fade only
            self.assertIn('fc-match "Inter"', r.stderr)


    def test_cli_box_and_hollow(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "words.json"
            src.write_text(json.dumps(WORDS), encoding="utf-8")
            r = self.run_cli(str(src), "--mode", "karaoke", "--box")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(",3,13,0,2,", r.stdout)   # BorderStyle 3
            self.assertIn("opaque-rectangle", r.stdout)
            self.assertIn("NOT a rounded pill", r.stderr)
            r = self.run_cli(str(src), "--mode", "word-pop", "--box",
                             "--box-colour", "#101820",
                             "--box-padding", "14")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("&H00201810", r.stdout)
            self.assertIn(",3,14,0,2,", r.stdout)
            r = self.run_cli(str(src), "--mode", "word-pop",
                             "--style", "hollow-outline")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("HollowOutline", r.stdout)
            self.assertIn("&HFF38E0FF", r.stdout)   # transparent fill
            self.assertIn(r"\3c&H0038E0FF&", r.stdout)
            self.assertIn("transparent fill", r.stderr)
            r = self.run_cli(str(src), "--mode", "karaoke", "--hollow")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(r"\t(450,451,\3c&H0038E0FF&)", r.stdout)
            # Box + hollow is refused, not silently invisible text.
            r = self.run_cli(str(src), "--box", "--hollow")
            self.assertEqual(r.returncode, 2)
            self.assertIn("invisible", r.stderr)
            r = self.run_cli(str(src), "--box-colour", "#101820")
            self.assertEqual(r.returncode, 2)
            self.assertIn("without", r.stderr)


def _has_libass():
    if not shutil.which("ffmpeg"):
        return False
    r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"],
                       capture_output=True, text=True)
    return " subtitles " in r.stdout


@unittest.skipUnless(_has_libass(), "ffmpeg with libass required")
class Render(unittest.TestCase):
    def test_karaoke_frames_change_over_2s(self):
        words = [{"word": "soft", "start": 0.0, "end": 0.9},
                 {"word": "light", "start": 0.9, "end": 1.9}]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            # DejaVu Sans is present on this machine (CAPCUT-TEXT.md);
            # the style font itself is verified per render machine.
            (d / "cap.ass").write_text(
                ca.generate_ass(words, mode="karaoke", font="DejaVu Sans"),
                encoding="utf-8")
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 "color=c=0x202040:s=540x960:r=10:d=2",
                 "-vf", "subtitles=cap.ass", "-c:v", "libx264",
                 "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                 str(d / "out.mp4")],
                check=True, cwd=d, capture_output=True, text=True)
            hashes = []
            for t in ("0.3", "1.6"):
                frame = d / f"f{t}.png"
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-ss", t, "-i",
                     str(d / "out.mp4"), "-frames:v", "1", str(frame)],
                    check=True, capture_output=True, text=True)
                data = frame.read_bytes()
                self.assertGreater(len(data), 1000)
                hashes.append(hashlib.sha256(data).hexdigest())
            self.assertNotEqual(hashes[0], hashes[1],
                                "karaoke fill should change the frame")

    def test_horror_hook_flicker_frames_change(self):
        # Bebas Neue is not installed here (fc-match falls back), so
        # render with DejaVu Sans: this proves libass accepts the
        # creep/fade/flicker tag stack, not the Bebas look itself.
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "cap.ass").write_text(
                ca.generate_ass(HOOK, mode="word-pop",
                                style="HorrorHook", font="DejaVu Sans",
                                effect="flicker"),
                encoding="utf-8")
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 "color=c=0x101010:s=540x960:r=20:d=3",
                 "-vf", "subtitles=cap.ass", "-c:v", "libx264",
                 "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                 str(d / "out.mp4")],
                check=True, cwd=d, capture_output=True, text=True)
            hashes = []
            for t in ("0.2", "1.8"):   # fade/dip vs settled + YOU
                frame = d / f"f{t}.png"
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-ss", t, "-i",
                     str(d / "out.mp4"), "-frames:v", "1", str(frame)],
                    check=True, capture_output=True, text=True)
                data = frame.read_bytes()
                self.assertGreater(len(data), 1000)
                hashes.append(hashlib.sha256(data).hexdigest())
            self.assertNotEqual(hashes[0], hashes[1],
                                "horror fade/creep/flicker should "
                                "change the frame")

    def test_cute_bubble_and_luxury_title_frames_change(self):
        # Fredoka/Cinzel are not installed here (fc-match falls back),
        # so render with DejaVu Sans: this proves libass accepts the
        # bounce / letterspaced slow-fade tag stacks and the top
        # title band, not the named faces' look itself. No pill/box
        # shape is emitted, so there is no box render to verify.
        specs = [
            ("cute", ca.generate_ass(CUTE, mode="word-pop",
                                     style="CuteBubble",
                                     font="DejaVu Sans"), "0x302030"),
            ("luxury", ca.generate_ass(TITLE, mode="karaoke",
                                       style="LuxuryTitle",
                                       font="DejaVu Sans"), "0x101010"),
        ]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for name, ass, colour in specs:
                (d / f"{name}.ass").write_text(ass, encoding="utf-8")
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                     f"color=c={colour}:s=540x960:r=20:d=3",
                     "-vf", f"subtitles={name}.ass", "-c:v", "libx264",
                     "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                     str(d / f"{name}.mp4")],
                    check=True, cwd=d, capture_output=True, text=True)
                hashes = []
                for t in ("0.2", "2.0"):
                    frame = d / f"{name}-{t}.png"
                    subprocess.run(
                        ["ffmpeg", "-y", "-v", "error", "-ss", t, "-i",
                         str(d / f"{name}.mp4"), "-frames:v", "1",
                         str(frame)],
                        check=True, capture_output=True, text=True)
                    data = frame.read_bytes()
                    self.assertGreater(len(data), 1000)
                    hashes.append(hashlib.sha256(data).hexdigest())
                self.assertNotEqual(hashes[0], hashes[1],
                                    f"{name} caption should change "
                                    "the frame over time")

    def test_handwritten_and_minimal_sans_frames_change(self):
        # Caveat/Inter are not installed here (fc-match falls back),
        # so render with DejaVu Sans: this proves libass accepts the
        # -2deg style Angle + gentle-pop stack and the fade-only
        # lower-third band, not the named faces' look itself.
        specs = [
            ("hand", ca.generate_ass(DIARY, mode="word-pop",
                                     style="Handwritten",
                                     font="DejaVu Sans"), "0x302018"),
            ("minimal", ca.generate_ass(SUBS, mode="karaoke",
                                        style="MinimalSans",
                                        font="DejaVu Sans"), "0x181818"),
        ]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for name, ass, colour in specs:
                (d / f"{name}.ass").write_text(ass, encoding="utf-8")
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                     f"color=c={colour}:s=540x960:r=20:d=4",
                     "-vf", f"subtitles={name}.ass", "-c:v", "libx264",
                     "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                     str(d / f"{name}.mp4")],
                    check=True, cwd=d, capture_output=True, text=True)
                hashes = []
                for t in ("0.2", "2.0"):
                    frame = d / f"{name}-{t}.png"
                    subprocess.run(
                        ["ffmpeg", "-y", "-v", "error", "-ss", t, "-i",
                         str(d / f"{name}.mp4"), "-frames:v", "1",
                         str(frame)],
                        check=True, capture_output=True, text=True)
                    data = frame.read_bytes()
                    self.assertGreater(len(data), 1000)
                    hashes.append(hashlib.sha256(data).hexdigest())
                self.assertNotEqual(hashes[0], hashes[1],
                                    f"{name} caption should change "
                                    "the frame over time")


    def _frame_counts(self, ass, t, bg="0x00FF00", dur=2.5):
        """Render one libass frame on a solid bg; count pixel classes.

        Raw rgb24 via ffmpeg, so no imaging library is needed. The
        green background showing through glyph interiors is the
        hollow proof; a large black rectangle is the box proof.
        """
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "cap.ass").write_text(ass, encoding="utf-8")
            r = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 f"color=c={bg}:s=540x960:r=20:d={dur}",
                 "-vf", "subtitles=cap.ass", "-ss", str(t),
                 "-frames:v", "1", "-f", "rawvideo",
                 "-pix_fmt", "rgb24", "-"],
                cwd=d, check=True, capture_output=True)
            data = r.stdout
        counts = {"black": 0, "green": 0, "white": 0, "yellow": 0,
                  "total": len(data) // 3}
        for i in range(0, len(data) - 2, 3):
            red, green, blue = data[i], data[i + 1], data[i + 2]
            if red < 30 and green < 30 and blue < 30:
                counts["black"] += 1
            elif green > 200 and red < 80 and blue < 80:
                counts["green"] += 1
            elif red > 200 and green > 200 and blue > 200:
                counts["white"] += 1
            elif red > 200 and green > 170 and blue < 120:
                counts["yellow"] += 1
        counts["nongreen"] = counts["total"] - counts["green"]
        return counts

    def test_box_rectangle_and_hollow_outline_render(self):
        # DejaVu Sans is present here; this proves libass renders
        # BorderStyle 3 as a filled rectangle and hollow as
        # outline-only with the background showing through.
        words = [{"word": "soft", "start": 0.0, "end": 0.9},
                 {"word": "light", "start": 0.9, "end": 1.9}]
        box = self._frame_counts(
            ca.generate_ass(words, mode="karaoke", box=True,
                            font="DejaVu Sans"), 0.5)
        plain = self._frame_counts(
            ca.generate_ass(words, mode="karaoke",
                            font="DejaVu Sans"), 0.5)
        # Opaque rectangle: far more black than outline-only text,
        # with the caption text still visible on top of it.
        self.assertGreater(box["black"], 4000)
        self.assertGreater(box["black"], plain["black"] * 3)
        self.assertGreater(box["white"] + box["yellow"], 200)
        hollow_ass = ca.generate_ass(words, mode="karaoke",
                                     style="HollowOutline",
                                     font="DejaVu Sans")
        early = self._frame_counts(hollow_ass, 0.3)   # light unsung
        late = self._frame_counts(hollow_ass, 1.2)    # both sung
        filled = self._frame_counts(
            ca.generate_ass(words, mode="karaoke",
                            font="DejaVu Sans"), 1.2)
        # Outline only: no black fill/shadow, background shows
        # through interiors (more green, less ink than filled).
        self.assertEqual(late["black"], 0)
        self.assertGreater(late["green"], filled["green"])
        self.assertLess(late["nongreen"], filled["nongreen"] * 0.85)
        # Unsung word has a white outline; at its onset the outline
        # switches to the yellow accent (white gone, yellow grows).
        self.assertGreater(early["white"], 200)
        self.assertGreater(early["yellow"], 100)
        self.assertEqual(late["white"], 0)
        self.assertGreater(late["yellow"], early["yellow"] * 1.5)

    def test_box_word_pop_rectangle_grows_render(self):
        words = [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.5}
                 for i, w in enumerate("soft light slow night".split())]
        ass = ca.generate_ass(words, mode="word-pop", box=True,
                              font="DejaVu Sans")
        early = self._frame_counts(ass, 0.2)    # "soft" only
        late = self._frame_counts(ass, 1.8)     # full line
        self.assertGreater(early["black"], 1000)
        self.assertGreater(late["black"], early["black"] * 2)
        self.assertGreater(late["white"], 200)  # resting words on box


class TestUnderlinePill(unittest.TestCase):
    WORDS = [{"word": "soft", "start": 0.0, "end": 0.9},
             {"word": "light", "start": 0.9, "end": 1.9}]

    def test_underline_flag_and_legacy_identical(self):
        plain = ca.generate_ass(self.WORDS, mode="karaoke")
        under, warnings = ca.generate_with_warnings(
            self.WORDS, mode="karaoke", underline=True)
        # Style line field order: Bold,Italic,Underline,StrikeOut
        self.assertIn(",0,0,0,0,", plain)
        self.assertIn(",0,0,1,0,", under)
        self.assertTrue(any("underline ON" in w for w in warnings))
        # Only the style line changes
        self.assertEqual(
            [l for l in plain.splitlines() if not l.startswith("Style:")],
            [l for l in under.splitlines() if not l.startswith("Style:")])

    def test_pill_refused_honestly(self):
        with self.assertRaises(ca.CaptionError) as cm:
            ca.generate_ass(self.WORDS, mode="karaoke", pill=True)
        self.assertIn("no corner-radius", str(cm.exception))
        self.assertIn("--box", str(cm.exception))

    def test_underline_with_box_and_hollow(self):
        for kw in ({"box": True}, {"hollow": True}):
            ass = ca.generate_ass(self.WORDS, mode="word-pop",
                                  underline=True, **kw)
            self.assertIn(",0,0,1,0,", ass)


if __name__ == "__main__":
    unittest.main()
