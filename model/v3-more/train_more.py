#!/usr/bin/env python3
"""Train editing model MORE (2026-12-16 night, user: 'Train it more').

New labels:
- Arlecchino v4 (A1 clips, NO captions, 14 varied transitions centred on
  beat): USER 50% nice -> 5.0/10, weight 3 (real user label)
- Arlecchino v3 (same, shake only, no captions): user asked transitions
  change -> derived 4.2, weight 1.5 (preference, not a user %)
- Arlecchino v2-100 best (same clips, big captions): user 'captions why
  are they there' -> derived 3.8, weight 1.5
- Raiden V2 approved 7.5, Gojo v1 user 1% -> 1.0 (already in base data)

Taste: HistGB+ExtraTrees ensemble on base 510 windows + new windows.
Calibration layer fitted on preference pairs: caption_on penalty,
transition-variety bonus (features the 17 window feats cannot see).
Creator: retrain creator_model.py (no-caption pure edit, varied-mix).
Loop: render candidates from Arlecchino moments, score, retrain
params->score surrogate, render round-2 from surrogate's best region.
No upload. Run: .venv-beats/bin/python train_more.py
"""
import json, pickle, subprocess, sys, itertools, shutil
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, r2_score

HOME = Path.home(); YF = HOME / "workspace/your_files"
OUT = YF / "ai-model-training/v3-more"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HOME / "workspace/tools/megha-editor"))

# reuse feature extraction from train_edit_model.py (defs only)
src = (YF / "ai-model-training/train_edit_model.py").read_text().split("def build()")[0]
g = {}; exec(src, g)
probe, frames, audio_feats, window_feats = g["probe"], g["frames"], g["audio_feats"], g["window_feats"]

NEW = [  # rel path, label, weight, note, caption_on, trans_variety
 ("ai-model-training/creator/v4-transitions/best-edit.mp4", 5.0, 3.0, "USER 50% nice, A1 clips, no captions, varied transitions", 0, 1.0),
 ("ai-model-training/creator/v3-nocaption/best-edit.mp4", 4.2, 1.5, "derived: user asked transitions change", 0, 0.1),
 ("ai-model-training/creator/v2-100/best-edit.mp4", 3.8, 1.5, "derived: user rejected captions, clips A1", 1, 0.1),
]
KEY = {  # for old-vs-new ranking check: rel, true label, caption_on, variety
 "raiden_v2_approved": ("master-system-video/v2/raiden-v2-small.mp4", 7.5, 1, 0.5),
 "gojo_v1_user1pct": ("master-system-video/gojo-master-small.mp4", 1.0, 1, 0.2),
 "arlecchino_v4_user50pct": (NEW[0][0], 5.0, 0, 1.0),
 "arlecchino_v3_shake": (NEW[1][0], 4.2, 0, 0.1),
 "arlecchino_v2_captions": (NEW[2][0], 3.8, 1, 0.1),
}

def video_windows(rel):
    p = YF / rel; dur, _, _ = probe(p)
    buf, fps = frames(p, dur); au = audio_feats(p, dur)
    rows, t = [], 0.0
    while t + 2 <= dur:
        f = window_feats(buf, fps, au, t)
        if f: rows.append(f)
        t += 1.0
    return np.array(rows)

def make_model():
    return [HistGradientBoostingRegressor(random_state=0, max_iter=300, learning_rate=0.06),
            ExtraTreesRegressor(n_estimators=300, random_state=0, n_jobs=4)]

def fit_pred(models, Xtr, ytr, wtr, Xte):
    ps = []
    for m in models:
        m.fit(Xtr, ytr, sample_weight=wtr); ps.append(m.predict(Xte))
    return np.mean(ps, axis=0)

# ---- calibration: score += a*variety + b*caption_on, fitted on pairs ----
# pairs (delta_label, delta_variety, delta_caption): v3->v4, v2->v3
A = np.array([[0.9, 0.0], [0.0, -1.0]]); bvec = np.array([0.8, 0.4])
cal, *_ = np.linalg.lstsq(A, bvec, rcond=None)
CAL = {"variety_bonus": round(float(cal[0]), 3), "caption_penalty": round(float(cal[1]), 3)}
def calibrate(score, caption_on, variety):
    return score + CAL["variety_bonus"] * variety + CAL["caption_penalty"] * caption_on

