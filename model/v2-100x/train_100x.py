#!/usr/bin/env python3
"""100x training: 100 model variants (seeds/hyperparams, group-split CV) +
100 boosting-stage epoch curve, on expanded dataset = v1 windows (our reels +
degradations) + viral-reel feature profiles encoded from saved breakdowns.
NO Instagram/YouTube footage or music downloaded. Viral profiles are ESTIMATED
from breakdown text (cut pace, colour, captions, music type) in v1 feature
scale, labelled from engagement in breakdown metadata. Viral ratings come
from an ensemble trained WITHOUT viral data (out-of-sample for viral)."""
import csv, json, pickle
from pathlib import Path
import numpy as np
from sklearn.ensemble import (HistGradientBoostingRegressor, ExtraTreesRegressor,
    RandomForestRegressor, GradientBoostingRegressor)
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, r2_score

HOME=Path.home(); SRC=HOME/"workspace/your_files/ai-model-training"; OUT=SRC/"v2-100x"; OUT.mkdir(parents=True,exist_ok=True)
FEATS=["motion_mean","motion_max","motion_std","hook_motion","cut_rate","cut_strength",
 "static_ratio","black_ratio","white_ratio","saturation","brightness","sharpness",
 "caption_edge","colour_var","audio_rms","bass_ratio","energy_rise"]
# viral profiles estimated from reel-breakdowns/ALL-REELS-BREAKDOWN.md (2026-12-15)
VIRAL=[
 dict(name="Do Bhai Dono Tabahi Pt1 @aitoonsofficial_1m",likes=117229,followers=527480,dur=60,label=9.0,
      note="story, dialogue, beat 5-8s, cliffhanger",
      f=[12,45,12,35,0.4,45,0.25,0,0,0.65,80,7,0.05,45,0.18,0.12,2]),
 dict(name="Quote portraits @amaze_d007",likes=None,followers=194,dur=14,label=7.5,
      note="B/W portraits, 1-1.3s cuts, Montagem, quote overlay; likes not returned",
      f=[35,90,28,70,2.2,80,0.05,0.05,0.02,0.18,95,8,0.07,20,0.30,0.40,5]),
 dict(name="FAST Ayanokoji @charlyanthony09",likes=27823,followers=87805,dur=12.166,label=9.3,
      note="0.8s beat cuts, motion-blur transitions, blue/orange, no text",
      f=[55,130,40,110,3.2,105,0,0,0,0.68,85,8.5,0.01,50,0.32,0.38,10]),
 dict(name="Become Ayanokoji Pt4 @themindnx",likes=None,followers=14265,dur=56,label=8.0,
      note="Hindi voice, static centre, bg cycle 5s, dark/red/blue; likes not returned",
      f=[10,35,10,25,0.3,35,0.45,0.05,0,0.55,60,6.5,0.05,35,0.16,0.10,1]),
 dict(name="Hiyuki ice @nyanu.tt",likes=24694,followers=7107,dur=18,label=9.1,
      note="2s smooth lyric cuts, ice-blue world, glowing eyes hook",
      f=[28,75,20,65,1.2,55,0.05,0,0.03,0.60,110,8,0.06,40,0.28,0.25,4]),
]
d=np.load(SRC/"dataset.npz",allow_pickle=True); X,y,g=d["X"],d["y"],d["groups"].astype(str)
rng=np.random.default_rng(42)
# expanded: viral pseudo-windows (16 jittered windows per viral reel)
Xv,yv,gv=[],[],[]
for v in VIRAL:
    base=np.array(v["f"],dtype=float)
    for i in range(16):
        jitter=base*(1+rng.normal(0,0.08,len(base)))
        jitter[[6,7,8]]=np.clip(jitter[[6,7,8]],0,1)
        Xv.append(jitter); yv.append(v["label"]+rng.normal(0,0.15)); gv.append("viral|"+v["name"])
