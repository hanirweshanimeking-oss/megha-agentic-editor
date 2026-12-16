#!/usr/bin/env python3
"""Train Megha editing taste/energy scorer (real model, CPU).
Data: our own reels with known user verdicts + frame-domain degradations of good
edits (freeze/black/desaturate/blur/slow/no-bass) labelled low, originals high.
Features per 2s window: motion, cuts, static, black, saturation, brightness,
sharpness, caption-edge proxy, audio RMS/bass, beat-offset proxy.
Model: sklearn HistGradientBoostingRegressor -> score 0-10.
Benchmark: held-out split by source+degradation group; ranking Raiden vs Gojo
vs baseline see_video score (Gojo 9.2 > Raiden 8.9, wrong).
Run: ~/workspace/tools/megha-editor/.venv-beats/bin/python train_edit_model.py
"""
import json, pickle, subprocess, sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, r2_score

HOME = Path.home(); OUT = HOME/"workspace/your_files/ai-model-training"; OUT.mkdir(parents=True, exist_ok=True)
YF = HOME/"workspace/your_files"
# (path, label score 0-10, source-note) labels from user verdicts / eye scores
VIDEOS = [
 ("master-system-video/v2/raiden-v2-small.mp4", 7.5, "user uploaded/approved, eye 7.5"),
 ("trend-edit-now/raiden-close-eyes-trend-small.mp4", 7.0, "trend edit taste PASS"),
 ("pro-editor-demo/pro-demo-small.mp4", 6.5, "pro demo"),
 ("like-this-reel/DfC-edit-small.mp4", 6.0, "glowing eyes recreation"),
 ("ayanokoji-series/day1-small-bg.mp4", 6.5, "published series"),
 ("ayanokoji-series/day3-small-bg.mp4", 6.5, "published series"),
 ("master-system-video/gojo-master-small.mp4", 1.0, "USER 1% of expectations"),
 ("megha-editor-app-test/bench-20s-small.mp4", 2.5, "bench, rotated/wrong-char contamination"),
 ("fast-animation-test2/tiffin-chor-small.mp4", 2.0, "user: not good"),
 ("master-animated-test/master-animated-test-small.mp4", 2.0, "user: not good"),
]
FEATS = ["motion_mean","motion_max","motion_std","hook_motion","cut_rate","cut_strength",
 "static_ratio","black_ratio","white_ratio","saturation","brightness","sharpness",
 "caption_edge","colour_var","audio_rms","bass_ratio","energy_rise"]

def probe(p):
    r=subprocess.run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)],capture_output=True,text=True)
    d=json.loads(r.stdout); v=next(s for s in d["streams"] if s["codec_type"]=="video")
    return float(d["format"]["duration"]), v["width"], v["height"]