def main():
    d = np.load(YF / "ai-model-training/dataset.npz")
    X0, y0, grp0 = d["X"], d["y"], d["groups"]
    w0 = np.ones(len(y0))
    Xn, yn, gn, wn = [], [], [], []
    for rel, lab, w, note, cap, var in NEW:
        rows = video_windows(rel)
        Xn.append(rows); yn += [lab] * len(rows); gn += [rel] * len(rows); wn += [w] * len(rows)
        print(rel, lab, len(rows), "windows")
    X = np.vstack([X0] + Xn); y = np.concatenate([y0, yn])
    groups = np.concatenate([grp0, gn]); w = np.concatenate([w0, wn])
    np.savez(OUT / "dataset_v3.npz", X=X, y=y, groups=groups, w=w)
    print("dataset v3", X.shape, "base", X0.shape)

    # held-out by group, old data only vs new data (same protocol)
    def heldout(Xa, ya, ga, wa):
        maes, accs = [], []
        for seed in range(5):
            tr, te = next(GroupShuffleSplit(1, test_size=0.25, random_state=seed).split(Xa, ya, ga))
            p = fit_pred(make_model(), Xa[tr], ya[tr], wa[tr], Xa[te])
            maes.append(mean_absolute_error(ya[te], p))
            accs.append(((p >= 5) == (ya[te] >= 5)).mean())
        return round(float(np.mean(maes)), 3), round(float(np.mean(accs)), 3)
    old_mae, old_acc = heldout(X0, y0, grp0, w0)
    new_mae, new_acc = heldout(X, y, groups, w)
    print("heldout old", old_mae, old_acc, "new", new_mae, new_acc)

    # old model vs new model on key videos (new = in-sample for Arlecchino, noted)
    old_models = make_model(); fit_pred(old_models, X0, y0, w0, X0[:1])
    new_models = make_model(); fit_pred(new_models, X, y, w, X[:1])
    ranking = {}
    for name, (rel, lab, cap, var) in KEY.items():
        rows = video_windows(rel)
        o = float(np.mean([m.predict(rows).mean() for m in old_models]))
        n = float(np.mean([m.predict(rows).mean() for m in new_models]))
        ranking[name] = {"true_label": lab, "old_model": round(o, 2),
                         "new_model_raw": round(n, 2),
                         "new_model_calibrated": round(calibrate(n, cap, var), 2)}
        print(name, ranking[name])
    # leave-one-video-out for the 3 user-labelled keys (honest generalisation)
    lovo = {}
    for name in ["raiden_v2_approved", "gojo_v1_user1pct", "arlecchino_v4_user50pct"]:
        rel, lab, cap, var = KEY[name]
        mask = np.array([not str(gr).startswith(rel.split("/")[0] + "/" + rel.split("/")[1])
                         if name == "arlecchino_v4_user50pct" else rel not in str(gr) for gr in groups])
        # for arlecchino also drop v2/v3 derived (same clips) -> true LOVO
        if name == "arlecchino_v4_user50pct":
            mask = np.array(["ai-model-training/creator" not in str(gr) for gr in groups])
        rows = video_windows(rel)
        p = fit_pred(make_model(), X[mask], y[mask], w[mask], rows)
        lovo[name] = {"true_label": lab, "lovo_pred_raw": round(float(p.mean()), 2),
                      "lovo_pred_calibrated": round(calibrate(float(p.mean()), cap, var), 2)}
        print("LOVO", name, lovo[name])

    with open(OUT / "edit_taste_model_v3.pkl", "wb") as f:
        pickle.dump({"models": new_models, "calibration": CAL, "features": g["FEATS"]}, f)

    # ---- creator retrain (updated rules in creator_model.py) ----
    import creator_model as cm
    cmodels, cacc = cm.train()
    ctx_arlec = [14, .67, 90, 12, 1, 129.2, .18, .25, .8, .2]  # Arlecchino montagem ctx
    recipe, conf = cm.predict(cmodels, ctx_arlec)
    print("creator recipe for Arlecchino ctx:", recipe, conf)

    # ---- candidate loop ----
    cand = run_loop(new_models)
    bench = {
      "labels_new": [{"file": r, "label": l, "weight": wt, "note": n} for r, l, wt, n, c, v in NEW],
      "dataset_windows_base": int(len(y0)), "dataset_windows_v3": int(len(y)),
      "heldout_group_split_5seeds": {"old_mae": old_mae, "old_good_bad_acc": old_acc,
                                     "new_mae": new_mae, "new_good_bad_acc": new_acc},
      "previous_benchmarks": {"v1_mae": 1.009, "v1_acc": 0.831, "v2_100x_mean_mae": 1.423, "v2_100x_mean_acc": 0.806},
      "calibration": CAL,
      "key_ranking_old_vs_new": ranking,
      "leave_one_video_out": lovo,
      "creator_accuracy": cacc, "creator_mean_accuracy": round(float(np.mean(list(cacc.values()))), 4),
      "creator_recipe_arlecchino_ctx": recipe, "creator_confidence": conf,
      "candidate_loop": cand,
      "note": "Arlecchino v4 label is real user 50%; v3/v2 labels derived from preference. "
              "New-model scores on Arlecchino are in-sample; LOVO is the honest generalisation check."}
    (OUT / "benchmark_v3.json").write_text(json.dumps(bench, indent=1))
    print(json.dumps({k: bench[k] for k in ["heldout_group_split_5seeds", "calibration",
          "key_ranking_old_vs_new", "leave_one_video_out"]}, indent=1))
    return bench

