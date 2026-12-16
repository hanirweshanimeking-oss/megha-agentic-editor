#!/usr/bin/env python3
"""One-click AI background removal for Megha Editor (fast edition).

Engine: ISNet-Anime (free, local, CPU) via onnxruntime directly.
Speed (2026-12-16 benchmark, 2s Gojo clip): the stock rembg path runs the
model at fixed 1024x1024 (~4-6s/mask). Here the ONNX graph's fixed Resize
sizes are scaled down proportionally, giving smaller-input copies of the
same model: 512x512 mask IoU 0.97 vs 1024 at ~0.6-1.0s/mask. Quality
presets pick model size + mask step; key masks are computed in parallel
(2 workers x 2 threads) and cached per clip hash, so repeat edits of the
same clip window skip inference entirely.

Presets (--quality):
  preview   384 model, mask every 6 frames  (fastest, draft)
  fast      512 model, mask every 5 frames  (default; IoU ~0.97 vs quality)
  balanced  640 model, mask every 4 frames
  quality   1024 model, mask every 3 frames (original slow path)

Modes (--bg): transparent|green|blur|color:#RRGGBB|image:PATH
Temporal smoothing: alpha mask EMA across keyframes (reduces flicker),
scene-cut reset, linear interpolation between key masks.
Run with .venv-bg/bin/python; editor calls this as a subprocess.
"""
import argparse, concurrent.futures as cf, hashlib, json, os, subprocess
import sys, time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache-bg"
MODELS = ["isnet-anime", "u2net_human_seg", "u2net", "silueta", "u2netp"]
PRESETS = {  # quality -> (model input size, mask step)
    "preview": (384, 6),
    "fast": (512, 5),
    "balanced": (640, 4),
    "quality": (1024, 3),
}
MEAN = (0.485, 0.456, 0.406)


def probe(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_streams", "-show_format", str(path)], text=True)
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    fps = eval(v.get("avg_frame_rate", "30/1")) or 30.0
    return {"w": v["width"], "h": v["height"], "fps": float(fps),
            "dur": float(d["format"].get("duration", 0)),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


# ---------- model handling ----------
def _isnet_path():
    home = os.environ.get("REMBG_HOME") or str(Path.home() / ".rembg")
    p = Path(home) / "models" / "isnet-anime" / "isnet-anime.onnx"
    return p if p.exists() else None


def scaled_model(size):
    """Return path to ISNet copy scaled to size x size input (cached).

    The stock graph hard-codes 1024 input and fixed Resize target sizes.
    Scaling every Resize target proportionally yields a valid smaller
    model (verified: IoU 0.97 at 512 vs 1024 on Gojo frame).
    Falls back to the original 1024 model if onnx pkg is unavailable.
    """
    src = _isnet_path()
    if src is None or size >= 1024:
        return src
    dst = CACHE / "models" / f"isnet-{size}x{size}.onnx"
    if dst.exists() and dst.stat().st_size > 10_000_000:
        return dst
    try:
        import onnx
    except ImportError:
        return src
    dst.parent.mkdir(parents=True, exist_ok=True)
    m = onnx.load(str(src))
    s = size / 1024.0
    inits = {i.name: i for i in m.graph.initializer}
    for n in m.graph.node:
        if n.op_type == "Resize" and len(n.input) >= 4:
            t = inits.get(n.input[3])
            if t is None:
                continue
            arr = onnx.numpy_helper.to_array(t).copy()
            arr[2] = max(1, round(arr[2] * s))
            arr[3] = max(1, round(arr[3] * s))
            t.CopyFrom(onnx.numpy_helper.from_array(arr, t.name))
    for t in list(m.graph.input) + list(m.graph.output):
        d = t.type.tensor_type.shape.dim
        if len(d) == 4:
            d[2].dim_value = size
            d[3].dim_value = size
    del m.graph.value_info[:]
    tmp = dst.with_suffix(".tmp.onnx")
    onnx.save(m, str(tmp))
    tmp.replace(dst)
    return dst


class Masker:
    """Direct ORT ISNet masker; falls back to rembg for other models."""

    def __init__(self, model, size, threads=2):
        self.model, self.size = model, size
        self.session = None
        self.ort = None
        if model == "isnet-anime":
            path = scaled_model(size)
            if path is not None:
                import onnxruntime as ort
                so = ort.SessionOptions()
                so.intra_op_num_threads = threads
                so.inter_op_num_threads = 1
                so.graph_optimization_level = \
                    ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                self.ort = ort.InferenceSession(
                    str(path), sess_options=so,
                    providers=["CPUExecutionProvider"])
                self.input_name = self.ort.get_inputs()[0].name
                shape = self.ort.get_inputs()[0].shape
                self.size = int(shape[2]) if isinstance(shape[2], int) else size
        if self.ort is None:  # rembg fallback (other models / no onnx file)
            from rembg import new_session
            self.session = new_session(model)

    def mask(self, rgb):
        """rgb HxWx3 uint8 -> alpha HxW float32 0..1 at frame size."""
        h, w = rgb.shape[:2]
        if self.ort is not None:
            im = Image.fromarray(rgb).resize(
                (self.size, self.size), Image.Resampling.LANCZOS)
            px = np.asarray(im).astype(np.float32) / 255.0
            tensor = np.empty((1, 3, self.size, self.size), np.float32)
            for c in range(3):
                tensor[0, c] = px[:, :, c] - MEAN[c]
            pred = np.squeeze(self.ort.run(None, {self.input_name: tensor})[0][:, 0])
            pred = (pred - pred.min()) / ((pred.max() - pred.min()) or 1.0)
            mask = Image.fromarray((pred * 255).astype(np.uint8)).resize(
                (w, h), Image.Resampling.LANCZOS)
            return np.asarray(mask, dtype=np.float32) / 255.0
        from rembg import remove
        out = remove(Image.fromarray(rgb), session=self.session, only_mask=True)
        return np.asarray(out, dtype=np.float32) / 255.0


def feather(alpha, radius=1.2):
    if radius <= 0:
        return alpha
    im = Image.fromarray((alpha * 255).astype(np.uint8))
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, dtype=np.float32) / 255.0


def bg_frame(mode, w, h, rgb):
    if mode == "green":
        return np.full((h, w, 3), (0, 255, 0), np.uint8)
    if mode.startswith("color:"):
        hx = mode[6:].lstrip("#")
        c = tuple(int(hx[i:i+2], 16) for i in (0, 2, 4))
        return np.full((h, w, 3), c, np.uint8)
    if mode == "blur":
        im = Image.fromarray(rgb).filter(ImageFilter.GaussianBlur(18))
        return np.asarray(im)
    if mode.startswith("image:"):
        im = Image.open(mode[6:]).convert("RGB")
        scale = max(w / im.width, h / im.height)
        im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1))
        x, y = (im.width - w) // 2, (im.height - h) // 2
        return np.asarray(im.crop((x, y, x + w, y + h)))
    raise ValueError(f"unknown bg mode {mode}")


