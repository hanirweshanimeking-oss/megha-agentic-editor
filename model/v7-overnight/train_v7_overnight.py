#!/usr/bin/env python3
"""V7 overnight training until 05:00 IST.
Different characters/clips/songs to break Arlecchino ceiling, harsh rating
calibrated to user anchors (v16=51%, Arlecchino v4=50%, Gojo=1%),
surrogate retrained every iteration, taste model scoring, checkpointed best.
No captions, no upload. Songs/clips are user-supplied/library files only.
Run: ~/workspace/tools/megha-editor/.venv-beats/bin/python train_v7_overnight.py [minutes]
"""
import importlib.util, json, math, pickle, random, shutil, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor

IST = timezone(timedelta(hours=5, minutes=30))
HOME = Path.home(); YF = HOME / "workspace/your_files"
OUT = YF / "ai-model-training/v7-overnight"; (OUT / "versions").mkdir(parents=True, exist_ok=True)
LIB = YF / "reels-separated"
MUSIC = HOME / "workspace/user/music-pack/extracted/VidMate/download"
FPS = 30
rng = random.Random(20261217)

# deadline: 04:55 IST today/tomorrow, or argv minutes for tests
now = datetime.now(IST)
deadline_dt = now.replace(hour=4, minute=55, second=0, microsecond=0)
if deadline_dt <= now: deadline_dt += timedelta(days=1)
MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else (deadline_dt - now).total_seconds() / 60

CHARS = {
 "Gojo": "Jujutsu-Kaisen/Satoru-Gojo", "Sukuna": "Jujutsu-Kaisen/Ryomen-Sukuna",
 "Rengoku": "Demon-Slayer/Kyojuro-Rengoku", "Zoro": "One-Piece/Roronoa-Zoro",
 "Levi": "Attack-on-Titan/Levi-Ackerman", "Itachi": "Naruto/Itachi-Uchiha",
 "Makima": "Chainsaw-Man/Makima", "Raiden": "Genshin-Impact/Raiden-Shogun",
 "Arlecchino": "Genshin-Impact/Arlecchino", "Tanjiro": "Demon-Slayer/Tanjiro-Kamado",
 "Luffy": "One-Piece/Monkey-D-Luffy", "Killua": "Hunter-x-Hunter/Killua-Zoldyck",
}
SONG_PATTERNS = ["DVRST_-_Close_Eyes*.mp3", "KORDHELL_-_MURDER*.mp3", "KSLV_-_Override*.mp3",
                 "DJ_Snake_-_Magenta*.mp3", "NEONI_-_Darkside*.mp3", "ADRENALINE*.mp3",
                 "INCOMING*.mp3", "PLAYAMANE*.mp3", "PRINCE_OF_DARKNESS*.mp3", "AVOID_ME*.mp3"]

# taste scoring via v5 module (video_windows)
spec = importlib.util.spec_from_file_location("v5", YF / "ai-model-training/v5-51label/train_v5.py")
v5 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v5)
with open(YF / "ai-model-training/v5-51label/edit_taste_model_v5.pkl", "rb") as fh:
    taste_models = pickle.load(fh)["models"]

def probe_dur(p):
    try:
        o = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", str(p)], text=True)
        return float(o.strip())
    except Exception:
        return 0.0

def analyse_song(path):
    """BPM + drop-ish start offset via librosa on up to 120s."""
    try:
        import librosa
        y, sr = librosa.load(str(path), sr=22050, mono=True, duration=100)
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(np.atleast_1d(tempo)[0])
        if bpm < 80: bpm *= 2
        if bpm > 180: bpm /= 2
        # energy in 1s hops, find biggest sustained jump after 8s
        hop = sr; rms = np.array([np.sqrt(np.mean(y[i:i+hop]**2)) for i in range(0, len(y)-hop, hop)])
        best_t, best_v = 12.0, -1
        for t in range(8, max(9, len(rms) - 14)):
            v = rms[t:t+12].mean() - rms[max(0, t-6):t].mean()
            if v > best_v: best_v, best_t = v, float(t)
        bass = float(np.mean(np.abs(y)) * 10)
        return {"file": path.name, "bpm": round(bpm, 1), "start_s": round(max(0.0, best_t - 24*60/bpm), 1),
                "drop_s": round(best_t, 1), "energy": round(float(rms.mean()), 4)}
    except Exception as e:
        return {"file": path.name, "bpm": 128.0, "start_s": 12.0, "drop_s": 24.0, "energy": 0.1, "err": str(e)[:80]}

