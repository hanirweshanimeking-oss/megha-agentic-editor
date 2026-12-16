#!/usr/bin/env python3
"""Megha Editor - local CapCut/Edits-style video editor for Muse.
Zero-dependency (stdlib + ffmpeg + numpy). Web UI + JSON project + CLI.
Project JSON drives everything; Muse edits the JSON, checks the timeline
in the UI / contact sheet, then exports via ffmpeg.
"""
import argparse, hashlib, json, math, os, re, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

ROOT = Path(__file__).resolve().parent
WORKSPACE = Path.home() / "workspace"
PRESETS_DIR = WORKSPACE / "custom-skills/anime-edit-master/templates/presets"
CLIP_LIBRARY = WORKSPACE / "your_files/reels-separated"
MUSIC_PACK = WORKSPACE / "user/music-pack/extracted"
CACHE = ROOT / ".cache"; CACHE.mkdir(exist_ok=True)
(ROOT / "projects").mkdir(exist_ok=True); (ROOT / "exports").mkdir(exist_ok=True)

TRANSITIONS = ["fade","fadeblack","fadewhite","slideleft","slideright","slideup","slidedown",
 "smoothleft","smoothright","smoothup","smoothdown","circleopen","circleclose","radial",
 "zoomin","squeezeh","squeezev","hblur","pixelize","diagtl","diagbr","wipeleft","wiperight",
 "coverleft","coverright","revealleft","revealright","dissolve","distance","hlwind","hrwind"]
EFFECTS = ["none","push-in","punch-zoom","shake","flash-in","slow-mo","speed-ramp","vignette","bw","warm","cool"]
CAPTION_STYLES = ["pop-bold","lyrics-glow","minimal","karaoke","hook-big"]

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"cmd failed: {' '.join(map(str,cmd[:6]))}...\n{r.stderr[-1500:]}")
    return r

def probe(path):
    r = run(["ffprobe","-v","quiet","-print_format","json","-show_format","-show_streams",str(path)])
    d = json.loads(r.stdout); fmt = d.get("format",{})
    v = next((s for s in d.get("streams",[]) if s["codec_type"]=="video"),{})
    return {"duration": float(fmt.get("duration",0)), "width": v.get("width"), "height": v.get("height"),
            "fps": eval(v.get("avg_frame_rate","0/1")) if v.get("avg_frame_rate") not in (None,"0/0") else 0}

