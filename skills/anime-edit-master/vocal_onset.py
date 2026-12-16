#!/usr/bin/env python3
"""vocal_onset.py -- timed lyrics from vocal onsets (faster-whisper, word timestamps).

Turns USER-SUPPLIED audio (never downloads music) into the timed-lyrics file
godmotion.py / fast_reel.py consume, plus a word-level JSON for word-by-word pop:

  lyrics.txt :  start|end|text          (one phrase per line, seconds)
  words.json :  [{"word": ..., "start": ..., "end": ...}, ...]

Two modes:
  transcribe  run faster-whisper on an audio file (optionally a --start/--end window)
  convert     reuse an existing ASR JSON (ddot-v3-work asr.py / asr-hi.py format:
              [{"s","e","text","words":[{"w","s","e","p"}]}]) -- no re-transcribing.
              Also accepts this module's own --asr-out and plain
              [{"start","end","text","words":[{"word","start","end"}]}] shapes.

Main process is pure stdlib. Whisper runs in a subprocess under a python that has
faster-whisper installed (auto-found, or --python / $VOCAL_ONSET_PYTHON).

Examples:
  # Kalyani chorus window, times rebased to the reel (audio_start=98 -> offset -98)
  python3 vocal_onset.py transcribe ~/workspace/user/files/KALYANI_....mp3 \
      --start 98 --end 150 --language hi --offset -98 \
      --out lyrics.txt --words words.json --asr-out asr.json

  # Reuse yesterday's ASR, no whisper run
  python3 vocal_onset.py convert asr-hi.json --offset -98 \
      --out lyrics.txt --words words.json

  # Short caption phrases (max 4 words each, timed from word onsets)
  python3 vocal_onset.py convert asr-hi.json --offset -98 --max-words 4 --out lyrics.txt

Then wire into the edit (times are already reel-relative after --offset):
  python3 ../godmotion/godmotion.py ... --audio <mp3> --audio-start 98 \
      --lyrics lyrics.txt --duration 30 ...

Importable API (for fast_reel / godmotion to call in-process):
  segments = load_asr_json(path)                 # -> [{s,e,text,words:[{w,s,e,p}]}]
  segments = transcribe(audio, start=98, end=150, language="hi")
  phrases, words = build(segments, offset=-98, max_words=4)
  write_lyrics(phrases, "lyrics.txt"); write_words(words, "words.json")
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
# Known faster-whisper venv + model cache on this machine (ddot-v3-work).
KNOWN_VENV_PYTHON = HOME / "workspace/your_files/like-this-reel/ddot-v3-work/.venv/bin/python"
KNOWN_MODEL_DIR = HOME / "workspace/your_files/like-this-reel/ddot-v3-work/models"
DEFAULT_MODEL = "small"
MIN_DUR = 0.08  # whisper sometimes emits zero-length words; give captions a floor


# --------------------------------------------------------------------------- ASR shape
def _f(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def normalize_segments(raw):
    """Accept asr.py format, this module's format, or {segments:[...]} -> canonical list.

    Canonical: [{"s": float, "e": float, "text": str,
                 "words": [{"w": str, "s": float, "e": float, "p": float|None}]}]
    """
    if isinstance(raw, dict):
        raw = raw.get("segments") or raw.get("results") or []
    out = []
    for seg in raw or []:
        if not isinstance(seg, dict):
            continue
        words = []
        for w in seg.get("words") or []:
            if not isinstance(w, dict):
                continue
            text = str(w.get("w", w.get("word", ""))).strip()
            if not text:
                continue
            s = _f(w.get("s", w.get("start")))
            e = _f(w.get("e", w.get("end")), s)
            p = w.get("p", w.get("probability"))
            words.append({"w": text, "s": s, "e": max(e, s),
                          "p": None if p is None else _f(p)})
        text = str(seg.get("text", "")).strip()
        if not text and words:
            text = " ".join(w["w"] for w in words)
        if not text:
            continue
        s = _f(seg.get("s", seg.get("start")), words[0]["s"] if words else 0.0)
        e = _f(seg.get("e", seg.get("end")), words[-1]["e"] if words else s)
        if words:  # trust word onsets over segment bounds (segment s can precede voice)
            s = min(s, words[0]["s"]) if seg.get("s", seg.get("start")) is not None else words[0]["s"]
            e = max(e, words[-1]["e"])
        out.append({"s": s, "e": max(e, s), "text": text, "words": words})
    out.sort(key=lambda x: x["s"])
    return out


def load_asr_json(path):
    return normalize_segments(json.loads(Path(path).expanduser().read_text(encoding="utf-8")))


# --------------------------------------------------------------------------- build outputs
def clean_text(t):
    """One caption line: collapse whitespace, strip pipes (godmotion splits on '|')."""
    t = re.sub(r"\s+", " ", str(t)).strip()
    return t.replace("|", "/").strip(" ")


def build(segments, offset=0.0, start=None, end=None, max_words=0,
          max_phrase_sec=0.0, min_prob=0.0):
    """Segments -> (phrases, words) with offset applied.

    phrases: [(start, end, text)]   words: [{"word","start","end"}]
    start/end filter in SOURCE time (before offset). Anything ending at/before
    t=0 after offset is dropped; starts are clamped to 0. max_words / max_phrase_sec
    chunk long segments by word onsets (needs word timestamps; else segment kept whole).
    """
    phrases, words = [], []
    for seg in segments:
        if start is not None and seg["e"] <= start:
            continue
        if end is not None and seg["s"] >= end:
            continue
        seg_words = [w for w in seg["words"]
                      if (start is None or w["e"] > start)
                      and (end is None or w["s"] < end)
                      and (min_prob <= 0 or w["p"] is None or w["p"] >= min_prob)]
        for w in seg_words:
            s, e = w["s"] + offset, w["e"] + offset
            if e <= 0:
                continue
            words.append({"word": clean_text(w["w"]),
                          "start": round(max(s, 0.0), 3),
                          "end": round(max(e, max(s, 0.0) + MIN_DUR), 3)})
        # phrase(s)
        chunks = []
        if seg_words and (max_words > 0 or max_phrase_sec > 0):
            cur = []
            for w in seg_words:
                if cur and ((max_words and len(cur) >= max_words)
                            or (max_phrase_sec and w["e"] - cur[0]["s"] > max_phrase_sec)):
                    chunks.append(cur)
                    cur = []
                cur.append(w)
            if cur:
                chunks.append(cur)
            chunks = [(c[0]["s"], c[-1]["e"], " ".join(x["w"] for x in c)) for c in chunks]
        else:
            s, e = seg["s"], seg["e"]
            text = seg["text"]
            if seg_words:
                s, e = seg_words[0]["s"], seg_words[-1]["e"]
                if len(seg_words) < len(seg["words"]):  # window/prob filter cut words
                    text = " ".join(w["w"] for w in seg_words)
            if start is not None:
                s = max(s, start)
            if end is not None:
                e = min(e, end)
            chunks = [(s, e, text)]
        for s, e, text in chunks:
            text = clean_text(text)
            s, e = s + offset, e + offset
            if not text or e <= 0:
                continue
            s = max(s, 0.0)
            phrases.append((round(s, 3), round(max(e, s + MIN_DUR), 3), text))
    phrases.sort(key=lambda x: x[0])
    words.sort(key=lambda x: x["start"])
    # de-overlap phrases: a phrase never runs past the next phrase's onset
    fixed = []
    for i, (s, e, t) in enumerate(phrases):
        if i + 1 < len(phrases) and e > phrases[i + 1][0] > s:
            e = round(phrases[i + 1][0], 3)  # next onset wins, even if phrase gets tiny
            fixed.append((s, max(e, round(s + 0.01, 3)), t))
        else:
            fixed.append((s, max(e, round(s + MIN_DUR, 3)), t))
    return fixed, words


def lyrics_text(phrases):
    return "".join(f"{s:.3f}|{e:.3f}|{t}\n" for s, e, t in phrases)


def write_lyrics(phrases, path):
    if str(path) == "-":
        sys.stdout.write(lyrics_text(phrases))
    else:
        p = Path(path).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(lyrics_text(phrases), encoding="utf-8")


def write_words(words, path):
    if str(path) == "-":
        json.dump(words, sys.stdout, ensure_ascii=False, indent=1)
        sys.stdout.write("\n")
    else:
        p = Path(path).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(words, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- whisper subprocess
def _has_whisper(python):
    try:
        r = subprocess.run([str(python), "-c", "import faster_whisper"],
                           capture_output=True, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def find_whisper_python(explicit=None):
    """--python > $VOCAL_ONSET_PYTHON > known ddot-v3 venv > this interpreter."""
    candidates = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    if os.environ.get("VOCAL_ONSET_PYTHON"):
        candidates.append(Path(os.environ["VOCAL_ONSET_PYTHON"]).expanduser())
    candidates += [KNOWN_VENV_PYTHON, Path(sys.executable)]
    seen = set()
    for c in candidates:
        if str(c) in seen:
            continue
        seen.add(str(c))
        if c.exists() and _has_whisper(c):
            return c
    tried = ", ".join(str(c) for c in candidates)
    raise SystemExit(
        "vocal_onset: no python with faster-whisper found. Tried: " + tried +
        "\nPass --python <venv>/bin/python (venv with `pip install faster-whisper`).")


_WORKER = r"""
import json, sys, wave
cfg = json.load(sys.stdin)
import numpy as np
from faster_whisper import WhisperModel

