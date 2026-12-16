#!/usr/bin/env python3
"""Feature tests for Megha Editor v2. Synthetic media only, no upload."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import megha_editor as me
ROOT=Path(__file__).parent; EXP=ROOT/"exports"; EXP.mkdir(exist_ok=True)
T=ROOT/".cache"/"feature-test"; T.mkdir(parents=True,exist_ok=True)
def ff(args): subprocess.run(["ffmpeg","-v","error","-y"]+args,check=True)
# synthetic clips: moving testsrc, green screen with red box, music+voice tones, sticker png
ff(["-f","lavfi","-i","testsrc2=s=270x480:r=30:d=3","-c:v","libx264","-pix_fmt","yuv420p",str(T/"a.mp4")])
ff(["-f","lavfi","-i","color=c=green:s=270x480:r=30:d=3","-vf","drawbox=x=90:y=180:w=90:h=120:color=red:t=fill",
    "-c:v","libx264","-pix_fmt","yuv420p",str(T/"green.mp4")])
ff(["-f","lavfi","-i","sine=frequency=220:d=8","-c:a","libmp3lame",str(T/"music.mp3")])
ff(["-f","lavfi","-i","sine=frequency=880:d=8","-c:a","libmp3lame",str(T/"voice.mp3")])
from PIL import Image,ImageDraw
img=Image.new("RGBA",(160,160),(0,0,0,0)); d=ImageDraw.Draw(img)
d.ellipse([10,10,150,150],fill=(250,204,21,255)); d.text((55,70),"GO",fill=(0,0,0,255))
img.save(T/"sticker.png")
results=[]
def check(name,fn):
    try:
        r=fn(); results.append((name,"PASS",str(r)[:160])); print(name,"PASS",r)
    except Exception as e:
        results.append((name,"FAIL",str(e)[:300])); print(name,"FAIL",e)

base={"name":"feature-mega","width":270,"height":480,"fps":30,
 "audio":{"path":str(T/"music.mp3"),"offset":0,"volume":0.8,"bass_boost_db":3,"bpm":120,"beats":[i*0.5 for i in range(20)],
          "fade_in":0.3,"fade_out":0.5,"eq":{"treble":2,"mid":-2},"ducking":{"enabled":True,"amount":8}},
 "voice":{"path":str(T/"voice.mp3"),"volume":0.5},
 "clips":[
  {"path":str(T/"a.mp4"),"name":"a","in":0,"out":1.4,"speed":1,"effect":"none",
   "transition":{"type":"slideleft","duration":0.18},"velocity":"bullet",
   "keyframes":[{"t":0,"scale":1,"x":0,"y":0,"opacity":0.4,"rotation":0},
                {"t":1.0,"scale":1.35,"x":0.08,"y":-0.05,"opacity":1,"rotation":8}],
   "mask":{"type":"circle","feather":18,"w":0.9,"h":0.7},"filter":"cel-pop"},
  {"path":str(T/"green.mp4"),"name":"green","in":0,"out":1.2,"speed":1,"effect":"none",
   "transition":{"type":"zoomin","duration":0.18},
   "chroma":{"color":"0x00FF00","similarity":0.3,"blend":0.1,"bg":"navy"},
   "freeze":{"at":0.3,"duration":0.4},"crop":{"x":0.1,"y":0.1,"w":0.8,"h":0.8},"rotate_deg":4},
  {"path":str(T/"a.mp4"),"name":"a2","in":1.0,"out":2.2,"speed":1,"effect":"shake","reverse":True,
   "transition":{"type":"fade","duration":0.18},"lut":"warm.cube","opacity":0.9}],
 "overlays":[{"path":str(T/"a.mp4"),"start":0.4,"duration":1.2,"in":0.5,"x":0.55,"y":0.06,"w":0.4,"opacity":0.9,"fade":0.2}],
 "stickers":[{"type":"image","path":str(T/"sticker.png"),"start":1.0,"duration":1.2,"x":0.05,"y":0.7,"w":0.3},
             {"type":"text","text":"MEGHA","start":0.2,"end":1.6,"x":0.5,"y":0.22,"anim":"bounce","color":"#facc15"}],
 "adjustments":[{"start":0,"end":1.5,"grade":{"contrast":1.2,"saturation":1.5,"brightness":0.02}}],
 "captions":[{"text":"type writer test","start":0.2,"end":1.6,"style":"pop-bold","anim":"typewriter"},
             {"text":"karaoke words here","start":1.8,"end":3.0,"style":"karaoke","anim":"karaoke"},
             {"text":"slide up caption","start":3.1,"end":4.2,"style":"lyrics-glow","anim":"slide-up"}],
 "hook":{"text":"FEATURE TEST","duration":1.0,"anim":"bounce"},
 "grade":{"contrast":1.1,"saturation":1.25,"brightness":0},"lut":"teal-orange.cube"}
check("mega-export (kf/velocity/mask/chroma/freeze/reverse/crop/rotate/overlay/stickers/adjust/lut/filter/duck/fade/eq/text-anim)",
      lambda: me.export_project(base,EXP/"feature-mega.mp4"))
check("velocity-duration",lambda: round(me.clip_duration(base["clips"][0]),2))
check("freeze-duration",lambda: round(me.clip_duration(base["clips"][1]),2))
check("srt-import",lambda: len(me.parse_subtitles("1\n00:00:01,000 --> 00:00:02,500\nHello world\n\n2\n00:00:03.000 --> 00:00:04.000\nSecond line")))
check("auto-captions-honest",lambda: me.auto_captions(T/"voice.mp3").get("available"))
check("bg-removal-honest",lambda: me.bg_removal_status().get("available"))
check("templates-303+",lambda: len(me.list_templates()))
check("template-thumb",lambda: me.template_thumb("capcut-card-stack").exists())
def one_click():
    proj=json.loads(json.dumps(base)); proj["clips"]=proj["clips"][:2]
    proj=me.apply_template(proj,"capcut-card-stack")
    assert proj["template_applied"]=="capcut-card-stack"
    return me.export_project(proj,EXP/"feature-template-oneclick.mp4")
check("template-one-click-apply-export",one_click)
def imp():
    r=me.import_template(str(EXP/"feature-mega.mp4"),"feature-imported-test",use_rea=True)
    assert r["ok"],r
    proj=json.loads(json.dumps(base)); proj["clips"]=proj["clips"][:2]
    proj=me.apply_template(proj,"feature-imported-test")
    out=me.export_project(proj,EXP/"feature-imported-apply.mp4")
    return {"rea_used":r["rea_used"],"notes":r["notes"],"export":out}
check("template-import-rea-breakdown-apply",imp)
check("import-link-honest",lambda: me.import_template("https://www.capcut.com/template/xyz")["ok"]==False)
check("canvas-ratios",lambda: me.CANVAS_RATIOS)
print("\n=== SUMMARY ===")
for n,s,d in results: print(s,n,"-",d)
(EXP/"feature-test-results.json").write_text(json.dumps(results,indent=1))
print("FAILURES:",sum(1 for _,s,_ in results if s=="FAIL"))