# ---------- beat detection (numpy onset flux + autocorr tempo) ----------
def detect_beats(path, max_s=120):
    import numpy as np
    sr = 22050
    raw = subprocess.run(["ffmpeg","-v","quiet","-t",str(max_s),"-i",str(path),
        "-ac","1","-ar",str(sr),"-f","f32le","-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    if len(x) < sr: return {"bpm":0,"beats":[],"confidence":0}
    hop, win = 512, 1024
    frames = [x[i:i+win] for i in range(0, len(x)-win, hop)]
    energy = np.array([np.sqrt(np.mean(f*f)+1e-9) for f in frames])
    flux = np.maximum(0, np.diff(energy)); flux = flux - flux.mean()
    fps_f = sr/hop
    best = (0,0)
    for bpm in np.arange(70, 181, 0.5):
        lag = int(round(60/bpm*fps_f))
        if lag >= len(flux): continue
        score = np.dot(flux[:-lag], flux[lag:]) / (len(flux)-lag)
        # prefer common phonk tempos slightly
        if score > best[1]: best = (bpm, score)
    bpm = float(best[0]); period = 60/bpm
    # phase: maximise flux at beat positions
    best_phase, best_s = 0, -1
    for ph in np.arange(0, period, 0.01):
        idx = ((np.arange(ph, len(flux)/fps_f, period))*fps_f).astype(int)
        idx = idx[idx < len(flux)]
        s = flux[idx].sum() if len(idx) else 0
        if s > best_s: best_s, best_phase = s, ph
    dur = len(x)/sr
    beats = [round(float(t),3) for t in np.arange(best_phase, dur, period)]
    return {"bpm": round(bpm,1), "beats": beats, "period": round(period,4),
            "phase": round(float(best_phase),3), "duration": round(dur,2)}

def waveform(path, points=400):
    import numpy as np
    sr = 8000
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",str(path),"-ac","1","-ar",str(sr),
        "-f","f32le","-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    if len(x)==0: return []
    chunks = np.array_split(np.abs(x), points)
    return [round(float(c.max()) if len(c) else 0,3) for c in chunks]

def thumbnail(path, t=0.5, w=160):
    key = hashlib.md5(f"{path}|{t}|{w}".encode()).hexdigest()
    out = CACHE / f"thumb-{key}.jpg"
    if not out.exists() or out.stat().st_mtime < Path(path).stat().st_mtime:
        subprocess.run(["ffmpeg","-v","quiet","-y","-ss",str(t),"-i",str(path),"-frames:v","1",
            "-vf",f"scale={w}:-2",str(out)], capture_output=True)
    return out

# ---------- project helpers ----------
def default_project(name="untitled"):
    return {"name":name,"width":540,"height":960,"fps":30,
      "audio":{"path":"","offset":0,"volume":1.0,"bass_boost_db":0,"bpm":0,"beats":[]},
      "clips":[],"captions":[],"hook":{"text":"","duration":1.0},
      "preset":"","grade":{"contrast":1.1,"saturation":1.25,"brightness":0}}

def clip_duration(c): return max(0.05,(c["out"]-c["in"])/c.get("speed",1.0))

def snap_to_beats(project, start_beat=0):
    """Set clip out-points so transition centres land exactly on beats."""
    beats = project.get("audio",{}).get("beats",[])
    clips = project["clips"]
    if not beats or not clips: return project
    base = beats[start_beat-1] if start_beat > 0 else 0.0
    bounds = [b-base for b in beats[start_beat:start_beat+len(clips)-1]]
    prev_t = 0.0; cursor = 0.0
    for i,c in enumerate(clips):
        if i < len(bounds):
            target_dur = bounds[i] - cursor + (prev_t if i>0 else 0)
            # d_i such that centre of transition i == bounds[i]; see renderer math
            target_dur = max(0.2, target_dur)
            c["out"] = round(c["in"] + target_dur*c.get("speed",1.0),3)
            cursor = bounds[i]
            prev_t = c.get("transition",{}).get("duration",0.18)
    return project

def apply_preset(project, preset_name):
    p = json.loads((PRESETS_DIR/f"{preset_name}.json").read_text())
    project["preset"] = preset_name
    if "grade" in p: project["grade"].update({k:v for k,v in p["grade"].items() if isinstance(v,(int,float))})
    trans = p.get("transitions") or ["slideleft","slideright"]
    td = p.get("transition_s",0.18)
    for i,c in enumerate(project["clips"]):
        c["transition"] = {"type": trans[i % len(trans)], "duration": td}
        if p.get("push_in") and c.get("effect","none")=="none": c["effect"]="push-in"
    if p.get("audio",{}).get("bass_boost_db"):
        project["audio"]["bass_boost_db"] = p["audio"]["bass_boost_db"]
    return project

# ---------- renderer ----------
def segment_filter(c, W, H, fps, grade):
    dur = clip_duration(c); speed = c.get("speed",1.0)
    f = [f"trim=start={c['in']}:end={c['out']}", "setpts=(PTS-STARTPTS)/"+str(speed),
         f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}", f"fps={fps}"]
    eff = c.get("effect","none"); frames = max(1,int(dur*fps))
    if eff=="push-in":
        f.append(f"zoompan=z='min(1+0.12*on/{frames},1.12)':d=1:s={W}x{H}:fps={fps}")
    elif eff=="punch-zoom":
        f.append(f"zoompan=z='1+0.25*exp(-on/6)':d=1:s={W}x{H}:fps={fps}")
    elif eff=="shake":
        f += [f"scale={int(W*1.08)}:{int(H*1.08)}",
              f"crop={W}:{H}:x='(in_w-out_w)/2+10*sin(2*PI*t*13)':y='(in_h-out_h)/2+8*cos(2*PI*t*17)'"]
    elif eff=="flash-in":
        f.append("eq=brightness='0.35*exp(-t*9)':eval=frame")
    elif eff=="bw": f.append("hue=s=0")
    elif eff=="warm": f.append("colorbalance=rs=.15:bs=-.15")
    elif eff=="cool": f.append("colorbalance=rs=-.1:bs=.18")
    g = grade or {}
    f.append(f"eq=contrast={g.get('contrast',1.1)}:saturation={g.get('saturation',1.25)}:brightness={g.get('brightness',0)}")
    if eff=="vignette" or g.get("vignette"): f.append("vignette=PI/4.5")
    f.append("format=yuv420p")
    return ",".join(f)

def ass_escape(s): return s.replace("\\","").replace("{","").replace("}","").replace("\n","\\N")
def ts_ass(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_ass(project, path):
    W,H = project["width"], project["height"]
    styles = {
      "pop-bold":  f"Style: cap,DejaVu Sans,{int(H*0.055)},&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,{int(H*0.16)},1",
      "lyrics-glow":f"Style: cap,DejaVu Sans,{int(H*0.045)},&H00FFFFFF,&H0000FFFF,&H00FF00FF,&H80000000,-1,-1,0,0,100,100,0,0,1,3,3,2,40,40,{int(H*0.14)},1",
      "minimal":   f"Style: cap,DejaVu Sans,{int(H*0.035)},&H00FFFFFF,&H0000FFFF,&H00000000,&H60000000,0,0,0,0,100,100,0,0,1,2,1,2,40,40,{int(H*0.10)},1",
      "karaoke":   f"Style: cap,DejaVu Sans,{int(H*0.05)},&H0000FFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,{int(H*0.16)},1",
      "hook-big":  f"Style: cap,DejaVu Sans,{int(H*0.075)},&H00FFFFFF,&H0000FFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,2,8,40,40,{int(H*0.08)},1",
    }
    lines = ["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","",
      "[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding"]
    # one style per used caption style, named cap-<style>
    used = {c.get("style","pop-bold") for c in project.get("captions",[])} | {"hook-big"}
    for st in used:
        lines.append(styles.get(st,styles["pop-bold"]).replace("Style: cap,",f"Style: cap-{st},"))
    lines += ["","[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    hook = project.get("hook",{})
    if hook.get("text"):
        lines.append(f"Dialogue: 0,{ts_ass(0)},{ts_ass(hook.get('duration',1.0))},cap-hook-big,,0,0,0,,{{\\fad(60,120)\\fscx70\\fscy70\\t(0,160,\\fscx100\\fscy100)}}{ass_escape(hook['text'].upper())}")
    for c in project.get("captions",[]):
        st = c.get("style","pop-bold")
        pop = "{\\fad(40,80)\\fscx75\\fscy75\\t(0,130,\\fscx100\\fscy100)}" if st in ("pop-bold","hook-big") else "{\\fad(60,100)}"
        lines.append(f"Dialogue: 0,{ts_ass(c['start'])},{ts_ass(c['end'])},cap-{st},,0,0,0,,{pop}{ass_escape(c['text'])}")
    Path(path).write_text("\n".join(lines))

def export_project(project, out_path, log=print):
    W,H,fps = project["width"],project["height"],project["fps"]
    clips = project["clips"]
    if not clips: raise ValueError("no clips")
    tmp = Path(tempfile.mkdtemp(prefix="megha-edit-"))
    segs, durs = [], []
    for i,c in enumerate(clips):
        seg = tmp/f"seg{i}.mp4"; durs.append(clip_duration(c))
        run(["ffmpeg","-v","error","-y","-i",c["path"],"-vf",
             segment_filter(c,W,H,fps,project.get("grade")),"-an",
             "-c:v","libx264","-preset","veryfast","-crf","19",str(seg)])
        segs.append(seg); log(f"segment {i+1}/{len(clips)} {durs[-1]:.2f}s")
    # xfade chain; transition centre on boundary beat
    inputs = []
    for s in segs: inputs += ["-i",str(s)]
    if len(segs)==1:
        filt = "[0:v]null[vout]"; total = durs[0]
    else:
        parts, prev, cum, tsum = [], "0:v", durs[0], 0.0
        for i in range(len(segs)-1):
            tr = clips[i].get("transition",{"type":"slideleft","duration":0.18})
            td = min(float(tr.get("duration",0.18)), durs[i]/2, durs[i+1]/2)
            offset = cum - tsum - td/2
            label = "vout" if i==len(segs)-2 else f"x{i}"
            parts.append(f"[{prev}][{i+1}:v]xfade=transition={tr.get('type','slideleft')}:duration={td:.3f}:offset={offset:.3f}[{label}]")
            prev, cum, tsum = label, cum+durs[i+1], tsum+td
        filt = ";".join(parts); total = cum-tsum
    # captions
    ass = tmp/"caps.ass"; build_ass(project, ass)
    has_caps = bool(project.get("captions") or project.get("hook",{}).get("text"))
    if has_caps:
        filt += f";[vout]ass={ass}[vcap]"; vlabel="[vcap]"
    else: vlabel="[vout]"
    audio = project.get("audio",{}); cmd = ["ffmpeg","-v","error","-y"]+inputs
    if audio.get("path"):
        cmd += ["-ss",str(audio.get("offset",0)),"-i",audio["path"]]
        ai = len(segs)
        af = f"atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={audio.get('volume',1.0)}"
        if audio.get("bass_boost_db"): af += f",bass=g={audio['bass_boost_db']}"
        af += ",loudnorm=I=-14:TP=-1.5:LRA=11"
        filt += f";[{ai}:a]{af}[aout]"
        cmd += ["-filter_complex",filt,"-map",vlabel,"-map","[aout]","-c:a","aac","-b:a","160k"]
    else:
        cmd += ["-filter_complex",filt,"-map",vlabel,"-an"]
    cmd += ["-c:v","libx264","-preset","veryfast","-crf","19","-r",str(fps),
            "-movflags","+faststart","-t",f"{total:.3f}",str(out_path)]
    run(cmd); log(f"exported {out_path} total {total:.2f}s")
    return {"path":str(out_path),"duration":round(total,2),"clips":len(clips)}

def contact_sheet(project, out_path, cols=6):
    """Timeline visual check: one frame per clip. Parallel + thumbnail cache."""
    from concurrent.futures import ThreadPoolExecutor as _Pool
    clips=project["clips"]
    def grab(c):
        f=thumbnail(c["path"],(c["in"]+c["out"])/2,180)
        return f if f.exists() else None
    with _Pool(max_workers=4) as ex:
        frames=[f for f in ex.map(grab,clips) if f]
    if frames:
        tmp=Path(tempfile.mkdtemp(prefix="megha-sheet-"))
        for i,f in enumerate(frames):
            import shutil as _sh; _sh.copy(f,tmp/f"f{i}.jpg")
        run(["ffmpeg","-v","error","-y","-i",str(tmp/"f%d.jpg"),
             "-filter_complex",f"tile={cols}x{math.ceil(len(frames)/cols)}:margin=4:padding=4",
             "-frames:v","1",str(out_path)])
    return out_path

def thumbnails_parallel(clips):
    from concurrent.futures import ThreadPoolExecutor as _Pool
    with _Pool(max_workers=4) as ex:
        return list(ex.map(lambda c: thumbnail(c["path"],(c["in"]+c["out"])/2),clips))

# ================= v2: all editing-app features (clean-room) =================
IMPORTED_TEMPLATES = ROOT/"templates_imported"; IMPORTED_TEMPLATES.mkdir(exist_ok=True)
LUTS_DIR = ROOT/"luts"; LUTS_DIR.mkdir(exist_ok=True)
VELOCITY_PRESETS = {
 "none":[[0,1],[1,1]], "ramp-up":[[0,0.4],[1,2.2]], "ramp-down":[[0,2.2],[1,0.4]],
 "bullet":[[0,2.0],[0.45,0.25],[0.6,0.25],[1,2.0]], "hero":[[0,0.35],[0.5,1.6],[1,0.35]],
 "flash-in":[[0,3.0],[0.25,0.6],[1,1.0]], "montage-pulse":[[0,1.8],[0.5,0.5],[1,1.8]]}
NAMED_FILTERS = {
 "none":"", "vivid":"eq=saturation=1.45:contrast=1.12", "dark-mood":"curves=preset=darker,eq=saturation=0.9",
 "bright":"curves=preset=lighter", "warm":"colorbalance=rs=.16:bs=-.16,eq=saturation=1.2",
 "cool":"colorbalance=rs=-.1:bs=.18", "bw":"hue=s=0,eq=contrast=1.25", "sepia":"curves=preset=vintage",
 "cel-pop":"eq=saturation=1.5:contrast=1.2,unsharp=5:5:1.2",
 "manga-bw":"hue=s=0,eq=contrast=1.45:brightness=0.03,unsharp=5:5:1.5",
 "neon-night":"eq=saturation=1.6:contrast=1.25,colorbalance=bs=0.18:rs=-0.06",
 "pastel":"eq=saturation=0.75:brightness=0.08:contrast=0.9",
 "golden":"colorbalance=rs=0.16:gs=0.05:bs=-0.16,eq=saturation=1.25",
 "cold-villain":"colorbalance=bs=0.16:rs=-0.1,eq=contrast=1.3:saturation=0.9",
 "retro-80s":"curves=preset=vintage,eq=saturation=1.3,hue=h=8",
 "glow":"split[a][b];[b]gblur=sigma=18,eq=brightness=0.12[bl];[a][bl]blend=all_mode=screen:all_opacity=0.35",
 "grain":"noise=alls=14:allf=t+u", "sharpen":"unsharp=5:5:1.4", "soft":"gblur=sigma=1.4",
 "rgb-split":"rgbashift=rh=6:bh=-6"}
CANVAS_RATIOS = {"9:16":(540,960),"1:1":(720,720),"4:5":(720,900),"16:9":(960,540),"3:4":(720,960)}
TEXT_ANIMS = ["pop","fade","slide-up","bounce","shake","typewriter","karaoke","none"]
MASK_TYPES = ["none","circle","rect","linear-left","linear-right","split-top","split-bottom"]

def _kf(c,prop,default):
    pts=sorted((float(k.get("t",0)),float(k.get(prop,default))) for k in c.get("keyframes",[]) if prop in k)
    return pts
def _piecewise(pts,var,default):
    if not pts: return str(default)
    if len(pts)==1: return str(pts[0][1])
    expr=str(pts[-1][1])
    for (t0,v0),(t1,v1) in reversed(list(zip(pts,pts[1:]))):
        seg=f"({v0}+({v1}-{v0})*clip(({var}-{t0})/{max(t1-t0,1e-6)},0,1))"
        expr=f"if(lt({var},{t1}),{seg},{expr})"
    return f"if(lt({var},{pts[0][0]}),{pts[0][1]},{expr})"
def velocity_points(c):
    v=c.get("velocity")
    if not v: return None
    if isinstance(v,str): return VELOCITY_PRESETS.get(v)
    if isinstance(v,dict):
        if v.get("points"): return [[float(a),float(b)] for a,b in v["points"]]
        return VELOCITY_PRESETS.get(v.get("preset","none"))
    if isinstance(v,list): return [[float(a),float(b)] for a,b in v]
    return None
def _speed_at(pts,frac):
    if frac<=pts[0][0]: return pts[0][1]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        if frac<=x1: return y0+(y1-y0)*((frac-x0)/max(x1-x0,1e-9))
    return pts[-1][1]
def clip_duration(c):  # override: velocity integral + freeze
    src=max(0.05,c["out"]-c["in"]); pts=velocity_points(c)
    if pts and pts!=VELOCITY_PRESETS["none"]:
        n=200; dur=sum((src/n)/max(_speed_at(pts,(i+0.5)/n),0.05) for i in range(n))
    else:
        dur=src/c.get("speed",1.0)
    if c.get("freeze"): dur+=float(c["freeze"].get("duration",0.5))
    return max(0.05,dur)

def ensure_luts():
    specs={"warm.cube":(1.08,1.0,0.88),"cool.cube":(0.9,1.0,1.12),
           "teal-orange.cube":(1.12,0.96,0.9),"faded.cube":(0.94,0.96,0.98)}
    size=17
    for name,(rm,gm,bm) in specs.items():
        p=LUTS_DIR/name
        if p.exists(): continue
        lines=[f'TITLE "{name}"',f"LUT_3D_SIZE {size}"]
        for b in range(size):
            for g in range(size):
                for r in range(size):
                    lines.append(f"{min(1,r/(size-1)*rm):.4f} {min(1,g/(size-1)*gm):.4f} {min(1,b/(size-1)*bm):.4f}")
        p.write_text("\n".join(lines))
    return sorted(p.name for p in LUTS_DIR.glob("*.cube"))
def list_luts(): return ensure_luts()

def _preset_path(name):
    for d in (IMPORTED_TEMPLATES,PRESETS_DIR):
        p=d/f"{name}.json"
        if p.exists(): return p
    raise FileNotFoundError(f"template {name} not found")
def apply_preset(project,preset_name):  # override: imported templates too
    p=json.loads(_preset_path(preset_name).read_text())
    project["preset"]=preset_name
    if "grade" in p: project.setdefault("grade",{}).update({k:v for k,v in p["grade"].items() if isinstance(v,(int,float))})
    trans=p.get("transitions") or ["slideleft","slideright"]; td=p.get("transition_s",0.18)
    for i,c in enumerate(project["clips"]):
        c["transition"]={"type":trans[i%len(trans)],"duration":td}
        if p.get("push_in") and c.get("effect","none")=="none": c["effect"]="push-in"
        if p.get("filter"): c["filter"]=p["filter"]
    if p.get("audio",{}).get("bass_boost_db"): project.setdefault("audio",{})["bass_boost_db"]=p["audio"]["bass_boost_db"]
    if p.get("text",{}).get("hook_s"): project.setdefault("hook",{})["duration"]=p["text"]["hook_s"]
    if p.get("caption_style"):
        for cap in project.get("captions",[]): cap["style"]=p["caption_style"]
    return project
def list_templates():
    out=[]
    for src,d in (("recreated",PRESETS_DIR),("imported",IMPORTED_TEMPLATES)):
        for f in sorted(d.glob("*.json")):
            try: data=json.loads(f.read_text())
            except Exception: continue
            mode=data.get("mode","") or "general"
            out.append({"name":f.stem,"description":data.get("description","")[:160],"mode":mode,
              "category":mode if src=="recreated" else "imported","source":src,
              "transitions":data.get("transitions",[]),"thumb":f"/api/template-thumb?name={f.stem}"})
    return out
def template_thumb(name):
    out=CACHE/f"tpl-{re.sub(r'[^A-Za-z0-9_-]','-',name)}.jpg"
    if out.exists(): return out
    try: data=json.loads(_preset_path(name).read_text())
    except Exception: data={}
    from PIL import Image,ImageDraw
    import colorsys
    h=(hash(name)%360)/360; r,g,b=[int(x*255) for x in colorsys.hsv_to_rgb(h,0.65,0.55)]
    img=Image.new("RGB",(270,480),(r//3,g//3,b//3)); dr=ImageDraw.Draw(img)
    for y in range(480):
        dr.line([(0,y),(270,y)],fill=(int(r*(0.3+y/700)),int(g*(0.3+y/700)),int(b*(0.3+y/700))))
    dr.rectangle([18,60,252,300],outline=(255,255,255),width=3)
    words=name.replace("-"," ").upper().split(); lines=[]; cur=""
    for w in words:
        if len(cur+" "+w)>16: lines.append(cur);cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur)
    y=90
    for ln in lines[:6]: dr.text((28,y),ln,fill=(255,255,255)); y+=26
    dr.text((28,330),str(data.get("mode","template"))[:28],fill=(255,230,150))
    dr.text((28,360),", ".join(data.get("transitions",[])[:3])[:34],fill=(220,240,255))
    dr.text((28,430),"ONE-CLICK APPLY",fill=(255,255,255))
    img.save(out,quality=85); return out
def apply_template(project,name):
    """One-click: preset + beat snap (beats_per_clip) + ending caption."""
    data=json.loads(_preset_path(name).read_text())
    project=apply_preset(project,name)
    beats=project.get("audio",{}).get("beats",[]); bpc=int(data.get("beats_per_clip",1) or 1)
    if beats and project["clips"]:
        period=(beats[1]-beats[0]) if len(beats)>1 else 0.5
        for c in project["clips"]:
            if not velocity_points(c):
                c["out"]=round(c["in"]+bpc*period*c.get("speed",1.0),3)
    if data.get("ending_text"):
        total=sum(clip_duration(c) for c in project["clips"])
        project.setdefault("captions",[]).append({"text":data["ending_text"],
          "start":round(max(0,total-0.9),2),"end":round(total,2),"style":"hook-big","anim":"pop"})
    project["template_applied"]=name
    return project

def _scene_cuts(path):
    r=subprocess.run(["ffmpeg","-v","info","-i",str(path),"-vf",
      "select='gt(scene,0.35)',metadata=print","-an","-f","null","-"],capture_output=True,text=True)
    return [round(float(x),3) for x in re.findall(r"pts_time:([0-9.]+)",r.stderr)]
def _grade_estimate(path,dur):
    try:
        from PIL import Image
        import numpy as np
        sats=[]; brs=[]
        for t in [dur*f for f in (0.2,0.5,0.8)]:
            f=CACHE/f"grade-{hashlib.md5(f'{path}{t}'.encode()).hexdigest()}.jpg"
            subprocess.run(["ffmpeg","-v","quiet","-y","-ss",str(t),"-i",str(path),"-frames:v","1",
                            "-vf","scale=90:-2",str(f)],capture_output=True)
            if f.exists():
                a=np.asarray(Image.open(f).convert("HSV"),dtype=float)
                sats.append(a[:,:,1].mean()/255); brs.append(a[:,:,2].mean()/255)
        sat=float(np.mean(sats)) if sats else 0.4; br=float(np.mean(brs)) if brs else 0.5
        return {"contrast":round(1.05+max(0,0.5-br)*0.3,2),
                "saturation":round(min(1.6,max(0.8,0.7+sat*1.1)),2),
                "brightness":round(max(-0.08,min(0.08,(0.5-br)*0.15)),3)}
    except Exception:
        return {"contrast":1.12,"saturation":1.3,"brightness":0}
def import_template(source,name="",use_rea=True):
    """CapCut/Edits/IG template -> rea breakdown -> notes -> recreated preset.
    Style only. Proprietary template files/links cannot be imported directly:
    user supplies the template VIDEO file (screen-record/export), rea breaks
    it down, we recreate mechanics. No assets/music/fonts/Pro items copied."""
    if str(source).startswith(("http://","https://")):
        return {"ok":False,"error":"Direct CapCut/Edits/IG template links and proprietary template files cannot be imported. "
          "Save/screen-record the template as a video file, then import that file here - rea-video will break it down and recreate the style."}
    path=Path(source)
    if not path.exists(): return {"ok":False,"error":f"file not found: {source}"}
    name=re.sub(r"[^A-Za-z0-9_-]","-",name or path.stem.lower())[:48] or "imported-template"
    info=probe(path); dur=info["duration"]
    beats=detect_beats(path) if dur>1 else {"bpm":0,"beats":[]}
    cuts=_scene_cuts(path); shots=[0.0]+[c for c in cuts if 0.15<c<dur-0.1]
    shot_durs=[round(b-a,3) for a,b in zip(shots,shots[1:]+[dur])]
    rea_notes=""; rea_used=False
    rea_cli=Path.home()/"workspace/custom-skills/rea-video-work/.venv/bin/rea-video"
    if use_rea and rea_cli.exists():
        outdir=IMPORTED_TEMPLATES/f"{name}-rea"
        try:
            r=subprocess.run([str(rea_cli),"--lang","en","decompose",str(path),"-o",str(outdir),
              "--no-vlm","--no-ocr","--no-asr","--no-speakers","--no-stems","--no-moments","--lang","en"],
              capture_output=True,text=True,timeout=900)
            rea_used=(outdir/"breakdown.json").exists() or (outdir/"VIDEO.md").exists()
            if rea_used:
                for fn in ("video/rhythm.md","video/timeline.md","VIDEO.md"):
                    f=outdir/fn
                    if f.exists(): rea_notes+=f"\n\n## rea {fn}\n"+f.read_text(errors="ignore")[:4000]
        except Exception as e:
            rea_notes=f"\nrea-video failed ({e}); fast analysis used."
    period=60/beats["bpm"] if beats.get("bpm") else 0.5
    med=sorted(shot_durs)[len(shot_durs)//2] if shot_durs else period
    bpc=max(1,min(4,round(med/period))) if period else 1
    trans=["smoothleft","smoothright","slideleft","slideright","zoomin","squeezeh"]
    preset={"name":name,"description":f"Imported via rea breakdown of {path.name}: {len(shots)} shots, "
      f"{beats.get('bpm',0)} BPM, recreated mechanics only (no proprietary assets/music/fonts)",
      "mode":"imported","beats_per_clip":bpc,"transition_s":0.18,
      "transitions":[trans[i%len(trans)] for i in range(max(4,min(8,len(shots))))],
      "grade":_grade_estimate(path,dur),"caption_style":"pop-bold","push_in":True,
      "text":{"hook_s":round(min(2.0,max(0.6,shot_durs[0] if shot_durs else 1.0)),2),"pop":True},
      "audio":{"bass_boost_db":4},"source_video":path.name,
      "analysis":{"duration":dur,"bpm":beats.get("bpm",0),"cuts":cuts,"shot_durations":shot_durs,"rea_used":rea_used}}
    (IMPORTED_TEMPLATES/f"{name}.json").write_text(json.dumps(preset,indent=1))
    notes=(f"# Template import notes: {name}\nSource video: {path.name} (style only, nothing copied)\n"
      f"Duration {dur:.2f}s, BPM {beats.get('bpm',0)}, shots {len(shots)}, cuts {cuts}\n"
      f"Shot durations {shot_durs}, beats/clip {bpc}, grade {preset['grade']}\n"
      f"Recreated preset: {name}.json - one-click in Template Gallery.{rea_notes}\n")
    (IMPORTED_TEMPLATES/f"{name}-notes.md").write_text(notes)
    return {"ok":True,"template":name,"preset":preset,"notes":str(IMPORTED_TEMPLATES/f"{name}-notes.md"),
            "rea_used":rea_used}


def parse_subtitles(text):
    caps=[]; blocks=re.split(r"\n\s*\n",text.strip())
    def ts(s):
        s=s.strip().replace(",","."); parts=s.split(":")
        return sum(float(p)*60**i for i,p in enumerate(reversed(parts)))
    for b in blocks:
        m=re.search(r"([0-9:,.]+)\s*-->\s*([0-9:,.]+)",b)
        if not m: continue
        txt=" ".join(l.strip() for l in b[m.end():].splitlines() if l.strip())
        txt=re.sub(r"<[^>]+>","",txt)
        if txt: caps.append({"text":txt,"start":round(ts(m.group(1)),3),
                             "end":round(ts(m.group(2)),3),"style":"pop-bold","anim":"pop"})
    return caps
def auto_captions(path):
    """Local ASR: faster-whisper in .venv-edit (edit_tools), word timestamps."""
    try:
        import edit_tools
        r = edit_tools.auto_captions(path)
        if r.get("ok"):
            return {"available": True, "engine": r["engine"], "language": r.get("language"),
                    "captions": r["captions"], "words": r.get("words", []),
                    "seconds": r.get("seconds")}
    except Exception:
        pass
    try:
        from faster_whisper import WhisperModel
        model=WhisperModel("tiny",device="cpu",compute_type="int8")
        segs,_=model.transcribe(str(path))
        return {"available":True,"engine":"faster-whisper",
          "captions":[{"text":s.text.strip(),"start":round(s.start,3),"end":round(s.end,3),
                       "style":"pop-bold","anim":"karaoke"} for s in segs if s.text.strip()]}
    except ImportError: pass
    except Exception as e: return {"available":False,"captions":[],"error":str(e)}
    try:
        import whisper
        res=whisper.load_model("tiny").transcribe(str(path))
        return {"available":True,"engine":"whisper",
          "captions":[{"text":s["text"].strip(),"start":round(s["start"],3),"end":round(s["end"],3),
                       "style":"pop-bold","anim":"karaoke"} for s in res["segments"]]}
    except ImportError: pass
    except Exception as e: return {"available":False,"captions":[],"error":str(e)}
    return {"available":False,"captions":[],
      "note":"No local ASR installed (faster-whisper/whisper not found, rea ASR extra not installed). "
             "Auto captions OFF honestly - use Import SRT/VTT, or install faster-whisper (free, local) to enable."}
BG_VENV_PY=ROOT/".venv-bg/bin/python"
def bg_removal_status():
    if BG_VENV_PY.exists() and (ROOT/"bg_remove.py").exists():
        return {"available":True,"engine":"ISNet-Anime scaled-model fast presets + mask cache (local CPU, free)","default_quality":"fast","quality_presets":["preview","fast","balanced","quality"],
                "modes":["transparent","green","blur","color:#RRGGBB","image:PATH"],
                "one_click":"UI clip panel BG Remove / CLI bg-remove / POST /api/bg-remove"}
    for mod in ("rembg","mediapipe"):
        try:
            __import__(mod); return {"available":True,"engine":mod}
        except ImportError: continue
    return {"available":False,"note":"rembg venv missing; chroma key still works."}
def bg_remove_clip(path,bg="green",model="isnet-anime",width=540,start=0.0,dur=None,out=None,quality="fast"):
    """One-click AI bg removal via bg_remove.py in .venv-bg (rembg/ISNet-Anime)."""
    src=Path(path); ext=".webm" if bg=="transparent" else ".mp4"
    out=Path(out) if out else ROOT/"exports"/(src.stem[:40]+f"-nobg-{bg.split(':')[0]}{ext}")
    sheet=ROOT/"exports"/(out.stem+"-sheet.jpg")
    cmd=[str(BG_VENV_PY),str(ROOT/"bg_remove.py"),str(src),str(out),
         "--bg",bg,"--model",model,"--width",str(width),"--start",str(start),"--quality",quality,
         "--sheet",str(sheet)]
    if dur: cmd+=["--dur",str(dur)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0: raise RuntimeError("bg-remove failed: "+r.stderr[-1200:])
    res=json.loads(r.stdout.strip().splitlines()[-1])
    res["url"]=f"/exports/{Path(res['path']).name}"
    res["sheet_url"]=f"/exports/{sheet.name}"
    return res

def _ass_color(hexcolor):
    h=str(hexcolor or "#ffffff").lstrip("#")
    if len(h)==6: return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()
    return "&H00FFFFFF"
def build_ass(project,path):  # override: text animations + stickers
    W,H=project["width"],project["height"]
    styles={
      "pop-bold":f"Style: cap,DejaVu Sans,{int(H*0.055)},&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,{int(H*0.16)},1",
      "lyrics-glow":f"Style: cap,DejaVu Sans,{int(H*0.045)},&H00FFFFFF,&H0000FFFF,&H00FF00FF,&H80000000,-1,-1,0,0,100,100,0,0,1,3,3,2,40,40,{int(H*0.14)},1",
      "minimal":f"Style: cap,DejaVu Sans,{int(H*0.035)},&H00FFFFFF,&H0000FFFF,&H00000000,&H60000000,0,0,0,0,100,100,0,0,1,2,1,2,40,40,{int(H*0.10)},1",
      "karaoke":f"Style: cap,DejaVu Sans,{int(H*0.05)},&H0000FFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,{int(H*0.16)},1",
      "hook-big":f"Style: cap,DejaVu Sans,{int(H*0.075)},&H00FFFFFF,&H0000FFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,2,8,40,40,{int(H*0.08)},1"}
    lines=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","",
      "[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding"]
    used={c.get("style","pop-bold") for c in project.get("captions",[])}|{"hook-big"}
    for st in used: lines.append(styles.get(st,styles["pop-bold"]).replace("Style: cap,",f"Style: cap-{st},"))
    lines.append(f"Style: sticker,DejaVu Sans,{int(H*0.05)},&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,5,10,10,10,1")
    lines+=["","[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    def anim_tags(anim,y_frac=0.84):
        x,y=int(W/2),int(H*y_frac)
        return {"pop":"{\\fad(40,80)\\fscx70\\fscy70\\t(0,150,\\fscx108\\fscy108)\\t(150,260,\\fscx100\\fscy100)}",
          "fade":"{\\fad(180,180)}","none":"",
          "slide-up":f"{{\\an2\\move({x},{y+int(H*0.06)},{x},{y},0,280)\\fad(60,100)}}",
          "bounce":"{\\fad(30,80)\\fscx55\\fscy55\\t(0,170,\\fscx118\\fscy118)\\t(170,300,\\fscx96\\fscy96)\\t(300,400,\\fscx100\\fscy100)}",
          "shake":"{\\fad(30,60)\\frz4\\t(0,70,\\frz-4)\\t(70,140,\\frz3)\\t(140,220,\\frz0)}",
          "karaoke":"{\\fad(40,80)}","typewriter":"{\\fad(20,60)}"}.get(anim,"{\\fad(60,100)}")
    hook=project.get("hook",{})
    if hook.get("text"):
        lines.append(f"Dialogue: 0,{ts_ass(0)},{ts_ass(hook.get('duration',1.0))},cap-hook-big,,0,0,0,,{anim_tags(hook.get('anim','pop'),0.12)}{ass_escape(hook['text'].upper())}")
    for c in project.get("captions",[]):
        st=c.get("style","pop-bold"); anim=c.get("anim") or ("pop" if st in ("pop-bold","hook-big") else "fade")
        if anim=="typewriter":
            txt=c["text"]; span=max(0.1,c["end"]-c["start"])
            for i in range(1,len(txt)+1):
                s=c["start"]+span*(i-1)/max(len(txt),1); e=c["start"]+span*i/max(len(txt),1) if i<len(txt) else c["end"]
                lines.append(f"Dialogue: 0,{ts_ass(s)},{ts_ass(e)},cap-{st},,0,0,0,,{anim_tags(anim)}{ass_escape(txt[:i])}")
        elif anim=="karaoke":
            words=c["text"].split(); cs=int(max(10,(c["end"]-c["start"])*100/max(len(words),1)))
            kt=" ".join(f"{{\\k{cs}}}{ass_escape(w)}" for w in words)
            lines.append(f"Dialogue: 0,{ts_ass(c['start'])},{ts_ass(c['end'])},cap-{st},,0,0,0,,{anim_tags(anim)}{kt}")
        else:
            lines.append(f"Dialogue: 0,{ts_ass(c['start'])},{ts_ass(c['end'])},cap-{st},,0,0,0,,{anim_tags(anim)}{ass_escape(c['text'])}")
    for s in project.get("stickers",[]):
        if s.get("type")!="text": continue
        x=int(W*float(s.get("x",0.5))); y=int(H*float(s.get("y",0.25)))
        fs=int(s.get("size",H*0.05)); col=_ass_color(s.get("color","#ffffff"))
        lines.append(f"Dialogue: 1,{ts_ass(s.get('start',0))},{ts_ass(s.get('end',2))},sticker,,0,0,0,,"
          f"{{\\an5\\pos({x},{y})\\fs{fs}\\1c{col}}}{anim_tags(s.get('anim','pop'))[1:-1] if False else ''}{ass_escape(s['text'])}")
    Path(path).write_text("\n".join(lines))

def _mask_png(mask,W,H,tmp):
    from PIL import Image,ImageDraw,ImageFilter
    img=Image.new("L",(W,H),0); dr=ImageDraw.Draw(img)
    t=mask.get("type","circle"); cx,cy=W*float(mask.get("x",0.5)),H*float(mask.get("y",0.5))
    mw,mh=W*float(mask.get("w",0.8)),H*float(mask.get("h",0.6))
    if t=="circle": dr.ellipse([cx-mw/2,cy-mh/2,cx+mw/2,cy+mh/2],fill=255)
    elif t=="rect": dr.rectangle([cx-mw/2,cy-mh/2,cx+mw/2,cy+mh/2],fill=255)
    elif t=="linear-left": dr.rectangle([0,0,W*float(mask.get("w",0.6)),H],fill=255)
    elif t=="linear-right": dr.rectangle([W*(1-float(mask.get("w",0.6))),0,W,H],fill=255)
    elif t=="split-top": dr.rectangle([0,0,W,H*float(mask.get("h",0.5))],fill=255)
    elif t=="split-bottom": dr.rectangle([0,H*(1-float(mask.get("h",0.5))),W,H],fill=255)
    else: dr.rectangle([0,0,W,H],fill=255)
    if mask.get("invert"):
        img=img.point(lambda v:255-v)
    feather=int(mask.get("feather",18))
    if feather>0: img=img.filter(ImageFilter.GaussianBlur(feather/3))
    p=Path(tmp)/f"mask-{hashlib.md5(json.dumps(mask,sort_keys=True).encode()).hexdigest()}.png"
    img.save(p); return p

def _segment_chain(c,pc,W,H,fps,grade,seeked=False):
    """pc: piece {in,out,speed,offset,freeze_dur?}. Returns filter chain (no label)."""
    f=[]
    if pc.get("freeze_dur"):
        _a=0 if seeked else pc['in']
        f+=[f"trim=start={_a}:end={_a+1/fps}","setpts=PTS-STARTPTS",
            "loop=loop=-1:size=1:start=0",f"trim=duration={pc['freeze_dur']}","setpts=PTS-STARTPTS"]
    else:
        _a,_b=(0,pc['out']-pc['in']) if seeked else (pc['in'],pc['out'])
        f+=[f"trim=start={_a}:end={_b}",f"setpts=(PTS-STARTPTS)/{pc.get('speed',1.0)}"]
        if c.get("reverse"): f.append("reverse")
    f.append(f"fps={fps}")
    crop=c.get("crop")
    if crop:
        f.append(f"crop=iw*{crop.get('w',1)}:ih*{crop.get('h',1)}:iw*{crop.get('x',0)}:ih*{crop.get('y',0)}")
    f+=[f"scale={W}:{H}:force_original_aspect_ratio=increase"+(":flags=bilinear" if W<=540 else ""),f"crop={W}:{H}"]
    off=pc.get("offset",0)
    rot_pts=_kf(c,"rotation",0); static_rot=float(c.get("rotate_deg",0) or 0)
    if rot_pts or static_rot:
        expr=_piecewise(rot_pts,f"(t+{off})",0)
        f.append(f"rotate=a='({static_rot}+{expr})*PI/180':ow={W}:oh={H}:c=black")
    scale_pts=_kf(c,"scale",1); x_pts=_kf(c,"x",0); y_pts=_kf(c,"y",0)
    if scale_pts or x_pts or y_pts:
        z=_piecewise(scale_pts,f"(on/{fps}+{off})",1)
        xe=_piecewise(x_pts,f"(on/{fps}+{off})",0); ye=_piecewise(y_pts,f"(on/{fps}+{off})",0)
        f.append(f"zoompan=z='clip({z},0.2,4)':x='iw/2-(iw/zoom/2)+({xe})*{W}':y='ih/2-(ih/zoom/2)+({ye})*{H}':d=1:s={W}x{H}:fps={fps}")
    eff=c.get("effect","none"); dur=max(0.1,(pc["out"]-pc["in"])/pc.get("speed",1.0)); frames=max(1,int(dur*fps))
    if eff=="push-in": f.append(f"zoompan=z='min(1+0.12*on/{frames},1.12)':d=1:s={W}x{H}:fps={fps}")
    elif eff=="punch-zoom": f.append(f"zoompan=z='1+0.25*exp(-on/6)':d=1:s={W}x{H}:fps={fps}")
    elif eff=="shake":
        f+=[f"scale={int(W*1.08)}:{int(H*1.08)}",
            f"crop={W}:{H}:x='(in_w-out_w)/2+10*sin(2*PI*t*13)':y='(in_h-out_h)/2+8*cos(2*PI*t*17)'"]
    elif eff=="flash-in": f.append("eq=brightness='0.35*exp(-t*9)':eval=frame")
    elif eff=="bw": f.append("hue=s=0")
    elif eff=="warm": f.append("colorbalance=rs=.15:bs=-.15")
    elif eff=="cool": f.append("colorbalance=rs=-.1:bs=.18")
    if c.get("filter") and NAMED_FILTERS.get(c["filter"]):
        chain=NAMED_FILTERS[c["filter"]]
        if "split[a][b]" not in chain: f.append(chain)  # glow handled at project stage
    if c.get("lut"):
        lut=Path(c["lut"]); lut=lut if lut.exists() else LUTS_DIR/c["lut"]
        if lut.exists(): f.append(f"lut3d=file='{lut}'")
    g=grade or {}
    f.append(f"eq=contrast={g.get('contrast',1.1)}:saturation={g.get('saturation',1.25)}:brightness={g.get('brightness',0)}")
    if eff=="vignette" or g.get("vignette"): f.append("vignette=PI/4.5")
    return f

def render_segment(c,seg,W,H,fps,grade,tmp,preset='ultrafast',crf='16',threads=2):
    pts=velocity_points(c); pieces=[]
    if c.get("freeze"):
        at=float(c["freeze"].get("at",0.3)); fd=float(c["freeze"].get("duration",0.5))
        src_at=c["in"]+at*c.get("speed",1.0)
        pieces=[{"in":c["in"],"out":src_at,"speed":c.get("speed",1.0),"offset":0},
                {"in":src_at,"out":src_at+1/fps,"speed":1,"offset":at,"freeze_dur":fd},
                {"in":src_at,"out":c["out"],"speed":c.get("speed",1.0),"offset":at+fd}]
        pieces=[p for p in pieces if p.get("freeze_dur") or p["out"]>p["in"]+0.01]
    elif pts and pts!=VELOCITY_PRESETS["none"]:
        n=10; src=c["out"]-c["in"]; off=0.0
        for i in range(n):
            a=c["in"]+src*i/n; b=c["in"]+src*(i+1)/n; sp=max(0.05,_speed_at(pts,(i+0.5)/n))
            pieces.append({"in":a,"out":b,"speed":sp,"offset":off}); off+=(b-a)/sp
    else:
        pieces=[{"in":c["in"],"out":c["out"],"speed":c.get("speed",1.0),"offset":0}]
    piece_files=[]
    for pi,pc in enumerate(pieces):
        pf=Path(tmp)/f"piece-{Path(seg).stem}-{pi}.mp4"
        chain=_segment_chain(c,pc,W,H,fps,grade,seeked=True)
        dur=pc.get("freeze_dur") or max(0.05,(pc["out"]-pc["in"])/pc.get("speed",1.0))
        inputs=["-ss",str(pc["in"]),"-i",c["path"]]; graph_parts=[]; label="fg"
        needs_rgba=bool(c.get("chroma") or (c.get("mask") or {}).get("type","none")!="none")
        chain.append("format=rgba" if needs_rgba else "format=yuv420p")
        graph_parts.append(f"[0:v]{','.join(chain)}[fg]")
        cur="fg"
        if c.get("chroma"):
            ch=c["chroma"]; col=str(ch.get("color","0x00FF00")).replace("#","0x")
            graph_parts.append(f"[{cur}]chromakey={col}:{ch.get('similarity',0.3)}:{ch.get('blend',0.1)}[ck]")
            graph_parts.append(f"color=c={ch.get('bg','black')}:s={W}x{H}:r={fps}:d={dur+0.5}[bg]")
            graph_parts.append(f"[bg][ck]overlay=0:0:format=auto[comp]"); cur="comp"
        mask=c.get("mask") or {}
        if mask.get("type","none")!="none":
            mp=_mask_png(mask,W,H,tmp)
            inputs+=["-loop","1","-i",str(mp)]
            graph_parts.append(f"[1:v]format=gray,scale={W}:{H}[mask]")
            graph_parts.append(f"[{cur}]format=rgba[frgba]")
            graph_parts.append(f"[frgba][mask]alphamerge[masked]")
            graph_parts.append(f"color=c=black:s={W}x{H}:r={fps}:d={dur+0.5}[mbg]")
            graph_parts.append(f"[mbg][masked]overlay=0:0:format=auto[mcomp]"); cur="mcomp"
        op_pts=_kf(c,"opacity",1); static_op=float(c.get("opacity",1) or 1)
        if op_pts or static_op<1:
            expr=_piecewise(op_pts,f"(T+{pc.get('offset',0)})",static_op) if op_pts else str(static_op)
            graph_parts.append(f"color=c=black:s={W}x{H}:r={fps}:d={dur+0.5}[obg]")
            graph_parts.append(f"[{cur}][obg]blend=all_expr='A*clip({expr},0,1)+B*(1-clip({expr},0,1))'[op]"); cur="op"
        graph_parts.append(f"[{cur}]format=yuv420p[vout]")
        run(["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",";".join(graph_parts),
             "-map","[vout]","-an","-t",f"{dur:.3f}","-r",str(fps),
             "-c:v","libx264","-preset",preset,"-crf",crf,"-threads",str(threads),str(pf)])
        piece_files.append(pf)
    if len(piece_files)==1:
        import shutil as _shm; _shm.move(str(piece_files[0]), str(seg))  # cross-device safe
    else:
        lst=Path(tmp)/f"concat-{Path(seg).stem}.txt"
        lst.write_text("".join(f"file '{pf}'\n" for pf in piece_files))
        try:  # same codec params -> stream copy, no re-encode
            run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(lst),
                 "-c","copy",str(seg)])
        except Exception:
            inputs=[]; parts=[]
            for i,pf in enumerate(piece_files): inputs+=["-i",str(pf)]; parts.append(f"[{i}:v]")
            run(["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",
                 "".join(parts)+f"concat=n={len(piece_files)}:v=1:a=0[vout]","-map","[vout]",
                 "-c:v","libx264","-preset",preset,"-crf",crf,str(seg)])
    return seg


def export_project(project,out_path,log=print):  # override v2
    W,H,fps=project["width"],project["height"],project["fps"]; clips=project["clips"]
    if not clips: raise ValueError("no clips")
    ensure_luts()
    tmp=Path(tempfile.mkdtemp(prefix="megha-edit-")); segs=[]; durs=[]
    for i,c in enumerate(clips):
        seg=tmp/f"seg{i}.mp4"; durs.append(clip_duration(c))
        render_segment(c,seg,W,H,fps,project.get("grade"),tmp)
        segs.append(seg); log(f"segment {i+1}/{len(clips)} {durs[-1]:.2f}s")
    inputs=[]
    for s in segs: inputs+=["-i",str(s)]
    parts=[]
    if len(segs)==1:
        parts.append("[0:v]null[vx]"); total=durs[0]; cur="vx"
    else:
        prev,cum,tsum="0:v",durs[0],0.0
        for i in range(len(segs)-1):
            tr=clips[i].get("transition",{"type":"slideleft","duration":0.18})
            td=min(float(tr.get("duration",0.18)),durs[i]/2,durs[i+1]/2)
            offset=cum-tsum-td/2; label="vx" if i==len(segs)-2 else f"x{i}"
            parts.append(f"[{prev}][{i+1}:v]xfade=transition={tr.get('type','slideleft')}:duration={td:.3f}:offset={offset:.3f}[{label}]")
            prev,cum,tsum=label,cum+durs[i+1],tsum+td
        total=cum-tsum; cur="vx"
    # adjustment layers + project filter/LUT
    adj_chain=[]
    for adj in project.get("adjustments",[]):
        g=adj.get("grade",{}); en=f":enable='between(t,{adj.get('start',0)},{adj.get('end',total)})'"
        adj_chain.append(f"eq=contrast={g.get('contrast',1)}:saturation={g.get('saturation',1)}:brightness={g.get('brightness',0)}{en}")
        if adj.get("filter") and NAMED_FILTERS.get(adj["filter"]) and "split" not in NAMED_FILTERS[adj["filter"]]:
            adj_chain.append(NAMED_FILTERS[adj["filter"]]+en)
    if project.get("filter") and NAMED_FILTERS.get(project["filter"]) and "split" not in NAMED_FILTERS[project["filter"]]:
        adj_chain.append(NAMED_FILTERS[project["filter"]])
    if project.get("lut"):
        lut=Path(project["lut"]); lut=lut if lut.exists() else LUTS_DIR/project["lut"]
        if lut.exists(): adj_chain.append(f"lut3d=file='{lut}'")
    if adj_chain:
        parts.append(f"[{cur}]{','.join(adj_chain)}[vadj]"); cur="vadj"
    if project.get("filter")=="glow":
        parts.append(f"[{cur}]split[ga][gb]"); parts.append("[gb]gblur=sigma=18,eq=brightness=0.12[gl]")
        parts.append("[ga][gl]blend=all_mode=screen:all_opacity=0.35[vglow]"); cur="vglow"
    # overlays / PIP / image stickers
    overlays=list(project.get("overlays",[])) + [
        {**s,"path":s.get("path","")} for s in project.get("stickers",[]) if s.get("type")=="image" and s.get("path")]
    next_input=len(segs)
    for j,ov in enumerate(overlays):
        if not ov.get("path"): continue
        start=float(ov.get("start",0)); dur=float(ov.get("duration",max(0.5,(ov.get("out",2)-ov.get("in",0)))))
        is_img=Path(ov["path"]).suffix.lower() in (".png",".jpg",".jpeg",".webp")
        if is_img: inputs+=["-loop","1","-t",str(dur),"-i",ov["path"]]
        else: inputs+=["-i",ov["path"]]
        ow=max(40,int(W*float(ov.get("w",0.4))))
        chain=[f"trim=start={ov.get('in',0)}:end={ov.get('in',0)+dur}",
               f"setpts=PTS-STARTPTS+{start}/TB",f"scale={ow}:-2","format=rgba"]
        if ov.get("chroma"):
            ch=ov["chroma"]; col=str(ch.get("color","0x00FF00")).replace("#","0x")
            chain.append(f"chromakey={col}:{ch.get('similarity',0.3)}:{ch.get('blend',0.1)}")
        if float(ov.get("opacity",1))<1:
            chain.append(f"colorchannelmixer=aa={ov['opacity']}")
        if ov.get("fade"):
            chain.append(f"fade=t=in:st={start}:d={ov['fade']}:alpha=1")
            chain.append(f"fade=t=out:st={start+dur-float(ov['fade'])}:d={ov['fade']}:alpha=1")
        parts.append(f"[{next_input}:v]{','.join(chain)}[ov{j}]")
        parts.append(f"[{cur}][ov{j}]overlay=x={int(W*float(ov.get('x',0.55)))}:y={int(H*float(ov.get('y',0.08)))}"
                     f":enable='between(t,{start},{start+dur})':eof_action=pass[vov{j}]")
        cur=f"vov{j}"; next_input+=1
    ass=tmp/"caps.ass"; build_ass(project,ass)
    has_caps=bool(project.get("captions") or project.get("hook",{}).get("text")
                  or any(s.get("type")=="text" for s in project.get("stickers",[])))
    if has_caps:
        parts.append(f"[{cur}]ass={ass}[vcap]"); cur="vcap"
    parts.append(f"[{cur}]format=yuv420p[vout]")
    # audio: music + optional voice, ducking/fade/EQ
    audio=project.get("audio",{}); voice=project.get("voice",{})
    cmd=["ffmpeg","-v","error","-y"]+inputs; amap=None
    def audio_chain(a,label_in):
        chain=[f"atrim=0:{total:.3f}","asetpts=PTS-STARTPTS",f"volume={a.get('volume',1.0)}"]
        eq=a.get("eq",{})
        if a.get("bass_boost_db") or eq.get("bass"): chain.append(f"bass=g={eq.get('bass',a.get('bass_boost_db',0))}")
        if eq.get("treble"): chain.append(f"treble=g={eq['treble']}")
        if eq.get("mid"): chain.append(f"equalizer=f=1000:width_type=o:width=1:g={eq['mid']}")
        if a.get("fade_in"): chain.append(f"afade=t=in:st=0:d={a['fade_in']}")
        if a.get("fade_out"): chain.append(f"afade=t=out:st={max(0,total-float(a['fade_out']))}:d={a['fade_out']}")
        return chain
    music_idx=voice_idx=None
    if audio.get("path"):
        cmd+=["-ss",str(audio.get("offset",0)),"-i",audio["path"]]; music_idx=next_input; next_input+=1
    if voice.get("path"):
        cmd+=["-ss",str(voice.get("offset",0)),"-i",voice["path"]]; voice_idx=next_input; next_input+=1
    if music_idx is not None and voice_idx is not None:
        parts.append(f"[{music_idx}:a]{','.join(audio_chain(audio,'m'))}[mus]")
        parts.append(f"[{voice_idx}:a]{','.join(audio_chain(voice,'v'))},asplit=2[vox][voxsc]")
        if audio.get("ducking",{}).get("enabled",True):
            amt=float(audio.get("ducking",{}).get("amount",8))
            parts.append(f"[mus][voxsc]sidechaincompress=threshold=0.02:ratio={amt}:attack=20:release=300[ducked]")
            mus="ducked"
        else:
            parts.append("[voxsc]anull[unused]"); mus="mus"
        parts.append(f"[{mus}][vox]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        amap="[aout]"
    elif music_idx is not None or voice_idx is not None:
        idx=music_idx if music_idx is not None else voice_idx
        a=audio if music_idx is not None else voice
        parts.append(f"[{idx}:a]{','.join(audio_chain(a,'a'))},loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        amap="[aout]"
    filt=";".join(parts)
    cmd+=["-filter_complex",filt,"-map","[vout]"]
    if amap: cmd+=["-map",amap,"-c:a","aac","-b:a","160k"]
    else: cmd+=["-an"]
    cmd+=["-c:v","libx264","-preset","veryfast","-crf","19","-r",str(fps),
          "-movflags","+faststart","-t",f"{total:.3f}",str(out_path)]
    run(cmd); log(f"exported {out_path} total {total:.2f}s")
    return {"path":str(out_path),"duration":round(total,2),"clips":len(clips)}

def features_status():
    tpl=list_templates()
    return {"templates":len(tpl),"imported_templates":sum(1 for t in tpl if t["source"]=="imported"),
      "transitions":TRANSITIONS,"filters":list(NAMED_FILTERS),"luts":list_luts(),
      "velocity_presets":list(VELOCITY_PRESETS),"text_anims":TEXT_ANIMS,"masks":MASK_TYPES,
      "canvas_ratios":CANVAS_RATIOS,"auto_captions":auto_captions.__doc__.strip().splitlines()[0],
      "bg_removal":bg_removal_status(),
      "working":["keyframes scale/x/y/opacity/rotation","velocity curves","masks","overlay/PIP",
        "stickers text+image","text animation","chroma key","audio ducking/fade/EQ","reverse",
        "freeze frame","crop/rotate/canvas ratios","adjustment layers","LUT/filter browser",
        "transition browser","undo/redo (UI)","drag trim (UI)","template gallery one-click",
        "template import via rea breakdown","SRT/VTT caption import",
        "one-click AI BG remove (rembg ISNet-Anime, transparent/green/blur/colour/image)",
        "FAST export preview/fast/master + progress % + parallel cached segments + stream-copy",
        "FAST preview: cached 270px proxies + canvas composite + cached waveform/beats/thumbs"],
      "partial":["auto captions: needs local ASR install (honest off, SRT works)",
        "AI bg removal CPU speed: ~seconds/frame at 540w, use short clips / lower width",
        "preview canvas composite approximates transitions/effects (export is exact); proxies 270px",
        "CapCut proprietary template files/links cannot import directly - import template video, rea recreates style"]}


# ================= v3: FAST preview + export (1-minute edit target) =================
# Bottleneck found by benchmark (2026-12-16): v2 encoded every clip as a
# segment AND re-encoded the xfade final = 2x encodes, sequentially.
# v3: (a) simple projects (typical template reels) render in ONE ffmpeg
# graph = one encode; (b) complex projects render segments in PARALLEL with
# an unchanged-clip cache; (c) preview proxies + cached waveform/beats/
# thumbnails; (d) encoder modes preview/fast/master; (e) progress %.
import time as _time, shutil as _shutil
from concurrent.futures import ThreadPoolExecutor as _TPE

EXPORT_MODES = {
 # preview: 540 max, ultrafast, no loudnorm (audio approx) - fastest check
 "preview": {"max_w":540, "preset":"ultrafast","crf":"23","loudnorm":False,
             "seg_preset":"ultrafast","seg_crf":"18","audio_kbps":"128k"},
 # fast: project size (540 default), ultrafast crf21, loudnorm on
 "fast":    {"max_w":None,"preset":"ultrafast","crf":"21","loudnorm":True,
             "seg_preset":"ultrafast","seg_crf":"16","audio_kbps":"160k"},
 # master: project size (set 1080x1920), ultrafast crf19 (bigger file, fits 1-min), loudnorm on
 "master":  {"max_w":None,"preset":"ultrafast","crf":"19","loudnorm":True,
             "seg_preset":"ultrafast","seg_crf":"14","audio_kbps":"192k"},
}
SEG_CACHE = CACHE/"segments"; SEG_CACHE.mkdir(exist_ok=True)
PROXY_CACHE = CACHE/"proxies"; PROXY_CACHE.mkdir(exist_ok=True)
JSON_CACHE = CACHE/"json"; JSON_CACHE.mkdir(exist_ok=True)

def _sig(path):
    st = Path(path).stat(); return f"{path}|{st.st_size}|{int(st.st_mtime)}"

_encoder_cache = None
def detect_encoder():
    """Hardware encode if it actually works here, else libx264. Tested, not assumed."""
    global _encoder_cache
    if _encoder_cache: return _encoder_cache
    cache_f = JSON_CACHE/"encoder.json"
    if cache_f.exists():
        try:
            _encoder_cache = json.loads(cache_f.read_text()); return _encoder_cache
        except Exception: pass
    result = {"encoder":"libx264","hardware":False,
              "note":"h264_nvenc/h264_vaapi/h264_qsv tested with a real 1-frame encode; none usable in this VM (no GPU /dev/dri, no libcuda) - CPU libx264 used"}
    for enc,extra in (("h264_nvenc",[]),("h264_vaapi",["-vaapi_device","/dev/dri/renderD128"]),
                      ("h264_qsv",[])):
        try:
            r = subprocess.run(["ffmpeg","-v","error","-y"]+extra+
                ["-f","lavfi","-i","color=s=320x320:d=0.1","-c:v",enc,"-f","null","-"],
                capture_output=True,text=True,timeout=20)
            if r.returncode == 0:
                result = {"encoder":enc,"hardware":True,"note":f"{enc} verified by test encode"}
                break
        except Exception: pass
    cache_f.write_text(json.dumps(result)); _encoder_cache = result
    return result

def _enc_args(cfg):
    enc = detect_encoder()["encoder"]
    if enc == "libx264":
        return ["-c:v","libx264","-preset",cfg["preset"],"-crf",cfg["crf"]]
    if enc == "h264_nvenc":
        return ["-c:v","h264_nvenc","-preset","p4","-cq",cfg["crf"]]
    return ["-c:v",enc,"-qp",cfg["crf"]]

# --- cached waveform / beats / probe (avoid re-decode of full song) ---
_waveform_raw, _beats_raw, _probe_raw = waveform, detect_beats, probe
_probe_mem = {}
def probe(path):
    k = _sig(path)
    if k not in _probe_mem: _probe_mem[k] = _probe_raw(path)
    return _probe_mem[k]
def waveform(path, points=400):
    f = JSON_CACHE/(hashlib.md5(f"wave|{_sig(path)}|{points}".encode()).hexdigest()+".json")
    if f.exists(): return json.loads(f.read_text())
    w = _waveform_raw(path, points); f.write_text(json.dumps(w)); return w
def detect_beats(path, max_s=120):
    f = JSON_CACHE/(hashlib.md5(f"beats|{_sig(path)}|{max_s}".encode()).hexdigest()+".json")
    if f.exists(): return json.loads(f.read_text())
    b = _beats_raw(path, max_s); f.write_text(json.dumps(b)); return b

def proxy_path(path, width=270):
    """Low-res cached preview proxy (ultrafast, no audio). Generated once."""
    key = hashlib.md5(f"proxy|{_sig(path)}|{width}".encode()).hexdigest()
    out = PROXY_CACHE/f"{key}.mp4"
    if out.exists() and out.stat().st_size > 1000: return out
    info = probe(path)
    if info.get("width") and info["width"] <= width:
        run(["ffmpeg","-v","error","-y","-i",str(path),"-map","0:v","-c","copy",
             "-movflags","+faststart",str(out)])  # already small: stream copy
    else:
        run(["ffmpeg","-v","error","-y","-i",str(path),
             "-vf",f"scale={width}:-2,fps=30","-an","-c:v","libx264",
             "-preset","ultrafast","-crf","26","-movflags","+faststart",str(out)])
    return out

def _is_simple_clip(c):
    if c.get("velocity") and velocity_points(c) not in (None, VELOCITY_PRESETS["none"]): return False
    if c.get("freeze") or c.get("mask",{}).get("type","none") != "none": return False
    if c.get("chroma") or c.get("keyframes") or c.get("reverse") or c.get("crop"): return False
    if c.get("rotate_deg") or float(c.get("opacity",1) or 1) < 1: return False
    if c.get("filter") == "glow": return False
    return True

def _segment_cached(c, W, H, fps, grade, cfg):
    key = hashlib.md5(json.dumps({"c":c,"W":W,"H":H,"fps":fps,"g":grade,
        "sig":_sig(c["path"]),"p":cfg["seg_preset"],"crf":cfg["seg_crf"]},
        sort_keys=True,default=str).encode()).hexdigest()
    out = SEG_CACHE/f"{key}.mp4"
    if out.exists() and out.stat().st_size > 1000:
        return out, True
    tmp = Path(tempfile.mkdtemp(prefix="megha-seg-"))
    render_segment(c, out, W, H, fps, grade, tmp,
                   preset=cfg["seg_preset"], crf=cfg["seg_crf"], threads=2)
    return out, False

def _run_progress(cmd, total, lo, hi, progress, log):
    if not progress:
        run(cmd); return
    cmd = [cmd[0],"-progress","pipe:1","-nostats"]+cmd[1:]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    last = -1
    for line in proc.stdout:
        m = re.match(r"out_time_ms=(\d+)", line.strip())
        if m and total > 0:
            pct = int(lo + (hi-lo)*min(1.0, int(m.group(1))/1e6/total))
            if pct != last:
                last = pct; progress(pct); log(f"progress {pct}%")
    err = proc.stderr.read(); proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{err[-1500:]}")

def _finalize(project, inputs, parts, cur, total, next_input, out_path, cfg, log, progress, tmp, W, H, fps):
    """Shared tail: adjustments/filter/LUT/glow/overlays/captions/audio/encode.
    inputs/parts/cur come from either single-graph or segment path."""
    adj_chain = []
    for adj in project.get("adjustments",[]):
        g = adj.get("grade",{}); en = f":enable='between(t,{adj.get('start',0)},{adj.get('end',total)})'"
        adj_chain.append(f"eq=contrast={g.get('contrast',1)}:saturation={g.get('saturation',1)}:brightness={g.get('brightness',0)}{en}")
        if adj.get("filter") and NAMED_FILTERS.get(adj["filter"]) and "split" not in NAMED_FILTERS[adj["filter"]]:
            adj_chain.append(NAMED_FILTERS[adj["filter"]]+en)
    if project.get("filter") and NAMED_FILTERS.get(project["filter"]) and "split" not in NAMED_FILTERS[project["filter"]]:
        adj_chain.append(NAMED_FILTERS[project["filter"]])
    if project.get("lut"):
        lut = Path(project["lut"]); lut = lut if lut.exists() else LUTS_DIR/project["lut"]
        if lut.exists(): adj_chain.append(f"lut3d=file='{lut}'")
    if adj_chain:
        parts.append(f"[{cur}]{','.join(adj_chain)}[vadj]"); cur = "vadj"
    if project.get("filter") == "glow":
        parts.append(f"[{cur}]split[ga][gb]"); parts.append("[gb]gblur=sigma=18,eq=brightness=0.12[gl]")
        parts.append("[ga][gl]blend=all_mode=screen:all_opacity=0.35[vglow]"); cur = "vglow"
    # video background: BG-removed (green-screen) foreground over a video
    bgv = project.get("background_video") or {}
    if bgv.get("path"):
        inputs += ["-stream_loop","-1","-ss",str(bgv.get("in",0)),"-i",bgv["path"]]
        blur = float(bgv.get("blur",6)); darken = float(bgv.get("darken",-0.12))
        bgchain = [f"trim=start=0:end={total:.3f}","setpts=PTS-STARTPTS",f"fps={fps}",
                   f"scale={W}:{H}:force_original_aspect_ratio=increase",f"crop={W}:{H}"]
        if blur > 0: bgchain.append(f"gblur=sigma={blur}")
        bgchain.append(f"eq=brightness={darken}:saturation=0.92")
        parts.append(f"[{next_input}:v]{','.join(bgchain)}[vbg]"); next_input += 1
        if project.get("background_chroma",True):
            parts.append(f"[{cur}]format=rgba,chromakey=0x00FF00:0.30:0.10,despill=type=green[fgkey]")
        else:
            parts.append(f"[{cur}]format=rgba[fgkey]")
        parts.append(f"[vbg][fgkey]overlay=0:0:format=auto:shortest=1[vbgcomp]"); cur = "vbgcomp"
    overlays = list(project.get("overlays",[])) + [
        {**s,"path":s.get("path","")} for s in project.get("stickers",[]) if s.get("type")=="image" and s.get("path")]
    for j,ov in enumerate(overlays):
        if not ov.get("path"): continue
        start = float(ov.get("start",0)); dur = float(ov.get("duration",max(0.5,(ov.get("out",2)-ov.get("in",0)))))
        is_img = Path(ov["path"]).suffix.lower() in (".png",".jpg",".jpeg",".webp")
        if is_img: inputs += ["-loop","1","-t",str(dur),"-i",ov["path"]]
        else: inputs += ["-ss",str(ov.get("in",0)),"-i",ov["path"]]
        ow = max(40,int(W*float(ov.get("w",0.4))))
        chain = [f"trim=start=0:end={dur}", f"setpts=PTS-STARTPTS+{start}/TB",
                 f"scale={ow}:-2","format=rgba"]
        if ov.get("chroma"):
            ch = ov["chroma"]; col = str(ch.get("color","0x00FF00")).replace("#","0x")
            chain.append(f"chromakey={col}:{ch.get('similarity',0.3)}:{ch.get('blend',0.1)}")
        if float(ov.get("opacity",1)) < 1:
            chain.append(f"colorchannelmixer=aa={ov['opacity']}")
        if ov.get("fade"):
            chain.append(f"fade=t=in:st={start}:d={ov['fade']}:alpha=1")
            chain.append(f"fade=t=out:st={start+dur-float(ov['fade'])}:d={ov['fade']}:alpha=1")
        parts.append(f"[{next_input}:v]{','.join(chain)}[ov{j}]")
        parts.append(f"[{cur}][ov{j}]overlay=x={int(W*float(ov.get('x',0.55)))}:y={int(H*float(ov.get('y',0.08)))}"
                     f":enable='between(t,{start},{start+dur})':eof_action=pass[vov{j}]")
        cur = f"vov{j}"; next_input += 1
    ass = tmp/"caps.ass"; build_ass(project, ass)
    has_caps = bool(project.get("captions") or project.get("hook",{}).get("text")
                    or any(s.get("type")=="text" for s in project.get("stickers",[])))
    if has_caps:
        parts.append(f"[{cur}]ass={ass}[vcap]"); cur = "vcap"
    parts.append(f"[{cur}]format=yuv420p[vout]")
    audio = project.get("audio",{}); voice = project.get("voice",{})
    cmd = ["ffmpeg","-v","error","-y"]+inputs; amap = None
    def audio_chain(a):
        chain = [f"atrim=0:{total:.3f}","asetpts=PTS-STARTPTS",f"volume={a.get('volume',1.0)}"]
        eq = a.get("eq",{})
        if a.get("bass_boost_db") or eq.get("bass"): chain.append(f"bass=g={eq.get('bass',a.get('bass_boost_db',0))}")
        if eq.get("treble"): chain.append(f"treble=g={eq['treble']}")
        if eq.get("mid"): chain.append(f"equalizer=f=1000:width_type=o:width=1:g={eq['mid']}")
        if a.get("fade_in"): chain.append(f"afade=t=in:st=0:d={a['fade_in']}")
        if a.get("fade_out"): chain.append(f"afade=t=out:st={max(0,total-float(a['fade_out']))}:d={a['fade_out']}")
        return chain
    loud = ",loudnorm=I=-14:TP=-1.5:LRA=11" if cfg["loudnorm"] else ""
    music_idx = voice_idx = None
    if audio.get("path"):
        cmd += ["-ss",str(audio.get("offset",0)),"-i",audio["path"]]; music_idx = next_input; next_input += 1
    if voice.get("path"):
        cmd += ["-ss",str(voice.get("offset",0)),"-i",voice["path"]]; voice_idx = next_input; next_input += 1
    if music_idx is not None and voice_idx is not None:
        parts.append(f"[{music_idx}:a]{','.join(audio_chain(audio))}[mus]")
        parts.append(f"[{voice_idx}:a]{','.join(audio_chain(voice))},asplit=2[vox][voxsc]")
        if audio.get("ducking",{}).get("enabled",True):
            amt = float(audio.get("ducking",{}).get("amount",8))
            parts.append(f"[mus][voxsc]sidechaincompress=threshold=0.02:ratio={amt}:attack=20:release=300[ducked]")
            mus = "ducked"
        else:
            parts.append("[voxsc]anull[unused]"); mus = "mus"
        parts.append(f"[{mus}][vox]amix=inputs=2:duration=first:dropout_transition=0{loud}[aout]")
        amap = "[aout]"
    elif music_idx is not None or voice_idx is not None:
        idx = music_idx if music_idx is not None else voice_idx
        a = audio if music_idx is not None else voice
        parts.append(f"[{idx}:a]{','.join(audio_chain(a))}{loud}[aout]")
        amap = "[aout]"
    cmd += ["-filter_complex",";".join(parts),"-map","[vout]"]
    if amap: cmd += ["-map",amap,"-c:a","aac","-b:a",cfg["audio_kbps"]]
    else: cmd += ["-an"]
    cmd += _enc_args(cfg)+["-r",str(fps),"-movflags","+faststart","-t",f"{total:.3f}",str(out_path)]
    _run_progress(cmd, total, 70, 100, progress, log)

def export_project(project, out_path, log=print, mode="fast", progress=None, _cfg_override=None, _depth=0):  # v3 override
    """mode: preview (540 superfast, no loudnorm) | fast (superfast+loudnorm)
    | master (veryfast crf19, use 1080x1920 project). progress(pct) optional."""
    t0 = _time.time()
    cfg = dict(EXPORT_MODES.get(mode, EXPORT_MODES["fast"])); cfg.update(_cfg_override or {})
    W,H,fps = project["width"],project["height"],project["fps"]
    if cfg["max_w"] and W > cfg["max_w"]:
        H = int(H*cfg["max_w"]/W)//2*2; W = cfg["max_w"]
        project = {**project,"width":W,"height":H}
    clips = project["clips"]
    if not clips: raise ValueError("no clips")
    ensure_luts()
    durs = [clip_duration(c) for c in clips]
    tmp = Path(tempfile.mkdtemp(prefix="megha-edit-"))
    def emit(pct):
        if progress: progress(int(pct))
        log(f"progress {int(pct)}%")
    # stream-copy fast path: single untouched clip, matching size, no post fx
    g = project.get("grade",{})
    neutral = abs(g.get("contrast",1.1)-1)<0.01 and abs(g.get("saturation",1.25)-1)<0.01 \
        and not g.get("brightness") and not g.get("vignette")
    if len(clips)==1 and _is_simple_clip(clips[0]) and clips[0].get("effect","none")=="none" \
       and not clips[0].get("filter") and not clips[0].get("lut") and neutral \
       and not project.get("captions") and not project.get("hook",{}).get("text") \
       and not project.get("overlays") and not project.get("filter") and not project.get("lut") \
       and not project.get("background_video") \
       and not project.get("adjustments") and probe(clips[0]["path"]).get("width")==W:
        c = clips[0]; total = durs[0]
        cmd = ["ffmpeg","-v","error","-y","-ss",str(c["in"]),"-t",f"{total:.3f}","-i",c["path"]]
        audio = project.get("audio",{})
        if audio.get("path") and not audio.get("bass_boost_db") and audio.get("volume",1)==1:
            cmd += ["-ss",str(audio.get("offset",0)),"-t",f"{total:.3f}","-i",audio["path"],
                    "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a",cfg["audio_kbps"]]
        else:
            cmd += ["-map","0:v","-c:v","copy","-an"]
        cmd += ["-movflags","+faststart",str(out_path)]
        run(cmd); emit(100)
        secs = round(_time.time()-t0,2)
        log(f"exported {out_path} total {total:.2f}s stream-copy in {secs}s")
        return {"path":str(out_path),"duration":round(total,2),"clips":1,
                "mode":mode,"path_type":"stream-copy","seconds":secs}
    simple = all(_is_simple_clip(c) for c in clips)

    # long simple reel: render ~8-clip chunks in parallel, then join chunks.
    # Avoids 30-deep xfade chain (every frame through every xfade) + uses cores.
    if False and simple and _depth==0 and len(clips)>10 and sum(durs)>12:  # chunking measured SLOWER (34.9s vs 21.2s single-graph, CPU quota) - disabled
        chunk_size=8
        groups=[clips[i:i+chunk_size] for i in range(0,len(clips),chunk_size)]
        chunk_cfg={"preset":"ultrafast","crf":"16","loudnorm":False,"max_w":None}
        def render_chunk(gi):
            gi,group=gi
            sub={**project,"clips":group,"captions":[],"hook":{"text":"","duration":1},
                 "audio":{"path":""},"voice":{},"overlays":[],"stickers":[],"adjustments":[],
                 "filter":None,"lut":None}
            out=tmp/f"chunk{gi}.mp4"
            export_project(sub,out,log=lambda *a:None,mode=mode,_cfg_override=chunk_cfg,_depth=1)
            gd=[clip_duration(c) for c in group]
            td=sum(min(float(c.get("transition",{}).get("duration",0.18)),gd[i]/2,gd[i+1]/2)
                   for i,c in enumerate(group[:-1]))
            return out,sum(gd)-td,group[-1].get("transition",{"type":"slideleft","duration":0.18})
        with _TPE(max_workers=min(3,len(groups))) as ex:
            chunks=list(ex.map(render_chunk,list(enumerate(groups))))
        emit(70)
        joined={**project,"grade":{"contrast":1,"saturation":1,"brightness":0},
          "clips":[{"path":str(out),"name":out.name,"in":0,"out":round(dur,3),"speed":1,
                    "effect":"none","transition":tr} for out,dur,tr in chunks]}
        res=export_project(joined,out_path,log=log,mode=mode,progress=progress,_depth=1)
        res["path_type"]=f"chunk-parallel({len(groups)} chunks x{chunk_size})+join"
        res["seconds"]=round(_time.time()-t0,2)
        log(f"exported {out_path} {res['path_type']} in {res['seconds']}s")
        return res
    inputs, parts = [], []
    if simple:
        # ONE graph, ONE encode: decode each clip once (input seek), xfade, out
        for i,c in enumerate(clips):
            inputs += ["-ss",str(c["in"]),"-i",c["path"]]
            pc = {"in":c["in"],"out":c["out"],"speed":c.get("speed",1.0),"offset":0}
            chain = _segment_chain(c,pc,W,H,fps,project.get("grade"),seeked=True)
            chain.append("format=yuv420p")
            parts.append(f"[{i}:v]{','.join(chain)}[seg{i}]")
        emit(10); path_type = "single-graph"
        seg_labels = [f"seg{i}" for i in range(len(clips))]
    else:
        # complex clips: parallel segment render + unchanged-clip cache
        done = [0]
        def job(i_c):
            i,c = i_c
            seg,hit = _segment_cached(c,W,H,fps,project.get("grade"),cfg)
            done[0] += 1; emit(70*done[0]/len(clips))
            log(f"segment {i+1}/{len(clips)} {'cache-hit' if hit else 'rendered'} {durs[i]:.2f}s")
            return seg
        with _TPE(max_workers=min(3,len(clips))) as ex:
            segs = list(ex.map(job, list(enumerate(clips))))
        for s in segs: inputs += ["-i",str(s)]
        seg_labels = [f"{i}:v" for i in range(len(segs))]
        path_type = "parallel-segments+cache"
    if len(clips) == 1:
        parts.append(f"[{seg_labels[0]}]null[vx]"); total = durs[0]
    else:
        prev,cum,tsum = seg_labels[0],durs[0],0.0
        for i in range(len(clips)-1):
            tr = clips[i].get("transition",{"type":"slideleft","duration":0.18})
            td = min(float(tr.get("duration",0.18)),durs[i]/2,durs[i+1]/2)
            offset = cum-tsum-td/2
            label = "vx" if i == len(clips)-2 else f"x{i}"
            if td <= 0.01:  # hard cut via concat-style xfade fade 0.01 min; use fade
                td = 0.01
            parts.append(f"[{prev}][{seg_labels[i+1]}]xfade=transition={tr.get('type','slideleft')}:duration={td:.3f}:offset={offset:.3f}[{label}]")
            prev,cum,tsum = label,cum+durs[i+1],tsum+td
        total = cum-tsum
    _finalize(project, inputs, parts, "vx", total, len(clips), out_path, cfg, log, progress, tmp, W, H, fps)
    emit(100)
    secs = round(_time.time()-t0,2)
    log(f"exported {out_path} total {total:.2f}s mode={mode} {path_type} in {secs}s")
    return {"path":str(out_path),"duration":round(total,2),"clips":len(clips),
            "mode":mode,"path_type":path_type,"seconds":secs,
            "width":W,"height":H,"encoder":detect_encoder()["encoder"]}

def fast_status():
    return {"modes":EXPORT_MODES,"encoder":detect_encoder(),
      "caches":{"segments":len(list(SEG_CACHE.glob('*.mp4'))),
                "proxies":len(list(PROXY_CACHE.glob('*.mp4'))),
                "json":len(list(JSON_CACHE.glob('*.json'))),
                "thumbs":len(list(CACHE.glob('thumb-*.jpg')))},
      "preview":"270px cached proxies + canvas composite (hook/captions/stickers/grade/transition approx), range-served media",
      "export":"simple=single-graph one encode; complex=parallel(3) cached segments; stream-copy when untouched"}


EXPORT_JOBS={}
# ---------- HTTP API + UI ----------
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send_json(self,obj,code=200):
        b=json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",len(b)); self.end_headers()
        self.wfile.write(b)
    def send_file(self,path,ctype="application/octet-stream"):
        p=Path(path)
        if not p.exists(): return self.send_json({"error":"not found"},404)
        size=p.stat().st_size; start,end=0,size-1; code=200
        rng=self.headers.get("Range","")
        m=re.match(r"bytes=(\d*)-(\d*)",rng or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1): start=int(m.group(1))
            if m.group(2): end=min(size-1,int(m.group(2)))
            if not m.group(1) and m.group(2): start=max(0,size-int(m.group(2)))
            code=206
        self.send_response(code)
        self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(end-start+1))
        self.send_header("Accept-Ranges","bytes")
        self.send_header("Cache-Control","public, max-age=86400")
        if code==206: self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
        self.end_headers()
        with open(p,"rb") as fh:
            fh.seek(start); left=end-start+1
            while left>0:
                chunk=fh.read(min(262144,left))
                if not chunk: break
                self.wfile.write(chunk); left-=len(chunk)
    def do_GET(self):
        u=urlparse(self.path); q={k:v[0] for k,v in parse_qs(u.query).items()}
        try:
            if u.path=="/": return self.send_file(ROOT/"index.html","text/html")
            if u.path=="/api/meta":
                return self.send_json({"transitions":TRANSITIONS,"effects":EFFECTS,"caption_styles":CAPTION_STYLES,
                    "clip_library":str(CLIP_LIBRARY),"music_pack":str(MUSIC_PACK),
                    "filters":list(NAMED_FILTERS),"luts":list_luts(),"velocity_presets":list(VELOCITY_PRESETS),
                    "text_anims":TEXT_ANIMS,"masks":MASK_TYPES,"canvas_ratios":CANVAS_RATIOS})
            if u.path=="/api/presets":
                out=[]
                for f in sorted(PRESETS_DIR.glob("*.json")):
                    try:
                        d=json.loads(f.read_text()); out.append({"name":f.stem,"mode":d.get("mode",""),
                            "description":d.get("description","")[:120],"transitions":d.get("transitions",[])})
                    except Exception: pass
                return self.send_json(out)
            if u.path=="/api/browse":
                base=Path(q.get("dir",str(CLIP_LIBRARY)))
                if WORKSPACE not in base.resolve().parents and base.resolve()!=WORKSPACE:
                    return self.send_json({"error":"outside workspace"},403)
                dirs=[{"name":d.name,"path":str(d)} for d in sorted(base.iterdir()) if d.is_dir()][:200]
                files=[{"name":f.name,"path":str(f)} for f in sorted(base.iterdir())
                       if f.suffix.lower() in (".mp4",".mov",".mkv",".webm",".mp3",".wav",".m4a")][:200]
                return self.send_json({"dir":str(base),"parent":str(base.parent),"dirs":dirs,"files":files})
            if u.path=="/api/probe": return self.send_json(probe(q["path"]))
            if u.path=="/api/thumb": return self.send_file(thumbnail(q["path"],float(q.get("t",0.5))),"image/jpeg")
            if u.path=="/api/waveform": return self.send_json(waveform(q["path"]))
            if u.path=="/api/beats": return self.send_json(detect_beats(q["path"]))
            if u.path=="/api/media":
                p=Path(q["path"])
                if WORKSPACE not in p.resolve().parents: return self.send_json({"error":"outside"},403)
                return self.send_file(p,"video/mp4" if p.suffix.lower() in (".mp4",".mov") else "audio/mpeg")
            if u.path=="/api/projects":
                return self.send_json([f.stem for f in sorted((ROOT/"projects").glob("*.json"))])
            if u.path=="/api/project":
                return self.send_json(json.loads((ROOT/"projects"/f"{q['name']}.json").read_text()))
            if u.path=="/api/templates": return self.send_json(list_templates())
            if u.path=="/api/template-thumb": return self.send_file(template_thumb(q["name"]),"image/jpeg")
            if u.path=="/api/transitions": return self.send_json(TRANSITIONS)
            if u.path=="/api/filters": return self.send_json({"filters":list(NAMED_FILTERS),"luts":list_luts()})
            if u.path=="/api/features": return self.send_json(features_status())
            if u.path=="/api/fast-status": return self.send_json(fast_status())
            if u.path=="/api/proxy":
                pp=Path(q["path"])
                if WORKSPACE not in pp.resolve().parents: return self.send_json({"error":"outside"},403)
                pr=proxy_path(pp,int(q.get("w",270)))
                return self.send_json({"proxy":str(pr),"url":f"/api/proxy-file?name={pr.name}"})
            if u.path=="/api/proxy-file":
                return self.send_file(PROXY_CACHE/Path(q["name"]).name,"video/mp4")
            if u.path=="/api/export-status":
                return self.send_json(EXPORT_JOBS.get(q.get("id",""),{"error":"unknown job"}))
            if u.path.startswith("/exports/"):
                return self.send_file(ROOT/"exports"/Path(u.path).name,"video/mp4")
            return self.send_json({"error":"unknown"},404)
        except Exception as e: return self.send_json({"error":str(e)},500)
    def do_POST(self):
        u=urlparse(self.path); body=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        try:
            if u.path=="/api/project":
                name=re.sub(r"[^A-Za-z0-9_-]","-",body.get("name","untitled"))
                (ROOT/"projects"/f"{name}.json").write_text(json.dumps(body,indent=1))
                return self.send_json({"saved":name})
            if u.path=="/api/apply-preset":
                return self.send_json(apply_preset(body["project"],body["preset"]))
            if u.path=="/api/snap-beats":
                return self.send_json(snap_to_beats(body["project"],body.get("start_beat",0)))
            if u.path=="/api/apply-template":
                return self.send_json(apply_template(body["project"],body["template"]))
            if u.path=="/api/import-template":
                return self.send_json(import_template(body["source"],body.get("name",""),body.get("use_rea",True)))
            if u.path=="/api/autocaptions":
                return self.send_json(auto_captions(body["path"]))
            if u.path=="/api/bg-remove":
                return self.send_json(bg_remove_clip(body["path"],body.get("bg","green"),
                    body.get("model","isnet-anime"),int(body.get("width",540)),
                    float(body.get("start",0)),body.get("dur"),
                    quality=body.get("quality","fast")))
            if u.path=="/api/import-srt":
                return self.send_json({"captions":parse_subtitles(body["text"])})
            if u.path in ("/api/export","/api/export-async"):
                proj=body["project"]; mode=body.get("mode","fast")
                name=re.sub(r"[^A-Za-z0-9_-]","-",proj.get("name","export"))
                suffix="" if mode=="fast" else f"-{mode}"
                out=ROOT/"exports"/f"{name}{suffix}.mp4"
                def do_export(progress=None):
                    res=export_project(proj,out,mode=mode,progress=progress)
                    res["url"]=f"/exports/{out.name}"
                    sheet=ROOT/"exports"/f"{name}-sheet.jpg"; contact_sheet(proj,sheet)
                    res["sheet"]=f"/exports/{sheet.name}"; return res
                if u.path=="/api/export":
                    return self.send_json(do_export())
                job_id=hashlib.md5(f"{name}{mode}{_time.time()}".encode()).hexdigest()[:12]
                EXPORT_JOBS[job_id]={"id":job_id,"pct":0,"done":False,"mode":mode}
                def worker():
                    try:
                        res=do_export(progress=lambda pct: EXPORT_JOBS[job_id].update(pct=pct))
                        EXPORT_JOBS[job_id].update(pct=100,done=True,result=res)
                    except Exception as e:
                        EXPORT_JOBS[job_id].update(done=True,error=str(e))
                threading.Thread(target=worker,daemon=True).start()
                return self.send_json({"id":job_id,"mode":mode})
            return self.send_json({"error":"unknown"},404)
        except Exception as e: return self.send_json({"error":str(e)},500)

def serve(port=8765):
    print(f"Megha Editor: http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1",port),Handler).serve_forever()

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Megha Editor")
    sub=ap.add_subparsers(dest="cmd")
    s=sub.add_parser("serve"); s.add_argument("--port",type=int,default=8765)
    e=sub.add_parser("export"); e.add_argument("project"); e.add_argument("out"); e.add_argument("--mode",default="fast",choices=list(EXPORT_MODES))
    b=sub.add_parser("beats"); b.add_argument("audio")
    p=sub.add_parser("presets")
    sh=sub.add_parser("sheet"); sh.add_argument("project"); sh.add_argument("out")
    tp=sub.add_parser("templates")
    at=sub.add_parser("apply-template"); at.add_argument("project"); at.add_argument("template"); at.add_argument("--out")
    it=sub.add_parser("import-template"); it.add_argument("source"); it.add_argument("--name",default=""); it.add_argument("--no-rea",action="store_true")
    ac=sub.add_parser("autocaptions"); ac.add_argument("audio")
    bgc=sub.add_parser("bg-remove"); bgc.add_argument("input"); bgc.add_argument("out",nargs="?")
    bgc.add_argument("--bg",default="green"); bgc.add_argument("--model",default="isnet-anime")
    bgc.add_argument("--width",type=int,default=540); bgc.add_argument("--start",type=float,default=0)
    bgc.add_argument("--dur",type=float,default=None)
    fe=sub.add_parser("features")
    fs=sub.add_parser("fast-status")
    px=sub.add_parser("proxy"); px.add_argument("input"); px.add_argument("--width",type=int,default=270)
    a=ap.parse_args()
    if a.cmd=="serve": serve(a.port)
    elif a.cmd=="export":
        proj=json.loads(Path(a.project).read_text())
        print(export_project(proj,a.out,mode=a.mode,progress=lambda pct: print(f"progress {pct}%",flush=True)))
    elif a.cmd=="beats": print(json.dumps(detect_beats(a.audio)))
    elif a.cmd=="presets": print("\n".join(sorted(f.stem for f in PRESETS_DIR.glob("*.json"))))
    elif a.cmd=="sheet":
        proj=json.loads(Path(a.project).read_text()); print(contact_sheet(proj,a.out))
    elif a.cmd=="templates": print(json.dumps(list_templates(),indent=1))
    elif a.cmd=="apply-template":
        proj=apply_template(json.loads(Path(a.project).read_text()),a.template)
        out=a.out or a.project; Path(out).write_text(json.dumps(proj,indent=1)); print(f"applied {a.template} -> {out}")
    elif a.cmd=="import-template": print(json.dumps(import_template(a.source,a.name,use_rea=not a.no_rea),indent=1))
    elif a.cmd=="autocaptions": print(json.dumps(auto_captions(a.audio),indent=1))
    elif a.cmd=="bg-remove":
        print(json.dumps(bg_remove_clip(a.input,a.bg,a.model,a.width,a.start,a.dur,a.out),indent=1))
    elif a.cmd=="features": print(json.dumps(features_status(),indent=1))
    elif a.cmd=="fast-status": print(json.dumps(fast_status(),indent=1))
    elif a.cmd=="proxy": print(proxy_path(a.input,a.width))
    else: ap.print_help()
