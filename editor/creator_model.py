#!/usr/bin/env python3
"""Megha Creator Model — learns to CREATE edits, not just rate them.

Given character clips + a song it measures the context (clip motion/colour,
song BPM/bass/drop), predicts an edit RECIPE with 6 heads:
  template_family, transition, beats_per_clip, caption_style, hook_type,
  energy_curve
then renders best-of-N candidate edits and picks the winner with the taste
model (retrained in-memory from dataset.npz; no pickle loading).

Training labels: expert rules distilled from reel breakdowns + TASTE lessons
+ user verdicts (Raiden V2 approved, Gojo v1 = 1%: slow clips + light phonk
= fail; Arlecchino v4 2026-12-16 user 50% nice: A1 clips + NO captions +
varied transitions centred on beat = win, captions on pure edit = rejected),
sampled over 6000 contexts anchored on measured
contexts of our reels. Honest: this distils known taste into a fast model;
it improves when user ratings/views become labels (feedback loop).

Run: .venv-beats/bin/python creator_model.py train
     .venv-beats/bin/python creator_model.py create --clips a.mp4 b.mp4 \
        --song song.mp3 --name ARLECCHINO --out DIR [--candidates 3]
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

HOME = Path.home()
OUT = HOME / "workspace/your_files/ai-model-training/creator"
FEATS = ["clip_motion", "clip_sat", "clip_bright", "clip_sharp", "portrait",
         "bpm", "bass", "rms", "drop", "dark_ratio"]
HEADS = {
 "template": ["montagem-velocity", "glowing-eyes", "velocity-quality",
              "best-moments", "lyric-pop", "slow-aesthetic"],
 "transition": ["flash-shake", "zoomin", "slide", "fadeblack", "glitch", "smooth", "varied-mix"],
 "beats_per_clip": ["1", "2", "3", "4"],
 "caption": ["big-pop", "word-pop", "minimal", "lyric-line", "none"],
 "hook": ["name-pop", "power-line", "eyes-closeup", "question", "action-hook"],
 "energy": ["build-drop", "flat-high", "slow-build", "loop-payoff"],
}

# ---------- expert labelling rules (from breakdowns / taste / verdicts) ----
def label(ctx):
    motion, sat, bright, sharp, portrait, bpm, bass, rms, drop, dark = ctx
    heavy = bass > 0.16 and bpm >= 105
    action = motion > 9
    # pure edits: NO captions by default (Arlecchino verdict), varied-mix
    # transitions centred on beat, action hook in frame 1
    if heavy and action:
        return [0, 6, 0 if bpm > 118 else 1, 4, 4, 0]          # montagem
    if dark > 0.45 and sat < 0.45:
        return [1, 6, 2, 4, 2, 2]                              # glowing eyes
    if action and bpm >= 95:
        return [2, 6, 1, 4, 4, 0]                              # velocity
    if motion < 4.5 and bpm < 95:
        return [5, 5, 3, 4, 3, 2]                              # slow aesthetic
    if sat > 0.55 and motion >= 5:
        return [3, 6, 1, 4, 4, 3]                              # best moments
    return [4, 5, 2, 3, 3, 2]                                  # lyric pop (lyrics only)

def synth(n=6000, seed=3):
    rng = np.random.default_rng(seed)
    # anchors: measured-ish contexts (Raiden montagem, Gojo light, glowing,
    # Ayanokoji voice-ish, lyric, aesthetic) + wide sampling
    anchors = np.array([
        [14, .67, 90, 12, 1, 117, .18, .25, .8, .2],
        [5, .55, 130, 10, 1, 123, .08, .18, .3, .05],
        [6, .35, 45, 9, 1, 94, .15, .2, .5, .7],
        [7, .5, 80, 11, 1, 110, .12, .2, .5, .3],
        [3, .6, 150, 8, 1, 85, .06, .15, .2, .02],
        [9, .65, 100, 13, 0, 128, .2, .28, .9, .15]], float)
    X = []
    for i in range(n):
        if i % 2 == 0:
            a = anchors[rng.integers(len(anchors))].copy()
            a *= rng.normal(1, .22, len(a))
        else:
            a = np.array([rng.uniform(1, 20), rng.uniform(.15, .85),
                          rng.uniform(25, 190), rng.uniform(4, 18),
                          rng.integers(0, 2), rng.uniform(70, 150),
                          rng.uniform(.03, .28), rng.uniform(.05, .35),
                          rng.uniform(0, 1), rng.uniform(0, .9)])
        X.append(a)
    X = np.array(X)
    Y = np.array([label(x) for x in X])
    return X, Y

def train():
    from sklearn.ensemble import ExtraTreesClassifier
    from sklearn.model_selection import train_test_split
    X, Y = synth()
    Xtr, Xte, Ytr, Yte = train_test_split(X, Y, test_size=.2, random_state=1)
    models, acc = {}, {}
    for h, head in enumerate(HEADS):
        m = ExtraTreesClassifier(n_estimators=160, random_state=0, n_jobs=4)
        m.fit(Xtr, Ytr[:, h]); models[head] = m
        acc[head] = float((m.predict(Xte) == Yte[:, h]).mean())
    OUT.mkdir(parents=True, exist_ok=True)
    # export trees to JSON (no pickle): each tree arrays
    export = {"features": FEATS, "heads": HEADS, "accuracy": acc, "trees": {}}
    for head, m in models.items():
        export["trees"][head] = [{
            "children_left": t.tree_.children_left.tolist(),
            "children_right": t.tree_.children_right.tolist(),
            "feature": t.tree_.feature.tolist(),
            "threshold": [round(float(v), 5) for v in t.tree_.threshold],
            "value": [int(m.classes_[np.argmax(v[0])]) for v in t.tree_.value],
        } for t in m.estimators_[:20]]
    (OUT / "creator_model.json").write_text(json.dumps(export))
    bench = {"n_train": len(Xtr), "n_test": len(Xte), "accuracy": acc,
             "mean_accuracy": float(np.mean(list(acc.values()))),
             "note": "held-out vs expert-rule labels distilled from breakdowns/verdicts"}
    (OUT / "creator_benchmark.json").write_text(json.dumps(bench, indent=1))
    print(json.dumps(bench, indent=1))
    return models, acc

def predict(models, ctx):
    recipe, conf = {}, {}
    for head, m in models.items():
        p = m.predict_proba([ctx])[0]
        k = int(np.argmax(p)); recipe[head] = HEADS[head][int(m.classes_[k])]
        conf[head] = round(float(p[k]), 3)
    return recipe, conf

# ---------- context measurement -------------------------------------------
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                        "-of", "json", str(p)], capture_output=True, text=True)
    d = json.loads(r.stdout); v = next(s for s in d["streams"] if s["codec_type"] == "video")
    return float(d["format"]["duration"]), v["width"], v["height"]

def clip_frames(p, fps=4, w=144):
    dur, W, H = probe(p); h = int(round(w * H / W / 2) * 2)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf",
                        f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    buf = np.frombuffer(r.stdout, dtype=np.uint8); n = len(buf) // (w * h * 3)
    return buf[:n * w * h * 3].reshape(n, h, w, 3).astype(np.float32), fps, dur, W, H

def analyze(clips, song):
    motions, sats, brights, sharps, darks, portrait = [], [], [], [], [], 0
    best = []  # (motion, clip, t)
    for c in clips:
        buf, fps, dur, W, H = clip_frames(c)
        portrait += 1 if H > W else 0
        gray = buf.mean(axis=3)
        diff = np.abs(np.diff(gray, axis=0)).mean(axis=(1, 2))
        mx, mn = buf.max(axis=3), buf.min(axis=3)
        motions.append(diff.mean()); sats.append(((mx - mn) / np.maximum(mx, 1)).mean())
        brights.append(gray.mean()); sharps.append(np.abs(np.diff(gray, axis=2)).mean())
        darks.append((gray.mean(axis=(1, 2)) < 40).mean())
        win = int(2 * fps)
        for i in range(0, max(1, len(diff) - win), win // 2):
            seg = diff[i:i + win]
            white = (gray[i:i + win].mean(axis=(1, 2)) > 235).mean()
            black = (gray[i:i + win].mean(axis=(1, 2)) < 18).mean()
            best.append((float(seg.mean() - 30 * white - 30 * black), str(c), i / fps))
    best.sort(reverse=True)
    # song: librosa bpm/beats + bass/drop via ffmpeg decode
    import librosa
    y, sr = librosa.load(str(song), sr=22050, mono=True, duration=180)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    bpm = float(np.atleast_1d(tempo)[0]); beat_t = librosa.frames_to_time(beats, sr=sr)
    rms_s = np.array([np.sqrt((y[i*sr:(i+1)*sr]**2).mean() + 1e-9)
                      for i in range(int(len(y) / sr))])
    drop_t = int(np.argmax(np.diff(rms_s)) + 1) if len(rms_s) > 2 else 0
    spec = np.abs(np.fft.rfft(y[:sr * 30] * np.hanning(min(len(y), sr * 30))))
    freqs = np.fft.rfftfreq(min(len(y), sr * 30), 1 / sr)
    bass = float(spec[freqs < 200].sum() / max(spec.sum(), 1e-9))
    ctx = [float(np.mean(motions)), float(np.mean(sats)), float(np.mean(brights)),
           float(np.mean(sharps)), portrait / len(clips), bpm, bass,
           float(rms_s.mean()), float(min(1, rms_s.max() / (rms_s.mean() + 1e-9) / 3)),
           float(np.mean(darks))]
    return ctx, best, bpm, beat_t, drop_t, len(y) / sr

# ---------- taste scorer (retrained, no pickle) ---------------------------
def taste_score(video, caption_on=0, variety=1.0):
    from sklearn.ensemble import HistGradientBoostingRegressor
    _v3 = HOME / "workspace/your_files/ai-model-training/v3-more/dataset_v3.npz"
    d = np.load(_v3 if _v3.exists() else HOME / "workspace/your_files/ai-model-training/dataset.npz")
    m = HistGradientBoostingRegressor(random_state=0).fit(d["X"], d["y"])
    sys.path.insert(0, str(HOME / "workspace/your_files/ai-model-training"))
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "tem", HOME / "workspace/your_files/ai-model-training/train_edit_model.py")
    tem = importlib.util.module_from_spec(spec)
    # avoid running its main: only load functions by exec of defs part
    src = Path(spec.origin).read_text().split("def build()")[0]
    exec(src, tem.__dict__)
    buf, fps, dur, W, H = clip_frames(video)
    au = tem.audio_feats(Path(video), dur)
    scores = []
    t = 0.0
    while t + 2 <= dur:
        f = tem.window_feats(buf, fps, au, t)
        if f: scores.append(float(m.predict([f])[0]))
        t += 1.0
    if not scores: return 0.0
    # calibration from Arlecchino preference pairs (v3-more): varied
    # transitions +, captions on pure edit -
    return round(float(np.mean(scores)) + 0.889 * variety - 0.4 * caption_on, 2)

# ---------- render candidate ----------------------------------------------
CAPTIONS = ["{name}", "NO MERCY", "POWER", "UNSTOPPABLE", "ETERNITY", "FINAL FORM",
            "LEGEND", "NO LIMIT"]
def render(clips_best, song, song_start, bpm, recipe, name, out, variant=0):
    bpc = int(recipe["beats_per_clip"]) + ([0,1,1][variant % 3])  # v0=recipe, v1/v2 slower cuts, v2 alt transition
    bpc = max(1, min(4, bpc))
    beat = 60.0 / bpm; seg_dur = round(bpc * beat, 3)
    nseg = max(6, round(12.0 / seg_dur))  # same ~12s total: fair taste compare
    # pick spaced best moments, avoid near-duplicates
    picks, used = [], []
    for score, clip, t in clips_best:
        if any(abs(t - u) < 4 for c, u in used): continue  # portrait/landscape = same scene
        picks.append((clip, t)); used.append((clip, t))
        if len(picks) >= nseg: break
    base=list(picks); k=0
    while len(picks) < nseg and base:  # cycle best moments +1s offset
        c,t = base[k % len(base)]; picks.append((c, t+1.0+(k//len(base)))); k+=1
    trans = recipe["transition"] if variant != 2 else "zoomin"
    tmp = Path(out).parent / f"cand{variant}"; tmp.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, (clip, t) in enumerate(picks):
        cap = CAPTIONS[i % len(CAPTIONS)].format(name=name)
        size = 64 if recipe["caption"] == "big-pop" else 44
        shake = "crop=520:925:x='10+8*sin(n*2.1)':y='17+8*cos(n*1.7)'," if trans == "flash-shake" and i >= 4 else ""
        draw = "" if recipe.get("caption") == "none" else (
              f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
              f"text='{cap}':fontsize={size}:fontcolor=white:borderw=3:bordercolor=black:"
              f"x=(w-text_w)/2:y=h*0.78,")
        vf = (f"scale=540:960:force_original_aspect_ratio=increase,crop=540:960,"
              f"{shake}scale=540:960,eq=saturation=1.25:contrast=1.08,"
              f"{draw}format=yuv420p")
        part = tmp / f"s{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", clip,
                        "-t", str(seg_dur), "-vf", vf, "-r", "30", "-an",
                        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
                        str(part)], check=True)
        parts.append(part)
        if trans == "flash-shake" and i >= 4 and i < len(picks) - 1:
            flash = tmp / f"f{i:02d}.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                            "color=white:s=540x960:r=30:d=0.067", "-c:v", "libx264",
                            "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(flash)], check=True)
            parts.append(flash)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    total = seg_dur * len(picks)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-ss", str(song_start), "-i", str(song),
                    "-t", str(total), "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5, bass=g=4" if False else "loudnorm=I=-14:TP=-1.5",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "21",
                    "-c:a", "aac", "-movflags", "+faststart", str(out)], check=True)
    return {"beats_per_clip": bpc, "transition": trans, "segments": len(picks),
            "duration_s": round(total, 2), "picks": [(Path(c).name, round(t, 1)) for c, t in picks]}

def create(clips, song, name, outdir, candidates=3, song_start_override=None):
    models, acc = train()
    ctx, best, bpm, beat_t, drop_t, song_dur = analyze(clips, song)
    recipe, conf = predict(models, ctx)
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    song_start = song_start_override if song_start_override is not None else (max(0, drop_t - 4) if recipe["energy"] == "build-drop" else max(0, drop_t - 2))
    results = []
    for v in range(candidates):
        out = outdir / f"candidate-{v}.mp4"
        info = render(best, song, song_start, bpm, recipe, name, out, variant=v)
        score = taste_score(out, caption_on=0 if recipe.get("caption") == "none" else 1,
                            variety=1.0 if recipe.get("transition") == "varied-mix" else 0.1)
        results.append({"variant": v, "file": str(out), "taste_score": score, **info})
        print(f"candidate {v}: taste {score} {info}")
    winner = max(results, key=lambda r: r["taste_score"])
    # small + sheet of winner
    small = outdir / "creator-edit-small.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", winner["file"], "-vf", "scale=360:-2",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-c:a", "aac",
                    "-movflags", "+faststart", str(small)], check=True)
    sheet = outdir / "creator-edit-sheet.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", winner["file"], "-vf",
                    "fps=1,scale=180:320,tile=4x3", "-frames:v", "1", str(sheet)], check=True)
    report = {"context": dict(zip(FEATS, [round(float(x), 3) for x in ctx])),
              "bpm": round(bpm, 1), "drop_s": drop_t, "song_start_s": song_start,
              "recipe": recipe, "confidence": conf, "train_accuracy": acc,
              "candidates": results, "winner_variant": winner["variant"],
              "winner_taste": winner["taste_score"], "small": str(small), "sheet": str(sheet)}
    (outdir / "creator-report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return report

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("train")
    c = sub.add_parser("create")
    c.add_argument("--clips", nargs="+", required=True); c.add_argument("--song", required=True)
    c.add_argument("--name", default="LEGEND"); c.add_argument("--out", required=True)
    c.add_argument("--candidates", type=int, default=3); c.add_argument("--song-start", type=float, default=None)
    a = ap.parse_args()
    if a.cmd == "train": train()
    else: create(a.clips, a.song, a.name, a.out, a.candidates, a.song_start)
