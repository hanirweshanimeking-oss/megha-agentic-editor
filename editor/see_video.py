#!/usr/bin/env python3
"""Megha see-video: mp4 -> full details report (simple words).

Measures (no guessing): duration/res/fps, cuts+timing, motion/energy curve,
static spans, colours/brightness/saturation, loudness, BPM/beats (librosa),
drop, bass, OCR caption text+timing (RapidOCR), transcript (faster-whisper),
frame sheet, loop similarity, taste score.
Agent then eye-checks the sheet and fills: character, action timeline
(body/expression/camera per timestamp), transition audit (type, on beat?,
on action?, nice/bad why), scene-by-scene summary + meaning.
Usage: see_video.py VIDEO [--out DIR] [--no-asr] [--rea]
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, **kw)

def probe(path):
    r = run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(path)])
    d = json.loads(r.stdout); v = next(s for s in d["streams"] if s["codec_type"]=="video")
    a = next((s for s in d["streams"] if s["codec_type"]=="audio"), None)
    fps = eval(v.get("avg_frame_rate","30/1")) or 30
    return {"duration_s": round(float(d["format"]["duration"]),2),
            "width": v["width"], "height": v["height"], "fps": round(fps,2),
            "size_mb": round(int(d["format"]["size"])/1e6,2),
            "audio": bool(a), "audio_codec": a["codec_name"] if a else None}

def frames(path, dur, outdir, fps=4, w=180):
    """Sample frames; return arrays + per-frame stats."""
    raw = run(["ffmpeg","-v","error","-i",str(path),"-vf",f"fps={fps},scale={w}:-2",
               "-f","rawvideo","-pix_fmt","rgb24","-"], )
    # height from first probe of scaled: recompute via ffprobe on filter is messy; infer from bytes
    return raw.stdout

def sample(path, meta, fps=4, w=180):
    h = int(round(w*meta["height"]/meta["width"]/2)*2)
    p = subprocess.run(["ffmpeg","-v","error","-i",str(path),"-vf",f"fps={fps},scale={w}:{h}",
                        "-f","rawvideo","-pix_fmt","rgb24","-"], capture_output=True)
    buf = np.frombuffer(p.stdout, dtype=np.uint8)
    n = len(buf)//(w*h*3); buf = buf[:n*w*h*3].reshape(n,h,w,3)
    times = [round(i/fps,2) for i in range(n)]
    return buf, times

def analyse_frames(buf, times):
    f = buf.astype(np.float32)
    gray = f.mean(axis=3)
    diff = np.zeros(len(buf)); 
    if len(buf)>1: diff[1:] = np.abs(gray[1:]-gray[:-1]).mean(axis=(1,2))
    bright = gray.mean(axis=(1,2))
    mx, mn = f.max(axis=3), f.min(axis=3)
    sat = ((mx-mn)/np.maximum(mx,1)).mean(axis=(1,2))
    # motion centroid shift (camera/action direction proxy)
    cent = []
    for i in range(1,len(buf)):
        d = np.abs(gray[i]-gray[i-1]); d[d<18]=0
        ys,xs = np.mgrid[0:d.shape[0],0:d.shape[1]]
        tot = d.sum()
        cent.append([round(float((xs*d).sum()/tot/d.shape[1]),2) if tot else .5,
                     round(float((ys*d).sum()/tot/d.shape[0]),2) if tot else .5])
    # cuts: diff peak well above local median
    med = np.median(diff[1:]) if len(diff)>2 else 0
    thr = max(16.0, med*1.35)
    cuts = []
    for i in range(1,len(buf)):
        peak = diff[i]>=diff[i-1] and (i+1>=len(buf) or diff[i]>=diff[i+1]*0.85)
        if diff[i]>=thr and peak and (not cuts or times[i]-cuts[-1]["t"]>=0.34):
            cuts.append({"t":times[i],"strength":round(float(diff[i]),1)})
    # static spans: motion < 1.2 for >=0.75s
    static=[]; start=None
    for i,t in enumerate(times):
        low = diff[i]<1.2
        if low and start is None: start=t
        if (not low or i==len(times)-1) and start is not None:
            end=t; 
            if end-start>=0.75: static.append({"start":start,"end":end})
            start=None
    # dominant colours overall (quantised)
    px = buf[::max(1,len(buf)//40)].reshape(-1,3)
    q = (px//32*32+16)
    cols, counts = np.unique(q,axis=0,return_counts=True)
    top = cols[np.argsort(-counts)[:5]]
    palette = ["#%02x%02x%02x"%tuple(c) for c in top]
    # energy per second
    per_sec={}
    for t,d in zip(times,diff): per_sec.setdefault(int(t),[]).append(float(d))
    energy=[{"t":s,"motion":round(float(np.mean(v)),1)} for s,v in sorted(per_sec.items())]
    # loop: first vs last frame similarity
    loop = round(float(1-np.abs(gray[0]-gray[-1]).mean()/255),3) if len(buf)>1 else 0
    return {"cuts":cuts,"cut_count":len(cuts),"cut_threshold":round(float(thr),1),
            "motion_mean":round(float(diff[1:].mean()),2) if len(diff)>1 else 0,
            "motion_max":round(float(diff.max()),1),
            "brightness_mean":round(float(bright.mean()),1),
            "saturation_mean":round(float(sat.mean()),3),
            "palette":palette,"static_spans":static,"energy_per_sec":energy,
            "loop_similarity":loop,"black_ratio":round(float((bright<18).mean()),3),"motion_centroid":cent,
            "_diff":[round(float(x),1) for x in diff],"_bright":[round(float(x),0) for x in bright]}

def sheet(path, meta, out, cols=6, rows=4):
    n=cols*rows; step=meta["duration_s"]/n
    imgs=[]
    for i in range(n):
        t=min(step*i+0.05, meta["duration_s"]-0.05)
        p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",str(path),
                          "-frames:v","1","-vf","scale=180:-2","-f","image2pipe","-vcodec","png","-"],
                         capture_output=True)
        from io import BytesIO
        im=Image.open(BytesIO(p.stdout)).convert("RGB")
        d=ImageDraw.Draw(im); d.rectangle([0,0,52,16],fill=(0,0,0))
        d.text((3,3),f"{t:.1f}s",fill=(255,255,0)); imgs.append(im)
    W,H=imgs[0].size; sh=Image.new("RGB",(cols*W,rows*H))
    for i,im in enumerate(imgs): sh.paste(im,((i%cols)*W,(i//cols)*H))
    sh.save(out,quality=88); return str(out)

def audio(path, meta):
    if not meta["audio"]: return {"ok":False}
    r=run(["ffmpeg","-i",str(path),"-af","loudnorm=print_format=json","-f","null","-"])
    m=re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S); loud={}
    if m:
        j=json.loads(m.group(0)); loud={"lufs":float(j["input_i"]),"true_peak":float(j["input_tp"])}
    p=subprocess.run(["ffmpeg","-v","error","-i",str(path),"-ac","1","-ar","22050",
                      "-f","f32le","-"],capture_output=True)
    y=np.frombuffer(p.stdout,dtype=np.float32); sr=22050
    win=sr//4; rms=[float(np.sqrt((y[i:i+win]**2).mean())) if len(y[i:i+win]) else 0
                     for i in range(0,len(y),win)]
    # bass ratio via FFT per 0.5s
    bass=[]
    for i in range(0,len(y),sr//2):
        seg=y[i:i+sr//2]
        if len(seg)<1024: break
        sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)))); fr=np.fft.rfftfreq(len(seg),1/sr)
        bass.append(round(float(sp[(fr>=20)&(fr<150)].sum()/max(sp.sum(),1e-9)),3))
    drop_t,drop_gain=0,0
    for i in range(2,len(rms)):
        g=np.mean(rms[i:i+4])-np.mean(rms[max(0,i-4):i])
        if g>drop_gain: drop_gain,drop_t=g,i*0.25
    return {"ok":True,**loud,"rms_per_0.25s":[round(x,3) for x in rms],
            "bass_ratio_mean":round(float(np.mean(bass)),3) if bass else 0,
            "drop_at_s":round(drop_t,2),"drop_gain":round(float(drop_gain),3)}

OCR_CODE=r'''
import json,sys,subprocess
from rapidocr_onnxruntime import RapidOCR
path,dur=sys.argv[1],float(sys.argv[2]); eng=RapidOCR(); out=[]
steps=max(8,int(dur*2))
for i in range(steps):
    t=dur*i/steps+0.05; f=f"/tmp/see_ocr_{i}.jpg"
    subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",path,"-frames:v","1",
                    "-vf","scale=540:-2",f,"-y"],capture_output=True)
    res,_=eng(f)
    texts=[r[1] for r in res if r[2]>0.55] if res else []
    if texts: out.append({"t":round(t,2),"text":texts})
print(json.dumps({"ok":True,"engine":"rapidocr","frames":out}))
'''

def ocr(path,dur):
    py=ROOT/".venv-cv/bin/python"
    if not py.exists(): return {"ok":False,"error":"venv-cv missing"}
    r=subprocess.run([str(py),"-c",OCR_CODE,str(path),str(dur)],capture_output=True,text=True)
    if r.returncode: return {"ok":False,"error":r.stderr[-500:]}
    d=json.loads(r.stdout.strip().splitlines()[-1])
    # collapse consecutive same text -> caption spans
    spans=[]
    for fr in d["frames"]:
        key=" | ".join(fr["text"])
        if spans and spans[-1]["text"]==key: spans[-1]["end"]=fr["t"]
        else: spans.append({"start":fr["t"],"end":fr["t"],"text":key})
    d["caption_spans"]=spans; return d

def score(meta,fr,au,beats):
    s={}
    cuts_per_s=fr["cut_count"]/max(meta["duration_s"],1)
    s["hook"]=8 if fr["_diff"][1:5] and max(fr["_diff"][1:5])>6 else 5
    s["energy"]=min(10,round(3+fr["motion_mean"]*0.55,1))
    s["pacing"]=min(10,round(4+cuts_per_s*5,1)) if cuts_per_s<2.5 else 7
    s["colour"]=min(10,round(4+fr["saturation_mean"]*14,1))
    s["sound"]=9 if -16<=au.get("lufs",-99)<=-11 else 6
    s["loop"]=round(fr["loop_similarity"]*10,1)
    s["static_penalty"]=-min(3,len(fr["static_spans"]))-round(fr.get("black_ratio",0)*8,1)
    s["total"]=round(max(0,min(10,(s["hook"]+s["energy"]+s["pacing"]+s["colour"]+s["sound"]+s["loop"])/6+s["static_penalty"]*0.3)),1)
    return s

def cut_beat_offsets(cuts,beats):
    if not beats: return []
    out=[]
    for c in cuts:
        b=min(beats,key=lambda x:abs(x-c["t"]))
        out.append({"cut_t":c["t"],"nearest_beat":b,"offset_ms":int((c["t"]-b)*1000)})
    return out

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("video")
    ap.add_argument("--out",default=""); ap.add_argument("--no-asr",action="store_true")
    ap.add_argument("--rea",action="store_true",help="also run rea-video core decompose (slow)")
    a=ap.parse_args(); path=Path(a.video).expanduser()
    out=Path(a.out) if a.out else ROOT/"exports"/("see-"+path.stem)
    out.mkdir(parents=True,exist_ok=True)
    meta=probe(path); buf,times=sample(path,meta); fr=analyse_frames(buf,times)
    au=audio(path,meta)
    beats={}; transcript={}
    try:
        import edit_tools
        wav=out/"audio.wav"
        run(["ffmpeg","-v","error","-y","-i",str(path),"-ac","1","-ar","22050",str(wav)])
        beats=edit_tools.beats_pro(wav)
        if not a.no_asr: transcript=edit_tools.auto_captions(path)
    except Exception as e: beats={"ok":False,"error":str(e)}
    oc=ocr(path,meta["duration_s"])
    sh=sheet(path,meta,out/"sheet.jpg")
    sc=score(meta,fr,au,beats.get("beats",[]))
    rep={"video":str(path),"meta":meta,
         "hook":{"first_frame_motion":fr["_diff"][1:5],"brightness_first_s":fr["_bright"][:4]},
         "cuts":fr["cuts"],"cut_count":fr["cut_count"],
         "cuts_per_sec":round(fr["cut_count"]/meta["duration_s"],2),
         "cut_beat_offsets":cut_beat_offsets(fr["cuts"],beats.get("beats",[])),
         "motion":{"mean":fr["motion_mean"],"max":fr["motion_max"],"energy_per_sec":fr["energy_per_sec"]},
         "static_spans":fr["static_spans"],"black_ratio":fr["black_ratio"],
         "colours":{"palette":fr["palette"],"brightness":fr["brightness_mean"],"saturation":fr["saturation_mean"]},
         "music":{"bpm":beats.get("bpm"),"beats":beats.get("beats",[]),
                  "lufs":au.get("lufs"),"true_peak":au.get("true_peak"),
                  "bass_ratio":au.get("bass_ratio_mean"),"drop_at_s":au.get("drop_at_s")},
         "captions_ocr":oc.get("caption_spans",[]),"ocr_ok":oc.get("ok"),
         "transcript":transcript.get("captions",[]),"transcript_lang":transcript.get("language"),
         "ending":{"loop_similarity":fr["loop_similarity"]},
         "score":sc,"sheet":sh,
         "agent_eye_check":["Open sheet.jpg: name character, expression, body action per timestamp",
           "Action timeline: 'at Xs he/she <action>, camera <move>, expression <..>'",
           "Transition audit per cut: type (hard/flash/zoom/whip/fade), on beat? on action? nice/bad why",
           "Caption style: font/size/position/animation from sheet (OCR gives text+timing)",
           "Scene-by-scene summary + meaning in simple words; what works / what fails"]}
    if a.rea:
        rea=Path.home()/"workspace/custom-skills/rea-video-work/.venv/bin/rea-video"
        r=run([str(rea),"--lang","en","decompose",str(path),"-o",str(out/"rea"),
               "--no-vlm","--no-ocr","--no-asr","--no-speakers","--no-stems","--no-moments","--lang","en"])
        rep["rea"]={"ok":r.returncode==0,"dir":str(out/"rea")}
    (out/"report.json").write_text(json.dumps(rep,indent=1))
    md=render_md(rep); (out/"REPORT.md").write_text(md)
    print(md); print(f"\nSaved: {out}/REPORT.md  sheet: {sh}")

def render_md(r):
    m,mu,sc=r["meta"],r["music"],r["score"]
    lines=[f"# Video details — {Path(r['video']).name}","",
      f"**{m['duration_s']}s · {m['width']}x{m['height']} · {m['fps']}fps · {m['size_mb']}MB**","",
      "## Summary (agent fills after eye-check sheet)","- Scene by scene: see sheet + cuts below.","",
      "## Hook (first 1s)",f"- First-frame motion {r['hook']['first_frame_motion']} (high = action starts immediately)","",
      "## Cuts / transitions",
      f"- {r['cut_count']} cuts ({r['cuts_per_sec']}/s) at: "+", ".join(str(c['t'])+'s' for c in r["cuts"]),
      "- Cut→beat offsets ms: "+", ".join(f"{o['cut_t']}s:{o['offset_ms']:+d}" for o in r["cut_beat_offsets"]),
      "- Transition audit (agent): type + nice/bad why per cut, on action?","",
      "## Action timeline (agent eye-check)","- at Xs: body action, expression, camera move","",
      "## Captions (OCR text + timing)"]
    lines+= [f"- {c['start']}–{c['end']}s: {c['text']}" for c in r["captions_ocr"]] or ["- none read"]
    lines+=["", "## Music",
      f"- BPM {mu['bpm']} · loudness {mu['lufs']} LUFS · bass ratio {mu['bass_ratio']} · drop ~{mu['drop_at_s']}s",
      f"- Transcript: {r['transcript'] or 'no speech'}","",
      "## Colours / energy",
      f"- Palette {' '.join(r['colours']['palette'])} · brightness {r['colours']['brightness']} · saturation {r['colours']['saturation']}",
      "- Energy/sec: "+", ".join(f"{e['t']}s:{e['motion']}" for e in r["motion"]["energy_per_sec"]),
      f"- Static spans: {r['static_spans'] or 'none'}","",
      "## Ending / loop",f"- Loop similarity {r['ending']['loop_similarity']} (1 = last frame = first frame)","",
      "## Score",f"- {sc}","",
      "## What works / what fails (agent fills)","- Works: ","- Fails: "]
    return "\n".join(lines)

if __name__=="__main__": main()
