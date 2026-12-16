#!/usr/bin/env python3
"""Taste gate for reels (TASTE.md): playable/faststart, vertical, static
spans, cut density, loudness, black frames. Importable: check(path)->dict.
Usage: python3 taste_check.py <reel.mp4> [--json] [--report FILE|--no-report]

Report-JSON checks (warnings only, never change pass): if a render report
is present -- explicit --report / check(path, report=dict|path), else the
sibling <stem>.json both renderers write -- overlay opacity caps, split
layout cells, and glitch/freeze/flash/dark hero counts, flash/dark
strength + window caps, glitch slice heroes, flash+dark shared slots,
and flash/dark in a voice-mode report are checked against the same
taste caps the engine warns on. An auto-discovered report older than the
reel is stale (previous render; fast_reel calls check() before writing
its report) and is skipped with a warning; explicit reports always run.
check(path, report=False) disables report checks."""
import json, math, os, subprocess, sys, re
from pathlib import Path

# Taste caps, mirroring templates/tests/test_templates.py overlay_caps
# (drift-guarded there against OVERLAY_CAPS): overlay opacity ceilings
# per type; hero accents cap 3 per reel. Grain dirties fastest (lowest
# cap); vignette/lightleak/particles stay a tint/sparse dots, never a
# wash; confetti a touch higher (falling pieces season a celebration,
# past 0.4 they bury the subject); speedlines run higher because the
# face ellipse is untouched; retro matches speedlines (past 0.5 the
# stacked sepia/grain/vignette wash out colour and bury the subject,
# mirroring the engine RETRO_OPACITY_CAP warning); vhs matches too
# (past 0.5 scanlines + tracking noise bury the subject, mirroring
# the engine VHS_OPACITY_CAP warning); aura matches too (past 0.5
# the fixed violet wash recolours the whole frame and buries the
# subject, mirroring the engine AURA_OPACITY_CAP warning); glow
# highest because only above-threshold highlights bloom (below threshold
# screen is an exact identity).
OVERLAY_CAPS = {"grain": 0.25, "vignette": 0.35, "lightleak": 0.35,
                "particles": 0.35, "confetti": 0.4,
                "speedlines": 0.5, "retro": 0.5, "vhs": 0.5,
                "aura": 0.5, "glow": 0.85}
# Glow-only report fields (render_template.validate_overlay ranges);
# every other overlay type rejects these keys in the engine.
GLOW_FIELDS = {"threshold": (0, 1), "knee": (0, 0.5),
               "sigma": (0, 200)}
SPLIT_CELLS = {"duo-stack": 2, "manga3": 3, "grid4": 4, "tier4": 4}
HERO_CAP = 3
GLITCH_RGB_CAP = 10        # px at 1080-wide reference (CAPCUT-EFFECTS)
GLITCH_WINDOW_CAP_S = 0.3  # s per glitch hit
FREEZE_HOLD_CAP_S = 1.0    # longer reads as a static span
# Flash/dark caps mirroring render_template validate_flash/validate_dark
# + plan_heroes taste warnings: flash strength is engine-capped at 0.6
# (taste-warn past 0.5, clipped-face risk), dark strength is 0-1
# (taste-warn past 0.85, near-black blink); both cap at 0.35 in lyrics
# mode, are banned active in voice mode, and warn past a 0.3s window.
FLASH_STRENGTH_CAP = 0.6
FLASH_STRENGTH_TASTE_CAP = 0.5
DARK_STRENGTH_CAP = 1.0
DARK_STRENGTH_TASTE_CAP = 0.85
LYRICS_STRENGTH_CAP = 0.35
HERO_WINDOW_CAP_S = 0.3    # s per flash/dark hit

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

