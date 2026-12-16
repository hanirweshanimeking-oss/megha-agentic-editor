#!/usr/bin/env python3
"""Parametric transition + filter engine for Megha Editor.

Not lakhs of files: lakhs/crores of parameter combinations generated on
demand via ffmpeg xfade (built-in + custom expr) and filter chains.
Honest note: many combinations look similar or bad; taste gate / human
pick chooses the good ones per beat. No copyrighted assets.
"""
import argparse, itertools, json, math, random, subprocess, sys
from pathlib import Path

# ---------- TRANSITIONS ----------
XFADE = """fade wipeleft wiperight wipeup wipedown slideleft slideright slideup slidedown
circlecrop rectcrop distance fadeblack fadewhite radial smoothleft smoothright smoothup
smoothdown circleopen circleclose vertopen vertclose horzopen horzclose dissolve pixelize
diagtl diagtr diagbl diagbr hlslice hrslice vuslice vdslice hblur fadegrays wipetl wipetr
wipebl wipebr squeezeh squeezev zoomin fadefast fadeslow hlwind hrwind vuwind vdwind
coverleft coverright coverup coverdown revealleft revealright revealup revealdown""".split()  # 58

EASINGS = {
 "linear": "P", "ease-in": "pow(P,2)", "ease-out": "1-pow(1-P,2)",
 "ease-inout": "if(lt(P,0.5),2*P*P,1-pow(-2*P+2,2)/2)",
 "ease-in-cubic": "pow(P,3)", "ease-out-cubic": "1-pow(1-P,3)",
 "back": "clip(P+sin(P*PI)*0.22*(1-P),0,1)",
 "expo": "clip(if(eq(P,0),0,pow(2,10*P-10)),0,1)",
}  # 8, custom patterns only (xfade built-ins have fixed easing)
DIRECTIONS = {"left": ("X/W", "Y/H"), "right": ("1-X/W", "Y/H"),
              "up": ("X/W", "Y/H"), "down": ("X/W", "1-Y/H")}  # U,V per direction
# custom patterns: expr template with {E}=eased progress {U},{V}=direction coords
CUSTOM = {
 "wipe-eased": "if(lt({U},{E}),B,A)",
 "soft-wipe": "A*(1-clip(({E}-{U})*6+0.5,0,1))+B*clip(({E}-{U})*6+0.5,0,1)",
 "bars": "if(lt(mod({U}*6,1),{E}),B,A)",
 "blinds": "if(lt(mod({U}*W,72)/72,{E}),B,A)",
 "checker": "if(lt((mod(floor(X/40),2)+mod(floor(Y/40),2))/3,{E}),B,A)",
 "circle-eased": "if(lt(sqrt(pow(X-W/2,2)+pow(Y-H/2,2))/(0.75*H),{E}),B,A)",
 "diamond": "if(lt(abs(X/W-0.5)+abs(Y/H-0.5),{E}),B,A)",
 "diagonal": "if(lt(({U}+{V})/2,{E}),B,A)",
 "radial-sweep": "if(lt((atan2(Y-H/2,X-W/2)+PI)/(2*PI),{E}),B,A)",
 "fade-eased": "A*(1-{E})+B*{E}",
 "iris-soft": "A*(1-clip({E}*1.6-sqrt(pow(X-W/2,2)+pow(Y-H/2,2))/(0.75*H),0,1))+B*clip({E}*1.6-sqrt(pow(X-W/2,2)+pow(Y-H/2,2))/(0.75*H),0,1)",
 "venetian": "if(lt(mod({V}*H,90)/90,{E}),B,A)",
}  # 12 patterns x 4 directions x 8 easings = 384
DURATIONS = [0.08, 0.12, 0.18, 0.25, 0.35, 0.45, 0.6, 0.8]          # 8
BLUR = [0, 2, 3, 5]          # tmix frames (motion blur)              4
RGB = [0, 4, 8, 14]          # rgbashift px                            4
FLASH = ["none", "white", "black", "gold"]                            # 4
SHAKE = [0, 4, 9, 16]        # px amplitude                            4
PULSE = [0, 0.04, 0.09, 0.16]  # scale pulse                           4
GRADES_T = ["none", "vivid", "dark", "bright", "warm", "cool", "bw", "sepia"]  # 8
FLIP = [0, 1]                                                         # 2

