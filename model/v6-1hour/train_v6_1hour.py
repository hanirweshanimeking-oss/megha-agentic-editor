#!/usr/bin/env python3
"""V6 1-hour continuous training loop.
Reuses V5 renderer (velocity ramps, action-peak-on-beat, no captions,
A1 Arlecchino moments, warm/MOVIE fixes). Each iteration: propose params
(random -> surrogate-guided local search), render reel, harsh-rate
(calibrated: v16 user=51%), taste-score, retrain surrogate, checkpoint.
Retrains taste model at start; creator recipe rules updated at end from
best params. No upload.
Run: .venv-beats/bin/python train_v6_1hour.py [minutes]
"""
import importlib.util, json, random, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor

MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 55.0
HOME = Path.home(); YF = HOME / "workspace/your_files"
OUT = YF / "ai-model-training/v6-1hour"; (OUT / "versions").mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location(
    "v5", YF / "ai-model-training/v5-51label/train_v5.py")
v5 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v5)
v5.OUT = OUT  # render/train_taste write here

rng = random.Random(20261216)
KEYS = ["ramp", "sat", "trans_dur", "bass", "avg_speed", "hold_scale"]
BOUNDS = {"ramp": (0.3, 0.85), "sat": (1.35, 1.8), "trans_dur": (0.04, 0.14),
          "bass": (2.0, 6.0), "avg_speed": (0.95, 1.45), "hold_scale": (0.9, 1.4)}
SEED = dict(ramp=0.70, sat=1.55, trans="restraint", trans_dur=0.08,
            bass=4, avg_speed=1.25, hold_scale=1.15)  # v5 best

def clamp(p):
    for k, (lo, hi) in BOUNDS.items():
        p[k] = round(float(np.clip(p[k], lo, hi)), 3)
    p["bass"] = round(p["bass"], 1)
    p["trans"] = "hard" if p["trans_dur"] <= 0.055 else "restraint"
    return p

def propose(results, it):
    if it == 1:
        return dict(SEED)
    if it <= 6 or rng.random() < 0.3:  # explore
        return clamp({k: rng.uniform(*BOUNDS[k]) for k in KEYS} | {"trans": "restraint"})
    # exploit: surrogate over grid + mutate best
    X = [[r["params"][k] for k in KEYS] for r in results]
    y = [r["combined"] for r in results]
    sur = ExtraTreesRegressor(n_estimators=300, random_state=it).fit(X, y)
    grid = [{k: rng.uniform(*BOUNDS[k]) for k in KEYS} for _ in range(4000)]
    best = max(results, key=lambda r: r["combined"])["params"]
    for _ in range(2000):
        grid.append({k: best[k] + rng.gauss(0, (BOUNDS[k][1]-BOUNDS[k][0])*0.08) for k in KEYS})
    G = np.array([[g[k] for k in KEYS] for g in grid])
    # UCB-ish: surrogate mean + exploration bonus via tree variance
    preds = np.array([t.predict(G) for t in sur.estimators_[:60]])
    score = preds.mean(0) + 0.7 * preds.std(0)
    return clamp(dict(grid[int(np.argmax(score))]) | {"trans": "restraint"})

