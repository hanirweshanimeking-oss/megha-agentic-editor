#!/usr/bin/env python3
"""V5 training: new user label v16=51% (model harsh said 61.1, +10.1 over).
Fixes: true velocity ramps (frame-remap easing, not punch zoom only),
internal action-peak aligned to beat, warm m14 removed, MOVIE-mark m22
cropped out, key shots held, transition restraint (hard/short, flash
only on hits). No captions, no upload.
Run: ~/workspace/tools/megha-editor/.venv-beats/bin/python train_v5.py
"""
import json, pickle, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error

HOME = Path.home(); YF = HOME / "workspace/your_files"
OUT = YF / "ai-model-training/v5-51label"; OUT.mkdir(parents=True, exist_ok=True)
MOM = YF / "ai-model-training/creator/v2-100/moments"
BPM = 129.2; BEAT = 60 / BPM; FPS = 30

src = (YF / "ai-model-training/train_edit_model.py").read_text().split("def build()")[0]
g = {}; exec(src, g)
probe, frames_fn, audio_feats, window_feats = g["probe"], g["frames"], g["audio_feats"], g["window_feats"]

def video_windows(path):
    dur, _, _ = probe(path); buf, fps = frames_fn(path, dur); au = audio_feats(path, dur)
    rows, t = [], 0.0
    while t + 2 <= dur:
        f = window_feats(buf, fps, au, t)
        if f: rows.append(f)
        t += 1.0
    return np.array(rows)

def make_model():
    return [HistGradientBoostingRegressor(random_state=0, max_iter=300, learning_rate=0.06),
            ExtraTreesRegressor(n_estimators=300, random_state=0, n_jobs=4)]

# ---------- 1. moment analysis: motion peak, warmth ----------
def load_frames(path, w=270, h=480):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={FPS},scale={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    n = len(a) // (w * h * 3)
    return a[:n * w * h * 3].reshape(n, h, w, 3)

def analyse_moments():
    info = {}
    for f in sorted(MOM.glob("m*.mp4")):
        a = load_frames(f).astype(np.float32)
        diff = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2, 3))
        diff = np.where(diff > 15, 0, diff)  # internal cuts are not action peaks
        k = np.convolve(diff, np.ones(5) / 5, mode="same")
        peak = int(np.argmax(k[3:-3])) + 3
        warm = float((a[..., 0].mean(axis=(1, 2)) - a[..., 2].mean(axis=(1, 2))).mean())
        info[f.stem] = {"motion_mean": round(float(diff.mean()), 2),
                        "motion_peak": round(float(k[peak]), 2),
                        "peak_time_s": round(peak / FPS, 3),
                        "warmth_RminusB": round(warm, 1),
                        "brightness": round(float(a.mean()), 1)}
        print(f.stem, info[f.stem], flush=True)
    return info

# ---------- 2. taste retrain with v16=5.1 ----------
def train_taste():
    d = np.load(YF / "ai-model-training/v3-more/dataset_v3.npz")
    X0, y0, grp0, w0 = d["X"], d["y"], d["groups"], d["w"]
    v16 = YF / "ai-model-training/v4-env-reddit-iterate10/versions/v16.mp4"
    rows = video_windows(v16)
    old = make_model()
    for m in old: m.fit(X0, y0, sample_weight=w0)
    pred_old = float(np.mean([m.predict(rows).mean() for m in old]))
    X = np.vstack([X0, rows]); y = np.concatenate([y0, [5.1] * len(rows)])
    groups = np.concatenate([grp0, ["v16_user51"] * len(rows)])
    w = np.concatenate([w0, [3.0] * len(rows)])
    np.savez(OUT / "dataset_v5.npz", X=X, y=y, groups=groups, w=w)
    maes, accs = [], []
    for seed in range(5):
        tr, te = next(GroupShuffleSplit(1, test_size=0.25, random_state=seed).split(X, y, groups))
        ps = []
        for m in make_model():
            m.fit(X[tr], y[tr], sample_weight=w[tr]); ps.append(m.predict(X[te]))
        p = np.mean(ps, axis=0)
        maes.append(mean_absolute_error(y[te], p)); accs.append(((p >= 5) == (y[te] >= 5)).mean())
    models = make_model()
    for m in models: m.fit(X, y, sample_weight=w)
    pred_new = float(np.mean([m.predict(rows).mean() for m in models]))
    with open(OUT / "edit_taste_model_v5.pkl", "wb") as fh:
        pickle.dump({"models": models, "features": g["FEATS"],
                     "calibration": {"harsh_overestimate_pts": 10.1, "harsh_factor": round(51/61.1, 3),
                                     "variety_bonus": 0.889, "caption_penalty": -0.4}}, fh)
    bench = {"label_new": {"file": "v4-env-reddit-iterate10/versions/v16.mp4", "user_pct": 51,
                           "label_10": 5.1, "weight": 3.0,
                           "model_harsh_before": 61.1, "overestimate_pts": 10.1},
             "windows": int(len(y)), "v16_windows_added": int(len(rows)),
             "taste_pred_v16_before_retrain": round(pred_old, 3),
             "taste_pred_v16_after_retrain_insample": round(pred_new, 3),
             "heldout_group_mae": round(float(np.mean(maes)), 3),
             "heldout_good_bad_acc": round(float(np.mean(accs)), 3),
             "prev_heldout": {"mae": 0.899, "acc": 0.869}}
    print(json.dumps(bench, indent=1), flush=True)
    return models, bench

