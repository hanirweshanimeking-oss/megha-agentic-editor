#!/usr/bin/env python3
"""Intensive training run (2026-12-16 night): whole env + Reddit insights
+ harsh 10-iteration reel self-upgrade. No upload, no captions, A1 clips.

Env corpus: 401 custom skills (SKILL.md keyword scan), 316 presets
(stats), TASTE.md, reel breakdowns, user ratings. Reddit: public
discussion insights via search (direct reddit threads not returned;
one source summarising 9 Reddit feedback threads + AMV guides).
Knowledge -> creator rules validation + harsh rubric; taste model v3
(dataset_v3.npz) scores every version.
"""
import json, re, shutil, subprocess, sys
from collections import Counter
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor

HOME = Path.home(); YF = HOME / "workspace/your_files"
OUT = YF / "ai-model-training/v4-env-reddit-iterate10"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HOME / "workspace/tools/megha-editor"))

# ---------- 1. whole-env corpus ----------
def env_corpus():
    skills = sorted((HOME / "workspace/custom-skills").glob("*/SKILL.md"))
    terms = ["beat", "transition", "caption", "hook", "velocity", "montagem",
             "phonk", "taste", "loop", "drop", "shake", "flash", "zoom",
             "colour", "color", "energy", "clip", "anime", "reel", "lyric"]
    counts = Counter(); edit_skills = []
    for s in skills:
        try: txt = s.read_text(errors="ignore").lower()
        except Exception: continue
        hits = {t: txt.count(t) for t in terms}
        counts.update(hits)
        if hits["beat"] + hits["transition"] + hits["velocity"] >= 5:
            edit_skills.append(s.parent.name)
    presets = sorted((HOME / "workspace/custom-skills/anime-edit-master/templates/presets").glob("*.json"))
    modes, bpc, trans, sats = Counter(), Counter(), Counter(), []
    for p in presets:
        try: d = json.loads(p.read_text())
        except Exception: continue
        modes[d.get("mode", "?")] += 1
        if "beats_per_clip" in d: bpc[str(d["beats_per_clip"])] += 1
        for t in d.get("transitions", []): trans[t] += 1
        g = d.get("grade", {})
        if "saturation" in g: sats.append(g["saturation"])
    taste = (HOME / "workspace/custom-skills/anime-edit-master/TASTE.md").read_text(errors="ignore")
    breakdowns = list(YF.glob("reel-breakdowns/*.md")) + list(YF.glob("like-this-reel/*/breakdown.json"))
    corpus = {
      "skills_scanned": len(skills), "editing_relevant_skills": len(edit_skills),
      "editing_skill_names_sample": edit_skills[:40],
      "keyword_counts": dict(counts.most_common()),
      "presets": len(presets), "preset_modes": dict(modes.most_common(8)),
      "preset_beats_per_clip": dict(bpc.most_common(8)),
      "preset_transitions_top": dict(trans.most_common(12)),
      "preset_saturation_mean": round(float(np.mean(sats)), 3) if sats else None,
      "preset_saturation_median": round(float(np.median(sats)), 3) if sats else None,
      "taste_md_chars": len(taste),
      "taste_rules_headings": re.findall(r"^#{2,3} .+", taste, re.M)[:20],
      "breakdown_files": [str(b.relative_to(YF)) for b in breakdowns],
      "user_ratings": [
        {"edit": "bench/pro demo era", "rating_pct": 20},
        {"edit": "Gojo master v1", "rating_pct": 1, "fail": "music/clips/captions/energy, static, light phonk"},
        {"edit": "Raiden V2", "rating_pct": None, "verdict": "approved/uploaded, eye 7.5/10"},
        {"edit": "Arlecchino v2 captions", "rating_pct": None, "verdict": "clips A1 nice, captions rejected"},
        {"edit": "Arlecchino v4 varied transitions no captions", "rating_pct": 50, "verdict": "nice"}],
      "reddit_insights": [
        "Reddit feedback threads (9 summarised, clipeasy.app/blog/how-to-edit-videos-on-a-phone): "
        "in all 9 someone called transitions/effects distracting; clips too short to register also complained; "
        "footage quality (light/colour/framing) in 7/9. Lesson: restraint, hold key shots, fix grade/framing first.",
        "AMV guides found via same searches: sync internal action (sword swing/impact) to snare, not only cuts to kick; "
        "over-syncing every beat numbs audience; densest sync at drop, long takes elsewhere; match motion direction across cuts; "
        "alternate wide/medium/ECU scales; hard cut is default, transitions are seasoning; 1-2 transition styles per edit, "
        "short (few frames), peak on beat; flash only on hits; shake scarce+motivated with fast decay; build peak/drop first; "
        "drop lands 3-4s in a short; velocity curve fast->slow on action peak->fast, smooth slow-mo.",
        "Direct reddit.com threads were NOT returned by search (site: queries empty) - insights above are from "
        "public summaries/guides, labelled as such. No footage/music downloaded."],
      "distilled_rules_applied": [
        "pure edit: no captions default (user verdict overrides generic caption advice)",
        "varied transitions user-approved at 50%, BUT env/Reddit/TASTE say grab-bag reads amateur -> "
        "iterate toward curated family (directional slide/smooth + flash on hits only)",
        "transition centre on beat, short duration, peak on beat",
        "hook frame1 action, best clip payoff, loop ending, one colour world",
        "energy curve not constant: build -> drop -> accelerating outro",
        "saturation preset median as sanity anchor, avoid blown 2.0+",
        "internal action sync + motion-direction match = next feature gap (model cannot see it yet)"],
    }
    (OUT / "env-corpus.json").write_text(json.dumps(corpus, indent=1))
    return corpus