def main():
    t0 = time.time(); deadline = t0 + MINUTES * 60
    info = v5.analyse_moments()
    models, bench = v5.train_taste()
    print("taste retrained", bench, flush=True)
    results = []
    prog = OUT / "progress.jsonl"; prog.write_text("")
    it = 0
    while time.time() < deadline:
        it += 1
        p = propose(results, it)
        out = OUT / "versions" / f"i{it:03d}.mp4"
        try:
            meas = v5.render(out, p, info)
        except Exception as e:
            print(it, "render fail", e, flush=True); continue
        rows = v5.video_windows(out)
        raw = float(np.mean([m.predict(rows).mean() for m in models]))
        pct, gains, flaws = v5.harsh_v5(p, meas)
        # extra harsh penalties v6: peak offset, warm, motion proxy via taste windows
        extra = 0.0
        if meas["peak_beat_offset_ms_mean"] > 140: extra -= 2
        if meas["warm_frame_ratio"] > 0.04: extra -= 2
        combined = round(pct + extra + (raw - 5.1) * 5, 2)
        r = {"iter": it, "file": out.name, "params": p, "taste_raw": round(raw, 3),
             "harsh_calibrated_pct": pct, "combined": combined,
             "meas": {k: v for k, v in meas.items() if k != "segments"},
             "elapsed_min": round((time.time()-t0)/60, 1)}
        results.append(r)
        with prog.open("a") as fh: fh.write(json.dumps(r) + "\n")
        best = max(results, key=lambda x: x["combined"])
        print(f"iter {it} combined {combined} harsh {pct} taste {raw:.3f} "
              f"peak_ms {meas['peak_beat_offset_ms_mean']} warm {meas['warm_frame_ratio']} "
              f"best i{best['iter']:03d}={best['combined']} elapsed {r['elapsed_min']}m", flush=True)
        # keep disk sane: delete non-top5 renders older than current
        ranked = sorted(results, key=lambda x: -x["combined"])[:5]
        keep = {x["file"] for x in ranked}
        for x in results:
            f = OUT / "versions" / x["file"]
            if x["file"] not in keep and f.exists():
                f.unlink()
        # checkpoint best-so-far every iter
        bf = OUT / "versions" / best["file"]
        if bf.exists():
            shutil.copy(bf, OUT / "best-edit.mp4")
        (OUT / "checkpoint.json").write_text(json.dumps(
            {"iters": it, "best": best, "elapsed_min": r["elapsed_min"]}, indent=1))
    # final artefacts
    best = max(results, key=lambda x: x["combined"])
    srcf = OUT / "best-edit.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf", "scale=360:-2",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac",
                    "-movflags", "+faststart", str(OUT / "best-small.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf",
                    "fps=1,scale=180:320,tile=4x3:padding=4:margin=4", "-frames:v", "1",
                    str(OUT / "best-sheet.jpg")], check=True)
    # creator recipe update from best params
    recipe = {"caption": "none", "template": "montagem-velocity", "hook": "action-hook",
              "energy": "build-drop", "transition": best["params"]["trans"],
              "trans_dur": best["params"]["trans_dur"], "ramp": best["params"]["ramp"],
              "sat": best["params"]["sat"], "bass": best["params"]["bass"],
              "avg_speed": best["params"]["avg_speed"], "hold_scale": best["params"]["hold_scale"],
              "source": f"v6 1hour loop best iter {best['iter']}"}
    (OUT / "creator_recipe_v6.json").write_text(json.dumps(recipe, indent=1))
    report = {"minutes": MINUTES, "iterations": len(results), "taste_bench": bench,
              "best": best, "top5": sorted(results, key=lambda x: -x["combined"])[:5],
              "all": results, "creator_recipe": recipe,
              "honest": "Harsh calibrated to user v16=51%, v5 best est 59.2%. "
                        "Same A1 clips/song ceiling; estimate only, user rating is truth. Not master yet."}
    (OUT / "REPORT.json").write_text(json.dumps(report, indent=1))
    md = ["# V6 1-hour training loop\n",
          f"Iterations: {len(results)} in ~{MINUTES:.0f} min. Taste MAE {bench['heldout_group_mae']}, "
          f"acc {bench['heldout_good_bad_acc']}.\n",
          f"Best iter {best['iter']}: combined {best['combined']}, harsh calibrated "
          f"{best['harsh_calibrated_pct']}% (user anchor v16=51%, v5 best est 59.2%), "
          f"taste {best['taste_raw']}, peak offset {best['meas']['peak_beat_offset_ms_mean']}ms, "
          f"warm {best['meas']['warm_frame_ratio']}.\n",
          f"Best params: `{json.dumps(best['params'])}`\n",
          "| iter | combined | harsh% | taste | peak ms | warm |",
          "|---|---|---|---|---|---|"]
    for r in sorted(results, key=lambda x: -x["combined"])[:10]:
        md.append(f"| {r['iter']} | {r['combined']} | {r['harsh_calibrated_pct']} | "
                  f"{r['taste_raw']} | {r['meas']['peak_beat_offset_ms_mean']} | "
                  f"{r['meas']['warm_frame_ratio']} |")
    md.append("\n" + report["honest"] + " No captions, no upload.")
    (OUT / "REPORT.md").write_text("\n".join(md))
    print("\n".join(md), flush=True)

if __name__ == "__main__":
    main()
