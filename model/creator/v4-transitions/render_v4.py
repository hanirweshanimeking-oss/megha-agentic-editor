#!/usr/bin/env python3
"""V4: same A1 Arlecchino clips/music/no captions as v3, NEW varied transitions.
Each transition is centred exactly on its cut (cut = 1.5 beats @129.2 BPM):
xfade offset = boundary - duration/2, segment handles sized accordingly."""
import subprocess, shutil, json
from pathlib import Path
HOME = Path.home()
OUT = HOME / "workspace/your_files/ai-model-training/creator/v4-transitions"
MOM = HOME / "workspace/your_files/ai-model-training/creator/v2-100/moments"
SONG = next((HOME / "workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
BPM = 129.2; BEAT = 60 / BPM; SEG = round(1.5 * BEAT, 3)  # 0.696s
ORDER = [24, 14, 26, 20, 28, 34, 30, 22, 36, 38]
N = 15  # same as v2/v3 (10.46s), last segment loops to hook moment
# (xfade type, duration) for boundaries 1..14 — varied, exciting, no repeat back-to-back
TRANS = [("smoothleft", .24), ("slideleft", .18), ("fadewhite", .12), ("slideup", .18),
         ("pixelize", .18), ("slideright", .18), ("circleopen", .20), ("hblur", .18),
         ("slidedown", .18), ("radial", .20), ("squeezeh", .18), ("smoothright", .24),
         ("diagtr", .18), ("fadewhite", .12)]
assert len(TRANS) == N - 1
total = SEG * N
tmp = OUT / "tmp"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
parts = []
for i in range(N):
    t = ORDER[i % len(ORDER)] if i < N - 1 else ORDER[0]
    tin = TRANS[i - 1][1] if i > 0 else 0
    tout = TRANS[i][1] if i < N - 1 else 0
    dur = SEG + (tin + tout) / 2
    # head punch matching incoming transition (decays in ~0.12s, centred energy on cut)
    head = ""
    if i > 0:
        kind = TRANS[i - 1][0]
        if kind in ("smoothleft", "smoothright"):
            head = ("scale=w='540*(1+0.16*exp(-t/0.05))':h='960*(1+0.16*exp(-t/0.05))':eval=frame,"
                    "crop=540:960,")
        elif kind == "fadewhite":
            head = "eq=brightness='0.35*exp(-t/0.04)':eval=frame,"
        elif kind == "pixelize":
            head = "hue=h='25*exp(-t/0.05)',eq=saturation='1.7+0.8*exp(-t/0.05)':eval=frame,"
        elif kind in ("slideleft", "slideright", "hblur"):
            head = ("scale=594:1056,crop=540:960:x='27+27*exp(-t/0.05)':y=48,")
    vf = (f"setpts=PTS/1.3,fps=30,trim=duration={dur:.3f},setpts=PTS-STARTPTS,{head}"
          f"eq=saturation=1.7:contrast=1.12,hue=h=-8,unsharp=5:5:0.6,vignette=PI/5,format=yuv420p")
    part = tmp / f"s{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(MOM / f"m{t}.mp4"),
                    "-vf", vf, "-r", "30", "-an", "-c:v", "libx264", "-preset", "ultrafast",
                    "-crf", "19", str(part)], check=True)
    parts.append(part)
# xfade chain, centres on boundaries k*SEG
inputs = []
for p in parts: inputs += ["-i", str(p)]
inputs += ["-ss", "54.3", "-i", str(SONG)]
fc = ""; prev = "0:v"
for k, (kind, td) in enumerate(TRANS, start=1):
    offset = k * SEG - td / 2
    label = f"x{k}"
    fc += f"[{prev}][{k}:v]xfade=transition={kind}:duration={td}:offset={offset:.3f}[{label}];"
    prev = label
fc = fc.rstrip(";")
master = OUT / "best-edit.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc,
                "-map", f"[{prev}]", "-map", f"{N}:a", "-t", f"{total:.3f}",
                "-af", "loudnorm=I=-13:TP=-1.2,bass=g=3",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
                "-c:a", "aac", "-movflags", "+faststart", str(master)], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master), "-vf", "scale=360:-2",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac",
                "-movflags", "+faststart", str(OUT / "best-edit-small.mp4")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master),
                "-vf", "fps=1,scale=180:320,tile=4x3", "-frames:v", "1",
                str(OUT / "best-edit-sheet.jpg")], check=True)
# transition eye-check sheet: frame at boundary-0.07 / boundary / +0.07 for each cut
frames = []
for k in range(1, N):
    for j, dt in enumerate((-0.07, 0.0, 0.07)):
        f = tmp / f"t{k:02d}_{j}.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{k*SEG+dt:.3f}", "-i", str(master),
                        "-frames:v", "1", "-vf", "scale=120:213", str(f)], check=True)
        frames.append(f)
lst = tmp / "tlist.txt"; lst.write_text("".join(f"file '{f}'\n" for f in frames))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-vf", "tile=6x7", "-frames:v", "1", str(OUT / "transition-sheet.jpg")], check=True)
meta = {"duration": round(total, 3), "seg": SEG, "bpm": BPM, "order": ORDER,
        "transitions": [{"cut": k, "at": round(k * SEG, 3), "type": TRANS[k-1][0],
                         "duration": TRANS[k-1][1], "centre_on_beat": True}
                        for k in range(1, N)],
        "captions": "none", "music": "ADRENALINE start 54.3 (same as v3)"}
(OUT / "transitions.json").write_text(json.dumps(meta, indent=1))
print(json.dumps(meta, indent=1))