def transition_count():
    bases = len(XFADE) + len(CUSTOM) * len(DIRECTIONS) * len(EASINGS)
    layers = (len(DURATIONS) * len(BLUR) * len(RGB) * len(FLASH) *
              len(SHAKE) * len(PULSE) * len(GRADES_T) * len(FLIP))
    return bases, layers, bases * layers

GRADE_F = {
 "none": "", "vivid": "eq=saturation=1.45:contrast=1.12",
 "dark": "eq=brightness=-0.08:contrast=1.18:saturation=1.1",
 "bright": "eq=brightness=0.07:saturation=1.15",
 "warm": "colorbalance=rs=0.12:gs=0.03:bs=-0.12,eq=saturation=1.15",
 "cool": "colorbalance=rs=-0.1:bs=0.14,eq=saturation=1.1",
 "bw": "hue=s=0,eq=contrast=1.15",
 "sepia": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131",
}

def _prep(idx, w, h, fps, p, win):
    """Filter chain preparing input idx; win=(t0,t1) transition window in its timeline."""
    t0, t1 = win
    en = f":enable='between(t,{t0:.3f},{t1:.3f})'"
    chain = [f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},setsar=1"]
    if GRADE_F[p["grade"]]:
        chain.append(GRADE_F[p["grade"]])
    if p["flip"]:
        chain.append("hflip")
    if p["pulse"]:
        a = p["pulse"]
        chain.append(f"scale=w='{w}*(1+{a}*exp(-pow((t-{t0:.3f})/0.12,2)))':h='{h}*(1+{a}*exp(-pow((t-{t0:.3f})/0.12,2)))':eval=frame,crop={w}:{h}")
    if p["shake"]:
        a = p["shake"]
        chain.append(f"scale={w+2*a}:{h+2*a},crop={w}:{h}:x='{a}+{a}*sin(43*t)*between(t,{t0:.3f},{t1:.3f})':y='{a}+{a}*cos(51*t)*between(t,{t0:.3f},{t1:.3f})'")
    if p["rgb"]:
        chain.append(f"rgbashift=rh={p['rgb']}:bh=-{p['rgb']}{en}")
    if p["blur"]:
        chain.append(f"tmix=frames={p['blur']}{en}")
    chain.append("format=yuv420p")
    return ",".join(chain) + f"[p{idx}]"

def transition_graph(p, w=540, h=960, fps=30, beat=1.0, flash_input=None):
    """Return filter_complex string. Transition centre lands exactly on `beat`
    (seconds in output timeline). Clip A must be >= beat+dur/2 long, clip B
    starts at beat-dur/2 in output. flash_input: input index of colour source."""
    dur = p["duration"]; off = max(0.0, beat - dur / 2)
    parts = [_prep(0, w, h, fps, p, (off, off + dur)),
             _prep(1, w, h, fps, p, (0, dur))]
    if p["base"] in XFADE:
        xf = f"xfade=transition={p['base']}:duration={dur}:offset={off:.3f}"
    else:
        u, v = DIRECTIONS[p["direction"]]
        expr = CUSTOM[p["base"]].format(E=f"({EASINGS[p['easing']]})", U=f"({u})", V=f"({v})")
        xf = f"xfade=transition=custom:duration={dur}:offset={off:.3f}:expr='{expr}'"
    if p["flash"] != "none" and flash_input is not None:
        parts.append(f"[p0][p1]{xf}[xf]")
        col = {"white": "white", "black": "black", "gold": "0xFFC84D"}[p["flash"]]
        parts.append(f"[{flash_input}:v]scale={w}:{h},format=yuva420p,"
                     f"fade=t=in:st={off:.3f}:d={dur/2:.3f}:alpha=1,"
                     f"fade=t=out:st={off+dur/2:.3f}:d={dur/2:.3f}:alpha=1[fl]")
        parts.append("[xf][fl]overlay=0:0:format=auto[vout]")
    else:
        parts.append(f"[p0][p1]{xf}[vout]")
    return ";".join(parts)

def random_transition(rng):
    if rng.random() < 0.45:
        base, direction, easing = rng.choice(list(CUSTOM)), rng.choice(list(DIRECTIONS)), rng.choice(list(EASINGS))
    else:
        base, direction, easing = rng.choice(XFADE), "left", "linear"
    return {"base": base, "direction": direction, "easing": easing,
            "duration": rng.choice(DURATIONS), "blur": rng.choice(BLUR),
            "rgb": rng.choice(RGB), "flash": rng.choice(FLASH),
            "shake": rng.choice(SHAKE), "pulse": rng.choice(PULSE),
            "grade": rng.choice(GRADES_T), "flip": rng.choice(FLIP)}