def frames(p, dur, fps=4, w=144):
    _,W,H=probe(p); h=int(round(w*H/W/2)*2)
    r=subprocess.run(["ffmpeg","-v","error","-i",str(p),"-vf",f"fps={fps},scale={w}:{h}",
      "-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True)
    buf=np.frombuffer(r.stdout,dtype=np.uint8); n=len(buf)//(w*h*3)
    return buf[:n*w*h*3].reshape(n,h,w,3).astype(np.float32), fps

def audio_feats(p, dur):
    r=subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True)
    a=np.frombuffer(r.stdout,dtype=np.float32)
    if len(a)<8000: return np.zeros((max(1,int(dur)),2),dtype=np.float32)
    out=[]
    for s in range(int(dur)):
        seg=a[s*8000:(s+1)*8000]
        if len(seg)<100: out.append([0,0]); continue
        rms=float(np.sqrt((seg**2).mean()))
        spec=np.abs(np.fft.rfft(seg*np.hanning(len(seg)))); freqs=np.fft.rfftfreq(len(seg),1/8000)
        bass=float(spec[freqs<200].sum()/max(spec.sum(),1e-9))
        out.append([rms,bass])
    return np.array(out,dtype=np.float32)

def window_feats(buf, fps, au, t0, win=2.0):
    i0,i1=int(t0*fps),min(len(buf),int((t0+win)*fps))
    if i1-i0<4: return None
    f=buf[i0:i1]; gray=f.mean(axis=3)
    diff=np.abs(np.diff(gray,axis=0)).mean(axis=(1,2)) if len(f)>1 else np.array([0.])
    mx,mn=f.max(axis=3),f.min(axis=3); sat=((mx-mn)/np.maximum(mx,1)).mean()
    bright=gray.mean(); sharp=np.abs(np.diff(gray,axis=2)).mean()
    bottom=gray[:,int(gray.shape[1]*0.65):,:]
    caption_edge=float((np.abs(np.diff(bottom,axis=2))>40).mean())
    secs=au[int(t0):int(t0+win)] if len(au) else np.zeros((1,2))
    rms=float(secs[:,0].mean()) if len(secs) else 0; bass=float(secs[:,1].mean()) if len(secs) else 0
    half=len(diff)//2 or 1
    return [float(diff.mean()),float(diff.max()),float(diff.std()),float(diff[:4].max()),
      float((diff>28).mean()*fps),float(diff[diff>28].mean()) if (diff>28).any() else 0,
      float((diff<1.2).mean()),float((bright<18) if False else (gray.mean(axis=(1,2))<18).mean()),
      float((gray.mean(axis=(1,2))>235).mean()),float(sat),float(bright),float(sharp),
      caption_edge,float(f.reshape(len(f),-1,3).mean(axis=1).std()),rms,bass,
      float(diff[half:].mean()-diff[:half].mean())]

def degrade(buf, kind, rng):
    b=buf.copy()
    if kind=="freeze":  # hold every frame 1s: static, no energy
        for i in range(len(b)): b[i]=b[(i//4)*4]
    elif kind=="black": b[::3]=0
    elif kind=="desat_dark":
        g=b.mean(axis=3,keepdims=True); b=(g*0.85+b*0.15)*0.55
    elif kind=="blur":  # downscale-up in numpy blocks
        small=b[:,::6,::6,:]; b=np.repeat(np.repeat(small,6,axis=1),6,axis=2)[:,:b.shape[1],:b.shape[2],:]
    elif kind=="slow_repeat":
        idx=np.minimum((np.arange(len(b))*0.4).astype(int),len(b)-1); b=b[idx]
    return b

def build():
    X,y,groups,meta=[],[],[],[]
    rng=np.random.default_rng(7)
    for rel,label,note in VIDEOS:
        p=YF/rel
        if not p.exists(): print("missing",rel); continue
        dur,_,_=probe(p); buf,fps=frames(p,dur); au=audio_feats(p,dur)
        variants=[("orig",buf,au,label)]
        if label>=6:  # degradations of good edits = bad training examples
            for kind,pen in [("freeze",5.5),("black",5.0),("desat_dark",3.5),("blur",3.0),("slow_repeat",4.5)]:
                variants.append((kind,degrade(buf,kind,rng),au,max(0.5,label-pen)))
            au2=au.copy(); au2[:,1]*=0.1; au2[:,0]*=0.4  # no bass / weak music
            variants.append(("weak_music",buf,au2,label-3.0))
        for kind,b,a,lab in variants:
            t=0.0
            while t+2<=dur:
                fv=window_feats(b,fps,a,t)
                if fv: X.append(fv); y.append(lab); groups.append(rel+"|"+kind); meta.append([rel,kind,round(t,1),lab,note])
                t+=1.0
        print(rel,label,"windows so far",len(X))
    return np.array(X),np.array(y),np.array(groups),meta

def main():
    X,y,groups,meta=build()
    print("dataset",X.shape,"label mean",y.mean())
    gss=GroupShuffleSplit(n_splits=1,test_size=0.25,random_state=3)
    tr,te=next(gss.split(X,y,groups))
    model=HistGradientBoostingRegressor(max_iter=300,learning_rate=0.06,max_depth=4,random_state=3)
    model.fit(X[tr],y[tr]); pred=np.clip(model.predict(X[te]),0,10)
    mae=float(mean_absolute_error(y[te],pred)); r2=float(r2_score(y[te],pred))
    # good/bad AUC-ish accuracy at threshold 5
    acc=float(((pred>=5)==(y[te]>=5)).mean())
    print(f"held-out MAE={mae:.2f} R2={r2:.3f} good/bad acc={acc:.3f} n_test={len(te)}")
    # retrain on all for shipped model
    model.fit(X,y)
    with open(OUT/"edit_taste_model.pkl","wb") as fh:
        pickle.dump({"model":model,"features":FEATS,"version":"1.0","mae":mae,"r2":r2,"acc":acc},fh)
    np.savez(OUT/"dataset.npz",X=X,y=y,groups=groups)
    (OUT/"dataset_meta.json").write_text(json.dumps(meta,indent=1))
    # demo scoring whole videos (mean window score)
    demo={}
    for rel in ["master-system-video/v2/raiden-v2-small.mp4","master-system-video/gojo-master-small.mp4",
                "trend-edit-now/raiden-close-eyes-trend-small.mp4","megha-editor-app-test/bench-20s-small.mp4"]:
        p=YF/rel; dur,_,_=probe(p); buf,fps=frames(p,dur); au=audio_feats(p,dur); scores=[]
        t=0.0
        while t+2<=dur:
            fv=window_feats(buf,fps,au,t)
            if fv: scores.append(float(np.clip(model.predict([fv])[0],0,10)))
            t+=1.0
        demo[rel]={"model_score":round(float(np.mean(scores)),2),"window_scores":[round(s,2) for s in scores]}
        print(rel,demo[rel]["model_score"])
    # best cut moments in raw Raiden clip
    raw=HOME/"workspace/your_files/reels-separated/Genshin-Impact/Raiden-Shogun/raiden-raw-01.mp4"
    best=[]
    if raw.exists():
        dur,_,_=probe(raw); buf,fps=frames(raw,dur); au=audio_feats(raw,dur); cand=[]
        t=0.0
        while t+2<=min(dur,80):
            fv=window_feats(buf,fps,au,t)
            if fv: cand.append((round(t,1),round(float(np.clip(model.predict([fv])[0],0,10)),2),round(fv[0],1)))
            t+=1.0
        cand.sort(key=lambda z:-z[1]); best=cand[:8]
        print("best raw seconds",best)
    report={"dataset_windows":int(len(X)),"videos":len(VIDEOS),"features":FEATS,
      "heldout":{"mae":round(mae,3),"r2":round(r2,3),"good_bad_acc":round(acc,3),"n_test":int(len(te))},
      "baseline_see_video":{"raiden_v2":8.9,"gojo_v1":9.2,"ranking_correct":False},
      "model_demo":demo,"best_raw_raiden_seconds":best,
      "templates_presets_count":len(list((HOME/"workspace/custom-skills/anime-edit-master/templates/presets").glob("*.json"))),
      "note":"Labels: user verdicts + degradations of good edits. Small data; eye-check still wins."}
    (OUT/"benchmark.json").write_text(json.dumps(report,indent=1))
    print(json.dumps(report,indent=1))

if __name__=="__main__": main()