def _overlay_checks(overlay, warn):
    items = overlay if isinstance(overlay, list) else [overlay]
    if len(items) > 1:
        warn(f"{len(items)} stacked overlays — one whole-canvas look "
             "per reel (taste)")
    out = []
    for o in items:
        if not isinstance(o, dict):
            warn(f"overlay entry not an object: {o!r:.80}")
            continue
        typ, op = o.get("type"), o.get("opacity")
        cap = OVERLAY_CAPS.get(typ)
        entry = {"type": typ, "opacity": op, "cap": cap, "ok": True}
        if cap is None:
            warn(f"overlay type {typ!r} unknown "
                 f"(known: {sorted(OVERLAY_CAPS)})")
            entry["ok"] = False
        allowed = {"type", "opacity"}
        if typ == "glow":
            allowed |= set(GLOW_FIELDS) | {"legacy"}
        unknown = sorted(set(o) - allowed)
        if unknown:
            warn(f"overlay {typ} unknown keys {unknown} — engine "
                 "rejects these (glow fields are glow-only)")
            entry["ok"] = False
        legacy = typ == "glow" and o.get("legacy") is True
        if typ == "glow":
            for key, (lo, hi) in GLOW_FIELDS.items():
                if key not in o:
                    continue
                entry[key] = o[key]
                if not _num(o[key]) or not math.isfinite(o[key]) \
                        or not (lo <= o[key] <= hi):
                    warn(f"overlay glow {key} {o[key]!r} not a "
                         f"number {lo:g}-{hi:g}")
                    entry["ok"] = False
            if "legacy" in o:
                entry["legacy"] = o["legacy"]
                if not isinstance(o["legacy"], bool):
                    warn(f"overlay glow legacy {o['legacy']!r} "
                         "not a bool")
                    entry["ok"] = False
        if not _num(op) or not (0 <= op <= 1):
            warn(f"overlay {typ} opacity {op!r} not a number 0-1")
            entry["ok"] = False
        elif legacy:
            # Legacy glow pins full-strength screen, ignoring
            # opacity (renders even at 0): judge the strength
            # actually rendered, not the reported slider.
            entry["effective_opacity"] = 1.0
            warn(f"overlay glow legacy renders full-strength "
                 f"(opacity {op:g} ignored) — exceeds taste cap "
                 f"{cap:g}")
            entry["ok"] = False
        elif cap is not None and op > cap:
            warn(f"overlay {typ}@{op:g} exceeds taste cap {cap:g} — "
                 "look eats the clip/captions")
            entry["ok"] = False
        out.append(entry)
    return out

def _split_checks(layout, out, warn):
    if not isinstance(layout, dict):
        warn(f"layout not an object: {layout!r:.80}")
        return {"type": None, "cells": 0}
    typ = layout.get("type")
    cells = layout.get("cells") or []
    if not isinstance(cells, list):
        warn("layout.cells not a list"); cells = []
    expected = SPLIT_CELLS.get(typ)
    summary = {"type": typ, "cells": len(cells), "expected": expected,
               "gutter": layout.get("gutter"),
               "clips_unused": len(layout.get("clips_unused") or [])}
    if expected is None:
        warn(f"split layout type {typ!r} unknown "
             f"(known: {sorted(SPLIT_CELLS)})")
    elif len(cells) != expected:
        warn(f"split {typ} has {len(cells)} cells, expected {expected}")
    gutter = layout.get("gutter")
    if gutter is not None and (not isinstance(gutter, int)
                               or isinstance(gutter, bool)
                               or gutter % 2 or not (0 <= gutter <= 64)):
        warn(f"split gutter {gutter!r} not an even int 0-64")
    W, H, dur = out.get("width"), out.get("height"), out.get("duration_s")
    ids = [c.get("id") for c in cells if isinstance(c, dict)]
    clips = [c.get("clip") for c in cells
             if isinstance(c, dict) and c.get("clip")]
    if len(set(ids)) != len(ids):
        warn(f"split cell ids duplicated: {ids}")
    if len(set(clips)) != len(clips):
        warn("split cells reuse the same clip — panels should differ")
    reveals = []
    rects = []
    for c in cells:
        if not isinstance(c, dict):
            warn(f"split cell not an object: {c!r:.80}"); continue
        x, y, w, h = c.get("x"), c.get("y"), c.get("w"), c.get("h")
        if all(_num(v) for v in (x, y, w, h)):
            rects.append((c.get("id"), x, y, w, h))
            if w <= 0 or h <= 0 or w % 2 or h % 2:
                warn(f"split cell {c.get('id')} size {w}x{h} "
                     "not positive/even (yuv420p)")
            if W and H and (x < 0 or y < 0 or x + w > W or y + h > H):
                warn(f"split cell {c.get('id')} {x},{y} {w}x{h} "
                     f"exceeds canvas {W}x{H}")
        rt = c.get("reveal_t")
        if _num(rt):
            reveals.append(rt)
            if rt < 0 or (dur and rt >= dur):
                warn(f"split cell {c.get('id')} reveal_t {rt:g}s "
                     f"outside reel duration {dur}s — never revealed")
    for i, (id1, x1, y1, w1, h1) in enumerate(rects):
        for id2, x2, y2, w2, h2 in rects[i + 1:]:
            if x1 < x2 + w2 and x2 < x1 + w1 and \
                    y1 < y2 + h2 and y2 < y1 + h1:
                warn(f"split cells {id1} and {id2} overlap")
    ri = [c.get("reveal_index") for c in cells if isinstance(c, dict)]
    if cells and sorted(v for v in ri if isinstance(v, int)) != \
            list(range(len(cells))):
        warn(f"split reveal_index {ri} not a 0..{len(cells) - 1} "
             "permutation — reveal order broken")
    summary["reveal_t"] = reveals
    return summary