# ---------- FILTERS (lakhs) ----------
CURVES = {  # LUT-style curve presets (ffmpeg curves)
 "none": "", "s-curve": "curves=preset=strong_contrast",
 "soft": "curves=preset=lighter", "dark-mood": "curves=preset=darker",
 "vintage": "curves=preset=vintage", "cross": "curves=preset=cross_process",
 "neg": "curves=preset=negative", "linear": "curves=preset=linear_contrast",
 "medium": "curves=preset=medium_contrast", "increase": "curves=preset=increase_contrast",
}  # 10
HUE = [-30, -15, 0, 15, 30, 60]              # 6
SAT = [0.0, 0.6, 1.0, 1.35, 1.8]             # 5
CONTRAST = [0.85, 1.0, 1.15, 1.35]           # 4
GAMMA = [0.8, 1.0, 1.2]                      # 3
GLOW = [0, 0.25, 0.5]                        # bloom strength (split+blur+screen-ish blend) 3
GRAIN = [0, 8, 20]                           # noise strength 3
VIGNETTE = [0, 0.35, 0.7]                    # 3
SHARPEN = [0, 0.8, 1.6]                      # unsharp 3
SOFTBLUR = [0, 1.2, 2.5]                     # gblur sigma 3
CHROMA = [0, 3, 7]                           # rgbashift px 3
ANIME = {  # style finishing chains
 "none": "",
 "cel-pop": "eq=saturation=1.5:contrast=1.2,unsharp=5:5:1.2",
 "manga-bw": "hue=s=0,eq=contrast=1.45:brightness=0.03,unsharp=5:5:1.5",
 "neon-night": "eq=saturation=1.6:contrast=1.25,colorbalance=bs=0.18:rs=-0.06",
 "pastel": "eq=saturation=0.75:brightness=0.08:contrast=0.9",
 "golden": "colorbalance=rs=0.16:gs=0.05:bs=-0.16,eq=saturation=1.25",
 "cold-villain": "colorbalance=bs=0.16:rs=-0.1,eq=contrast=1.3:saturation=0.9",
 "retro-80s": "curves=preset=vintage,eq=saturation=1.3,hue=h=8",
}  # 8

def filter_count():
    n = (len(CURVES) * len(HUE) * len(SAT) * len(CONTRAST) * len(GAMMA) *
         len(GLOW) * len(GRAIN) * len(VIGNETTE) * len(SHARPEN) *
         len(SOFTBLUR) * len(CHROMA) * len(ANIME))
    return n

def filter_chain(p):
    """ffmpeg -vf chain for one filter combination (glow handled by caller split)."""
    c = []
    if CURVES[p["curve"]]:
        c.append(CURVES[p["curve"]])
    c.append(f"hue=h={p['hue']}:s={p['sat']}")
    c.append(f"eq=contrast={p['contrast']}:gamma={p['gamma']}")
    if ANIME[p["anime"]]:
        c.append(ANIME[p["anime"]])
    if p["chroma"]:
        c.append(f"rgbashift=rh={p['chroma']}:bh=-{p['chroma']}")
    if p["softblur"]:
        c.append(f"gblur=sigma={p['softblur']}")
    if p["sharpen"]:
        c.append(f"unsharp=5:5:{p['sharpen']}")
    if p["grain"]:
        c.append(f"noise=alls={p['grain']}:allf=t+u")
    if p["vignette"]:
        c.append(f"vignette=angle={p['vignette']}")
    return ",".join(c)

def filter_graph(p, w=540, h=960):
    base = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},{filter_chain(p)}"
    if p["glow"]:
        return (base + ",split[a][b];[b]gblur=sigma=18,eq=brightness=0.12[bl];"
                f"[a][bl]blend=all_mode=screen:all_opacity={p['glow']},format=yuv420p[vout]")
    return base + ",format=yuv420p[vout]"

def random_filter(rng):
    return {"curve": rng.choice(list(CURVES)), "hue": rng.choice(HUE),
            "sat": rng.choice(SAT), "contrast": rng.choice(CONTRAST),
            "gamma": rng.choice(GAMMA), "glow": rng.choice(GLOW),
            "grain": rng.choice(GRAIN), "vignette": rng.choice(VIGNETTE),
            "sharpen": rng.choice(SHARPEN), "softblur": rng.choice(SOFTBLUR),
            "chroma": rng.choice(CHROMA), "anime": rng.choice(list(ANIME))}

