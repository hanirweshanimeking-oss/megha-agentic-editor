#!/usr/bin/env python3
"""
fast_reel.py — one-command anime reel pipeline (anime-edit-master).

Given a character clip folder + an audio file + a target duration it:
  1. frame-checks candidate clips automatically (1 fps thumbnails: sharpness,
     brightness, saturation, motion; rejects black/blurry/still/scene-cut
     windows) and picks the best segment window in each chosen clip,
  2. measures the beat grid from the audio itself (spectral-flux onset
     envelope, tempo + phase grid search — never a guessed BPM),
  3. starts the audio on a measured beat in its highest-energy window,
  4. cuts on the beat: every transition CENTER lands on a beat,
     varied smooth xfade transitions, no flash/shake spam,
  5. grades (contrast/saturation/sharpen/vignette), adds a text hook,
  6. loudnorms to -14 LUFS, extracts a cover + contact sheet,
  7. verifies: ffprobe specs, volumedetect, and re-measures the beat
     phase of the finished file to report cut-vs-beat offset in ms.

Example:
  python3 fast_reel.py \
    --character-dir ~/workspace/your_files/reels-separated/Jujutsu-Kaisen/Satoru-Gojo \
    --audio ~/workspace/user/files/DJ_Snake_-_Magenta_Riddim_128k__1_sjas.mp3 \
    --duration 18 --title "THE STRONGEST" --subtitle "SATORU GOJO" \
    --out ~/workspace/your_files/like-this-reel/fast-gojo.mp4

Only user-supplied / original audio. Never downloads music or clips.
Deps: ffmpeg/ffprobe, python3 + numpy (scipy not required).
"""
import argparse, json, math, os, random, subprocess, sys, time
from pathlib import Path

import numpy as np

TRANSITIONS = ["smoothleft", "circleopen", "hblur", "slideup", "smoothright",
               "zoomin", "smoothdown", "radial", "hblur", "circleclose",
               "slideleft", "smoothup"]
FONT_CANDIDATES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "ai-video-editor/assets/fonts/ttf"
LILITA = Path.home() / "workspace/your_files/roblox-2d-mom/LilitaOne.ttf"
# verified character registry: slug -> (library dir, verified json)
LIB = Path.home() / "workspace/your_files/reels-separated"
CHARACTERS = {
    "gojo": ("Jujutsu-Kaisen/Satoru-Gojo", "gojo.json"),
    "makima": ("Chainsaw-Man/Makima", "makima.json"),
    "tanjiro": ("Demon-Slayer/Tanjiro-Kamado", "tanjiro.json"),
    "naruto": ("Naruto/Naruto-Uzumaki", "naruto.json"),
    "sasuke": ("Naruto/Sasuke-Uchiha", "sasuke.json"),
    "luffy": ("One-Piece/Monkey-D-Luffy", "luffy.json"),
    "yuji": ("Jujutsu-Kaisen/Yuji-Itadori", "yuji.json"),
    "rengoku": ("Demon-Slayer/Kyojuro-Rengoku", "rengoku.json"),
    "marin": ("My-Dress-Up-Darling/Marin-Kitagawa", "marin.json"),
}

def velocity_expr(v, seg):
    """Correct CapCut velocity remap (TASTE.md gentle): fast at cut ->
    slow at segment centre (beat) -> fast out. Output PTS = t - A*sin(2pi t/seg),
    A=v*seg/2pi, derivative 1-v*cos(..): v=0.35 => 1.54x fast, 0.74x slow.
    Monotonic for v<1, total duration unchanged."""
    v = max(0.0, min(0.6, v))
    if v == 0: return None
    A = v * seg / (2 * math.pi)
    return f"setpts='PTS-({A:.5f}/TB)*sin(2*PI*PTS*TB/{seg:.4f})',fps=30"

def parse_lyrics(path, audio_start=0.0, song_time=False):
    """Timed 'start|end|text' (vocal onsets) or plain lines.
    song_time=True: timestamps are in song time, shifted by -audio_start."""
    out = []
    for line in Path(path).expanduser().read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"): continue
        parts = line.split("|")
        if len(parts) == 3:
            st, en = float(parts[0]), float(parts[1])
            if song_time: st, en = st - audio_start, en - audio_start
            out.append((st, en, parts[2].strip()))
        else:
            out.append((None, None, line))
    return out

