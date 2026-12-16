#!/usr/bin/env python3
"""Megha Editor pro tools (downloaded 2026-12-16, free/open-source, local CPU).

- auto-captions: faster-whisper (MIT) in .venv-edit, word timestamps
- beats-pro: librosa (ISC) in .venv-beats, real beat tracking
- reframe: OpenCV (Apache-2.0) in .venv-cv, subject/face tracking crop
- silence: ffmpeg silencedetect (auto-editor Unlicense cloned for reference)
Each runs as subprocess in its venv; stdout = one JSON object.
"""
import json, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def _run(venv, code, *args):
    py = ROOT / venv / "bin" / "python"
    if not py.exists():
        return {"ok": False, "error": f"{venv} missing - install step not done"}
    t = time.time()
    r = subprocess.run([str(py), "-c", code, *args], capture_output=True, text=True)
    if r.returncode != 0:
        return {"ok": False, "error": r.stderr[-800:]}
    out = json.loads(r.stdout.strip().splitlines()[-1])
    out["seconds"] = round(time.time() - t, 2)
    return out

CAP_CODE = r'''
import json,sys
from faster_whisper import WhisperModel
path,model_size=sys.argv[1],sys.argv[2]
m=WhisperModel(model_size,device="cpu",compute_type="int8",
               download_root=str(__import__("pathlib").Path.cwd()/".cache-whisper"))
segs,info=m.transcribe(path,word_timestamps=True,vad_filter=True)
caps=[];words=[]
for s in segs:
    if s.text.strip(): caps.append({"text":s.text.strip(),"start":round(s.start,3),
        "end":round(s.end,3),"style":"pop-bold","anim":"karaoke"})
    for w in (s.words or []):
        words.append({"word":w.word.strip(),"start":round(w.start,3),"end":round(w.end,3)})
print(json.dumps({"ok":True,"engine":"faster-whisper-"+model_size,
  "language":info.language,"captions":caps,"words":words}))
'''

BEAT_CODE = r'''
import json,sys,librosa,numpy as np
path=sys.argv[1]; max_s=float(sys.argv[2]) if len(sys.argv)>2 else 60
y,sr=librosa.load(path,mono=True,duration=max_s)
tempo,frames=librosa.beat.beat_track(y=y,sr=sr,units="time")
bpm=float(np.atleast_1d(tempo)[0])
print(json.dumps({"ok":True,"engine":"librosa","bpm":round(bpm,1),
  "beats":[round(float(t),3) for t in frames],
  "period":round(60/bpm,4) if bpm else 0}))
'''

REFRAME_CODE = r'''
import json,sys,cv2,numpy as np
path=sys.argv[1]
cap=cv2.VideoCapture(path)
W=int(cap.get(3));H=int(cap.get(4));fps=cap.get(5) or 30;n=int(cap.get(7))
face=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
anime_path=cv2.data.haarcascades+"haarcascade_animeface.xml"
import os
anime=cv2.CascadeClassifier(anime_path) if os.path.exists(anime_path) else None
pts=[];hits=0;checked=0;prev=None
step=max(1,int(fps//5))
for i in range(n):
    ok,fr=cap.read()
    if not ok: break
    if i%step: continue
    checked+=1
    if W>480: fr=cv2.resize(fr,(480,int(H*480/W)))
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
    dets=[]
    for clf in (anime,face):
        if clf is not None and not clf.empty():
            d=clf.detectMultiScale(g,1.1,5,minSize=(40,40))
            if len(d): dets=list(d);break
    cx=None
    if dets:
        x,y,w,h=max(dets,key=lambda d:d[2]*d[3]);cx=(x+w/2)/W;hits+=1
    elif prev is not None:
        # motion centroid fallback
        diff=cv2.absdiff(g,prev);_,th=cv2.threshold(diff,25,255,cv2.THRESH_BINARY)
        m=cv2.moments(th)
        if m["m00"]>5000: cx=(m["m10"]/m["m00"])/W
    prev=g
    if cx is not None: pts.append([round(i/fps,2),round(float(cx),3)])
cap.release()
# smooth centre-x
sm=[]
for i,(t,c) in enumerate(pts):
    win=[p[1] for p in pts[max(0,i-2):i+3]];sm.append([t,round(sum(win)/len(win),3)])
print(json.dumps({"ok":True,"engine":"opencv","width":W,"height":H,"fps":fps,
  "face_hit_rate":round(hits/max(checked,1),2),"checked":checked,"centre_x":sm}))
'''

def auto_captions(path, model="tiny"):
    return _run(".venv-edit", CAP_CODE, str(path), model)

def beats_pro(path, max_s=60):
    return _run(".venv-beats", BEAT_CODE, str(path), str(max_s))

def reframe_track(path):
    return _run(".venv-cv", REFRAME_CODE, str(path))

def silence_ranges(path, noise="-35dB", min_dur=0.4):
    r = subprocess.run(["ffmpeg","-i",str(path),"-af",
        f"silencedetect=noise={noise}:d={min_dur}","-f","null","-"],
        capture_output=True, text=True)
    import re
    starts=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r.stderr)]
    ends=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r.stderr)]
    return {"ok":True,"engine":"ffmpeg-silencedetect",
            "silences":[{"start":s,"end":e} for s,e in zip(starts,ends)]}

def status():
    return {"auto_captions":(ROOT/".venv-edit/bin/python").exists(),
            "beats_pro":(ROOT/".venv-beats/bin/python").exists(),
            "reframe":(ROOT/".venv-cv/bin/python").exists(),
            "silence":True}

if __name__ == "__main__":
    cmd=sys.argv[1] if len(sys.argv)>1 else "status"
    arg=sys.argv[2] if len(sys.argv)>2 else ""
    fn={"status":lambda:status(),"captions":lambda:auto_captions(arg,sys.argv[3] if len(sys.argv)>3 else "tiny"),
        "beats":lambda:beats_pro(arg),"reframe":lambda:reframe_track(arg),
        "silence":lambda:silence_ranges(arg)}[cmd]
    print(json.dumps(fn()))
