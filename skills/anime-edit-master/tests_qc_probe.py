#!/usr/bin/env python3
"""Tests for qc_probe.py — synthetic videos in a temp dir, known
black/freeze/cut times and sine loudness asserted within tolerance.
Run: python3 -m unittest tests_qc_probe -v  (from this directory)"""
import shutil, subprocess, tempfile, unittest
from pathlib import Path

import qc_probe as qp

FF = shutil.which("ffmpeg") and shutil.which("ffprobe")


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args],
                   check=True, capture_output=True, text=True)


class Parsers(unittest.TestCase):
    def test_garbage_is_empty_not_fake(self):
        self.assertEqual(qp.parse_scdet("junk"), [])
        self.assertEqual(qp.parse_black("junk"), [])
        self.assertEqual(qp.parse_freeze("junk", 5.0), [])
        self.assertIsNone(qp.parse_ebur128("junk"))
        self.assertIsNone(qp.parse_loudnorm("junk"))
        self.assertIsNone(qp.parse_loudnorm('{"input_i": }'))

    def test_ebur128_summary_and_inf(self):
        s = ("t: 1.0 M: -20 S: -20 I: -20 LUFS\nSummary:\n"
             "  Integrated loudness:\n    I: -21.1 LUFS\n"
             "  Loudness range:\n    LRA: 0.0 LU\n"
             "  True peak:\n    Peak: -16.6 dBFS\n")
        self.assertEqual(qp.parse_ebur128(s),
                         {"integrated_lufs": -21.1, "lra_lu": 0.0,
                          "true_peak_dbtp": -16.6})
        sil = s.replace("-21.1", "-inf").replace("-16.6", "-inf")
        r = qp.parse_ebur128(sil)
        self.assertIsNone(r["integrated_lufs"])
        self.assertIsNone(r["true_peak_dbtp"])

    def test_freeze_open_ended_closed_at_duration(self):
        s = ("lavfi.freezedetect.freeze_start: 3\n")
        [seg] = qp.parse_freeze(s, duration=5.0)
        self.assertEqual((seg["start"], seg["end"], seg["duration"]),
                         (3.0, 5.0, 2.0))
        self.assertTrue(seg["open_ended"])
        [seg] = qp.parse_freeze(s)  # no duration: honest None
        self.assertIsNone(seg["end"]); self.assertIsNone(seg["duration"])

    def test_beat_deviations(self):
        devs = qp.beat_deviations([{"t": 2.0}, {"t": 2.25}], 120, 0.0)
        self.assertEqual(devs[0]["deviation_ms"], 0.0)
        self.assertEqual(abs(devs[1]["deviation_ms"]), 250.0)


@unittest.skipUnless(FF, "ffmpeg/ffprobe required")
class Synthetic(unittest.TestCase):
    """5s: moving testsrc2 0-2, black 2-3, white 3-5, 1kHz sine.
    Known: cuts ~2.0/~3.0, black 2-3, freeze covering 2-3 and 3-5,
    sine loudness ~-21 LUFS / true peak ~-16.6 dBTP (ffmpeg sine
    default amplitude, measured 2026-12-16)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="qc-probe-test-"))
        cls.syn = cls.dir / "syn.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=320x568:r=30:d=2",
           "-f", "lavfi", "-i", "color=c=black:s=320x568:r=30:d=1",
           "-f", "lavfi", "-i", "color=c=white:s=320x568:r=30:d=2",
           "-f", "lavfi", "-i",
           "sine=frequency=1000:sample_rate=48000:d=5",
           "-filter_complex", "[0][1][2]concat=n=3:v=1:a=0[v]",
           "-map", "[v]", "-map", "3:a", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
           str(cls.syn))
        cls.r = qp.probe(cls.syn)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def test_cuts_at_known_times(self):
        ts = [c["t"] for c in self.r["cuts"]]
        for want in (2.0, 3.0):
            self.assertTrue(any(abs(t - want) <= 0.1 for t in ts),
                            f"no cut near {want}s in {ts}")

    def test_black_segment_and_warning(self):
        [b] = [b for b in self.r["black_segments"]
               if abs(b["start"] - 2.0) <= 0.1]
        self.assertAlmostEqual(b["end"], 3.0, delta=0.1)
        self.assertAlmostEqual(b["duration"], 1.0, delta=0.1)
        self.assertTrue(any("black mid-reel" in w
                            for w in self.r["warnings"]))

    def test_freeze_segments_and_hero_exemption(self):
        segs = self.r["freeze_segments"]
        self.assertTrue(any(s["start"] <= 2.1 and s["end"] >= 2.9
                            for s in segs), segs)
        self.assertTrue(any(abs(s["start"] - 3.0) <= 0.1
                            and s["duration"] >= 1.9 for s in segs),
                        segs)
        self.assertTrue(any(w.startswith("freeze") for w in
                            self.r["warnings"]))
        hero = qp.probe(self.syn, hero_times=(2.5, 4.0))
        self.assertFalse(any(w.startswith("freeze") for w in
                             hero["warnings"]), hero["warnings"])

    def test_sine_loudness_and_true_peak(self):
        eb = self.r["loudness"]["ebur128"]
        ln = self.r["loudness"]["loudnorm"]
        self.assertAlmostEqual(eb["integrated_lufs"], -21.1, delta=2.0)
        self.assertAlmostEqual(eb["true_peak_dbtp"], -16.6, delta=2.0)
        self.assertAlmostEqual(ln["input_i_lufs"],
                               eb["integrated_lufs"], delta=1.0)
        self.assertAlmostEqual(ln["input_tp_dbtp"],
                               eb["true_peak_dbtp"], delta=1.0)

    def test_beat_grid_on_and_off(self):
        on = qp.probe(self.syn, bpm=120, beat_offset=0.0)
        self.assertEqual(on["beat_grid"]["off_grid"], [])
        off = qp.probe(self.syn, bpm=120, beat_offset=0.25)
        self.assertTrue(off["beat_grid"]["off_grid"])
        self.assertTrue(any("off the" in w for w in off["warnings"]))
        plain = qp.probe(self.syn)  # no bpm -> no grid judgement
        self.assertNotIn("beat_grid", plain)

    def test_blur_sharp_vs_blurred(self):
        sharp, blurred = self.dir / "sharp.mp4", self.dir / "blur.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=320x568:r=30:d=2",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", str(sharp))
        ff("-i", str(sharp), "-vf", "gblur=sigma=8",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", str(blurred))
        bs = qp.probe(sharp)["blur"]
        bb = qp.probe(blurred)["blur"]
        self.assertTrue(bs["reliable"] and bb["reliable"], (bs, bb))
        self.assertGreater(bb["median"], bs["median"] * 2)

    def test_no_audio_short_clip_honest(self):
        short = self.dir / "short.mp4"
        ff("-f", "lavfi", "-i", "color=c=red:s=320x568:r=30:d=0.5",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", str(short))
        r = qp.probe(short)
        self.assertTrue(r["ok"], r)
        self.assertIsNone(r["loudness"])
        self.assertTrue(any("no audio" in w for w in r["warnings"]))
        self.assertFalse(r["blur"]["reliable"])  # flat colour -> NaN

    def test_missing_file(self):
        r = qp.probe(self.dir / "nope.mp4")
        self.assertFalse(r["ok"]); self.assertTrue(r["errors"])


if __name__ == "__main__":
    unittest.main()
