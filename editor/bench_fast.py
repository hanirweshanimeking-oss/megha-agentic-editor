#!/usr/bin/env python3
"""End-to-end benchmark: clips+song -> finished reel. 1-minute target.
Builds typical beat-sync reels (0.731s/clip, alternating transitions/effects,
hook+captions, loudnorm) from the Gojo library + user's Magenta file.
Usage: python3 bench_fast.py [--quick]
Reports exact seconds; note CPU contention from other jobs skews results."""
import copy, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import megha_editor as me

ROOT = Path(__file__).parent
GOJO = Path.home()/"workspace/your_files/reels-separated/Jujutsu-Kaisen/Satoru-Gojo"
SONG = "./user/music-pack/extracted/VidMate/download/DJ_Snake_-_Magenta_Riddim(128k).mp3"

def build(n_clips, w=540, h=960):
    pool = [f for f in sorted(GOJO.glob("*.mp4")) if me.probe(f)["duration"] > 2.0]
    files = [pool[i % len(pool)] for i in range(n_clips)]  # cycle if library short
    trans = ["smoothleft","smoothright","slideleft","slideright","zoomin","squeezeh"]
    clips = [{"path":str(f),"name":f.name,"in":0.5,"out":1.231,"speed":1,
              "effect":"push-in" if i%2==0 else "punch-zoom",
              "transition":{"type":trans[i%len(trans)],"duration":0.14}}
             for i,f in enumerate(files)]
    return {"name":f"bench-{n_clips}clips","width":w,"height":h,"fps":30,
      "audio":{"path":SONG,"offset":4.378,"volume":1.0,"bass_boost_db":5,"bpm":101.5,"beats":[]},
      "clips":clips,
      "captions":[{"text":"beat sync","start":0.2,"end":1.4,"style":"pop-bold"},
                  {"text":"megha editor fast","start":2.0,"end":3.4,"style":"lyrics-glow"}],
      "hook":{"text":"GOJO ON BEAT","duration":1.0},
      "preset":"capcut-card-stack",
      "grade":{"contrast":1.16,"saturation":1.3,"brightness":-0.02,"vignette":True}}

def e2e(label, proj, mode):
    t0 = time.time(); marks = {}
    t = time.time(); beats = me.detect_beats(proj["audio"]["path"]); marks["beats"] = round(time.time()-t,2)
    t = time.time(); me.waveform(proj["audio"]["path"]); marks["waveform"] = round(time.time()-t,2)
    t = time.time()
    me.thumbnails_parallel(proj["clips"])
    marks["thumbs"] = round(time.time()-t,2)
    out = ROOT/"exports"/f"bench-{label}.mp4"
    t = time.time(); res = me.export_project(copy.deepcopy(proj), out, mode=mode, log=lambda *a: None)
    marks["export"] = round(time.time()-t,2)
    t = time.time(); me.contact_sheet(proj, ROOT/"exports"/f"bench-{label}-sheet.jpg")
    marks["sheet"] = round(time.time()-t,2)
    total = round(time.time()-t0,2)
    print(f"{label}: reel={res['duration']}s mode={mode} {res['path_type']} "
          f"E2E={total}s {marks} file={out.stat().st_size//1024}KB", flush=True)
    return {"label":label,"reel_s":res["duration"],"mode":mode,"path_type":res["path_type"],
            "e2e_s":total,"marks":marks,"under_60s":total<=60}

if __name__ == "__main__":
    quick = "--quick" in sys.argv
    results = []
    # 0.731s/clip - 0.14 transition => ~0.591s/clip on timeline
    for secs, n in [(15,26),(20,34),(30,51)]:
        if quick and secs != 20: continue
        results.append(e2e(f"{secs}s-preview540", build(n), "preview"))
        results.append(e2e(f"{secs}s-fast540", build(n), "fast"))
    if not quick:
        results.append(e2e("20s-master1080", build(34,1080,1920), "master"))
    (ROOT/"exports"/"bench-fast-results.json").write_text(json.dumps(results,indent=1))
    print(json.dumps(results,indent=1))
