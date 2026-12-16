#!/usr/bin/env python3
"""Auto-reframe test for Megha Editor (standalone; does not edit the editor).

Pipeline: Haar face detection (bundled cascades) -> TrackerMIL between
detections -> motion/saliency centroid fallback. Scene cuts re-seed the
tracker. Output: per-frame 9:16 crop coordinates JSON + proof sheet JPG.
Requires the .venv-cv venv (opencv-python-headless<5, pillow, numpy).
"""
import json, math, os, sys, time
import cv2
import numpy as np
from PIL import Image, ImageDraw

SRC = os.path.expanduser(
    "~/workspace/your_files/reels-separated/Jujutsu-Kaisen/Satoru-Gojo/gojo-raw-01.mp4")
OUT_JSON = os.path.join(os.path.dirname(__file__), "exports", "reframe-test.json")
OUT_SHEET = os.path.join(os.path.dirname(__file__), "exports", "reframe-test-sheet.jpg")
STEP = 3                 # sample every 3rd frame (30fps -> 10fps)
SCALE = 0.25             # detect/track at quarter res (MIL at 0.5 was >2min/clip), report source coords
CROP_W, CROP_H = 810, 1440   # exact 9:16 inside 1080x1500


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def largest_face(cascade, gray):
    faces = cascade.detectMultiScale(gray, 1.1, 5, minSize=(28, 28))
    if len(faces) == 0:
        return None, 0
    faces = [tuple(int(x) for x in f) for f in faces
             if 0.06 * gray.shape[1] < f[2] < 0.98 * gray.shape[1]]
    if not faces:
        return None, 0
    return max(faces, key=lambda f: f[2] * f[3]), len(faces)


def motion_saliency_centre(gray, prev_gray):
    """Fallback subject centre: motion mass, else contrast saliency."""
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w]
    prior = np.exp(-(((xx - w / 2) / (0.42 * w)) ** 2 +
                     ((yy - h * 0.42) / (0.42 * h)) ** 2)).astype(np.float32)
    if prev_gray is not None:
        diff = cv2.GaussianBlur(cv2.absdiff(gray, prev_gray), (21, 21), 0)
        weight = np.maximum(diff.astype(np.float32) - 18, 0) * prior
        if weight.sum() > 4000:
            return (float((weight * xx).sum() / weight.sum()),
                    float((weight * yy).sum() / weight.sum()), "motion")
    sal = cv2.absdiff(gray, cv2.GaussianBlur(gray, (0, 0), 18)).astype(np.float32)
    weight = np.maximum(sal - 22, 0) * prior
    if weight.sum() <= 0:
        return w / 2, h * 0.42, "centre"
    return (float((weight * xx).sum() / weight.sum()),
            float((weight * yy).sum() / weight.sum()), "saliency")


