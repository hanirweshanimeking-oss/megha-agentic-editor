#!/usr/bin/env python3
import json, subprocess, itertools, random, shutil
from pathlib import Path
import numpy as np
HOME=Path.home(); OUT=HOME/"workspace/your_files/ai-model-training/creator/v2-100"
CLIP=HOME/"workspace/your_files/reels-separated/Genshin-Impact/Arlecchino/arlecchino-raw-01.mp4"
SONG=next((HOME/"workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
BPM=129.2; BEAT=60/BPM; SONG_START=54.3  # drop ~58 -> ~3.7s in
# eye-checked solo Arlecchino, one blue/purple world (raw-sheet every 2s)
GOOD=[24.0,26.0,20.0,14.0,28.0,16.0,30.0,22.0,34.0,36.0,38.0,32.0,24.5,26.5,20.5,28.5]
CAPS=["ARLECCHINO","NO MERCY","FATHER","POWER","UNSTOPPABLE","FINAL FORM","LEGEND","ETERNITY"]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# taste scorer trained once
import importlib.util
spec=importlib.util.spec_from_file_location("tem",HOME/"workspace/your_files/ai-model-training/train_edit_model.py")
tem=importlib.util.module_from_spec(spec); exec(Path(spec.origin).read_text().split("def build()")[0],tem.__dict__)
from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor
d=np.load(HOME/"workspace/your_files/ai-model-training/dataset.npz")
TASTE=HistGradientBoostingRegressor(random_state=0).fit(d["X"],d["y"])
def score(video):
    dur,_,_=tem.probe(video); buf,fps=tem.frames(video,dur); au=tem.audio_feats(video,dur); ss=[];t=0
    while t+2<=dur:
        f=tem.window_feats(buf,fps,au,t)
        if f: ss.append(float(np.clip(TASTE.predict([f])[0],0,10)))
        t+=1
    return round(float(np.mean(ss)),3),[round(s,2) for s in ss]
def render(p,out):
    bpc,trans,sat,capsize,speed,bass=p
    seg=round(bpc*BEAT,3); n=max(8,round(12.4/seg)); total=seg*n
    tmp=OUT/"tmp"; shutil.rmtree(tmp,ignore_errors=True); tmp.mkdir(parents=True)
    parts=[]
    for i in range(n):
        t=GOOD[i%len(GOOD)]; cap=CAPS[i%len(CAPS)]
        # loop: last segment repeats hook moment
        if i==n-1: t=GOOD[0]; cap="ARLECCHINO"
        zoom=""
        if trans=="zoom": zoom=f"zoompan=z='1+0.18*exp(-6*on/30)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=540x960:fps=30,"
        shake="crop=516:918:x='12+10*sin(n*2.3)':y='21+10*cos(n*1.9)',scale=540:960," if trans=="shake" and i>=4 else ""
        slide=f"crop=540:960:x='{int(60)}*exp(-5*t)':y=0," if False else ""
        # animated pop caption: fontsize decays from big, y settles
        vf=(f"scale=594:1056:force_original_aspect_ratio=increase,crop=594:1056,"
            f"setpts=PTS/{speed},fps=30,trim=duration={seg},setpts=PTS-STARTPTS,"
            f"{zoom}{shake}scale=540:960,eq=saturation={sat}:contrast=1.12:brightness=0.01,"
            f"hue=h=-8,unsharp=5:5:0.6,"
            f"drawtext=fontfile={FONT}:text='{cap}':fontsize='{capsize}+34*exp(-7*t)':"
            f"fontcolor=white:borderw=4:bordercolor=black@0.85:shadowcolor=red@0.8:shadowx=3:shadowy=3:"
            f"x=(w-text_w)/2:y=h*0.76-18*exp(-7*t),vignette=PI/5,format=yuv420p")
        part=tmp/f"s{i:02d}.mp4"
        src_dur=seg*speed+0.2
        subprocess.run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(CLIP),"-t",str(src_dur),
          "-vf",vf,"-r","30","-an","-c:v","libx264","-preset","ultrafast","-crf","19",str(part)],check=True)
        parts.append(part)
        if trans=="flash" and i>=3 and i<n-1:
            fl=tmp/f"f{i:02d}.mp4"
            subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","color=white:s=540x960:r=30:d=0.033",
              "-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(fl)],check=True); parts.append(fl)
    lst=tmp/"list.txt"; lst.write_text("".join(f"file '{x}'\n" for x in parts))
    af=f"loudnorm=I=-13:TP=-1.2,bass=g={bass}"
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),
      "-ss",str(SONG_START),"-i",str(SONG),"-t",str(total),"-map","0:v","-map","1:a","-af",af,
      "-c:v","libx264","-preset","ultrafast","-crf","20","-c:a","aac","-movflags","+faststart",str(out)],check=True)
    return total,n