def schedule_lyrics(events, duration, period):
    timed = [(s, e, t) for s, e, t in events if s is not None and e > 0 and s < duration]
    if timed:
        return [(max(0.0, s), min(e, duration), t) for s, e, t in timed]
    plain = [t for _, _, t in events]
    step = max(period * 2, duration / max(1, len(plain)))
    return [(i * step, min((i + 1) * step, duration), t)
            for i, t in enumerate(plain) if i * step < duration]

def lyric_filters(events, style, W, H):
    """elegant: small serif low-centre + thin line (Kalyani/DdOt taste);
    pop: big Lilita word-pop colour cycle (phonk/hype only)."""
    if style == "elegant":
        cand = [FONTS / "fraunces-700.ttf", FONTS / "fraunces-400.ttf"]
        font = next((str(c) for c in cand if c.exists()), FONT_CANDIDATES[0])
        size, y, border, colors = max(28, int(W * 0.058)), int(H * 0.76), 0, ["FFFFFF"]
    else:
        font = str(LILITA) if LILITA.exists() else FONT_CANDIDATES[0]
        size, y, border = max(40, int(W * 0.105)), int(H * 0.72), max(4, W // 90)
        colors = ["FFFFFF", "FFD93D", "4DFFEA", "FF5D8F"]
    fs = []
    for i, (st, en, text) in enumerate(events):
        t = text.upper() if style == "pop" else text
        if style == "pop":
            fontsize = f"'{size}*if(lt(t-{st:.3f},0.16),1.25-0.25*((t-{st:.3f})/0.16),1)'"
            alpha = f"'min(1,(t-{st:.3f})/0.05)'"
        else:
            fontsize = str(size)
            alpha = (f"'min(1,(t-{st:.3f})/0.15)*"
                     f"min(1,max(0,({en:.3f}-t)/0.15))'")
            fs.append(f"drawbox=x=(w-{int(W*0.22)})/2:y={y-size}:"
                      f"w={int(W*0.22)}:h=3:color=0xFF9EC6@0.9:t=fill:"
                      f"enable='between(t,{st:.3f},{en:.3f})'")
        fs.append(
            f"drawtext=fontfile={font}:text='{esc(t)}':fontsize={fontsize}:"
            f"fontcolor=0x{colors[i % len(colors)]}:borderw={border}:"
            f"bordercolor=black@0.85:shadowx=0:shadowy=4:shadowcolor=black@0.6:"
            f"x=(w-text_w)/2:y={y}-text_h/2:alpha={alpha}:"
            f"enable='between(t,{st:.3f},{en:.3f})'")
    return fs



def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,width,height,avg_frame_rate",
             "-show_entries", "format=duration", "-of", "json", str(path)])
    if r.returncode != 0:
        return None
    d = json.loads(r.stdout)
    v = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), None)
    if not v:
        return None
    return {"duration": float(d["format"]["duration"]),
            "width": v.get("width", 0), "height": v.get("height", 0)}


# ---------------------------------------------------------------- beat grid
def decode_mono(path, sr=22050):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1",
                        "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy(), sr