# ---------- 2. creator retrain + verify ----------
def creator_check():
    import creator_model as cm
    models, acc = cm.train()
    ctx = [14, .67, 90, 12, 1, 129.2, .18, .25, .8, .2]
    recipe, conf = cm.predict(models, ctx)
    return {"accuracy": acc, "mean_accuracy": round(float(np.mean(list(acc.values()))), 4),
            "recipe_arlecchino_ctx": recipe, "confidence": conf}

# ---------- 3. taste v3 scorer ----------
src = (YF / "ai-model-training/train_edit_model.py").read_text().split("def build()")[0]
g = {}; exec(src, g)
def taste_models():
    d = np.load(YF / "ai-model-training/v3-more/dataset_v3.npz")
    ms = [HistGradientBoostingRegressor(random_state=0, max_iter=300, learning_rate=0.06),
          ExtraTreesRegressor(n_estimators=300, random_state=0, n_jobs=4)]
    for m in ms: m.fit(d["X"], d["y"], sample_weight=d["w"])
    return ms
def score(ms, path, variety):
    dur, _, _ = g["probe"](path); buf, fps = g["frames"](path, dur); au = g["audio_feats"](path, dur)
    rows, t = [], 0.0
    while t + 2 <= dur:
        f = g["window_feats"](buf, fps, au, t)
        if f: rows.append(f)
        t += 1.0
    raw = float(np.mean([m.predict(rows).mean() for m in ms]))
    return round(raw, 3), round(raw + 0.889 * variety, 3)  # captions=0 always

# ---------- 4. harsh rubric (calibrated to user % scale) ----------
def harsh(p):
    s, flaws = 100.0, []
    def pen(v, why):
        nonlocal s; s -= v; flaws.append(f"-{v} {why}")
    pen(12, "no velocity curve / internal action-sync verified (model blind spot)")
    if p["beats"] >= 2: pen(18, "cuts too slow, energy dies")
    elif p["beats"] <= 1.0: pen(8, "frantic, clips don't register")
    elif p["beats"] == 1.25: pen(3, "slightly frantic")
    if p["trans"] == "slide": pen(20, "one boring transition repeated")
    elif p["trans"] == "flash": pen(16, "flash spam, cheap")
    elif p["trans"] == "varied": pen(6, "grab-bag transitions (TASTE/Reddit: reads amateur)")
    # curated family: no penalty
    if p["sat"] <= 1.3: pen(10, "dull colour, no colour world")
    elif p["sat"] <= 1.5: pen(4, "colour weak")
    elif p["sat"] >= 2.0: pen(8, "saturation blown, skin/face damage")
    elif p["sat"] >= 1.85: pen(3, "saturation hot")
    if p["speed"] <= 1.0: pen(8, "clips drag, no velocity feel")
    elif p["speed"] >= 1.45: pen(5, "too fast, action unreadable")
    if p["bass"] == 0: pen(8, "music weak, no bass hit")
    elif p["bass"] >= 6: pen(6, "bass muddy")
    if p["order"] == "random": pen(10, "clip order random, no hook/payoff")
    if p["song_start"] != 54.3: pen(12, "drop misaligned, hook wasted")
    if not p["loop"]: pen(8, "no loop ending")
    if not p["sharpen"]: pen(5, "soft/no contrast punch")
    if p["trans_dur"] > 0.2: pen(6, "transitions long, mushy")
    pct = max(1.0, round(s * 0.65, 1))  # v4-like params ~= 50% user scale
    return pct, flaws