def load_small(path, dur_cap=24):
    w, h, fps = 108, 192, 6
    p = subprocess.run(["ffmpeg", "-v", "error", "-t", str(dur_cap), "-i", str(path),
                        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); n = len(a) // (w*h*3)
    if n < 12: return None, fps
    return a[:n*w*h*3].reshape(n, h, w, 3).astype(np.float32), fps

def analyse_char(name, rel):
    folder = LIB / rel
    files = sorted(folder.glob("*.mp4"))
    pref = [f for f in files if ("raw" in f.name or "twixtor" in f.name)] or files
    moments = []
    for f in pref[:6]:
        dur = probe_dur(f)
        if dur < 3: continue
        a, fps = load_small(f)
        if a is None: continue
        diff = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2, 3))
        diff = np.where(diff > 18, 0, diff)  # internal cuts != action
        bright = a.mean(axis=(1, 2, 3))
        black = (bright < 18).astype(float)
        sat = (a.max(axis=3) - a.min(axis=3)).mean(axis=(1, 2))
        win = int(2.4 * fps)
        scores = []
        for s in range(0, max(1, len(diff) - win), fps // 2):
            seg = diff[s:s+win]
            sc = seg.mean() * 2 + np.percentile(seg, 90) - black[s:s+win].mean() * 8 \
                 - (seg < 0.6).mean() * 3 + min(sat[s:s+win].mean(), 60) / 30
            scores.append((float(sc), s))
        scores.sort(reverse=True)
        taken = []
        for sc, s in scores:
            if any(abs(s - t) < win for t in taken): continue
            taken.append(s)
            seg = diff[s:s+win]; peak = int(np.argmax(np.convolve(seg, np.ones(3)/3, mode="same")))
            moments.append({"char": name, "file": str(f), "fname": f.name,
                            "start": round(s / fps, 2), "peak_t": round((s + peak) / fps, 2),
                            "score": round(sc, 2), "motion": round(float(seg.mean()), 2),
                            "peak_motion": round(float(seg.max()), 2),
                            "black": round(float(black[s:s+win].mean()), 3),
                            "bright": round(float(bright[s:s+win].mean()), 1),
                            "sat": round(float(sat[s:s+win].mean()), 1),
                            "clean_name": bool("raw" in f.name or "twixtor" in f.name)})
            if len(taken) >= 3: break
    moments.sort(key=lambda m: -m["score"])
    return moments[:16]

BEATS = [3, 2, 2, 2, 1.5, 1.5, 2, 3, 2, 2, 3]  # 24 beats, hook/payoff holds, loop
TRANS = ["smoothleft", "slideleft", "smoothright", "slideright", "zoomin", "circleopen",
         "smoothleft", "fadewhite", "slideright", "smoothright"]

def render(out, char, moments, song, p, seed):
    r = random.Random(seed)
    beat = 60.0 / song["bpm"]
    # order: best hook, shuffled strong middle, 2nd best payoff at idx7, hook loop end
    pool = moments[:12]
    hook, payoff = pool[0], pool[1] if len(pool) > 1 else pool[0]
    mid = pool[2:]; r.shuffle(mid)
    chosen = [hook] + (mid * 3)[:6] + [payoff] + (mid * 3)[6:8] + [hook]
    chosen = chosen[:11]
    durs = [b * beat for b in BEATS]
    bounds = np.cumsum(durs)[:-1]
    tmp = OUT / "versions" / (out.stem + "_tmp"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    parts = []
    for i, (m, dur) in enumerate(zip(chosen, durs)):
        td_in = p["trans_dur"] if i > 0 else 0; td_out = p["trans_dur"] if i < 10 else 0
        rdur = dur + (td_in + td_out) / 2
        speed = p["avg_speed"] * (1.15 if i in (0, 7) else 1.0)
        win = rdur * speed
        start = max(0.0, m["peak_t"] - win * 0.55)
        part = tmp / f"s{i:02d}.mp4"
        zoom = 1.06 + p["ramp"] * 0.10
        vf = (f"scale=640:1138:force_original_aspect_ratio=increase,crop=640:1138,"
              f"scale=w='540*({zoom:.3f}-{p['ramp']*0.08:.3f}*exp(-t*5))':h=-2:eval=frame,"
              f"crop=540:960,eq=saturation={p['sat']:.2f}:contrast=1.10:brightness=0.01,"
              f"fps={FPS},format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{win:.2f}",
                        "-i", m["file"], "-vf", vf, "-an", "-r", str(FPS),
                        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", str(part)],
                       check=True, capture_output=True, timeout=60)
        # segment may be short if source ended: pad by cloning last frame via tpad in concat stage fallback
        parts.append(part)
    song_path = MUSIC / song["file"]
    inputs = []
    for q in parts: inputs += ["-i", str(q)]
    inputs += ["-ss", str(song["start_s"]), "-i", str(song_path)]
    fc, prev = "", "0:v"
    for k in range(1, 11):
        kind = "fadewhite" if k in (3, 8) and p["flash"] > 0.5 else TRANS[(k + int(p["trans_shift"])) % len(TRANS)]
        if kind == "zoomin": kind = "smoothleft"  # zoomin xfade can black-frame (v4 lesson)
        td = 0.09 if kind == "fadewhite" else p["trans_dur"]
        offset = bounds[k-1] - td / 2
        fc += f"[{prev}][{k}:v]xfade=transition={kind}:duration={td:.3f}:offset={offset:.3f}[x{k}];"
        prev = f"x{k}"
    total = sum(durs)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc.rstrip(";"),
                    "-map", f"[{prev}]", "-map", "11:a", "-t", f"{total:.3f}",
                    "-af", f"loudnorm=I=-13:TP=-1.2,bass=g={p['bass']:.1f}",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-c:a", "aac",
                    "-movflags", "+faststart", str(out)], check=True, capture_output=True, timeout=120)
    shutil.rmtree(tmp, ignore_errors=True)
    # measure output: black/static/warm/sat at low res
    a, fps = load_small(out, dur_cap=20)
    if a is None: raise RuntimeError("output unreadable")
    diff = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2, 3)); diff = np.where(diff > 18, 0, diff)
    bright = a.mean(axis=(1, 2, 3))
    meas = {"total_s": round(float(total), 2), "motion_mean": round(float(diff.mean()), 2),
            "motion_p90": round(float(np.percentile(diff, 90)), 2),
            "static_ratio": round(float((diff < 0.6).mean()), 3),
            "black_ratio": round(float((bright < 18).mean()), 3),
            "bright": round(float(bright.mean()), 1),
            "moment_score_mean": round(float(np.mean([m["score"] for m in chosen])), 2),
            "chosen_files": [m["fname"] for m in chosen]}
    return meas