def _finite(v):
    return _num(v) and math.isfinite(v)

def _window_s(entry, report):
    """Hero window seconds if derivable from a report entry: the full
    duration_s the engine reports, else window end-start, else
    beats * beat period (report bpm_measured/bpm), else gated_s (the
    visible, slot-0-clamped part -- a lower bound). None if unknown."""
    if _finite(entry.get("duration_s")):
        return entry["duration_s"]
    start, end = entry.get("window_start_t"), entry.get("window_end_t")
    if _finite(start) and _finite(end) and end >= start:
        return end - start
    bpm = report.get("bpm_measured", report.get("bpm"))
    if _finite(entry.get("beats")) and _finite(bpm) and bpm > 0:
        return entry["beats"] * 60.0 / bpm
    if _finite(entry.get("gated_s")):
        return entry["gated_s"]
    return None

def _hero_checks(report, out, warn):
    summary = {}
    dur = out.get("duration_s")
    # Render reports carry a top-level mode (pure-edit/lyrics/voice)
    # in both dry-run and render JSON, so the voice/lyrics gates below
    # arm on real reports. Legacy reports without mode leave it None:
    # mode gates stay silent, generic caps still apply.
    mode = report.get("mode")
    mode = mode.strip().lower() if isinstance(mode, str) else None
    for key, label in (("glitch_slots", "glitch"),
                       ("freeze_slots", "freeze"),
                       ("flash_slots", "flash"),
                       ("dark_slots", "dark")):
        if key not in report:
            continue
        slots = report[key]
        if not isinstance(slots, list):
            warn(f"{key} not a list"); continue
        summary[label] = {"count": len(slots), "cap": HERO_CAP,
                          "slots": [s.get("slot") for s in slots
                                    if isinstance(s, dict)]}
        if len(slots) > HERO_CAP:
            warn(f"{len(slots)} {label} heroes exceeds taste cap "
                 f"{HERO_CAP} per reel — accent spam")
    gl = [s for s in report.get("glitch_slots") or []
          if isinstance(s, dict)] \
        if isinstance(report.get("glitch_slots"), list) else []
    if gl:
        rgb = [s["rgb_shift"] for s in gl if _num(s.get("rgb_shift"))]
        win = [s.get("gated_s", s.get("duration_s")) for s in gl]
        win = [v for v in win if _num(v)]
        if rgb:
            summary["glitch"]["max_rgb_shift"] = max(rgb)
            if max(rgb) > GLITCH_RGB_CAP:
                warn(f"glitch rgb_shift {max(rgb):g}px > "
                     f"{GLITCH_RGB_CAP}px cap — face-shredding risk")
        if win:
            summary["glitch"]["max_window_s"] = round(max(win), 3)
            if max(win) > GLITCH_WINDOW_CAP_S:
                warn(f"glitch window {max(win):.2f}s > "
                     f"{GLITCH_WINDOW_CAP_S}s cap per hit")
        bad_slice = [s for s in gl if "slice" in s
                     and not isinstance(s["slice"], bool)]
        if bad_slice:
            warn(f"glitch slice not a bool on {len(bad_slice)} "
                 "hero(es) — engine rejects this")
        slice_n = sum(1 for s in gl if s.get("slice") is True)
        summary["glitch"]["slice_count"] = slice_n
        if slice_n > HERO_CAP:
            warn(f"{slice_n} slice heroes exceeds taste cap "
                 f"{HERO_CAP} per reel — band-slice spam")
    fz = [s for s in report.get("freeze_slots") or []
          if isinstance(s, dict)] \
        if isinstance(report.get("freeze_slots"), list) else []
    if fz:
        holds = [s.get("freeze_s", s.get("hold_s")) for s in fz]
        holds = [v for v in holds if _num(v)]
        if holds:
            summary["freeze"]["max_hold_s"] = round(max(holds), 3)
            if max(holds) > FREEZE_HOLD_CAP_S:
                warn(f"freeze hold {max(holds):.2f}s > "
                     f"{FREEZE_HOLD_CAP_S:g}s — reads as static span")
        late = [s for s in fz if _num(s.get("freeze_start_t"))
                and dur and s["freeze_start_t"] >= dur]
        if late:
            warn(f"{len(late)} freeze hero(es) start at/after reel "
                 f"end ({dur}s)")
    # flash/dark: strength caps (taste + lyrics), 0.3s window, and the
    # voice-mode ban, mirroring validate_flash/validate_dark +
    # plan_heroes. Entries exist only when active in engine reports;
    # a strength=0 entry is an explicit no-op, not a voice violation.
    for key, label, hard_cap, taste_cap in (
            ("flash_slots", "flash", FLASH_STRENGTH_CAP,
             FLASH_STRENGTH_TASTE_CAP),
            ("dark_slots", "dark", DARK_STRENGTH_CAP,
             DARK_STRENGTH_TASTE_CAP)):
        if label not in summary:
            continue
        entries = [s for s in report[key] if isinstance(s, dict)]
        if mode:
            summary[label]["mode"] = mode
        summary[label]["strength_cap"] = (
            LYRICS_STRENGTH_CAP if mode == "lyrics" else taste_cap)
        strengths = [s["strength"] for s in entries
                     if _finite(s.get("strength"))]
        bad = [s for s in entries if "strength" in s
               and not _finite(s["strength"])]
        if bad:
            warn(f"{label} strength not a number on {len(bad)} "
                 "hero(es)")
        if strengths:
            top = max(strengths)
            summary[label]["max_strength"] = top
            if top > hard_cap or min(strengths) < 0:
                warn(f"{label} strength {top:g} outside engine "
                     f"range 0-{hard_cap:g}")
            elif top > taste_cap:
                warn(f"{label} strength {top:g} > {taste_cap:g} "
                     "taste cap — " + ("clipped-face risk"
                                        if label == "flash" else
                                        "near-black blink, face lost"))
            if mode == "lyrics" and top > LYRICS_STRENGTH_CAP:
                warn(f"{label} strength {top:g} exceeds lyrics-mode "
                     f"cap {LYRICS_STRENGTH_CAP:g} — caption "
                     "readability")
        windows = [w for w in (_window_s(s, report) for s in entries)
                   if w is not None]
        if windows:
            summary[label]["max_window_s"] = round(max(windows), 3)
            summary[label]["window_cap_s"] = HERO_WINDOW_CAP_S
            if max(windows) > HERO_WINDOW_CAP_S:
                warn(f"{label} window {max(windows):.2f}s > "
                     f"{HERO_WINDOW_CAP_S}s cap per hit — "
                     + ("flash spam risk" if label == "flash"
                        else "dip spam risk"))
        if mode == "voice":
            active = [s for s in entries
                      if not _finite(s.get("strength"))
                      or s["strength"] > 0]
            if active:
                warn(f"{len(active)} {label} hero(es) in voice-mode "
                     f"report — {label} is banned in voice mode "
                     "(dialogue timing is sacred)")
    if "flash" in summary and "dark" in summary:
        def slot_ids(key):
            return {s["slot"] for s in report[key]
                    if isinstance(s, dict)
                    and isinstance(s.get("slot"), (int, str))
                    and not isinstance(s.get("slot"), bool)}
        shared = sorted(slot_ids("flash_slots")
                        & slot_ids("dark_slots"), key=str)
        summary["flash_dark_shared_slots"] = shared
        if shared:
            warn(f"flash+dark share slot(s) {shared} — dark "
                 "multiplies the flashed frame (separate slots "
                 "give cleaner hits)")
    return summary