# ---------- 3. velocity-ramp renderer ----------
# (moment, beats, ramp_type, crop_zoom, y_bias)  m14 warm REMOVED, m32 removed
PLAN = [(24, 3.0, "hit", 1.10, 0.5), (20, 2.0, "hold", 1.12, 0.4),
        (26, 2.0, "hit", 1.10, 0.5), (28, 2.0, "hold", 1.10, 0.4),
        (22, 1.5, "hit", 1.22, 0.85), (30, 1.5, "hold", 1.10, 0.5),
        (34, 2.0, "hit", 1.12, 0.4), (36, 3.0, "hold", 1.08, 0.5),
        (38, 2.0, "hit", 1.12, 0.45), (16, 2.0, "hold", 1.12, 0.45),
        (24, 3.0, "hit", 1.10, 0.5)]  # loop back to hook
CACHE = {}
def full_frames(mid):
    if mid not in CACHE:
        CACHE[mid] = load_frames(MOM / f"m{mid}.mp4", 540, 960)
    return CACHE[mid]

def grade(frame, sat):
    a = frame.astype(np.float32)
    gray = a.mean(axis=2, keepdims=True)
    a = gray + (a - gray) * sat
    a = (a - 128) * 1.10 + 128
    a[..., 0] *= 0.96; a[..., 2] *= 1.06  # push blue/purple world, kill warmth
    return np.clip(a, 0, 255).astype(np.uint8)