def feats(p):
    bpc,trans,sat,cap,speed,bass=p
    return [bpc,["flash","zoom","shake","none"].index(trans),sat,cap,speed,bass]
rng=random.Random(7)
# round1 grid
grid=list(itertools.product([1,1.5,2],["flash","zoom","shake"],[1.3,1.5],[68,84],[1.0,1.3],[4]))
rng.shuffle(grid); batch=grid[:12]
history=[]
for rnd in range(3):
    print(f"--- round {rnd+1} batch {len(batch)}",flush=True)
    for j,p in enumerate(batch):
        out=OUT/f"cand-r{rnd+1}-{j}.mp4"
        total,n=render(p,out); s,win=score(out)
        rec={"round":rnd+1,"params":{"beats_per_clip":p[0],"transition":p[1],"saturation":p[2],"caption_size":p[3],"speed":p[4],"bass_db":p[5]},
             "score":s,"windows":win,"duration":round(total,2),"segments":n,"file":out.name}
        history.append(rec); print(rec,flush=True)
    # retrain creator: params -> score label
    X=np.array([feats((h["params"]["beats_per_clip"],h["params"]["transition"],h["params"]["saturation"],h["params"]["caption_size"],h["params"]["speed"],h["params"]["bass_db"])) for h in history])
    y=np.array([h["score"] for h in history])
    model=ExtraTreesRegressor(n_estimators=300,random_state=rnd).fit(X,y)
    # retrain taste with candidate windows labelled by their score (self-distillation, logged)
    # (kept separate: TASTE2 for reporting only, selection uses original to avoid drift)
    cand=list(itertools.product([0.75,1,1.25,1.5,2],["flash","zoom","shake","none"],[1.2,1.35,1.5,1.65],[60,72,84,96],[0.85,1.0,1.15,1.3,1.5],[2,4,6]))
    seen={tuple(feats((h["params"]["beats_per_clip"],h["params"]["transition"],h["params"]["saturation"],h["params"]["caption_size"],h["params"]["speed"],h["params"]["bass_db"]))) for h in history}
    cand=[c for c in cand if tuple(feats(c)) not in seen]
    pred=model.predict(np.array([feats(c) for c in cand]))
    order=np.argsort(-pred)
    # exploit top + explore random
    batch=[cand[i] for i in order[:7]]+[cand[i] for i in rng.sample(range(len(cand)),3)]
    print("predicted next best",[round(float(pred[i]),2) for i in order[:7]],flush=True)
    (OUT/"loop-history.json").write_text(json.dumps(history,indent=1))
best=max(history,key=lambda h:h["score"])
print("BEST",best)
shutil.copy(OUT/best["file"],OUT/"best-edit.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","scale=360:-2","-c:v","libx264","-preset","veryfast","-crf","27","-c:a","aac","-movflags","+faststart",str(OUT/"best-edit-small.mp4")],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","fps=1,scale=180:320,tile=4x3","-frames:v","1",str(OUT/"best-edit-sheet.jpg")],check=True)
(OUT/"loop-history.json").write_text(json.dumps({"history":history,"best":best},indent=1))