def report_checks(report, out):
    """Overlay/split/hero (glitch/freeze/flash/dark/slice) checks
    from a render report dict.
    Appends to out['warnings']; returns summary dict ({} if the report
    carries none of the relevant keys). Never raises on bad shapes."""
    if not isinstance(report, dict):
        out["warnings"].append("report JSON is not an object — "
                               "report checks skipped")
        return {}
    warn = out["warnings"].append
    summary = {}
    try:
        if report.get("overlay") is not None:
            summary["overlay"] = _overlay_checks(report["overlay"], warn)
        if report.get("layout") is not None:
            summary["layout"] = _split_checks(report["layout"], out, warn)
        summary.update(_hero_checks(report, out, warn))
    except Exception as e:  # a malformed report must not kill the gate
        warn(f"report checks incomplete: {e}")
    return summary

def _load_report(path, report):
    """Resolve report arg -> (dict|None, meta). report: None=auto sibling
    <stem>.json, False=off, dict, or path to a JSON file."""
    if report is False:
        return None, {"source": "off"}
    if report is not None and not isinstance(report, (str, os.PathLike)):
        # dict expected; anything else flows to report_checks, which
        # warns instead of raising
        return report, {"source": "dict"}
    if report is not None:
        rp, explicit = Path(report), True
    else:
        rp, explicit = Path(path).with_suffix(".json"), False
    if not rp.is_file():
        if explicit:
            return None, {"source": str(rp), "error": "report not found"}
        return None, {"source": None}
    meta = {"source": str(rp)}
    if not explicit:
        try:
            if rp.stat().st_mtime < Path(path).stat().st_mtime - 1:
                meta["stale_skipped"] = True
                return None, meta
        except OSError:
            pass
    try:
        data = json.loads(rp.read_text())
    except (OSError, ValueError) as e:
        meta["error"] = f"unreadable report JSON: {e}"
        return None, meta
    # A sibling report naming a different output file is not this reel's.
    named = data.get("out") if isinstance(data, dict) else None
    if not explicit and named and \
            Path(str(named)).name != Path(path).name:
        meta["stale_skipped"] = True
        meta["named_out"] = str(named)
        return None, meta
    return data, meta