path, start, end = cfg["audio"], cfg.get("start"), cfg.get("end")
if path.lower().endswith(".wav"):
    w = wave.open(path)
    sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    audio = np.frombuffer(raw, dtype=dt).astype(np.float32)
    audio = (audio - 128.0) / 128.0 if sw == 1 else audio / float(2 ** (8 * sw - 1))
    if ch > 1:
        audio = audio.reshape(-1, ch).mean(axis=1)
    if sr != 16000:  # linear resample; ffmpeg path normally avoids this
        idx = np.linspace(0, len(audio) - 1, int(len(audio) * 16000 / sr))
        audio = np.interp(idx, np.arange(len(audio)), audio).astype(np.float32)
else:
    from faster_whisper.audio import decode_audio
    audio = decode_audio(path, sampling_rate=16000)
base = 0.0
if cfg.get("pre_sliced"):
    base = float(start or 0.0)
else:
    a = int((start or 0.0) * 16000)
    b = int(end * 16000) if end else len(audio)
    audio, base = audio[a:b], float(start or 0.0)
if len(audio) < 1600:
    print(json.dumps({"language": None, "segments": []})); sys.exit(0)

kw = {"device": cfg.get("device", "cpu"), "compute_type": cfg.get("compute_type", "int8")}
if cfg.get("download_root"):
    kw["download_root"] = cfg["download_root"]