Xall=np.vstack([X,np.array(Xv)]); yall=np.concatenate([y,np.array(yv)]); gall=np.concatenate([g,np.array(gv)])
print("base",X.shape,"expanded",Xall.shape)

def make_model(seed):
    kind=seed%5; r=np.random.default_rng(seed)
    if kind==0: return "HistGB",HistGradientBoostingRegressor(max_iter=int(r.integers(150,450)),
        learning_rate=float(r.uniform(0.03,0.12)),max_depth=int(r.integers(2,6)),random_state=seed)
    if kind==1: return "ExtraTrees",ExtraTreesRegressor(n_estimators=300,max_depth=int(r.integers(6,16)),
        min_samples_leaf=int(r.integers(1,5)),random_state=seed,n_jobs=2)
    if kind==2: return "RandomForest",RandomForestRegressor(n_estimators=300,max_depth=int(r.integers(6,16)),
        min_samples_leaf=int(r.integers(1,5)),random_state=seed,n_jobs=2)
    if kind==3: return "GradBoost",GradientBoostingRegressor(n_estimators=int(r.integers(150,400)),
        learning_rate=float(r.uniform(0.03,0.1)),max_depth=int(r.integers(2,5)),random_state=seed)
    return "Ridge",make_pipeline(StandardScaler(),Ridge(alpha=float(r.uniform(0.1,50))))

rows=[]; viral_preds=[]; our_groups=sorted(set(x.split("|")[0] for x in g if x.endswith("|orig")))
our_preds={k:[] for k in our_groups}
for seed in range(100):
    name,model=make_model(seed)
    tr,te=next(GroupShuffleSplit(1,test_size=0.25,random_state=seed).split(Xall,yall,gall))
    model.fit(Xall[tr],yall[tr]); pred=np.clip(model.predict(Xall[te]),0,10)
    rows.append(dict(iteration=seed+1,model=name,mae=round(float(mean_absolute_error(yall[te],pred)),4),
        r2=round(float(r2_score(yall[te],pred)),4),
        good_bad_acc=round(float(((pred>=5)==(yall[te]>=5)).mean()),4),n_test=len(te)))
    # rating ensemble: same config retrained on BASE only (viral out-of-sample)
    _,m2=make_model(seed); m2.fit(X,y)
    viral_preds.append(np.clip(m2.predict(np.array([v["f"] for v in VIRAL],dtype=float)),0,10))
    for k in our_groups:
        m=(g==k+"|orig"); our_preds[k].append(float(np.clip(m2.predict(X[m]),0,10).mean()))
    if (seed+1)%20==0: print(seed+1,"done, mean MAE",round(np.mean([r['mae'] for r in rows]),3))
best=min(rows,key=lambda r:r["mae"])
# epoch curve: 100 boosting stages, v1 split seed 3, base data
tr,te=next(GroupShuffleSplit(1,test_size=0.25,random_state=3).split(X,y,g))
gb=GradientBoostingRegressor(n_estimators=100,learning_rate=0.08,max_depth=3,random_state=3).fit(X[tr],y[tr])
curve=[]
for i,(ptr,pte) in enumerate(zip(gb.staged_predict(X[tr]),gb.staged_predict(X[te])),1):
    curve.append(dict(stage=i,train_mae=round(float(mean_absolute_error(y[tr],np.clip(ptr,0,10))),4),
        val_mae=round(float(mean_absolute_error(y[te],np.clip(pte,0,10))),4),
        val_acc=round(float(((np.clip(pte,0,10)>=5)==(y[te]>=5)).mean()),4)))
# final best-config model retrained on expanded data
_,final=make_model(best["iteration"]-1); final.fit(Xall,yall)
with open(OUT/"edit_taste_model_v2.pkl","wb") as fh:
    pickle.dump({"model":final,"features":FEATS,"version":"2.0-100x","best_variant":best},fh)