def check(path, report=None):
    """Return dict with pass/warnings; never raises on a bad file.
    report: None auto-discovers sibling <stem>.json, False disables,
    or pass a report dict / JSON path explicitly."""
    out = {"path": str(path), "pass": False, "warnings": [], "errors": []}
    probe = run(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration,size", "-show_streams", "-of", "json", str(path)])
    if probe.returncode != 0 or not probe.stdout.strip():
        out["errors"].append(f"unplayable/incomplete: {probe.stderr.strip()[:200]}")
        return out
    info = json.loads(probe.stdout)
    dur = float(info["format"]["duration"]); size = int(info["format"]["size"])
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    out.update(duration_s=round(dur, 2), size_mb=round(size / 1e6, 1),
               width=v[0]["width"] if v else None,
               height=v[0]["height"] if v else None,
               has_audio=bool(a))
    if not v: out["errors"].append("no video stream")
    if not a: out["errors"].append("no audio stream")
    if v and v[0]["height"] <= v[0]["width"]:
        out["warnings"].append("not vertical 9:16")
    if dur < 3: out["warnings"].append("very short (<3s)")

    fr = run(["ffmpeg", "-i", str(path), "-vf", "freezedetect=n=-60dB:d=1.0",
              "-map", "0:v", "-f", "null", "-"])
    freezes = [(float(s), float(d)) for s, d in re.findall(
        r"freeze_start: ([\d.]+).*?freeze_duration: ([\d.]+)", fr.stderr, re.S)]
    out["static_spans_gt1s"] = [{"at": round(s, 2), "for": round(d, 2)}
                                for s, d in freezes[:10]]
    if len(freezes) > 2:
        out["warnings"].append(f"{len(freezes)} static spans >1s (taste: nothing still)")

    sc = run(["ffmpeg", "-i", str(path), "-vf",
              "select='gt(scene,0.35)',showinfo", "-vsync", "vfr", "-f", "null", "-"])
    cuts = len(re.findall(r"showinfo", sc.stderr))
    out["scene_cuts"] = cuts
    out["avg_shot_s"] = round(dur / max(cuts, 1), 2)
    if cuts and out["avg_shot_s"] > 3.0:
        out["warnings"].append("avg shot >3s — pacing may drag")
    if cuts and out["avg_shot_s"] < 0.35:
        out["warnings"].append("avg shot <0.35s — effect/cut spam risk")

    bd = run(["ffmpeg", "-i", str(path), "-vf", "blackdetect=d=0.4:pix_th=0.10",
              "-map", "0:v", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd.stderr)
    out["black_spans"] = len(blacks)
    if len(blacks) > 2:
        out["warnings"].append(f"{len(blacks)} black spans — check bad segments")

    ln = run(["ffmpeg", "-i", str(path), "-af", "loudnorm=print_format=json",
              "-f", "null", "-"])
    m = re.search(r'"input_i"\s*:\s*"([-\d.]+)"', ln.stderr)
    if m:
        out["loudness_lufs"] = float(m.group(1))
        if not (-17.0 <= out["loudness_lufs"] <= -11.0):
            out["warnings"].append(f"loudness {out['loudness_lufs']} LUFS (target -14)")

    data, meta = _load_report(path, report)
    if meta.get("source") not in (None, "off"):
        out["report"] = meta
    if meta.get("stale_skipped"):
        out["warnings"].append(
            f"report JSON {meta['source']} is stale/not this reel — "
            "overlay/split/hero checks skipped")
    if meta.get("error"):
        out["warnings"].append(meta["error"])
    if data is not None:
        summary = report_checks(data, out)
        if summary:
            out["report_checks"] = summary
    out["pass"] = not out["errors"] and len(freezes) <= 2
    out["note"] = "eye-check frame sheet still required"
    return out

def main(argv):
    as_json = "--json" in argv
    report = None
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--report" and i + 1 < len(argv):
            report = argv[i + 1]; i += 2
        elif argv[i] == "--no-report":
            report = False; i += 1
        elif argv[i].startswith("--"):
            i += 1
        else:
            args.append(argv[i]); i += 1
    if not args:
        print(__doc__); return 2
    r = check(args[0], report=report)
    if as_json:
        print(json.dumps(r, indent=2))
    else:
        print(f"duration {r.get('duration_s')}s size {r.get('size_mb')}MB "
              f"video {r.get('width')}x{r.get('height')} "
              f"audio {'yes' if r.get('has_audio') else 'NO'}")
        print(f"static spans >1s: {len(r.get('static_spans_gt1s', []))}")
        for f in r.get("static_spans_gt1s", []):
            print(f"  freeze at {f['at']}s for {f['for']}s")
        print(f"scene cuts detected: {r.get('scene_cuts')} "
              f"(avg shot {r.get('avg_shot_s')}s) black spans {r.get('black_spans')}")
        if "loudness_lufs" in r:
            print(f"integrated loudness {r['loudness_lufs']} LUFS (target -14)")
        rc = r.get("report_checks") or {}
        if rc:
            bits = []
            for o in rc.get("overlay", []):
                bits.append(f"overlay {o['type']}@{o['opacity']} "
                            f"(cap {o['cap']})")
            if "layout" in rc:
                bits.append(f"split {rc['layout']['type']} "
                            f"cells {rc['layout']['cells']}/"
                            f"{rc['layout']['expected']}")
            for label in ("glitch", "freeze", "flash", "dark"):
                if label in rc:
                    bits.append(f"{label} heroes {rc[label]['count']}/"
                                f"{rc[label]['cap']}")
            print("report checks:", "; ".join(bits))
        for e in r["errors"]: print("ERROR:", e)
        for w in r["warnings"]: print("WARN:", w)
        print("TASTE GATE:", "PASS (eye-check still required)" if r["pass"]
              else "REVIEW — fix errors/static spans")
    return 0 if r["pass"] else 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