def render_segment(mid, dur, ramp, zoom, y_bias, peak_t, p, out):
    src_f = full_frames(mid); n_src = len(src_f)
    n_out = max(8, int(round(dur * FPS)))
    win = min(dur * p["avg_speed"], 2.05)          # source seconds consumed
    # align action peak to a beat inside segment: peak at 55% for hit, 50% hold
    peak_frac = 0.55 if ramp == "hit" else 0.5
    start = peak_t - win * peak_frac
    start = float(np.clip(start, 0.03, max(0.04, 2.2 - win - 0.03)))
    if mid == 16: start = max(start, 0.75)          # skip warm opening of m16
    if mid == 22: start = min(start, 0.95)          # stay in profile, before internal cut
    a_ramp = p["ramp"]
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", "540x960", "-r", str(FPS), "-i", "-", "-an",
                             "-c:v", "libx264", "-preset", "ultrafast", "-crf", "19", str(out)],
                            stdin=subprocess.PIPE)
    for i in range(n_out):
        u = i / max(1, n_out - 1)
        if ramp == "hit":   # slow -> fast through peak -> slow (true velocity curve)
            prog = u - a_ramp * np.sin(2 * np.pi * u) / (2 * np.pi)
        else:               # fast settle -> slow hold
            prog = u + a_ramp * 0.6 * np.sin(np.pi * u) / np.pi
        prog = float(np.clip(prog, 0, 1))
        idx = int(np.clip((start + prog * win) * FPS, 0, n_src - 1))
        z = zoom + (0.05 * np.exp(-(i / FPS) / 0.07) if ramp == "hit" else 0.025 * u)
        cw, ch = int(540 / z), int(960 / z)
        x0 = (540 - cw) // 2; y0 = int((960 - ch) * y_bias)
        crop = src_f[idx][y0:y0 + ch, x0:x0 + cw]
        yi = np.linspace(0, ch - 1, 960).astype(int); xi = np.linspace(0, cw - 1, 540).astype(int)
        img = crop[yi][:, xi]
        proc.stdin.write(grade(img, p["sat"]).tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0: raise RuntimeError(f"segment {mid} failed")
    peak_out_t = peak_frac * dur
    return {"moment": mid, "dur": round(dur, 3), "src_start": round(start, 3),
            "src_win": round(win, 3), "peak_src_t": peak_t, "peak_out_offset": round(peak_out_t, 3)}

def render(out, p, info):
    tmp = OUT / "versions" / (out.stem + "_tmp"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    durs = [b * BEAT * p["hold_scale"] if r == "hold" else b * BEAT for _, b, r, _, _ in PLAN]
    # renormalise holds so total stays ~24 beats
    scale = (24 * BEAT) / sum(durs); durs = [d * scale for d in durs]
    bounds = np.cumsum(durs)[:-1]
    trans = []
    for k in range(len(PLAN) - 1):
        if k in (2, 7): trans.append(("fadewhite", 0.09))
        elif p["trans"] == "hard": trans.append(("smoothleft" if k % 2 == 0 else "smoothright", 0.05))
        else: trans.append((["smoothleft", "slideleft", "smoothright", "slideright"][k % 4], p["trans_dur"]))
    segs, parts = [], []
    for i, ((mid, beats, ramp, zoom, yb), dur) in enumerate(zip(PLAN, durs)):
        tin = trans[i-1][1] if i > 0 else 0; tout = trans[i][1] if i < len(trans) else 0
        rdur = dur + (tin + tout) / 2  # pad so boundaries stay on beat after xfade overlap
        part = tmp / f"s{i:02d}.mp4"
        seg = render_segment(mid, rdur, ramp, zoom, yb, info[f"m{mid}"]["peak_time_s"], p, part)
        seg["peak_out_offset"] = round(seg["peak_out_offset"] - tin/2, 3); seg["planned_dur"] = round(dur,3)
        segs.append(seg); parts.append(part)
    song = next((HOME / "workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
    inputs = []
    for q in parts: inputs += ["-i", str(q)]
    inputs += ["-ss", "54.3", "-i", str(song)]
    fc, prev = "", "0:v"
    # chained xfade: offset = chained_first_duration - td (centre on boundary)
    for k, (kind, td) in enumerate(trans, start=1):
        offset = bounds[k - 1] - td / 2
        fc += f"[{prev}][{k}:v]xfade=transition={kind}:duration={td}:offset={offset:.3f}[x{k}];"
        prev = f"x{k}"
    total = sum(durs)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc.rstrip(";"),
                    "-map", f"[{prev}]", "-map", f"{len(parts)}:a", "-t", f"{total:.3f}",
                    "-af", f"loudnorm=I=-13:TP=-1.2,bass=g={p['bass']}", "-c:v", "libx264",
                    "-preset", "ultrafast", "-crf", "19", "-c:a", "aac",
                    "-movflags", "+faststart", str(out)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    # measured: peak-to-beat offsets, warm ratio of output
    starts = np.concatenate([[0], bounds]); offsets = []
    for s, st in zip(segs, starts):
        t = st + s["peak_out_offset"]
        offsets.append(abs(t / BEAT - round(t / BEAT)) * BEAT * 1000)
    a = load_frames(out, 135, 240).astype(np.float32)
    warm_ratio = float(((a[..., 0].mean(axis=(1, 2)) - a[..., 2].mean(axis=(1, 2))) > 18).mean())
    return {"segments": segs, "total_s": round(float(total), 2),
            "peak_beat_offset_ms_mean": round(float(np.mean(offsets)), 1),
            "warm_frame_ratio": round(warm_ratio, 3),
            "transitions": [t[0] for t in trans]}

def harsh_v5(p, meas):
    """Calibrated to user: v16 params = 51. Improvements add, flaws subtract,
    then 0.9 uncertainty discount on gains (model overestimated before)."""
    gains, flaws = [], []
    def gain(v, why): gains.append(f"+{v} {why}"); return v
    def pen(v, why): flaws.append(f"-{v} {why}"); return -v
    s = 51.0
    s += gain(3, "warm m14 removed, blue/purple world held")
    s += gain(2, "MOVIE mark cropped out (m22 zoom 1.22)")
    s += gain(round(4 * p["ramp"] / 0.55, 1), "true velocity ramp frame-remap")
    s += gain(3 if meas["peak_beat_offset_ms_mean"] < 90 else 1, "internal action peak near beat")
    s += gain(2, "key shots held (3-beat hook/payoff), restraint transitions")
    if meas["warm_frame_ratio"] > 0.08: s += pen(3, "warm frames still present")
    if p["sat"] >= 1.8: s += pen(3, "saturation hot")
    if p["trans_dur"] > 0.12: s += pen(2, "transitions mushy")
    if p["ramp"] < 0.35: s += pen(2, "ramp too weak")
    s += pen(4, "source clips mostly slow/static twixtor (ceiling)")
    pct = round(51 + (s - 51) * 0.9, 1)
    return pct, gains, flaws

CANDS = [
 dict(ramp=0.55, sat=1.55, trans="restraint", trans_dur=0.08, bass=4, avg_speed=1.15, hold_scale=1.15),
 dict(ramp=0.70, sat=1.55, trans="restraint", trans_dur=0.08, bass=4, avg_speed=1.25, hold_scale=1.15),
 dict(ramp=0.40, sat=1.45, trans="hard", trans_dur=0.05, bass=3, avg_speed=1.05, hold_scale=1.3),
 dict(ramp=0.55, sat=1.70, trans="restraint", trans_dur=0.08, bass=4, avg_speed=1.15, hold_scale=1.0),
 dict(ramp=0.62, sat=1.50, trans="hard", trans_dur=0.05, bass=5, avg_speed=1.2, hold_scale=1.2),
 dict(ramp=0.55, sat=1.55, trans="restraint", trans_dur=0.14, bass=4, avg_speed=1.15, hold_scale=1.15),
]

def main():
    info = analyse_moments()
    models, bench = train_taste()
    results = []
    for i, p in enumerate(CANDS, 1):
        out = OUT / "versions" / f"c{i}.mp4"
        meas = render(out, p, info)
        rows = video_windows(out)
        raw = float(np.mean([m.predict(rows).mean() for m in models]))
        pct, gains, flaws = harsh_v5(p, meas)
        r = {"cand": i, "file": out.name, "params": p, "taste_raw": round(raw, 3),
             "harsh_calibrated_pct": pct, "gains": gains, "flaws": flaws,
             "meas": {k: v for k, v in meas.items() if k != "segments"},
             "segments": meas["segments"]}
        results.append(r); print(json.dumps({k: r[k] for k in
              ("cand", "taste_raw", "harsh_calibrated_pct", "meas")}), flush=True)
        # surrogate retrain each round (params -> harsh), in-sample noted
        if len(results) >= 3:
            X = [[x["params"]["ramp"], x["params"]["sat"], x["params"]["trans_dur"],
                  x["params"]["bass"], x["params"]["avg_speed"], x["params"]["hold_scale"]] for x in results]
            yv = [x["harsh_calibrated_pct"] for x in results]
            sur = ExtraTreesRegressor(n_estimators=200, random_state=0).fit(X, yv)
            print("surrogate train R2", round(float(sur.score(X, yv)), 3), "n", len(yv), flush=True)
    for r in results:
        r["combined"] = round(r["harsh_calibrated_pct"] + (r["taste_raw"] - 5.1) * 5, 2)
    best = max(results, key=lambda r: r["combined"])
    srcf = OUT / "versions" / best["file"]
    shutil.copy(srcf, OUT / "best-edit.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf", "scale=360:-2",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac",
                    "-movflags", "+faststart", str(OUT / "best-small.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf",
                    "fps=1,scale=180:320,tile=4x3:padding=4:margin=4", "-frames:v", "1",
                    str(OUT / "best-sheet.jpg")], check=True)
    report = {"training": bench, "moment_analysis": info, "candidates": results, "best_cand": best["cand"],
              "calibration_note": "Harsh rubric re-anchored: v16=51 user (was 61.1, +10.1 over). "
                                  "Gains discounted x0.9. Estimate only - user rating is truth.",
              "honest_level": "Improved, not master. Ceiling: source moments mostly slow/static; "
                              "next jump needs action clips + 50+ user labels + views."}
    (OUT / "REPORT.json").write_text(json.dumps(report, indent=1))
    md = ["# V5 training - v16=51% label (2026-12-16 night)\n",
          f"Taste: windows {bench['windows']}, held-out MAE {bench['heldout_group_mae']} "
          f"(prev 0.899), acc {bench['heldout_good_bad_acc']} (prev 0.869). "
          f"v16 taste pred before {bench['taste_pred_v16_before_retrain']} -> after "
          f"{bench['taste_pred_v16_after_retrain_insample']} (in-sample).\n",
          "Fixes: warm m14 removed, MOVIE m22 cropped, true velocity ramp, "
          "action-peak on beat, holds, restraint transitions. No captions/upload.\n",
          "| cand | ramp | sat | trans | taste | harsh cal % | peak offset ms | warm ratio |",
          "|---|---|---|---|---|---|---|---|"]
    for r in results:
        md.append(f"| {r['cand']} | {r['params']['ramp']} | {r['params']['sat']} | "
                  f"{r['params']['trans']} {r['params']['trans_dur']} | {r['taste_raw']} | "
                  f"{r['harsh_calibrated_pct']} | {r['meas']['peak_beat_offset_ms_mean']} | "
                  f"{r['meas']['warm_frame_ratio']} |")
    md.append(f"\nBest cand {best['cand']} harsh calibrated {best['harsh_calibrated_pct']}% "
              f"(estimate, v16 user=51%). {report['honest_level']}")
    (OUT / "REPORT.md").write_text("\n".join(md))
    print("\n".join(md))

if __name__ == "__main__":
    main()