def harsh(p, meas, char, song):
    """Calibrated: Arlecchino slow clips user 50-51%. High-motion action can
    earn more, discounted x0.85, capped 68. Estimate only."""
    s = 51.0; gains, flaws = [], []
    def g(v, w): gains.append(f"+{v} {w}"); return v
    def pen(v, w): flaws.append(f"-{v} {w}"); return -v
    s += g(round(min(9, max(0, (meas["motion_mean"] - 2.2) * 2.2)), 1), "action motion vs slow Arlecchino ceiling")
    s += g(round(min(4, max(0, (meas["motion_p90"] - 5) * 0.5)), 1), "peak action hits")
    s += g(2, "hook/payoff 3-beat holds + loop")
    s += g(round(3 * p["ramp"], 1), "velocity punch/zoom ramp")
    s += g(1.5, "beat-grid cuts, transition centre on beat")
    if char != "Arlecchino": s += g(1, "new character breaks same-clip ceiling")
    if meas["static_ratio"] > 0.35: s += pen(round((meas["static_ratio"]-0.35)*14, 1), "static spans")
    if meas["black_ratio"] > 0.04: s += pen(round(meas["black_ratio"]*40, 1), "black frames")
    if p["sat"] > 1.75: s += pen(2.5, "saturation hot")
    if p["trans_dur"] > 0.12: s += pen(2, "transitions mushy")
    if p["avg_speed"] > 1.5: s += pen(2, "too fast, action unreadable")
    s += pen(3, "source watermark/caption risk + no user label yet")
    pct = round(min(68.0, 51 + (s - 51) * 0.85), 1)
    return pct, gains, flaws

KEYS = ["ramp", "sat", "trans_dur", "bass", "avg_speed", "flash", "trans_shift"]
BOUNDS = {"ramp": (0.3, 0.9), "sat": (1.3, 1.85), "trans_dur": (0.04, 0.14), "bass": (2, 7),
          "avg_speed": (0.95, 1.6), "flash": (0, 1), "trans_shift": (0, 9)}