# ---------- mask cache ----------
def _cache_key(inp, start, dur, W, H, fps, model, size, step):
    p = Path(inp)
    st = p.stat()
    h = hashlib.sha256()
    h.update(f"{p.name}|{st.st_size}|{st.st_mtime_ns}|{start}|{dur}|"
             f"{W}x{H}@{fps}|{model}|{size}|step{step}".encode())
    if st.st_size <= 64_000_000:  # content-hash small clips (rename-safe)
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()[:24]


def _cache_load(key):
    f = CACHE / "masks" / f"{key}.npz"
    if not f.exists():
        return None
    try:
        d = np.load(f)
        return {int(k): d[k].astype(np.float32) for k in d.files}
    except Exception:
        return None


def _cache_save(key, masks):
    f = CACHE / "masks" / f"{key}.npz"
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **{str(k): v.astype(np.float16)
                                 for k, v in masks.items()})
    tmp.replace(f)


# ---------- main ----------
def remove_bg(inp, out, bg="green", model="isnet-anime", width=540,
              start=0.0, dur=None, smooth=0.45, sheet=None, log=print,
              step=None, quality="fast", workers=2, use_cache=True):
    """smooth: weight of previous mask (0=off, 0.45 default anti-flicker)."""
    size, preset_step = PRESETS.get(quality, PRESETS["fast"])
    if step is None:
        step = preset_step
    info = probe(inp)
    W = width if width and width < info["w"] else info["w"]
    W -= W % 2
    H = int(info["h"] * W / info["w"]); H -= H % 2
    fps = min(info["fps"], 30.0)
    total_dur = dur if dur else max(0.1, info["dur"] - start)
    n_frames = int(total_dur * fps)
    transparent = (bg == "transparent")
    if transparent and not str(out).endswith(".webm"):
        out = str(Path(out).with_suffix(".webm"))
    log(f"bg-remove {inp} -> {out} mode={bg} model={model} quality={quality} "
        f"model_size={size} step={step} {W}x{H}@{fps:.0f} ~{n_frames} frames")

    t0 = time.time()
    key = _cache_key(inp, start, dur, W, H, fps, model, size, step) \
        if use_cache else None
    cached = _cache_load(key) if key else None
    cache_hit = cached is not None
    if cache_hit:
        log(f"mask cache HIT ({len(cached)} key masks) - no inference")

    dec = ["ffmpeg", "-v", "error"]
    if start: dec += ["-ss", str(start)]
    dec += ["-i", str(inp)]
    if dur: dec += ["-t", str(dur)]
    dec += ["-vf", f"fps={fps},scale={W}:{H}", "-f", "rawvideo",
            "-pix_fmt", "rgb24", "-"]
    pin = subprocess.Popen(dec, stdout=subprocess.PIPE)

    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgba" if transparent else "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if info["audio"] and not transparent:
        if start: enc += ["-ss", str(start)]
        enc += ["-i", str(inp)]
        if dur: enc += ["-t", str(dur)]
        enc += ["-map", "0:v", "-map", "1:a?", "-c:a", "aac", "-b:a", "128k",
                "-shortest"]
    if transparent:
        enc += ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0",
                "-crf", "30", "-row-mt", "1"]
    else:
        preset = "ultrafast" if quality in ("preview", "fast") else "veryfast"
        enc += ["-c:v", "libx264", "-preset", preset, "-crf", "19",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    enc += [str(out)]
    pout = subprocess.Popen(enc, stdin=subprocess.PIPE)

    maskers = []
    if not cache_hit:
        workers = max(1, min(workers, 4))
        maskers = [Masker(model, size, threads=2) for _ in range(workers)]
        log(f"model ready x{workers} in {time.time()-t0:.1f}s")

    samples = []
    want = {int(n_frames * f) for f in (0.1, 0.35, 0.6, 0.85)}
    frame_bytes = W * H * 3
    all_masks = dict(cached) if cache_hit else {}
    prev_mask = None      # last smoothed key mask (for EMA + interpolation)
    prev_key_idx = None
    pending = []          # (idx, rgb) frames since last key, awaiting next key
    i = 0
    prev_rgb = None

    def emit(rgb, alpha, idx):
        a = feather(alpha)[..., None]
        if transparent:
            frame = np.dstack([rgb, (a[..., 0] * 255).astype(np.uint8)])
        else:
            bgf = bg_frame(bg, W, H, rgb)
            frame = (rgb * a + bgf * (1 - a)).astype(np.uint8)
        pout.stdin.write(frame.tobytes())
        if idx in want:
            samples.append((rgb.copy(), frame.copy(), alpha.copy()))

    def flush_pending(next_mask, next_idx):
        nonlocal pending
        for idx, rgb in pending:
            if prev_mask is None or next_mask is None or next_idx == prev_key_idx:
                alpha = next_mask if next_mask is not None else prev_mask
            else:
                wgt = (idx - prev_key_idx) / (next_idx - prev_key_idx)
                alpha = (1 - wgt) * prev_mask + wgt * next_mask
            emit(rgb, alpha, idx)
        pending = []

    CHUNK = 90
    while True:
        # decode one chunk, marking key frames (step grid + scene cuts)
        chunk = []  # (idx, rgb, is_key, is_cut)
        while len(chunk) < CHUNK:
            raw = pin.stdout.read(frame_bytes)
            if len(raw) < frame_bytes:
                break
            rgb = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
            cut = False
            if prev_rgb is not None:
                diff = np.abs(rgb[::8, ::8].astype(np.int16)
                              - prev_rgb[::8, ::8].astype(np.int16)).mean()
                cut = diff > 28
            prev_rgb = rgb
            is_key = (i % max(step, 1) == 0) or cut
            chunk.append((i, rgb, is_key, cut))
            i += 1
        if not chunk:
            break
        keys = [(idx, rgb, cut) for idx, rgb, is_key, cut in chunk if is_key]
        # compute missing key masks in parallel
        missing = [(idx, rgb) for idx, rgb, _ in keys if idx not in all_masks]
        if missing:
            def work(j_rgb):
                j, rgb = j_rgb
                return j, maskers[j % len(maskers)].mask(rgb)
            with cf.ThreadPoolExecutor(len(maskers)) as ex:
                for idx, alpha in ex.map(work, missing):
                    all_masks[idx] = np.clip((alpha - 0.08) / 0.84, 0, 1)
        # emit chunk in order with EMA smoothing + interpolation
        key_set = {idx: cut for idx, _, cut in keys}
        for idx, rgb, is_key, cut in chunk:
            if is_key:
                alpha = all_masks[idx]
                if cut:
                    flush_pending(prev_mask, prev_key_idx)  # close old shot
                    prev_mask = None
                if prev_mask is not None and smooth > 0 and not cut:
                    alpha = (1 - smooth) * alpha + smooth * prev_mask
                    # cache stores RAW masks; smoothing reapplied on hit
                flush_pending(alpha, idx)
                emit(rgb, alpha, idx)
                prev_mask, prev_key_idx = alpha, idx
            else:
                pending.append((idx, rgb))
        log(f"  {i}/{n_frames} frames {time.time()-t0:.0f}s")
    flush_pending(prev_mask, prev_key_idx)
    pin.wait(); pout.stdin.close(); pout.wait()
    elapsed = time.time() - t0
    if pout.returncode != 0:
        raise RuntimeError(f"ffmpeg encode failed rc={pout.returncode}")
    if key and not cache_hit and all_masks:
        try:
            _cache_save(key, all_masks)
        except Exception as e:
            log(f"mask cache save failed: {e}")

    sheet_path = make_sheet(samples, sheet, transparent) if sheet and samples else None
    res = {"path": str(out), "frames": i, "width": W, "height": H,
           "fps": fps, "mode": bg, "model": model, "quality": quality,
           "model_size": size, "step": step, "key_masks": len(all_masks),
           "cache_hit": cache_hit,
           "seconds": round(elapsed, 1),
           "sec_per_frame": round(elapsed / max(i, 1), 2),
           "sheet": sheet_path}
    log(json.dumps(res))
    return res


def make_sheet(samples, sheet, transparent):
    """Rows: original | result (checker if transparent) | mask."""
    rows = []
    tw = 270
    for rgb, frame, alpha in samples:
        th = int(rgb.shape[0] * tw / rgb.shape[1])
        orig = Image.fromarray(rgb).resize((tw, th))
        if transparent:
            chk = Image.new("RGB", (tw, th), (200, 200, 200))
            px = chk.load()
            for yy in range(th):
                for xx in range(tw):
                    if (xx // 12 + yy // 12) % 2:
                        px[xx, yy] = (120, 120, 120)
            fg = Image.fromarray(frame).resize((tw, th))
            chk.paste(fg, (0, 0), fg)
            res_im = chk
        else:
            res_im = Image.fromarray(frame).resize((tw, th))
        mask = Image.fromarray((alpha * 255).astype(np.uint8)).convert("RGB").resize((tw, th))
        row = Image.new("RGB", (tw * 3 + 8, th), (20, 20, 20))
        row.paste(orig, (0, 0)); row.paste(res_im, (tw + 4, 0)); row.paste(mask, (tw * 2 + 8, 0))
        rows.append(row)
    H = sum(r.height + 4 for r in rows)
    out = Image.new("RGB", (rows[0].width, H), (20, 20, 20))
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height + 4
    out.save(sheet, quality=88)
    return str(sheet)


def status():
    try:
        import onnxruntime  # noqa
        return {"available": True,
                "engine": "ISNet-Anime scaled-model (local CPU, fast presets)",
                "models": MODELS, "quality_presets": list(PRESETS),
                "default_quality": "fast"}
    except ImportError:
        return {"available": False, "note": "onnxruntime not in this python; "
                "editor calls .venv-bg/bin/python bg_remove.py"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Megha Editor one-click BG remove")
    ap.add_argument("input", nargs="?")
    ap.add_argument("output", nargs="?")
    ap.add_argument("--bg", default="green",
                    help="transparent|green|blur|color:#RRGGBB|image:PATH")
    ap.add_argument("--model", default="isnet-anime", choices=MODELS)
    ap.add_argument("--width", type=int, default=540)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--dur", type=float, default=None)
    ap.add_argument("--smooth", type=float, default=0.45)
    ap.add_argument("--quality", default="fast", choices=list(PRESETS),
                    help="preview|fast(default)|balanced|quality")
    ap.add_argument("--step", type=int, default=None,
                    help="mask every N frames (default from quality preset)")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--sheet", default=None)
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if a.status:
        print(json.dumps(status())); sys.exit(0)
    if not a.input or not a.output:
        ap.print_help(); sys.exit(2)
    print(json.dumps(remove_bg(a.input, a.output, bg=a.bg, model=a.model,
                               width=a.width, start=a.start, dur=a.dur,
                               smooth=a.smooth, sheet=a.sheet, step=a.step,
                               quality=a.quality, workers=a.workers,
                               use_cache=not a.no_cache)))