if cfg.get("local_files_only"):
    kw["local_files_only"] = True
model = WhisperModel(cfg.get("model", "small"), **kw)
segs, info = model.transcribe(
    audio, language=cfg.get("language") or None, word_timestamps=True,
    vad_filter=bool(cfg.get("vad")), beam_size=int(cfg.get("beam", 5)),
    initial_prompt=cfg.get("initial_prompt") or None)
out = []
for s in segs:
    words = [{"w": x.word, "s": round(x.start + base, 3), "e": round(x.end + base, 3),
              "p": round(x.probability, 3)} for x in (s.words or [])]
    out.append({"s": round(s.start + base, 3), "e": round(s.end + base, 3),
                "text": s.text.strip(), "words": words})
    print(f"{s.start + base:8.2f}-{s.end + base:8.2f} {s.text.strip()}", file=sys.stderr, flush=True)
print(json.dumps({"language": info.language,
                  "language_probability": round(info.language_probability, 3),
                  "segments": out}, ensure_ascii=False))
"""


def _extract_window(audio, start, end, tmpdir):
    """ffmpeg -> 16k mono wav slice (accurate seek). Returns path or None if no ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    out = Path(tmpdir) / "window-16k.wav"
    cmd = [ffmpeg, "-v", "error", "-y"]
    if start:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(audio)]
    if end is not None:
        cmd += ["-t", f"{max(end - (start or 0.0), 0.1):.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists() or out.stat().st_size < 1000:
        print(f"vocal_onset: ffmpeg slice failed ({r.stderr.strip()[:200]}); "
              "handing original file to whisper", file=sys.stderr)
        return None
    return out


def transcribe(audio, start=None, end=None, language=None, model=DEFAULT_MODEL,
               python=None, model_dir=None, beam=5, vad=False, device="cpu",
               compute_type="int8", initial_prompt=None, local_files_only=False,
               quiet=False):
    """Run faster-whisper in the venv subprocess. Returns canonical segments (source times)."""
    audio = Path(audio).expanduser()
    if not audio.exists():
        raise SystemExit(f"vocal_onset: audio not found: {audio}")
    if end is not None and start is not None and end <= start:
        raise SystemExit("vocal_onset: --end must be greater than --start")
    py = find_whisper_python(python)
    if model_dir is None and KNOWN_MODEL_DIR.exists():
        model_dir = KNOWN_MODEL_DIR  # reuse cached small model; no re-download
    with tempfile.TemporaryDirectory(prefix="vocal-onset-") as tmp:
        sliced = _extract_window(audio, start, end, tmp)
        cfg = {"audio": str(sliced or audio), "pre_sliced": bool(sliced),
               "start": start, "end": end, "language": language, "model": model,
               "download_root": str(model_dir) if model_dir else None,
               "beam": beam, "vad": vad, "device": device,
               "compute_type": compute_type, "initial_prompt": initial_prompt,
               "local_files_only": local_files_only}
        if not quiet:
            print(f"vocal_onset: {py} model={model} language={language or 'auto'} "
                  f"window={start or 0}-{end if end is not None else 'end'}s "
                  f"({'ffmpeg slice' if sliced else 'direct decode'})", file=sys.stderr)
        r = subprocess.run([str(py), "-c", _WORKER], input=json.dumps(cfg),
                           capture_output=True, text=True)
        if r.stderr and not quiet:
            sys.stderr.write(r.stderr)
        if r.returncode != 0:
            raise SystemExit(f"vocal_onset: whisper subprocess failed ({r.returncode}):\n"
                             + (r.stderr or r.stdout)[-2000:])
        # worker prints segment lines to stderr; stdout's last line is the JSON payload
        payload = json.loads(r.stdout.strip().splitlines()[-1])
    if not quiet:
        print(f"vocal_onset: detected language={payload.get('language')} "
              f"p={payload.get('language_probability')}", file=sys.stderr)
    return normalize_segments(payload["segments"])


# --------------------------------------------------------------------------- CLI
def _common(ap):
    ap.add_argument("--out", default="-",
                    help="timed lyrics file 'start|end|text' (default: stdout)")
    ap.add_argument("--words", default=None,
                    help="word-level JSON [{word,start,end}] path ('-' for stdout)")
    ap.add_argument("--offset", type=float, default=0.0,
                    help="seconds added to every time; use -<audio_start> to rebase "
                         "song times onto the reel (e.g. --start 98 --offset -98)")
    ap.add_argument("--max-words", type=int, default=0,
                    help="chunk phrases to at most N words (caption pop); 0 = whole segment")
    ap.add_argument("--max-phrase-sec", type=float, default=0.0,
                    help="chunk phrases to at most S seconds; 0 = off")
    ap.add_argument("--min-prob", type=float, default=0.0,
                    help="drop words below this whisper probability (0 = keep all)")
    ap.add_argument("--quiet", action="store_true")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    # Flat shorthand: `vocal_onset.py song.mp3 ...` / `vocal_onset.py asr.json ...`
    if argv and argv[0] not in ("transcribe", "convert", "-h", "--help"):
        argv.insert(0, "convert" if argv[0].lower().endswith(".json") else "transcribe")

    ap = argparse.ArgumentParser(
        prog="vocal_onset.py",
        description="Timed lyrics (start|end|text) + word JSON from vocal onsets. "
                    "User-supplied audio only; never downloads music.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("transcribe", help="faster-whisper on user-supplied audio")
    t.add_argument("audio")
    t.add_argument("--start", type=float, default=None, help="window start in song seconds")
    t.add_argument("--end", type=float, default=None, help="window end in song seconds")
    t.add_argument("--language", default=None,
                   help="whisper language code, e.g. hi / te / en (default: auto-detect; "
                        "for Hindi songs pass hi -- auto often misreads sung Hindi)")
    t.add_argument("--model", default=DEFAULT_MODEL, help="whisper model (default small)")
    t.add_argument("--python", default=None,
                   help="python with faster-whisper (default: auto-find known venv, "
                        "or $VOCAL_ONSET_PYTHON)")
    t.add_argument("--model-dir", "--download-root", dest="model_dir", default=None,
                   help="faster-whisper model cache dir (default: known ddot-v3 models/)")
    t.add_argument("--beam", type=int, default=5)
    t.add_argument("--vad", action="store_true",
                   help="enable VAD filter (off by default: VAD eats sung vocals over music)")
    t.add_argument("--device", default="cpu")
    t.add_argument("--compute-type", default="int8")
    t.add_argument("--initial-prompt", default=None,
                   help="bias spelling, e.g. the real lyric line / song title")
    t.add_argument("--local-files-only", action="store_true",
                   help="never download a whisper model; fail if not cached")
    t.add_argument("--asr-out", default=None,
                   help="also save raw segments JSON (feed back via `convert` later)")
    _common(t)

    c = sub.add_parser("convert", help="existing ASR JSON -> timed lyrics, no whisper run")
    c.add_argument("asr_json", help="asr.py/asr-hi.py format [{s,e,text,words:[{w,s,e,p}]}]")
    c.add_argument("--start", type=float, default=None, help="keep only from this source second")
    c.add_argument("--end", type=float, default=None, help="keep only up to this source second")
    _common(c)

    a = ap.parse_args(argv)
    if a.cmd == "transcribe":
        segments = transcribe(a.audio, start=a.start, end=a.end, language=a.language,
                              model=a.model, python=a.python, model_dir=a.model_dir,
                              beam=a.beam, vad=a.vad, device=a.device,
                              compute_type=a.compute_type,
                              initial_prompt=a.initial_prompt,
                              local_files_only=a.local_files_only, quiet=a.quiet)
        if a.asr_out:
            p = Path(a.asr_out).expanduser()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(segments, ensure_ascii=False, indent=1) + "\n",
                         encoding="utf-8")
        # window already applied in transcription; don't filter twice
        phrases, words = build(segments, offset=a.offset, max_words=a.max_words,
                               max_phrase_sec=a.max_phrase_sec, min_prob=a.min_prob)
    else:
        segments = load_asr_json(a.asr_json)
        phrases, words = build(segments, offset=a.offset, start=a.start, end=a.end,
                               max_words=a.max_words, max_phrase_sec=a.max_phrase_sec,
                               min_prob=a.min_prob)

    if a.out == "-" and a.words == "-":
        raise SystemExit("vocal_onset: --out and --words cannot both be stdout")
    write_lyrics(phrases, a.out)
    if a.words:
        write_words(words, a.words)
    if not a.quiet:
        span = f"{phrases[0][0]:.2f}-{phrases[-1][1]:.2f}s" if phrases else "empty"
        print(f"vocal_onset: {len(segments)} segments -> {len(phrases)} phrases ({span}), "
              f"{len(words)} words; lyrics={a.out}" + (f" words={a.words}" if a.words else ""),
              file=sys.stderr)
        if not phrases:
            print("vocal_onset: WARNING no phrases -- check --start/--end/--offset "
                  "(offset drops anything ending at/before reel t=0)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