# ---------- candidate rendering (Arlecchino moments, v4 method) ----------
MOM = YF / "ai-model-training/creator/v2-100/moments"
ORDER = [24, 14, 26, 20, 28, 34, 30, 22, 36, 38]
VARIED = [("smoothleft", .24), ("slideleft", .18), ("fadewhite", .12), ("slideup", .18),
          ("pixelize", .18), ("slideright", .18), ("circleopen", .20), ("hblur", .18),
          ("slidedown", .18), ("radial", .20), ("squeezeh", .18), ("smoothright", .24),
          ("diagtr", .18), ("fadewhite", .12), ("zoomin", .18), ("diagbl", .18),
          ("fadeblack", .12), ("hlslice", .18), ("vuslice", .18), ("wipeleft", .18)]
def render_cand(out, beats, sat, trans_kind, captions, speed=1.3, bass=3):
    bpm = 129.2; seg = round(beats * 60 / bpm, 3); n = max(8, round(10.46 / seg))
    song = next((HOME / "workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
    if trans_kind == "varied": trans = [VARIED[i % len(VARIED)] for i in range(n - 1)]; var = 1.0
    elif trans_kind == "slide": trans = [("slideleft", .18)] * (n - 1); var = 0.1
    else: trans = [("fadewhite", .12)] * (n - 1); var = 0.1
    tmp = OUT / "candidates" / (out.stem + "_tmp"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    parts = []
    for i in range(n):
        t = ORDER[i % len(ORDER)] if i < n - 1 else ORDER[0]
        tin = trans[i - 1][1] if i > 0 else 0; tout = trans[i][1] if i < n - 1 else 0
        dur = seg + (tin + tout) / 2
        cap = (",drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
               "text='ARLECCHINO':fontsize=64:fontcolor=white:borderw=3:bordercolor=black:"
               "x=(w-text_w)/2:y=h*0.78") if captions else ""
        vf = (f"setpts=PTS/{speed},fps=30,trim=duration={dur:.3f},setpts=PTS-STARTPTS,"
              f"eq=saturation={sat}:contrast=1.12,hue=h=-8,unsharp=5:5:0.6,vignette=PI/5{cap},format=yuv420p")
        part = tmp / f"s{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(MOM / f"m{t}.mp4"), "-vf", vf,
                        "-r", "30", "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
                        str(part)], check=True)
        parts.append(part)
    inputs = []
    for p in parts: inputs += ["-i", str(p)]
    inputs += ["-ss", "54.3", "-i", str(song)]
    fc, prev = "", "0:v"
    for k, (kind, td) in enumerate(trans, start=1):
        fc += f"[{prev}][{k}:v]xfade=transition={kind}:duration={td}:offset={k*seg-td/2:.3f}[x{k}];"
        prev = f"x{k}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc.rstrip(";"),
                    "-map", f"[{prev}]", "-map", f"{n}:a", "-t", f"{seg*n:.3f}",
                    "-af", f"loudnorm=I=-13:TP=-1.2,bass=g={bass}", "-c:v", "libx264",
                    "-preset", "ultrafast", "-crf", "20", "-c:a", "aac",
                    "-movflags", "+faststart", str(out)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return var

def score_video(models, path, caption_on, variety):
    rel = str(Path(path).relative_to(YF))
    rows = video_windows(rel)
    raw = float(np.mean([m.predict(rows).mean() for m in models]))
    return round(raw, 3), round(calibrate(raw, caption_on, variety), 3)

def run_loop(models):
    grid = [  # round 1: explore around v4 winner + controls
      dict(beats=1.5, sat=1.7, trans="varied", captions=0),   # v4 replica params
      dict(beats=1.0, sat=1.7, trans="varied", captions=0),
      dict(beats=2.0, sat=1.7, trans="varied", captions=0),
      dict(beats=1.5, sat=1.4, trans="varied", captions=0),
      dict(beats=1.5, sat=2.0, trans="varied", captions=0),
      dict(beats=1.5, sat=1.7, trans="slide", captions=0),
      dict(beats=1.5, sat=1.7, trans="flash", captions=0),
      dict(beats=1.5, sat=1.7, trans="varied", captions=1),   # caption control
      dict(beats=1.0, sat=1.4, trans="varied", captions=0),
      dict(beats=2.0, sat=1.4, trans="varied", captions=0),
    ]
    results = []
    for rnd, params_list in [(1, grid)]:
        for i, p in enumerate(params_list):
            out = OUT / "candidates" / f"r{rnd}-{i}.mp4"
            var = render_cand(out, p["beats"], p["sat"], p["trans"], p["captions"])
            raw, cal_s = score_video(models, out, p["captions"], var)
            results.append({"round": rnd, "file": out.name, **p, "variety": var,
                            "raw": raw, "calibrated": cal_s})
            print("cand", results[-1])
    # surrogate params->calibrated score, propose round 2
    def feats(p): return [p["beats"], p["sat"], 1 if p["trans"] == "varied" else 0, p["captions"]]
    Xs = np.array([feats(r) for r in results]); ys = np.array([r["calibrated"] for r in results])
    sur = ExtraTreesRegressor(n_estimators=200, random_state=0).fit(Xs, ys)
    pool = [dict(beats=b, sat=s, trans=t, captions=0)
            for b in (1.0, 1.25, 1.5, 1.75, 2.0) for s in (1.3, 1.5, 1.7, 1.9) for t in ("varied", "slide")]
    pool.sort(key=lambda p: -sur.predict([feats(p)])[0])
    seen = {(r["beats"], r["sat"], r["trans"], r["captions"]) for r in results}
    r2 = [p for p in pool if (p["beats"], p["sat"], p["trans"], p["captions"]) not in seen][:4]
    for i, p in enumerate(r2):
        out = OUT / "candidates" / f"r2-{i}.mp4"
        var = render_cand(out, p["beats"], p["sat"], p["trans"], p["captions"])
        raw, cal_s = score_video(models, out, p["captions"], var)
        results.append({"round": 2, "file": out.name, **p, "variety": var, "raw": raw, "calibrated": cal_s})
        print("cand", results[-1])
    best = max(results, key=lambda r: r["calibrated"])
    # small + sheet of best
    srcf = OUT / "candidates" / best["file"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf", "scale=360:-2",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac",
                    "-movflags", "+faststart", str(OUT / "best-candidate-small.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf",
                    "fps=1,scale=180:320,tile=4x3", "-frames:v", "1",
                    str(OUT / "best-candidate-sheet.jpg")], check=True)
    (OUT / "loop-history.json").write_text(json.dumps(results, indent=1))
    return {"candidates": len(results),
            "round1_best": max((r for r in results if r["round"] == 1), key=lambda r: r["calibrated"]),
            "best": best, "all": results}

if __name__ == "__main__":
    main()