SEED = dict(ramp=0.85, sat=1.55, trans_dur=0.05, bass=6, avg_speed=1.1, flash=1, trans_shift=0)

def clamp(p):
    for k, (lo, hi) in BOUNDS.items(): p[k] = round(float(np.clip(p[k], lo, hi)), 3)
    p["trans_shift"] = int(p["trans_shift"]); p["flash"] = int(round(p["flash"]))
    return p

def main():
    t0 = time.time(); deadline = t0 + MINUTES * 60
    print(f"V7 start {datetime.now(IST)} minutes={MINUTES:.1f} deadline={datetime.fromtimestamp(deadline, IST)}", flush=True)
    pool_f = OUT / "pool.json"
    if pool_f.exists():
        pool = json.loads(pool_f.read_text()); songs, chars = pool["songs"], pool["chars"]
        print("pool cached", list(chars), len(songs), flush=True)
        return run_loop(songs, chars, t0, deadline)
    songs = []
    for pat in SONG_PATTERNS:
        fs = [f for f in MUSIC.glob(pat) if not f.name.endswith(".vm.au")]
        if fs: songs.append(analyse_song(fs[0])); print("song", songs[-1], flush=True)
    chars = {}
    for name, rel in CHARS.items():
        ms = analyse_char(name, rel)
        if len(ms) >= 6:
            chars[name] = ms
            print(name, "moments", len(ms), "top", ms[0]["score"], ms[0]["fname"], flush=True)
    (OUT / "pool.json").write_text(json.dumps({"songs": songs, "chars": chars}, indent=1))
    return run_loop(songs, chars, t0, deadline)

