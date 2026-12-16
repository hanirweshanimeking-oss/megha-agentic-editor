#!/usr/bin/env python3
"""Zero-download ffmpeg QC probe (GITHUB-HF-TOOLS Batch 6, B6-7/B6-12).

Report-only companion to taste_check.py: one video decode pass
(scdet + blackdetect + freezedetect + blurdetect + signalstats) and,
when audio exists, ebur128=peak=true + loudnorm measure. No installs,
no downloads; ffmpeg/ffprobe subprocess only. Importable:
probe(path, bpm=None, beat_offset=0.0, hero_times=())->dict.

Usage:
  python3 qc_probe.py <reel.mp4> [--json] [--strict]
      [--bpm 150 --beat-offset 0.12] [--hero-at 1.2,4.5]
      [--scdet-threshold 10] [--no-loudnorm]

Exit 0 = probed (warnings may exist), 2 = errors (unplayable / no
video / ffmpeg failure); --strict also returns 2 on any warning.
Missing audio, short clips and parse failures are reported honestly
as None + note, never as invented numbers.
"""
import argparse, json, math, re, statistics, subprocess, sys

# Taste thresholds (warnings only; this probe never edits or gates).
BLACK_WARN_S = 0.5        # black span longer than this, anywhere
FREEZE_WARN_S = 1.0       # freeze longer than this unless a hero time
                          # falls inside it (intentional freeze hero)
BLUR_WARN_MEDIAN = 15.0   # lavfi.blur median; UNCALIBRATED for anime,
                          # same-resolution comparison only (flat
                          # colour frames yield NaN -> unreliable)