vp=np.array(viral_preds)
ratings=[]
for i,v in enumerate(VIRAL):
    ratings.append(dict(kind="viral (profile estimated, model never saw it)",name=v["name"],
        likes=v["likes"],followers=v["followers"],duration_s=v["dur"],label_used_in_expanded=v["label"],
        model_rating=round(float(vp[:,i].mean()),2),rating_std=round(float(vp[:,i].std()),2),note=v["note"]))
for k in our_groups:
    lab=float(y[g==k+"|orig"][0])
    ratings.append(dict(kind="ours (measured windows)",name=k,likes=None,followers=None,duration_s=None,
        label_used_in_expanded=lab,model_rating=round(float(np.mean(our_preds[k])),2),
        rating_std=round(float(np.std(our_preds[k])),2),note="user verdict label "+str(lab)))
ratings.sort(key=lambda r:-r["model_rating"])
with open(OUT/"iterations_100.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(OUT/"epoch_curve_100.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(curve[0])); w.writeheader(); w.writerows(curve)
with open(OUT/"ratings.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(ratings[0])); w.writeheader(); w.writerows(ratings)
# simple SVG curve (val MAE per stage + variant MAE)
def svg(series_list,path,title):
    W,H=720,320; allv=[v for s,_ in series_list for v in s]; lo,hi=min(allv),max(allv); pad=(hi-lo)*0.1 or 1; lo-=pad; hi+=pad
    cols=["#2563eb","#dc2626"]
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="100%" height="100%" fill="white"/>',
         f'<text x="20" y="24" font-family="sans-serif" font-size="15">{title}</text>']
    for si,(s,lab) in enumerate(series_list):
        pts=" ".join(f"{40+i*(W-60)/max(1,len(s)-1):.1f},{H-30-(v-lo)/(hi-lo)*(H-70):.1f}" for i,v in enumerate(s))
        out.append(f'<polyline fill="none" stroke="{cols[si%2]}" stroke-width="2" points="{pts}"/>'
                   f'<text x="{W-220}" y="{44+si*18}" font-family="sans-serif" font-size="12" fill="{cols[si%2]}">{lab}</text>')
    out.append(f'<text x="40" y="{H-8}" font-family="sans-serif" font-size="11">1 to 100</text></svg>')
    Path(path).write_text("\n".join(out))
svg([([c["train_mae"] for c in curve],"train MAE"),([c["val_mae"] for c in curve],"val MAE")],
    OUT/"epoch_curve.svg","100 boosting stages - MAE (lower is better)")
svg([([r["mae"] for r in rows],"variant MAE")],OUT/"variants_mae.svg","100 model variants - held-out MAE")
summary=dict(base_windows=int(len(X)),expanded_windows=int(len(Xall)),viral_reels=len(VIRAL),
  variants=100,mean_mae=round(float(np.mean([r['mae'] for r in rows])),4),
  mean_r2=round(float(np.mean([r['r2'] for r in rows])),4),
  mean_acc=round(float(np.mean([r['good_bad_acc'] for r in rows])),4),
  best_variant=best,epoch_curve_first=curve[0],epoch_curve_stage50=curve[49],epoch_curve_stage100=curve[99],
  best_stage=min(curve,key=lambda c:c["val_mae"]),ratings=ratings,
  honest_limits=["Viral features ESTIMATED from breakdown text, not measured from footage (no IG/YT download).",
   "Only 5 viral reels, 2 with likes not returned; labels are judgement from engagement, not ground truth.",
   "Our labels: 10 reels user verdicts + degradations; 100 variants share same small data, not 100x more knowledge.",
   "Best-of-100 MAE is selection-biased; mean MAE is the honest number.",
   "Model sees motion/cuts/colour/caption-edge/bass only - no story, character, or hook meaning."])
(OUT/"benchmark_v2.json").write_text(json.dumps(summary,indent=1))
print(json.dumps({k:v for k,v in summary.items() if k!="ratings"},indent=1))
for r in ratings: print(r["model_rating"],r["kind"][:6],r["name"])