def main():
    t0 = time.time()
    cap = cv2.VideoCapture(SRC)
    if not cap.isOpened():
        print(json.dumps({"ok": False, "error": f"cannot open {SRC}"})); return 2
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    casc = {n: cv2.CascadeClassifier(cv2.data.haarcascades + f)
            for n, f in [("frontal_default", "haarcascade_frontalface_default.xml"),
                         ("frontal_alt2", "haarcascade_frontalface_alt2.xml"),
                         ("profile", "haarcascade_profileface.xml")]}
    # DNN face detector: API exists but YuNet model is NOT bundled in the wheel.
    dnn_note = "FaceDetectorYN_create present; model file not bundled in wheel"
    try:
        cv2.FaceDetectorYN_create("", "", (320, 320))
        dnn_note += "; empty-model create unexpectedly succeeded"
    except cv2.error as e:
        dnn_note += f"; empty-model create fails: {str(e).splitlines()[0][:120]}"

    tracker = None
    prev_gray = None
    crop_cx, crop_cy = W / 2, H / 2
    rows, proof = [], []
    stats = dict(sampled=0, haar_any=0, haar_default=0, haar_alt2=0, haar_profile=0,
                 tracker_ok=0, tracker_tried=0, cuts=0, reseeds=0,
                 method={})
    proof_times = [1.0, 5.0, 9.0, 13.0, 17.0, 21.0, 25.0, 29.0]

    idx = -1
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        idx += 1
        if idx % STEP:
            continue
        t = idx / fps
        small = cv2.resize(frame, None, fx=SCALE, fy=SCALE)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        stats["sampled"] += 1

        cut = False
        if prev_gray is not None:
            mad = float(cv2.absdiff(gray, prev_gray).mean())
            cut = mad > 34
        if cut:
            stats["cuts"] += 1
            tracker = None

        found = {}
        for name, c in casc.items():
            box, _ = largest_face(c, gray)
            if box:
                found[name] = box
                stats["haar_" + name.split("_")[-1] if name != "frontal_default"
                      else "haar_default"] += 1
        face = found.get("frontal_default") or found.get("frontal_alt2") or found.get("profile")
        if face:
            stats["haar_any"] += 1

        # Tracker update (before possible re-seed)
        track_box, track_ok = None, False
        if tracker is not None and not cut:
            stats["tracker_tried"] += 1
            track_ok, tb = tracker.update(small)
            if track_ok:
                track_box = tuple(int(v) for v in tb)
                stats["tracker_ok"] += 1
            else:
                tracker = None

        # Decide subject centre (small coords) + method
        if face:
            cx, cy, method = face[0] + face[2] / 2, face[1] + face[3] / 2, "haar"
            # Re-seed tracker on cut/failure or if it drifted far from the face
            drift = (track_box is None or
                     abs(track_box[0] + track_box[2] / 2 - cx) > 0.28 * gray.shape[1])
            if tracker is None or drift:
                pad = 0.18
                bx = clamp(face[0] - face[2] * pad, 0, gray.shape[1] - 10)
                by = clamp(face[1] - face[3] * pad, 0, gray.shape[0] - 10)
                bw = min(face[2] * (1 + 2 * pad), gray.shape[1] - bx)
                bh = min(face[3] * (1 + 2 * pad), gray.shape[0] - by)
                tracker = cv2.TrackerMIL_create()
                tracker.init(small, (int(bx), int(by), int(bw), int(bh)))
                stats["reseeds"] += 1
                track_box = (int(bx), int(by), int(bw), int(bh))
        elif track_ok and track_box:
            cx, cy, method = (track_box[0] + track_box[2] / 2,
                              track_box[1] + track_box[3] / 2, "trackerMIL")
        else:
            cx, cy, method = motion_saliency_centre(gray, prev_gray)
            if tracker is None:  # seed tracker on fallback box so it can carry
                bw, bh = gray.shape[1] * 0.45, gray.shape[0] * 0.38
                bx = clamp(cx - bw / 2, 0, gray.shape[1] - bw)
                by = clamp(cy - bh / 2, 0, gray.shape[0] - bh)
                tracker = cv2.TrackerMIL_create()
                tracker.init(small, (int(bx), int(by), int(bw), int(bh)))
                stats["reseeds"] += 1
        stats["method"][method] = stats["method"].get(method, 0) + 1

        # Desired crop centre (source coords); face sits slightly above centre
        want_cx = cx / SCALE
        want_cy = cy / SCALE + CROP_H * 0.06
        if cut:  # snap on cut, smooth within a shot
            crop_cx, crop_cy = want_cx, want_cy
        else:
            crop_cx += clamp(0.35 * (want_cx - crop_cx), -22, 22)
            crop_cy += clamp(0.35 * (want_cy - crop_cy), -22, 22)
        crop_x = int(round(clamp(crop_cx - CROP_W / 2, 0, W - CROP_W)))
        crop_y = int(round(clamp(crop_cy - CROP_H / 2, 0, H - CROP_H)))

        def src_box(b):
            return [int(v / SCALE) for v in b] if b else None
        rows.append(dict(t=round(t, 3), frame=idx, method=method, cut=cut,
                         face=src_box(face), tracker=src_box(track_box),
                         subject_cx=int(cx / SCALE), subject_cy=int(cy / SCALE),
                         crop=dict(x=crop_x, y=crop_y, w=CROP_W, h=CROP_H)))
        prev_gray = gray

        if proof_times and t >= proof_times[0]:
            proof_times.pop(0)
            proof.append((t, method, frame.copy(), src_box(face),
                          src_box(track_box), crop_x, crop_y))
    cap.release()

    xs = [r["crop"]["x"] for r in rows]; ys = [r["crop"]["y"] for r in rows]
    steps = [abs(xs[i] - xs[i - 1]) for i in range(1, len(xs))]
    n = max(stats["sampled"], 1)
    summary = dict(
        source=SRC, width=W, height=H, fps=fps, frames=total,
        duration_s=round(total / fps, 2), sampled_frames=stats["sampled"],
        sample_step=STEP, opencv=cv2.__version__,
        haar_any_pct=round(100 * stats["haar_any"] / n, 1),
        haar_default_pct=round(100 * stats["haar_default"] / n, 1),
        haar_alt2_pct=round(100 * stats["haar_alt2"] / n, 1),
        haar_profile_pct=round(100 * stats["haar_profile"] / n, 1),
        tracker_ok_pct=round(100 * stats["tracker_ok"] / max(stats["tracker_tried"], 1), 1),
        tracker_tried=stats["tracker_tried"], reseeds=stats["reseeds"],
        scene_cuts=stats["cuts"], method_counts=stats["method"],
        crop=dict(w=CROP_W, h=CROP_H, x_min=min(xs), x_max=max(xs),
                  y_min=min(ys), y_max=max(ys),
                  mean_abs_x_step=round(float(np.mean(steps)), 2) if steps else 0),
        dnn_note=dnn_note,
        csrt_kcf_saliency="absent in opencv-python-headless (contrib-only); used TrackerMIL",
        runtime_s=round(time.time() - t0, 1))
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(dict(summary=summary, frames=rows), f, indent=1)

    # Proof sheet: full frame + crop rect (yellow) + face (green)/tracker (cyan),
    # beside the actual 9:16 crop result.
    cols, pw, ph, cw = 4, 216, 300, 169
    rows_n = math.ceil(len(proof) / cols)
    sheet = Image.new("RGB", (cols * (pw + cw + 12) + 12, rows_n * (ph + 34) + 12), (18, 18, 22))
    d = ImageDraw.Draw(sheet)
    for i, (t, method, frame, face, track, cx0, cy0) in enumerate(proof):
        ox = 12 + (i % cols) * (pw + cw + 12); oy = 12 + (i // cols) * (ph + 34)
        full = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).resize((pw, ph))
        crop = Image.fromarray(cv2.cvtColor(
            frame[cy0:cy0 + CROP_H, cx0:cx0 + CROP_W], cv2.COLOR_BGR2RGB)).resize((cw, ph))
        sheet.paste(full, (ox, oy)); sheet.paste(crop, (ox + pw + 6, oy))
        sx, sy = pw / W, ph / H
        d.rectangle([ox + cx0 * sx, oy + cy0 * sy,
                     ox + (cx0 + CROP_W) * sx, oy + (cy0 + CROP_H) * sy],
                    outline=(255, 210, 0), width=3)
        for box, col in ((track, (0, 220, 255)), (face, (60, 255, 90))):
            if box:
                d.rectangle([ox + box[0] * sx, oy + box[1] * sy,
                             ox + (box[0] + box[2]) * sx, oy + (box[1] + box[3]) * sy],
                            outline=col, width=2)
        d.text((ox, oy + ph + 6),
               f"t={t:.1f}s {method} crop x={cx0} y={cy0}", fill=(240, 240, 240))
    sheet.save(OUT_SHEET, quality=88)
    print(json.dumps({"ok": True, "summary": summary,
                      "json": OUT_JSON, "sheet": OUT_SHEET}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