YAVG_DARK, YAVG_BLOWN = 20.0, 235.0   # signalstats mean luma 0-255
LUFS_TARGET, LUFS_TOL = -14.0, 3.0    # mirrors taste_check -17..-11
TRUE_PEAK_WARN_DBTP = -1.0
BEAT_TOLERANCE_MS = 70.0  # cut-to-nearest-beat deviation allowed
EDGE_S = 0.25             # head/tail margin for black-span labelling
# Detector floors: report spans at/above these, warn at thresholds above.
BLACK_MIN_S, FREEZE_MIN_S = 0.2, 0.5


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def _f(v):
    """float(v) if finite else None (handles '-inf', 'nan', junk)."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _r(x, nd=3):
    return round(x, nd) if isinstance(x, (int, float)) else x


# --- pure stderr parsers (unit-tested; garbage in -> empty/None out) ---

def parse_scdet(stderr):
    return [{"t": _r(float(t)), "score": _r(float(s), 2)} for s, t in
            re.findall(r"lavfi\.scd\.score:\s*([\d.]+),\s*"
                       r"lavfi\.scd\.time:\s*([\d.]+)", stderr)]


def parse_black(stderr):
    return [{"start": _r(float(a)), "end": _r(float(b)),
             "duration": _r(float(b) - float(a))}
            for a, b in re.findall(
                r"black_start:([\d.]+)\s+black_end:([\d.]+)", stderr)]


def parse_freeze(stderr, duration=None):
    """freezedetect emits start, then duration+end when motion resumes;
    a freeze running to EOF has no end line -> close it at `duration`
    and flag open_ended (honest: end is the file end, not detected)."""
    segs, cur = [], None
    for kind, val in re.findall(
            r"freeze_(start|duration|end):\s*([\d.]+)", stderr):
        if kind == "start":
            if cur is not None:
                segs.append(cur)
            cur = {"start": float(val), "end": None, "duration": None}
        elif cur is not None and kind == "duration":
            cur["duration"] = float(val)
        elif cur is not None and kind == "end":
            cur["end"] = float(val)
            segs.append(cur); cur = None
    if cur is not None:
        segs.append(cur)
    for s in segs:
        if s["end"] is None and duration is not None \
                and duration > s["start"]:
            s["end"] = duration
            s["open_ended"] = True
        if s["duration"] is None and s["end"] is not None:
            s["duration"] = s["end"] - s["start"]
        for k in ("start", "end", "duration"):
            s[k] = _r(s[k]) if s[k] is not None else None
    return segs


def parse_blur_signal(stderr):
    """lavfi.blur + signalstats YAVG per frame via metadata=print.
    Flat frames give blur=-nan: counted, excluded from stats."""
    blur = [_f(v) for v in re.findall(r"lavfi\.blur=([-\w.]+)", stderr)]
    yavg = [_f(v) for v in
            re.findall(r"lavfi\.signalstats\.YAVG=([-\w.]+)", stderr)]
    finite = [b for b in blur if b is not None]
    ys = [y for y in yavg if y is not None]
    frac = len(finite) / len(blur) if blur else 0.0
    reliable = len(finite) >= 10 and frac >= 0.5
    return {
        "blur": {"median": _r(statistics.median(finite), 2)
                 if finite else None,
                 "mean": _r(statistics.fmean(finite), 2)
                 if finite else None,
                 "frames": len(blur), "finite_frames": len(finite),
                 "finite_fraction": _r(frac, 2), "reliable": reliable},
        "yavg": {"mean": _r(statistics.fmean(ys), 1) if ys else None,
                 "min": _r(min(ys), 1) if ys else None,
                 "max": _r(max(ys), 1) if ys else None,
                 "frames": len(ys)},
    }


def parse_ebur128(stderr):
    """Summary block only (per-frame t:/M:/S: lines are not summary)."""
    m = re.search(r"Integrated loudness:\s*\n\s*I:\s*([-\d.]+|-\s*inf)"
                  r"\s*LUFS", stderr)
    if not m:
        return None
    lra = re.search(r"Loudness range:\s*\n\s*LRA:\s*([-\d.]+)\s*LU",
                    stderr)
    tp = re.search(r"True peak:\s*\n\s*Peak:\s*([-\d.]+|-\s*inf)\s*dBFS",
                   stderr)
    return {"integrated_lufs": _f(m.group(1).replace(" ", "")),
            "lra_lu": _f(lra.group(1)) if lra else None,
            "true_peak_dbtp": _f(tp.group(1).replace(" ", ""))
            if tp else None}


def parse_loudnorm(stderr):
    """loudnorm=print_format=json block; input_* are the measurement."""
    m = re.search(r'\{\s*"input_i".*?\}', stderr, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
    except ValueError:
        return None
    return {"input_i_lufs": _f(d.get("input_i")),
            "input_tp_dbtp": _f(d.get("input_tp")),
            "input_lra_lu": _f(d.get("input_lra")),
            "input_thresh_lufs": _f(d.get("input_thresh"))}


def beat_deviations(cuts, bpm, offset):
    """Each cut's signed deviation (ms) from the nearest beat of the
    grid offset + k*60/bpm. Pure; caller validates bpm > 0."""
    period = 60.0 / bpm
    out = []
    for c in cuts:
        k = round((c["t"] - offset) / period)
        dev_ms = (c["t"] - (offset + k * period)) * 1000.0
        out.append({"t": c["t"], "beat_index": int(k),
                    "deviation_ms": _r(dev_ms, 1)})
    return out


# --- probe ---

def probe(path, bpm=None, beat_offset=0.0, hero_times=(),
          scdet_threshold=10.0, loudnorm=True,
          beat_tolerance_ms=BEAT_TOLERANCE_MS):
    out = {"path": str(path), "ok": False, "warnings": [], "errors": [],
           "notes": []}
    warn, note = out["warnings"].append, out["notes"].append
    p = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size", "-show_streams", "-of", "json",
             str(path)])
    if p.returncode != 0 or not p.stdout.strip():
        out["errors"].append(
            f"unplayable/incomplete: {p.stderr.strip()[:200]}")
        return out
    try:
        info = json.loads(p.stdout)
        dur = float(info["format"]["duration"])
    except (ValueError, KeyError, TypeError) as e:
        out["errors"].append(f"ffprobe parse failure: {e}")
        return out
    streams = info.get("streams") or []
    v = [s for s in streams if s.get("codec_type") == "video"]
    a = [s for s in streams if s.get("codec_type") == "audio"]
    out.update(duration_s=_r(dur, 2), has_audio=bool(a),
               width=v[0].get("width") if v else None,
               height=v[0].get("height") if v else None)
    if dur < 1.0:
        note(f"very short clip ({dur:.2f}s) — loudness/blur stats "
             "may be unreliable or absent")
    if not v:
        out["errors"].append("no video stream — video QC skipped")
        out["cuts"] = out["black_segments"] = None
        out["freeze_segments"] = out["blur"] = out["yavg"] = None
    else:
        vf = (f"scdet=threshold={scdet_threshold:g},"
              f"blackdetect=d={BLACK_MIN_S}:pix_th=0.10,"
              f"freezedetect=n=-60dB:d={FREEZE_MIN_S},"
              "blurdetect,signalstats,"
              "metadata=print:key=lavfi.blur,"
              "metadata=print:key=lavfi.signalstats.YAVG")
        r = run(["ffmpeg", "-hide_banner", "-i", str(path),
                 "-map", "0:v:0", "-vf", vf, "-f", "null", "-"])
        if r.returncode != 0:
            out["errors"].append(
                f"ffmpeg video pass failed: {r.stderr.strip()[-300:]}")
            out["cuts"] = out["black_segments"] = None
            out["freeze_segments"] = out["blur"] = out["yavg"] = None
        else:
            cuts = parse_scdet(r.stderr)
            blacks = parse_black(r.stderr)
            freezes = parse_freeze(r.stderr, duration=dur)
            bs = parse_blur_signal(r.stderr)
            out.update(cuts=cuts, black_segments=blacks,
                       freeze_segments=freezes, blur=bs["blur"],
                       yavg=bs["yavg"],
                       avg_shot_s=_r(dur / (len(cuts) + 1), 2))
            for b in blacks:
                if b["duration"] > BLACK_WARN_S:
                    where = ("head" if b["start"] <= EDGE_S else
                             "tail" if b["end"] >= dur - EDGE_S
                             else "mid-reel")
                    warn(f"black {where} {b['start']:.2f}-"
                         f"{b['end']:.2f}s ({b['duration']:.2f}s > "
                         f"{BLACK_WARN_S}s) — dead/black segment")
            for f in freezes:
                if f["duration"] is None:
                    note(f"freeze from {f['start']}s has no detected "
                         "end and no duration to close it")
                    continue
                if f["duration"] > FREEZE_WARN_S:
                    hero = any(f["start"] <= h <= (f["end"] or dur)
                               for h in hero_times)
                    if hero:
                        note(f"freeze {f['start']:.2f}-"
                             f"{f['end']:.2f}s "
                             f"({f['duration']:.2f}s) contains a "
                             "--hero-at time — treated as intentional")
                    else:
                        warn(f"freeze {f['start']:.2f}-"
                             f"{f['end']:.2f}s "
                             f"({f['duration']:.2f}s > "
                             f"{FREEZE_WARN_S:g}s, no hero time inside)"
                             " — static span / accidental still")
            if cuts and out["avg_shot_s"] > 3.0:
                warn(f"avg shot {out['avg_shot_s']}s > 3s — pacing "
                     "may drag (taste)")
            if cuts and out["avg_shot_s"] < 0.35:
                warn(f"avg shot {out['avg_shot_s']}s < 0.35s — "
                     "cut/effect spam risk (taste)")
            bl = bs["blur"]
            if not bl["reliable"]:
                note(f"blur estimate unreliable: {bl['finite_frames']}/"
                     f"{bl['frames']} finite frames (flat/black "
                     "frames give NaN) — median not judged")
            elif bl["median"] is not None \
                    and bl["median"] > BLUR_WARN_MEDIAN:
                warn(f"blur median {bl['median']} > "
                     f"{BLUR_WARN_MEDIAN:g} — possibly soft; "
                     "uncalibrated for anime, compare same-resolution "
                     "reference before acting")
            ym = bs["yavg"]["mean"]
            if ym is not None and ym < YAVG_DARK:
                warn(f"mean luma YAVG {ym} < {YAVG_DARK:g} — very "
                     "dark overall")
            if ym is not None and ym > YAVG_BLOWN:
                warn(f"mean luma YAVG {ym} > {YAVG_BLOWN:g} — "
                     "blown-out overall")
            if bpm is not None:
                if bpm <= 0:
                    out["errors"].append(f"--bpm must be > 0, got {bpm}")
                else:
                    devs = beat_deviations(cuts, bpm, beat_offset)
                    off = [d for d in devs
                           if abs(d["deviation_ms"])
                           > beat_tolerance_ms]
                    out["beat_grid"] = {
                        "bpm": bpm, "offset_s": beat_offset,
                        "period_s": _r(60.0 / bpm, 4),
                        "tolerance_ms": beat_tolerance_ms,
                        "cuts": devs, "off_grid": off}
                    for d in off:
                        warn(f"cut at {d['t']:.3f}s is "
                             f"{d['deviation_ms']:+.0f}ms off the "
                             f"{bpm:g} BPM grid (offset "
                             f"{beat_offset:g}s, tolerance "
                             f"{beat_tolerance_ms:g}ms)")
    if not a:
        out["loudness"] = None
        warn("no audio stream — loudness/true-peak skipped "
             "(not measured)")
    else:
        loud = {"ebur128": None, "loudnorm": None}
        r = run(["ffmpeg", "-hide_banner", "-i", str(path),
                 "-map", "0:a:0", "-af", "ebur128=peak=true",
                 "-f", "null", "-"])
        loud["ebur128"] = parse_ebur128(r.stderr) \
            if r.returncode == 0 else None
        if loud["ebur128"] is None:
            note("ebur128 summary not parsed — loudness from "
                 "loudnorm only" if loudnorm else
                 "ebur128 summary not parsed — no loudness number")
        if loudnorm:
            r = run(["ffmpeg", "-hide_banner", "-i", str(path),
                     "-map", "0:a:0",
                     "-af", "loudnorm=print_format=json",
                     "-f", "null", "-"])
            loud["loudnorm"] = parse_loudnorm(r.stderr) \
                if r.returncode == 0 else None
            if loud["loudnorm"] is None:
                note("loudnorm measurement not parsed")
        out["loudness"] = loud
        eb, ln = loud["ebur128"] or {}, loud["loudnorm"] or {}
        lufs = eb.get("integrated_lufs")
        if lufs is None:
            lufs = ln.get("input_i_lufs")
        tp = eb.get("true_peak_dbtp")
        if tp is None:
            tp = ln.get("input_tp_dbtp")
        if lufs is None:
            note("integrated loudness unavailable (silence, too "
                 "short, or parse failure) — no number reported")
        elif not (LUFS_TARGET - LUFS_TOL <= lufs
                  <= LUFS_TARGET + LUFS_TOL):
            warn(f"integrated loudness {lufs:.1f} LUFS outside "
                 f"{LUFS_TARGET - LUFS_TOL:g}.."
                 f"{LUFS_TARGET + LUFS_TOL:g} (target "
                 f"{LUFS_TARGET:g})")
        if tp is not None and tp > TRUE_PEAK_WARN_DBTP:
            warn(f"true peak {tp:.1f} dBTP > "
                 f"{TRUE_PEAK_WARN_DBTP:g} — inter-sample clipping "
                 "risk on encode/playback")
    out["ok"] = not out["errors"]
    return out


def _human(r):
    lines = [f"duration {r.get('duration_s')}s video "
             f"{r.get('width')}x{r.get('height')} audio "
             f"{'yes' if r.get('has_audio') else 'NO'}"]
    if r.get("cuts") is not None:
        lines.append(f"scene cuts: {len(r['cuts'])} "
                     f"(avg shot {r.get('avg_shot_s')}s)")
        for c in r["cuts"]:
            lines.append(f"  cut at {c['t']:.3f}s score {c['score']}")
        lines.append(f"black segments (>={BLACK_MIN_S}s): "
                     f"{len(r['black_segments'])}")
        for b in r["black_segments"]:
            lines.append(f"  black {b['start']:.2f}-{b['end']:.2f}s "
                         f"({b['duration']:.2f}s)")
        lines.append(f"freeze segments (>={FREEZE_MIN_S}s): "
                     f"{len(r['freeze_segments'])}")
        for f in r["freeze_segments"]:
            lines.append(f"  freeze {f['start']}s-"
                         f"{f['end']}s ({f['duration']}s)"
                         + (" [to EOF]" if f.get("open_ended") else ""))
        bl, y = r["blur"], r["yavg"]
        lines.append(f"blur median {bl['median']} "
                     f"({'reliable' if bl['reliable'] else 'UNRELIABLE'}, "
                     f"{bl['finite_frames']}/{bl['frames']} finite) "
                     f"YAVG mean {y['mean']}")
    if r.get("beat_grid"):
        g = r["beat_grid"]
        lines.append(f"beat grid {g['bpm']:g} BPM offset "
                     f"{g['offset_s']:g}s: {len(g['off_grid'])}/"
                     f"{len(g['cuts'])} cuts off-grid "
                     f"(>{g['tolerance_ms']:g}ms)")
    loud = r.get("loudness")
    if loud:
        eb, ln = loud.get("ebur128") or {}, loud.get("loudnorm") or {}
        lines.append(
            f"loudness ebur128 I={eb.get('integrated_lufs')} LUFS "
            f"LRA={eb.get('lra_lu')} LU true-peak="
            f"{eb.get('true_peak_dbtp')} dBTP; loudnorm "
            f"I={ln.get('input_i_lufs')} TP={ln.get('input_tp_dbtp')}")
    for n in r["notes"]:
        lines.append(f"NOTE: {n}")
    for e in r["errors"]:
        lines.append(f"ERROR: {e}")
    for w in r["warnings"]:
        lines.append(f"WARN: {w}")
    lines.append("QC PROBE: " + ("OK (report-only; eye-check still "
                 "required)" if r["ok"] else "ERRORS — see above"))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ffmpeg QC probe: cuts/black/freeze/blur/"
                    "loudness (report-only)")
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true",
                    help="exit 2 on warnings too")
    ap.add_argument("--bpm", type=float, default=None,
                    help="expected beat grid BPM (enables off-grid "
                         "cut warnings)")
    ap.add_argument("--beat-offset", type=float, default=0.0,
                    help="first-beat time in seconds (default 0)")
    ap.add_argument("--beat-tolerance-ms", type=float,
                    default=BEAT_TOLERANCE_MS)
    ap.add_argument("--hero-at", default="",
                    help="comma-separated intentional freeze-hero "
                         "times, e.g. 1.2,4.5")
    ap.add_argument("--scdet-threshold", type=float, default=10.0,
                    help="scdet threshold 0-100 (ffmpeg default 10; "
                         "lower catches low-luma cuts, more false "
                         "positives)")
    ap.add_argument("--no-loudnorm", action="store_true",
                    help="skip the loudnorm measure pass")
    args = ap.parse_args(argv)
    try:
        heroes = tuple(float(x) for x in args.hero_at.split(",")
                       if x.strip())
    except ValueError:
        ap.error("--hero-at must be comma-separated seconds")
    r = probe(args.path, bpm=args.bpm, beat_offset=args.beat_offset,
              hero_times=heroes, scdet_threshold=args.scdet_threshold,
              loudnorm=not args.no_loudnorm,
              beat_tolerance_ms=args.beat_tolerance_ms)
    print(json.dumps(r, indent=2) if args.json else _human(r))
    if not r["ok"]:
        return 2
    return 2 if args.strict and r["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