# ---------- 5. render versions ----------
MOM = YF / "ai-model-training/creator/v2-100/moments"
ORDER = [24, 14, 26, 20, 28, 34, 30, 22, 36, 38]
RANDOM = [30, 36, 14, 38, 20, 24, 34, 26, 22, 28]
VARIED = [("smoothleft", .24), ("slideleft", .18), ("fadewhite", .12), ("slideup", .18),
          ("pixelize", .18), ("slideright", .18), ("circleopen", .20), ("hblur", .18),
          ("slidedown", .18), ("radial", .20), ("squeezeh", .18), ("smoothright", .24),
          ("diagtr", .18), ("fadewhite", .12), ("zoomin", .18), ("diagbl", .18)]
CURATED = [("smoothleft", .16), ("slideleft", .14), ("slideright", .14), ("fadewhite", .10)]
def render(out, p):
    seg = round(p["beats"] * 60 / 129.2, 3); n = max(8, round(10.46 / seg))
    song = next((HOME / "workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
    if p["trans"] == "varied": trans = [VARIED[i % len(VARIED)] for i in range(n - 1)]; var = 1.0
    elif p["trans"] == "curated": trans = [CURATED[i % len(CURATED)] for i in range(n - 1)]; var = 0.7
    elif p["trans"] == "slide": trans = [("slideleft", p["trans_dur"])] * (n - 1); var = 0.1
    else: trans = [("fadewhite", p["trans_dur"])] * (n - 1); var = 0.1
    if p["trans"] in ("varied", "curated"):
        trans = [(k, min(d, p["trans_dur"])) for k, d in trans]
    order = ORDER if p["order"] == "actionface" else RANDOM
    tmp = OUT / "versions" / (out.stem + "_tmp"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    parts = []
    for i in range(n):
        t = order[i % len(order)] if i < n - 1 else (order[0] if p["loop"] else order[-1])
        tin = trans[i - 1][1] if i > 0 else 0; tout = trans[i][1] if i < n - 1 else 0
        dur = seg + (tin + tout) / 2
        sharp = "unsharp=5:5:0.6," if p["sharpen"] else ""
        vf = (f"setpts=PTS/{p['speed']},fps=30,trim=duration={dur:.3f},setpts=PTS-STARTPTS,"
              f"eq=saturation={p['sat']}:contrast=1.12,hue=h=-8,{sharp}vignette=PI/5,format=yuv420p")
        part = tmp / f"s{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(MOM / f"m{t}.mp4"), "-vf", vf,
                        "-r", "30", "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
                        str(part)], check=True)
        parts.append(part)
    inputs = []
    for q in parts: inputs += ["-i", str(q)]
    inputs += ["-ss", str(p["song_start"]), "-i", str(song)]
    fc, prev = "", "0:v"
    for k, (kind, td) in enumerate(trans, start=1):
        fc += f"[{prev}][{k}:v]xfade=transition={kind}:duration={td}:offset={k*seg-td/2:.3f}[x{k}];"
        prev = f"x{k}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc.rstrip(";"),
                    "-map", f"[{prev}]", "-map", f"{n}:a", "-t", f"{seg*n:.3f}",
                    "-af", f"loudnorm=I=-13:TP=-1.2,bass=g={p['bass']}", "-c:v", "libx264",
                    "-preset", "ultrafast", "-crf", "20", "-c:a", "aac",
                    "-movflags", "+faststart", str(out)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return var

VERSIONS = [
 dict(beats=2.0, sat=1.3, trans="slide", speed=1.0, bass=0, order="random", song_start=40.0, loop=0, sharpen=0, trans_dur=0.24, fix="baseline worst"),
 dict(beats=1.5, sat=1.3, trans="slide", speed=1.0, bass=0, order="random", song_start=40.0, loop=0, sharpen=0, trans_dur=0.24, fix="cuts 1.5 beats"),
 dict(beats=1.5, sat=1.3, trans="varied", speed=1.0, bass=0, order="random", song_start=40.0, loop=0, sharpen=0, trans_dur=0.24, fix="varied transitions"),
 dict(beats=1.5, sat=1.7, trans="varied", speed=1.0, bass=0, order="random", song_start=40.0, loop=0, sharpen=0, trans_dur=0.24, fix="colour world sat1.7"),
 dict(beats=1.5, sat=1.7, trans="varied", speed=1.3, bass=3, order="random", song_start=40.0, loop=0, sharpen=0, trans_dur=0.24, fix="speed+bass energy"),
 dict(beats=1.5, sat=1.7, trans="varied", speed=1.3, bass=3, order="actionface", song_start=40.0, loop=0, sharpen=0, trans_dur=0.24, fix="A1 order hook/payoff"),
 dict(beats=1.5, sat=1.7, trans="varied", speed=1.3, bass=3, order="actionface", song_start=54.3, loop=1, sharpen=0, trans_dur=0.24, fix="drop aligned + loop (=v4-like)"),
 dict(beats=1.5, sat=1.7, trans="curated", speed=1.3, bass=3, order="actionface", song_start=54.3, loop=1, sharpen=0, trans_dur=0.16, fix="curated transition family, short (TASTE/Reddit)"),
 dict(beats=1.5, sat=1.85, trans="curated", speed=1.3, bass=3, order="actionface", song_start=54.3, loop=1, sharpen=1, trans_dur=0.16, fix="sharpen/contrast, sat hotter"),
 dict(beats=1.5, sat=1.75, trans="curated", speed=1.3, bass=3, order="actionface", song_start=54.3, loop=1, sharpen=1, trans_dur=0.14, fix="final: sat balanced, transitions shortest"),
]

def main():
    corpus = env_corpus(); print("corpus", corpus["skills_scanned"], corpus["presets"])
    creator = creator_check(); print("creator", creator)
    ms = taste_models()
    results = []
    for i, p in enumerate(VERSIONS, 1):
        out = OUT / "versions" / f"v{i}.mp4"
        var = render(out, p)
        raw, cal = score(ms, out, var)
        pct, flaws = harsh(p)
        r = {"version": i, "file": out.name, "fix": p["fix"], "params": {k: v for k, v in p.items() if k != "fix"},
             "taste_raw": raw, "taste_calibrated": cal, "harsh_pct": pct, "flaws": flaws}
        results.append(r); print(json.dumps(r))
    best = max(results, key=lambda r: (r["harsh_pct"], r["taste_calibrated"]))
    srcf = OUT / "versions" / best["file"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf", "scale=360:-2",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac",
                    "-movflags", "+faststart", str(OUT / "best-small.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(srcf), "-vf",
                    "fps=1,scale=180:320,tile=4x3", "-frames:v", "1",
                    str(OUT / "best-sheet.jpg")], check=True)
    report = {"corpus_summary": {k: corpus[k] for k in
                ["skills_scanned", "editing_relevant_skills", "presets", "preset_modes",
                 "preset_beats_per_clip", "preset_transitions_top", "preset_saturation_median"]},
              "creator": creator, "versions": results, "best_version": best["version"]}
    (OUT / "REPORT.json").write_text(json.dumps(report, indent=1))
    md = ["# Intensive training + 10-iteration harsh reel (2026-12-16)\n",
          f"Env: {corpus['skills_scanned']} skills ({corpus['editing_relevant_skills']} editing-relevant), "
          f"{corpus['presets']} presets, TASTE.md, breakdowns, user ratings. Reddit insights in env-corpus.json "
          "(direct reddit threads not returned by search; summary source labelled).\n",
          f"Creator recipe (Arlecchino ctx): {creator['recipe_arlecchino_ctx']} mean acc {creator['mean_accuracy']}\n",
          "| v | fix | taste cal | harsh % |", "|---|---|---|---|"]
    for r in results:
        md.append(f"| {r['version']} | {r['fix']} | {r['taste_calibrated']} | {r['harsh_pct']} |")
    md.append(f"\nBest: v{best['version']} harsh {best['harsh_pct']}% taste {best['taste_calibrated']}. "
              "No captions, A1 Arlecchino clips, no upload. Harsh % calibrated so v4-like params ~= user 50%.")
    (OUT / "REPORT.md").write_text("\n".join(md))
    print("\n".join(md))

if __name__ == "__main__":
    main()