def onset_envelope(x, sr, hop=256, win=1024):
    """Spectral-flux onset envelope; returns (env, env_sr)."""
    if len(x) < win:
        return np.zeros(1), sr / hop
    window = np.hanning(win).astype(np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop]
    mag = np.abs(np.fft.rfft(frames * window, axis=1))
    # emphasise low frequencies (kick/bass hits carry the beat in phonk/dembow)
    weights = np.ones(mag.shape[1], dtype=np.float32)
    weights[: max(2, mag.shape[1] // 16)] = 2.0
    mag *= weights
    flux = np.maximum(np.diff(mag, axis=0), 0).sum(axis=1)
    flux = np.concatenate([[0], flux])
    # normalise with a moving median-ish scale
    scale = np.percentile(flux, 95) or 1.0
    return (flux / scale).astype(np.float64), sr / hop


def measure_beat_grid(x, sr):
    """Grid-search period (75-170 BPM) + phase maximising onset on beats.

    Never returns None / crashes on short or empty audio (B13): the strict
    search needs >=8 beats, so audio under ~2.5s left ``best`` as None and
    unpacking it raised TypeError. Such audio gets a relaxed >=2-beat
    search, and empty/silent/too-short input a neutral 120 BPM grid with
    the same keys, so callers (main + verify, render_template) can proceed.
    Audio that satisfied the strict search is measured exactly as before.
    """
    def fallback(env, esr):
        return {"bpm": 120.0, "period": 0.5, "phase": 0.0, "score": 0.0,
                "env": env, "env_sr": esr}

    if x is None or not (sr and sr > 0) or len(x) == 0:
        esr = sr / 256 if (sr and sr > 0) else 22050 / 256
        return fallback(np.zeros(1), esr)
    if not np.isfinite(x).all():  # NaN/inf samples poison every score
        x = np.nan_to_num(np.asarray(x, dtype=np.float64),
                          nan=0.0, posinf=0.0, neginf=0.0)
    env, esr = onset_envelope(x, sr)
    if not np.isfinite(env).all():
        env = np.nan_to_num(env, nan=0.0, posinf=0.0, neginf=0.0)

    def search(min_beats):
        best = None
        for bpm in np.arange(75, 170.01, 0.25):
            period = 60.0 / bpm
            step = period * esr
            if step < 4:
                continue
            # phase search at hop resolution
            n_phases = max(8, int(step))
            for ph in range(n_phases):
                idx = np.arange(ph, len(env), step).astype(int)
                idx = idx[idx < len(env)]
                if len(idx) < min_beats:
                    continue
                score = env[idx].mean()
                if best is None or score > best[0]:
                    best = (score, bpm, ph / esr)
        return best

    best = search(8)
    if best is None:  # short audio: previously crashed unpacking None
        best = search(2)
        if best is None or best[0] <= 0:  # empty / silent / <2 beats
            return fallback(env, esr)
    score, bpm, phase = best
    # refine period/phase locally at finer resolution
    for bpm2 in np.arange(bpm - 0.5, bpm + 0.501, 0.02):
        period = 60.0 / bpm2
        for dph in np.arange(-0.03, 0.0301, 0.002):
            ph = phase + dph
            idx = np.round((np.arange(ph, len(env) / esr, period)) * esr).astype(int)
            idx = idx[(idx >= 0) & (idx < len(env))]
            if len(idx) < 8:
                continue
            s = env[idx].mean()
            if s > score:
                score, bpm, phase = s, bpm2, ph
    return {"bpm": float(bpm), "period": 60.0 / float(bpm),
            "phase": float(phase % (60.0 / bpm)), "score": float(score),
            "env": env, "env_sr": esr}


def pick_audio_start(x, sr, grid, duration):
    """Highest-energy window whose start sits exactly on a measured beat.
    Onset peaks lag the grid point slightly; +20ms puts the kick peak,
    not the grid line, on the cut (verified in nice-edit v2)."""
    period, phase = grid["period"], grid["phase"]
    total = len(x) / sr
    if total <= duration + 1:
        return max(0.0, phase)
    # energy in 0.25s blocks
    block = int(sr * 0.25)
    n = len(x) // block
    energy = (x[: n * block].reshape(n, block) ** 2).mean(axis=1)
    win = max(1, int(duration / 0.25))
    csum = np.concatenate([[0], np.cumsum(energy)])
    win_energy = csum[win:] - csum[:-win]
    best_start, best_e = phase, -1
    t = phase
    while t + duration <= total:
        e = win_energy[min(int(t / 0.25), len(win_energy) - 1)]
        if e > best_e:
            best_e, best_start = e, t
        t += period * 4  # phrase-aligned starts only (every 4 beats)
    return float(best_start + 0.020)


# ------------------------------------------------------------- clip scoring
def score_clip(path, seg_len):
    """1fps thumbnails -> best segment window. Returns dict or None."""
    info = probe(path)
    if not info or info["duration"] < seg_len + 0.5 or info["width"] < 360:
        return None
    w, h = 90, 160
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vf",
         f"fps=1,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    raw = np.frombuffer(r.stdout, dtype=np.uint8)
    n = len(raw) // (w * h * 3)
    if n < 3:
        return None
    frames = raw[: n * w * h * 3].reshape(n, h, w, 3).astype(np.float32)
    gray = frames.mean(axis=3)
    bright = gray.mean(axis=(1, 2)) / 255.0
    sat = (frames.max(axis=3) - frames.min(axis=3)).mean(axis=(1, 2)) / 255.0
    lap = np.abs(np.diff(gray, axis=1)).mean(axis=(1, 2)) + \
        np.abs(np.diff(gray, axis=2)).mean(axis=(1, 2))
    motion = np.concatenate([[0], np.abs(np.diff(gray, axis=0)).mean(axis=(1, 2)) / 255.0])
    # per-second quality: sharp, well-exposed, colourful, moving but not a cut
    q = (np.minimum(lap / 12.0, 1.5)
         + np.clip(1 - np.abs(bright - 0.45) * 2.2, 0, 1)
         + np.clip(sat * 3, 0, 1)
         + np.where((motion > 0.004) & (motion < 0.09), 0.6,
                    np.where(motion >= 0.09, -1.2, -0.4)))  # scene cut / still
    q[(bright < 0.04) | (bright > 0.97)] = -5  # black / white flash frames
    win = max(2, int(math.ceil(seg_len)))
    best_i, best_s = 0, -1e9
    for i in range(0, max(1, n - win + 1)):
        s = q[i:i + win].mean() - 0.5 * (q[i:i + win] < 0).mean()
        if s > best_s:
            best_s, best_i = s, i
    start = min(float(best_i), max(0.0, info["duration"] - seg_len - 0.1))
    res_bonus = min(info["width"] * info["height"] / (720 * 1280), 2.0) * 0.15
    mid = frames[min(n - 1, best_i + win // 2)]
    small = mid[::20, ::11].mean(axis=2)  # ~8x8
    phash = "".join("1" if px > small.mean() else "0" for px in small.flatten()[:64])
    return {"path": str(path), "start": round(start, 2), "phash": phash,
            "score": round(float(best_s + res_bonus), 3),
            "width": info["width"], "height": info["height"],
            "duration": round(info["duration"], 2)}


def esc(text):
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[2])
    ap.add_argument("--character-dir", default=None)
    ap.add_argument("--character", choices=sorted(CHARACTERS), default=None,
                    help="verified character slug: sets dir + clips-file")
    ap.add_argument("--velocity", type=float, default=0.30,
                    help="CapCut velocity amount 0-0.6 (0=off, taste default 0.30)")
    ap.add_argument("--punch", type=float, default=0.08, help="zoom punch amount")
    ap.add_argument("--motion-blur", type=int, default=2, help="tmix frames (1=off)")
    ap.add_argument("--energy-curve", action="store_true",
                    help="variable beats/clip: build long -> drop short -> final hold")
    ap.add_argument("--lyrics", default=None, help="timed start|end|text or plain lines")
    ap.add_argument("--lyric-style", choices=["elegant", "pop"], default="elegant")
    ap.add_argument("--lyrics-song-time", action="store_true",
                    help="lyric timestamps are song time (shift by -audio-start)")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--no-taste-gate", action="store_true")
    ap.add_argument("--strict-taste", action="store_true",
                    help="exit 2 if taste gate fails")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--duration", type=float, default=18.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cover", default=None)
    ap.add_argument("--title", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--beats-per-clip", type=int, default=3)
    ap.add_argument("--transition", type=float, default=0.35)
    ap.add_argument("--audio-start", type=float, default=None,
                    help="override auto beat-aligned start (seconds)")
    ap.add_argument("--max-candidates", type=int, default=18)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--preset", default="ultrafast")
    ap.add_argument("--clips-file", default=None,
                    help="JSON list of {file,start} visually verified clips; "
                         "only these are used (recommended: automated scoring "
                         "cannot detect rotated/wrong-character source edits)")
    a = ap.parse_args()
    t0 = time.time()
    timings = {}

    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    cover = Path(a.cover).expanduser() if a.cover else \
        out.with_name(out.stem + "-cover.jpg")
    font = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)

    # ---- beat grid first (clip length depends on it)
    x, sr = decode_mono(Path(a.audio).expanduser())
    if len(x) == 0:
        sys.exit("audio decode failed")
    if a.character:
        rel, vjson = CHARACTERS[a.character]
        a.character_dir = a.character_dir or str(LIB / rel)
        a.clips_file = a.clips_file or str(HERE / "verified" / vjson)
    if not a.character_dir:
        ap.error("--character-dir or --character required")
    grid = measure_beat_grid(x, sr)
    period = grid["period"]
    if a.energy_curve:
        # build (beats+1) -> drop (beats) -> accelerating outro (beats-1) -> hold
        beats_seq, acc = [], 0.0
        while acc < a.duration:
            frac = acc / max(a.duration, 0.1)
            b = (a.beats_per_clip + 1 if frac < 0.4 else
                 a.beats_per_clip if frac < 0.7 else max(1, a.beats_per_clip - 1))
            beats_seq.append(b); acc += b * period
        if len(beats_seq) > 3: beats_seq[-1] = a.beats_per_clip  # final hold/loop
    else:
        beats_seq = [a.beats_per_clip] * max(3, int(round(a.duration / (a.beats_per_clip * period))))
    clip_durs = [b * period for b in beats_seq]
    clip_dur = clip_durs[0]
    n_clips = len(clip_durs)
    total = sum(clip_durs)
    audio_start = a.audio_start if a.audio_start is not None else \
        pick_audio_start(x, sr, grid, total)
    timings["beat_grid_s"] = round(time.time() - t0, 1)
    print(f"beat: {grid['bpm']:.2f} BPM period={period:.4f}s "
          f"phase={grid['phase']:.3f}s audio_start={audio_start:.3f}s "
          f"clips={n_clips} x {clip_dur:.3f}s = {total:.2f}s")

    # ---- frame-check + pick clips
    t = time.time()
    cdir = Path(a.character_dir).expanduser()
    files = sorted(p for p in cdir.iterdir()
                   if p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm"))
    if not files:
        sys.exit(f"no clips in {cdir}")
    rng = random.Random(a.seed)
    seg_len = max(clip_durs) + a.transition
    verified_starts = {}
    if a.clips_file:
        entries = json.loads(Path(a.clips_file).expanduser().read_text())
        by_name = {f.name: f for f in files}
        files = [by_name[e["file"]] for e in entries if e["file"] in by_name]
        verified_starts = {e["file"]: float(e.get("start", 2.0)) for e in entries}
        if not files:
            sys.exit("clips-file matched no files in character-dir")
    rng.shuffle(files)
    if verified_starts:
        # visually verified clips: probe only, skip scoring decode (fast path)
        scored = []
        for f in files[: a.max_candidates]:
            info = probe(f)
            if info and info["duration"] > seg_len:
                scored.append({"path": str(f), "start": 2.0,
                               "score": round(min(info["width"] * info["height"]
                                                  / (720 * 1280), 2.0), 3),
                               "width": info["width"], "height": info["height"],
                               "duration": round(info["duration"], 2)})
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=4) as ex:
            scored = [s for s in ex.map(lambda f: score_clip(f, seg_len),
                                        files[: a.max_candidates]) if s]
    for s in scored:  # verified window beats automated window
        if Path(s["path"]).name in verified_starts:
            s["start"] = verified_starts[Path(s["path"]).name]
    scored.sort(key=lambda s: -s["score"])
    chosen, deferred = [], []
    for s_ in scored:  # anti-repetition: skip near-duplicate looks (phash)
        h = s_.get("phash")
        if h and any(c.get("phash") and
                     sum(x != y for x, y in zip(h, c["phash"])) < 6 for c in chosen):
            deferred.append(s_)
        else:
            chosen.append(s_)
        if len(chosen) >= n_clips: break
    chosen = (chosen + deferred)[:n_clips]
    if len(chosen) < n_clips:
        sys.exit(f"only {len(chosen)} usable clips, need {n_clips}")
    # best clip opens (hook), second-best closes (finale)
    chosen = [chosen[0]] + chosen[2:] + [chosen[1]]
    timings["clip_scoring_s"] = round(time.time() - t, 1)
    for c in chosen:
        print(f"  clip score={c['score']} start={c['start']}s "
              f"{c['width']}x{c['height']} {Path(c['path']).name[:60]}")

    # ---- render: one ffmpeg, xfade chain, centers on beats
    t = time.time()
    W, H = a.width, a.height
    inputs, filters = [], []
    for i, c in enumerate(chosen):
        length = clip_durs[i] + (a.transition if 0 < i < n_clips - 1
                                 else a.transition / 2)
        inputs += ["-ss", str(c["start"]), "-t", f"{length + 0.5:.3f}",
                   "-i", c["path"]]
        chain = (f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
                 f"crop={W}:{H},fps=30,setsar=1,"
                 f"eq=contrast=1.08:saturation=1.18:brightness=0.01,"
                 f"trim=duration={length:.3f},setpts=PTS-STARTPTS")
        vel = velocity_expr(a.velocity, length)
        if vel: chain += "," + vel
        if a.punch > 0:
            chain += (f",scale=w='iw*(1+{a.punch}*exp(-6*t))':"
                      f"h='ih*(1+{a.punch}*exp(-6*t))':eval=frame,crop={W}:{H}")
        if a.motion_blur > 1: chain += f",tmix=frames={a.motion_blur}"
        filters.append(chain + f",trim=duration={length:.3f},setpts=PTS-STARTPTS[v{i}]")
    cur = "v0"
    centers = []
    cum = 0.0
    for i in range(1, n_clips):
        cum += clip_durs[i - 1]
        center = cum
        centers.append(round(center, 3))
        offset = center - a.transition / 2
        tr = TRANSITIONS[(i - 1) % len(TRANSITIONS)]
        filters.append(
            f"[{cur}][v{i}]xfade=transition={tr}:"
            f"duration={a.transition}:offset={offset:.3f}[x{i}]")
        cur = f"x{i}"
    if font and a.title:
        filters.append(
            f"[{cur}]drawtext=fontfile={font}:text='{esc(a.title)}':"
            f"fontsize={max(36,int(W*0.085))}:fontcolor=white:borderw=3:bordercolor=black@0.7:"
            f"x=(w-text_w)/2:y=h*0.10:enable='between(t,0,2.2)'[t1]")
        cur = "t1"
        if a.subtitle:
            filters.append(
                f"[{cur}]drawtext=fontfile={font}:text='{esc(a.subtitle)}':"
                f"fontsize={max(28,int(W*0.06))}:fontcolor=white:borderw=3:bordercolor=black@0.7:"
                f"x=(w-text_w)/2:y=h*0.10+{int(H*0.06)}:enable='between(t,0,2.2)'[t2]")
            cur = "t2"
        filters.append(
            f"[{cur}]drawtext=fontfile={font}:text='{esc(a.title)}':"
            f"fontsize={max(34,int(W*0.078))}:fontcolor=white:borderw=3:bordercolor=black@0.7:"
            f"x=(w-text_w)/2:y=h*0.82:"
            f"enable='between(t,{total-1.6:.2f},{total:.2f})'[t3]")
        cur = "t3"
    lyric_events = []
    if a.lyrics:
        lyric_events = schedule_lyrics(
            parse_lyrics(a.lyrics, audio_start, a.lyrics_song_time), total, period)
        for lf in lyric_filters(lyric_events, a.lyric_style, W, H):
            filters.append(f"[{cur}]{lf}[lyr{len(filters)}]")
            cur = f"lyr{len(filters)-1}"
    filters.append(f"[{cur}]format=yuv420p[vout]")
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs,
           "-ss", f"{audio_start:.3f}", "-t", f"{total:.3f}",
           "-i", str(Path(a.audio).expanduser()),
           "-filter_complex", ";".join(filters),
           "-map", "[vout]", "-map", f"{n_clips}:a",
           "-af", f"afade=t=in:d=0.15,afade=t=out:st={total-0.7:.2f}:d=0.7,"
                  f"loudnorm=I=-14:TP=-1:LRA=11",
           "-c:v", "libx264", "-preset", a.preset, "-crf", "20",
           "-r", "30", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    r = run(cmd)
    if r.returncode != 0:
        sys.exit("render failed:\n" + r.stderr[-3000:])
    timings["render_s"] = round(time.time() - t, 1)

    # ---- cover + contact sheet
    t = time.time()
    cover_filter = f"scale={W}:{H}"
    if font and a.title:
        cover_filter += (f",drawtext=fontfile={font}:text='{esc(a.title)}':"
                         f"fontsize={max(40,int(W*0.093))}:fontcolor=white:borderw=4:"
                         f"bordercolor=black@0.7:x=(w-text_w)/2:y=h*0.80")
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{total-1.0:.2f}",
         "-i", str(out), "-frames:v", "1", "-vf", cover_filter,
         "-q:v", "3", str(cover)])
    sheet = out.with_name(out.stem + "-sheet.jpg")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf",
         f"fps={n_clips}/{total:.3f},scale=270:480,tile={n_clips}x1:padding=4",
         "-frames:v", "1", "-q:v", "4", str(sheet)])
    timings["cover_s"] = round(time.time() - t, 1)

    # ---- verify: specs, volume, beat phase of finished file
    t = time.time()
    info = probe(out)
    vol = run(["ffmpeg", "-i", str(out), "-af", "volumedetect",
               "-f", "null", "-"]).stderr
    mean_db = max_db = None
    for line in vol.splitlines():
        if "mean_volume" in line:
            mean_db = float(line.split(":")[-1].replace("dB", ""))
        if "max_volume" in line:
            max_db = float(line.split(":")[-1].replace("dB", ""))
    ox, osr = decode_mono(out)
    ogrid = measure_beat_grid(ox, osr)
    # offset: finished-file beat phase vs transition-center grid (multiples
    # of clip_dur); phase is modulo period, centers sit on beat multiples
    offset_ms = ((ogrid["phase"] + period / 2) % period - period / 2) * 1000
    timings["verify_s"] = round(time.time() - t, 1)
    timings["total_s"] = round(time.time() - t0, 1)

    report = {
        "out": str(out), "cover": str(cover), "sheet": str(sheet),
        "duration_s": round(info["duration"], 2),
        "width": info["width"], "height": info["height"],
        "bpm_measured": round(grid["bpm"], 2), "period_s": round(period, 4),
        "audio_start_s": round(audio_start, 3),
        "beats_per_clip": a.beats_per_clip, "beats_seq": beats_seq,
        "clip_durs_s": [round(d, 3) for d in clip_durs],
        "velocity": a.velocity, "punch": a.punch, "motion_blur": a.motion_blur,
        "energy_curve": a.energy_curve, "character": a.character,
        "lyrics": [{"start": round(s,3), "end": round(e,3), "text": t}
                   for s, e, t in lyric_events],
        "lyric_style": a.lyric_style if a.lyrics else None,
        "transition_centers_s": centers,
        "beat_offset_ms": round(offset_ms, 1),
        "output_bpm_measured": round(ogrid["bpm"], 2),
        "mean_volume_db": mean_db, "max_volume_db": max_db,
        "clips": chosen, "timings": timings,
    }
    if not a.no_taste_gate:
        sys.path.insert(0, str(HERE))
        import taste_check
        report["taste_gate"] = taste_check.check(out)
        print("TASTE GATE:", "PASS" if report["taste_gate"]["pass"] else "REVIEW",
              report["taste_gate"]["warnings"], report["taste_gate"]["errors"])
    report_path = out.with_suffix(".json")
    report_path.write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "clips"},
                     indent=2))
    print(f"report: {report_path}")
    if a.strict_taste and not report.get("taste_gate", {}).get("pass", True):
        sys.exit(2)


if __name__ == "__main__":
    main()