def catalog():
    b, l, t = transition_count()
    return {
      "transitions": {"xfade_bases": len(XFADE), "custom_patterns": len(CUSTOM),
        "directions": len(DIRECTIONS), "easings": len(EASINGS),
        "base_variants": b, "durations": len(DURATIONS), "blur": len(BLUR),
        "rgb": len(RGB), "flash": len(FLASH), "shake": len(SHAKE),
        "pulse": len(PULSE), "grades": len(GRADES_T), "flip": len(FLIP),
        "layer_combinations": l, "total_combinations": t,
        "formula": f"({len(XFADE)} + {len(CUSTOM)}x{len(DIRECTIONS)}x{len(EASINGS)}) x "
                   f"{len(DURATIONS)}x{len(BLUR)}x{len(RGB)}x{len(FLASH)}x{len(SHAKE)}x{len(PULSE)}x{len(GRADES_T)}x{len(FLIP)} = {t:,}"},
      "filters": {"curves": len(CURVES), "hue": len(HUE), "saturation": len(SAT),
        "contrast": len(CONTRAST), "gamma": len(GAMMA), "glow": len(GLOW),
        "grain": len(GRAIN), "vignette": len(VIGNETTE), "sharpen": len(SHARPEN),
        "softblur": len(SOFTBLUR), "chroma": len(CHROMA), "anime_styles": len(ANIME),
        "total_combinations": filter_count(),
        "formula": "10x6x5x4x3x3x3x3x3x3x3x8 = {:,}".format(filter_count())},
      "honest_note": "Parametric combinations generated on demand, not stored files. "
                     "Many look similar or bad; taste gate picks good ones per beat/scene.",
      "axes": {"xfade": XFADE, "custom": list(CUSTOM), "easings": list(EASINGS),
               "durations": DURATIONS, "flash": FLASH, "grades": GRADES_T,
               "curves": list(CURVES), "anime": list(ANIME)}}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1200:])
    return r

def render_transition(p, clip_a, clip_b, out, w=540, h=960, beat=1.0, total=2.0):
    flash = p["flash"] != "none"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(clip_a), "-i", str(clip_b)]
    if flash:
        cmd += ["-f", "lavfi", "-i", f"color=white:s={w}x{h}:r=30:d={total}"]
    cmd += ["-filter_complex", transition_graph(p, w, h, 30, beat, 2 if flash else None),
            "-map", "[vout]", "-t", str(total), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "23", "-pix_fmt", "yuv420p", str(out)]
    run(cmd)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("catalog")
    r = sub.add_parser("random"); r.add_argument("--seed", type=int, default=1)
    r.add_argument("--kind", choices=["transition", "filter"], default="transition")
    pv = sub.add_parser("preview"); pv.add_argument("--clip-a", required=True)
    pv.add_argument("--clip-b", required=True); pv.add_argument("--out", required=True)
    pv.add_argument("--seed", type=int, default=1); pv.add_argument("--beat", type=float, default=1.0)
    pv.add_argument("--params", help="JSON params; default random by seed")
    fp = sub.add_parser("filter-preview"); fp.add_argument("--clip", required=True)
    fp.add_argument("--out", required=True); fp.add_argument("--seed", type=int, default=1)
    fp.add_argument("--params")
    a = ap.parse_args()
    if a.cmd == "catalog":
        print(json.dumps(catalog(), indent=1))
    elif a.cmd == "random":
        rng = random.Random(a.seed)
        print(json.dumps(random_transition(rng) if a.kind == "transition" else random_filter(rng)))
    elif a.cmd == "preview":
        p = json.loads(a.params) if a.params else random_transition(random.Random(a.seed))
        render_transition(p, a.clip_a, a.clip_b, a.out, beat=a.beat)
        print(json.dumps({"out": a.out, "params": p}))
    elif a.cmd == "filter-preview":
        p = json.loads(a.params) if a.params else random_filter(random.Random(a.seed))
        run(["ffmpeg", "-y", "-v", "error", "-i", a.clip, "-filter_complex",
             filter_graph(p), "-map", "[vout]", "-t", "2", "-an", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "23", a.out])
        print(json.dumps({"out": a.out, "params": p}))

if __name__ == "__main__":
    main()
