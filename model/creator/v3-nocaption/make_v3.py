#!/usr/bin/env python3
import json,subprocess,shutil,itertools
from pathlib import Path
import numpy as np
HOME=Path.home(); OUT=HOME/"workspace/your_files/ai-model-training/creator/v3-nocaption"
DIR=HOME/"workspace/your_files/reels-separated/Demon-Slayer/Kyojuro-Rengoku"
SONG=next((HOME/"workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
BPM=129.2; BEAT=60/BPM; SONG_START=54.3
# eye-checked solo Rengoku only (cand-rengoku-clean.jpg), rejected 05 back-of-head,09/10/11/16 talking profile,17 demon
# (clip,start) hook fire-ring, build hands/eye/face, drop flame/action, payoff ring, loop hook
SEQ=[("12",0.4),("19",1.6),("02",0.3),("15",0.2),
     ("01",0.3),("14",0.2),("03",0.2),("06",0.1),("07",0.4),("04",0.4),("08",0.3),("01",1.2),("14",1.0),("03",1.2),("06",0.6),("12",1.4),
     ("19",2.4),("12",0.4)]
DURS=[2*BEAT]*4+[BEAT]*12+[2*BEAT]*2
import importlib.util
spec=importlib.util.spec_from_file_location("tem",HOME/"workspace/your_files/ai-model-training/train_edit_model.py")
tem=importlib.util.module_from_spec(spec); exec(Path(spec.origin).read_text().split("def build()")[0],tem.__dict__)
from sklearn.ensemble import HistGradientBoostingRegressor
d=np.load(HOME/"workspace/your_files/ai-model-training/dataset.npz")
TASTE=HistGradientBoostingRegressor(random_state=0).fit(d["X"],d["y"])
def score(video):
    dur,_,_=tem.probe(video); buf,fps=tem.frames(video,dur); au=tem.audio_feats(video,dur); ss=[];t=0
    while t+2<=dur:
        f=tem.window_feats(buf,fps,au,t)
        if f: ss.append(float(np.clip(TASTE.predict([f])[0],0,10)))
        t+=1
    return round(float(np.mean(ss)),3)
def render(p,out):
    trans,sat,speed=p; total=sum(DURS)
    tmp=OUT/"tmp"; shutil.rmtree(tmp,ignore_errors=True); tmp.mkdir(parents=True)
    parts=[]
    for i,((clip,st),seg) in enumerate(zip(SEQ,DURS)):
        src=DIR/f"rengoku-twixtor-clips-{clip}.mp4"
        drop=i>=4
        zoom=f"zoompan=z='1+0.16*exp(-7*on/30)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=540x960:fps=30," if trans=="zoom" and drop else ""
        shake="crop=524:932:x='8+7*sin(n*2.4)':y='14+7*cos(n*2.0)',scale=540:960," if trans=="shake" and drop else ""
        # NO captions/text at all. One fire grade, vignette.
        vf=(f"scale=594:1056:force_original_aspect_ratio=increase,crop=594:1056,"
            f"setpts=PTS/{speed},fps=30,trim=duration={seg:.3f},setpts=PTS-STARTPTS,"
            f"{zoom}{shake}scale=540:960,eq=saturation={sat}:contrast=1.10:brightness=0.005,"
            f"unsharp=5:5:0.5,vignette=PI/5,format=yuv420p")
        part=tmp/f"s{i:02d}.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-ss",str(st),"-i",str(src),"-t",str(seg*speed+0.2),
          "-vf",vf,"-r","30","-an","-c:v","libx264","-preset","ultrafast","-crf","18",str(part)],check=True)
        parts.append(part)
    lst=tmp/"list.txt"; lst.write_text("".join(f"file '{x}'\n" for x in parts))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),
      "-ss",str(SONG_START),"-i",str(SONG),"-t",str(total),"-map","0:v","-map","1:a",
      "-af","loudnorm=I=-13:TP=-1.2,bass=g=4",
      "-c:v","libx264","-preset","ultrafast","-crf","19","-c:a","aac","-movflags","+faststart",str(out)],check=True)
    return total
hist=[]
for j,p in enumerate(itertools.product(["zoom","shake","none"],[1.15,1.3],[1.0,1.25])):
    out=OUT/f"cand-{j}.mp4"; render(p,out); s=score(out)
    rec={"params":{"transition":p[0],"saturation":p[1],"speed":p[2],"captions":"none"},"score":s,"file":out.name}
    hist.append(rec); print(rec,flush=True)
best=max(hist,key=lambda h:h["score"]); print("BEST",best)
shutil.copy(OUT/best["file"],OUT/"best-edit.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","scale=360:-2","-c:v","libx264","-preset","veryfast","-crf","27","-c:a","aac","-movflags","+faststart",str(OUT/"best-edit-small.mp4")],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","fps=1,scale=180:320,tile=4x3","-frames:v","1",str(OUT/"best-edit-sheet.jpg")],check=True)
(OUT/"history.json").write_text(json.dumps({"history":hist,"best":best,"clips":SEQ},indent=1))
