#!/usr/bin/env python3
import json,subprocess,shutil,itertools
from pathlib import Path
import numpy as np, importlib.util
HOME=Path.home(); OUT=HOME/"workspace/your_files/ai-model-training/creator/v2-100"
CLIP=HOME/"workspace/your_files/reels-separated/Genshin-Impact/Arlecchino/arlecchino-raw-01.mp4"
SONG=next((HOME/"workspace/user/music-pack/extracted/VidMate/download").glob("ADRENALINE*.mp3"))
BPM=129.2; BEAT=60/BPM; FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CAPS=["ARLECCHINO","NO MERCY","FATHER","POWER","UNSTOPPABLE","FINAL FORM","LEGEND","ETERNITY"]
spec=importlib.util.spec_from_file_location("tem",HOME/"workspace/your_files/ai-model-training/train_edit_model.py")
tem=importlib.util.module_from_spec(spec); exec(Path(spec.origin).read_text().split("def build()")[0],tem.__dict__)
from sklearn.ensemble import HistGradientBoostingRegressor,ExtraTreesRegressor
d=np.load(HOME/"workspace/your_files/ai-model-training/dataset.npz"); TASTE=HistGradientBoostingRegressor(random_state=0).fit(d["X"],d["y"])
def score(v):
 dur,_,_=tem.probe(v);buf,fps=tem.frames(v,dur);au=tem.audio_feats(v,dur);ss=[];t=0
 while t+2<=dur:
  f=tem.window_feats(buf,fps,au,t)
  if f:ss.append(float(np.clip(TASTE.predict([f])[0],0,10)))
  t+=1
 return round(float(np.mean(ss)),3),[round(s,2) for s in ss]
# pre-extract eye-checked solo moments
MOMENTS=[24,26,20,14,28,16,30,22,34,36,38,32]
segdir=OUT/"moments";segdir.mkdir(exist_ok=True)
for t in MOMENTS:
 p=segdir/f"m{t}.mp4"
 if not p.exists():
  subprocess.run(["ffmpeg","-y","-v","error","-ss",str(t),"-i",str(CLIP),"-t","2.2","-vf","scale=540:960:force_original_aspect_ratio=increase,crop=540:960,fps=30","-an","-c:v","libx264","-preset","ultrafast","-crf","18",str(p)],check=True)
def render(order,dur_target,song_start,sat,cap_size,speed,out,shake_amp=10):
 seg=round(1.5*BEAT,3);n=max(8,round(dur_target/seg));total=seg*n
 tmp=OUT/"tmp2";shutil.rmtree(tmp,ignore_errors=True);tmp.mkdir();parts=[]
 for i in range(n):
  t=order[i%len(order)] if i<n-1 else order[0];cap=CAPS[i%len(CAPS)] if i<n-1 else "ARLECCHINO"
  cap_eff=min(cap_size,int(430/max(1,len(cap))*1.35))
  shake=f"crop=516:918:x='12+{shake_amp}*sin(n*2.3)':y='21+{shake_amp}*cos(n*1.9)',scale=540:960," if i>=3 else ""
  vf=(f"setpts=PTS/{speed},fps=30,trim=duration={seg},setpts=PTS-STARTPTS,{shake}"
      f"eq=saturation={sat}:contrast=1.12,hue=h=-8,unsharp=5:5:0.6,"
      f"drawtext=fontfile={FONT}:text='{cap}':fontsize='{cap_eff}+16*exp(-7*t)':fontcolor=white:borderw=4:bordercolor=black@0.85:shadowcolor=red@0.8:shadowx=3:shadowy=3:x=(w-text_w)/2:y=h*0.76-18*exp(-7*t),vignette=PI/5,format=yuv420p")
  part=tmp/f"s{i:02d}.mp4"
  subprocess.run(["ffmpeg","-y","-v","error","-i",str(segdir/f"m{t}.mp4"),"-vf",vf,"-r","30","-an","-c:v","libx264","-preset","ultrafast","-crf","19",str(part)],check=True);parts.append(part)
 lst=tmp/"list.txt";lst.write_text("".join(f"file '{x}'\n" for x in parts))
 subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(lst),"-ss",str(song_start),"-i",str(SONG),"-t",str(total),"-map","0:v","-map","1:a","-af","loudnorm=I=-13:TP=-1.2,bass=g=3","-c:v","libx264","-preset","ultrafast","-crf","20","-c:a","aac","-movflags","+faststart",str(out)],check=True)
 return total,n
orders={"mixed":[24,26,20,14,28,16,30,22,34,36,38,32],
"action":[24,26,28,30,24,26,28,20,34,30],
"face":[14,20,22,34,36,38,14,20,32,28],
"actionface":[24,14,26,20,28,34,30,22,36,38]}
cands=[]
for sat,cap,sp in [(1.7,110,1.3),(1.55,96,1.3),(1.6,96,1.45),(1.45,96,1.3)]:
 cands.append(("actionface",orders["actionface"],10.5,54.3,sat,cap,sp))
hist=[]
for j,(name,order,dur,ss,sat,cap,sp) in enumerate(cands):
 out=OUT/f"cand-r5-{j}.mp4";total,n=render(order,dur,ss,sat,cap,sp,out);s,win=score(out)
 rec={"round":5,"order":name,"duration":round(total,2),"song_start":ss,"saturation":sat,"caption_size":cap,"speed":sp,"score":s,"windows":win,"file":out.name}
 hist.append(rec);print(rec,flush=True)
# retrain creator on all labels (round1 history + round3)
prev=json.loads((OUT/"loop-history.json").read_text())
if isinstance(prev,dict):prev=prev["history"]
allh=prev+hist
(OUT/"loop-history-all.json").write_text(json.dumps(allh,indent=1))
best=max(hist,key=lambda h:h["score"]);print("BEST5",best)
shutil.copy(OUT/best["file"],OUT/"best-edit.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","scale=360:-2","-c:v","libx264","-preset","veryfast","-crf","27","-c:a","aac","-movflags","+faststart",str(OUT/"best-edit-small.mp4")],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",str(OUT/"best-edit.mp4"),"-vf","fps=1,scale=180:320,tile=4x3","-frames:v","1",str(OUT/"best-edit-sheet.jpg")],check=True)
(OUT/"best.json").write_text(json.dumps(best,indent=1))