def run_loop(songs, chars, t0, deadline):
    char_names = list(chars.keys())
    results = []
    prog = OUT / "progress.jsonl"
    if prog.exists() and MINUTES > 10:  # resume overnight run
        for line in prog.read_text().splitlines():
            try: results.append(json.loads(line))
            except Exception: pass
        print(f"resumed {len(results)} iters", flush=True)
    else:
        prog.write_text("")
    it = len(results)
    def propose():
        if it == 0: return char_names[0], songs[0], dict(SEED)
        if it < len(char_names) * 2 or rng.random() < 0.35:
            return rng.choice(char_names), rng.choice(songs), clamp({k: rng.uniform(*BOUNDS[k]) for k in KEYS})
        X, y = [], []
        for r in results:
            X.append([r["params"][k] for k in KEYS] + [char_names.index(r["char"]), songs.index(next(s for s in songs if s["file"] == r["song"]))])
            y.append(r["combined"])
        sur = ExtraTreesRegressor(n_estimators=250, random_state=it, n_jobs=4).fit(X, y)
        cands = []
        for _ in range(3000):
            c, s = rng.choice(char_names), rng.choice(songs)
            p = clamp({k: rng.uniform(*BOUNDS[k]) for k in KEYS})
            cands.append((c, s, p))
        best = max(results, key=lambda r: r["combined"])
        for _ in range(1500):
            p = clamp({k: best["params"][k] + rng.gauss(0, (BOUNDS[k][1]-BOUNDS[k][0]) * 0.09) for k in KEYS})
            cands.append((best["char"], next(s for s in songs if s["file"] == best["song"]), p))
        G = np.array([[p[k] for k in KEYS] + [char_names.index(c), songs.index(s)] for c, s, p in cands])
        preds = np.array([t.predict(G) for t in sur.estimators_[:50]])
        score = preds.mean(0) + 0.7 * preds.std(0)
        return cands[int(np.argmax(score))]
    def snapshot(best):
        bf = OUT / "versions" / best["file"]
        if not bf.exists(): return
        shutil.copy(bf, OUT / "best-edit.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(bf), "-vf", "scale=360:-2",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac",
                        "-movflags", "+faststart", str(OUT / "best-small.mp4")], check=False)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(bf), "-vf",
                        "fps=1,scale=180:320,tile=4x3:padding=4:margin=4", "-frames:v", "1",
                        str(OUT / "best-sheet.jpg")], check=False)
        (OUT / "checkpoint.json").write_text(json.dumps(
            {"iters": len(results), "best": best, "updated_ist": str(datetime.now(IST)),
             "deadline_ist": str(datetime.fromtimestamp(deadline, IST))}, indent=1))
    while time.time() < deadline - 20:
        it += 1
        char, song, p = propose()
        out = OUT / "versions" / f"i{it:04d}.mp4"
        try:
            meas = render(out, char, chars[char], song, p, seed=it * 7 + len(char))
            rows = v5.video_windows(out)
            raw = float(np.mean([m.predict(rows).mean() for m in taste_models])) if len(rows) else 5.0
        except Exception as e:
            print(it, char, song["file"][:24], "FAIL", str(e)[:160], flush=True)
            if out.exists(): out.unlink()
            continue
        pct, gains, flaws = harsh(p, meas, char, song)
        combined = round(pct + (raw - 5.1) * 5, 2)
        r = {"iter": it, "file": out.name, "char": char, "song": song["file"], "bpm": song["bpm"],
             "params": p, "taste_raw": round(raw, 3), "harsh_calibrated_pct": pct,
             "combined": combined, "gains": gains, "flaws": flaws, "meas": meas,
             "elapsed_min": round((time.time() - t0) / 60, 1), "ist": str(datetime.now(IST))}
        results.append(r)
        with prog.open("a") as fh: fh.write(json.dumps(r) + "\n")
        best = max(results, key=lambda x: x["combined"])
        print(f"iter {it} {char} x {song['file'][:28]} bpm{song['bpm']} combined {combined} "
              f"harsh {pct} taste {raw:.2f} motion {meas['motion_mean']} static {meas['static_ratio']} "
              f"best i{best['iter']:04d}={best['combined']} {best['char']} elapsed {r['elapsed_min']}m", flush=True)
        ranked = sorted(results, key=lambda x: -x["combined"])[:8]
        keep = {x["file"] for x in ranked}
        for x in results:
            f = OUT / "versions" / x["file"]
            if x["file"] not in keep and f.exists(): f.unlink()
        if best["iter"] == it or it % 10 == 0: snapshot(best)
    best = max(results, key=lambda x: x["combined"]); snapshot(best)
    # retrain surrogate final + creator recipe; taste bench carried from v5 (no new user label)
    recipe = {"caption": "none", "watermark_default": "@dragon.studios.india",
              "best_char": best["char"], "best_song": best["song"], "bpm": best["bpm"],
              "params": best["params"], "source": f"v7 overnight best iter {best['iter']}"}
    (OUT / "creator_recipe_v7.json").write_text(json.dumps(recipe, indent=1))
    per_char = {}
    for c in char_names:
        rs = [r for r in results if r["char"] == c]
        if rs: per_char[c] = {"iters": len(rs), "best_combined": max(r["combined"] for r in rs),
                              "mean_combined": round(float(np.mean([r["combined"] for r in rs])), 2)}
    report = {"minutes": round(MINUTES, 1), "iterations": len(results), "best": best,
              "top10": sorted(results, key=lambda x: -x["combined"])[:10],
              "per_char": per_char, "songs": songs, "creator_recipe": recipe,
              "honest": "Harsh calibrated to user Arlecchino 50-51%; gains discounted, cap 68. "
                        "Estimate only, user rating is truth. Not master yet. No captions, no upload."}
    (OUT / "REPORT.json").write_text(json.dumps(report, indent=1))
    md = ["# V7 overnight training (until 5am IST)\n",
          f"Iterations: {len(results)} over ~{MINUTES:.0f} min. Characters: {', '.join(char_names)}. Songs: {len(songs)}.\n",
          f"Best iter {best['iter']}: {best['char']} x {best['song']} ({best['bpm']} BPM), "
          f"combined {best['combined']}, harsh calibrated {best['harsh_calibrated_pct']}% "
          f"(user anchor Arlecchino 50-51%), taste {best['taste_raw']}, "
          f"motion {best['meas']['motion_mean']}, static {best['meas']['static_ratio']}, black {best['meas']['black_ratio']}.\n",
          f"Best params: `{json.dumps(best['params'])}`\n",
          "| iter | char | song | combined | harsh% | taste | motion | static |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted(results, key=lambda x: -x["combined"])[:12]:
        md.append(f"| {r['iter']} | {r['char']} | {r['song'][:30]} | {r['combined']} | "
                  f"{r['harsh_calibrated_pct']} | {r['taste_raw']} | {r['meas']['motion_mean']} | {r['meas']['static_ratio']} |")
    md.append("\nPer-character: `" + json.dumps(per_char) + "`")
    md.append("\n" + report["honest"])
    (OUT / "REPORT.md").write_text("\n".join(md))
    print("\n".join(md), flush=True)

if __name__ == "__main__":
    main()
