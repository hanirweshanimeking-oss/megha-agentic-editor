# GitHub / Hugging Face tools for anime reel editing — CPU Linux VM shortlist

Researched 2026-12-16 via browser search of github.com / huggingface.co pages.
No code/models downloaded, nothing installed. URLs below are verbatim from
search results. Licenses are as stated on those pages — **code license ≠
weights license**; re-check the exact checkpoint before any commercial use.

## The hard truth first (taste > tools)

This VM is CPU-only (no GPU assumed). That splits the list cleanly:

- **Analysis tools run great on CPU** (scene cuts, beat, lyrics/ASR, mattes on
  stills). These fix *decisions* — clip choice, cut points, lyric timing —
  which is where taste lives (see `TASTE.md`).
- **Enhancement tools (RIFE, Real-ESRGAN, Anime4K, waifu2x ncnn) are
  Vulkan/GPU tools.** Their ncnn-vulkan builds need a Vulkan GPU; on CPU /
  software Vulkan (llvmpipe) a 30s 1080×1920 reel would take far longer than
  the current ~59s `fast_reel.py` render and can *hurt* taste: interpolation
  smears intentional anime holds/impact frames, upscalers invent line detail
  and change the one colour world. They are **later, per-hero-clip only**,
  never a default pass over the whole reel.

Rule: adopt tools that make the *edit* smarter now; gate tools that make
pixels "smoother/sharper" behind the taste check, one clip at a time.

---

## ADOPT NOW (CPU-feasible, permissive license, direct workflow win)

### 1. PySceneDetect — scene/cut detection for clip mining
- URL: https://github.com/Breakthrough/PySceneDetect/
- License: BSD-3-Clause.
- Does: Python + OpenCV scene-cut/transition detection; split source episodes
  / long clips into shots.
- CPU/size: Pure CPU, no model download. Fast on downscaled proxies.
- Integrate: Pre-pass before `fast_reel.py` clip scoring — replace/augment
  the current motion/black/blur window rejection with true shot boundaries,
  so a chosen window never contains a hidden scene cut (a known taste-gate
  failure). Cache shot list per source file in the clip catalog; pick
  windows *inside* one shot, preferring the action peak. Also breakdown mode:
  run on a reference reel to get its exact cut list vs. beat grid.

### 2. faster-whisper (small, int8) + Systran HF weights — lyric/dialogue timing
- URLs: https://github.com/SYSTRAN/faster-whisper/blob/HEAD/README.md ·
  https://huggingface.co/Systran/faster-whisper-small/blob/main/README.md
- License: MIT (code and Whisper weights; HF card `license: mit`).
- Does: Whisper ASR on CTranslate2, up to 4× faster than openai/whisper,
  8-bit quantization on CPU, word timestamps, Silero VAD filter.
- CPU/size: Small model on CPU int8 ≈ 995 MB RAM, ~2m04s for 13 min audio in
  upstream benchmark → seconds for a 30–60s reel. Use `small` (multilingual,
  Hindi/Telugu/English) or `base` for speed; avoid large-v3 on CPU.
- Integrate: Lyrics mode in `fast_reel.py`/templates — transcribe the
  user-supplied song, then **force-align the real known lyrics** to those
  word times (never ship ASR-guessed lyric text as captions; user rule:
  real lyrics, word-for-word). Output feeds `lyrics-pop` / `slow-smooth-lyrics`
  presets and `vocal_onset.py`. Taste gate: caption word onset vs. vocal
  onset offset reported in ms, like beat offset.

### 3. WhisperX — forced word alignment (optional upgrade to #2)
- URL: https://github.com/m-bain/whisperX
- License: BSD-2-Clause (code). Alignment/diarization checkpoints have their
  own licenses — pyannote diarization is gated on HF (token + agreement);
  skip diarization, we don't need speaker labels.
- Does: faster-whisper + wav2vec2 forced alignment → accurate per-word
  start/end.
- CPU/size: Heavier (torch + wav2vec2 aligner per language); CPU works with
  int8, slower. Sung vocals are out-of-distribution for speech aligners —
  expect drift on melisma/phonk chops, verify against waveform.
- Integrate: Only if faster-whisper word times prove too loose for lyric-pop
  captions. Keep as optional `--align whisperx` path, not a hard dependency.

### 4. librosa — beat/onset/energy analysis (validate current hand-rolled grid)
- URL (license page found): https://github.com/librosa/librosa.github.io/blob/master/LICENSE
  (repo named in results as librosa/librosa; ISC license)
- License: ISC (permissive).
- Does: `beat_track` (Ellis DP tracker), onset envelope, tempo, chroma,
  RMS energy — canonical Python audio analysis, CPU-fast (seconds/track).
- Integrate: `SKILL.md` already notes "librosa analyzer needs venv install".
  Use it as a *second opinion* in `fast_reel.py`: cross-check the spectral-
  flux grid BPM/phase; if librosa and hand-rolled disagree >~20ms phase or
  octave (half/double BPM, common in phonk), flag for human/ear check instead
  of silently cutting off-beat. Also onset strength → energy curve for the
  build→drop→outro clip-length sequence.

### 5. Beat This! (CPJKU) — SOTA beat + downbeat tracker
- URL: https://github.com/CPJKU/beat_this
- License: MIT (code and published weights per repo; one downstream project
  claimed CC BY-NC-SA for the model — re-verify at download time).
- Does: ISMIR 2024 neural beat/downbeat tracking, more accurate than librosa
  on syncopated/dembow/phonk rhythms; gives downbeats (bar starts), not just
  beats.
- CPU/size: Small model; ONNX exports exist (~24 MB quantized in one
  downstream release). CPU inference on a 60s track is feasible; torch
  dependency is the main weight.
- Integrate: Downbeats are the missing piece for phrase-aligned starts
  (currently every-4-beats assumption) and for transition centres on the
  *bar*, not just any beat. Candidate to replace/augment `measure_beat_grid`
  behind a flag; keep librosa/hand-rolled fallback. Taste: cuts on downbeat
  for drop, off-downbeat only deliberately.

### 6. rembg + BiRefNet-lite / isnet / u2netp — character cutouts for depth
- URLs: https://github.com/danielgatis/rembg ·
  https://huggingface.co/ZhengPeng7/BiRefNet_lite/blob/main/README.md ·
  https://huggingface.co/ZhengPeng7/BiRefNet/blob/main/README.md
- License: rembg code MIT; BiRefNet/BiRefNet-lite MIT. ⚠️ rembg's *default*
  model is now `bria-rmbg` (RMBG-2.0, ~1.02 GB) under a BRIA license
  requiring a **paid agreement for commercial use** — always pass
  `-m birefnet-general-lite` (or `isnet-general-use` / `u2netp`) explicitly.
- Does: Background removal / alpha matte via ONNX Runtime.
- CPU/size: `u2netp` 4.7 MB (fast, rough), `isnet-general-use` ~168 MB,
  `birefnet-general-lite` ~215–224 MB (best edge/hair), full
  `birefnet-general` ~880–973 MB (too heavy for per-frame CPU). Stills and
  keyframes: fine. Per-frame 30fps video on CPU: not feasible — matte at
  6–12 fps and interpolate alpha, or matte one hero pose per clip.
- Integrate: The TASTE.md "overlay cutout slide-in on beat for depth" move:
  cut the character from a verified sheet/hero frame, composite over blurred
  grade-matched background, slide/scale into the beat. Also text-behind-
  subject lyric shots. Taste gate: edge halo check on contact sheet; matte
  must match the one colour world (decontaminate spill, re-grade cutout with
  same LUT as background).

### 7. FFmpeg `lut3d` / `haldclut` + own LUTs — one colour world, zero downloads
- Reference found: https://github.com/damionrashford/media-os/blob/HEAD/skills/ffmpeg-lut-grade/SKILL.md
  (recipes: `lut3d=file=look.cube:interp=tetrahedral`, Hald CLUT via
  filter_complex; Hald level 8 = 512×512)
- License: FFmpeg itself LGPL/GPL depending on build — invoked as subprocess,
  already the pipeline's engine. LUTs we author ourselves are ours.
- CPU/size: Negligible; one filter in the existing single-ffmpeg render.
- Integrate: Freeze each preset's grade (montagem-phonk, slow-smooth-lyrics…)
  into a named `.cube` (17³/33³) applied identically to every clip + cutout
  overlays — mechanically enforcing "ONE grade / one colour world" instead
  of per-clip eq tweaks drifting. Reference-matching: fit a LUT from a
  reference still's palette (see lut-match, Later) and A/B on contact sheet.
  ⚠️ Do not download random "free LUT packs" — license/provenance unclear.

---

## LATER (good tools, wrong hardware or narrow use — hero clips / stills only)

### 8. RIFE frame interpolation (rife-ncnn-vulkan)
- URL: https://github.com/nihui/rife-ncnn-vulkan
- License: MIT.
- Does: Real-time intermediate flow estimation; 24→48/60fps, slow-motion
  smoothing.
- CPU feasibility: **Vulkan GPU tool.** No practical CPU path in this build;
  PyTorch RIFE on CPU is minutes-per-second-of-video. Skip until GPU/Vulkan
  is confirmed on the VM.
- Taste integration (when available): `godmotion.py` velocity ramps are the
  right place — interpolate *only* the slow point of a ramp (0.1–0.5× on the
  beat hit) so slow-mo doesn't judder, never interpolate the whole reel:
  anime holds and impact frames are intentional; blanket 60fps destroys
  timing taste and smears line art on fast pans.

### 9. Real-ESRGAN anime models (AnimeVideo-v3 / x4plus_anime_6B)
- URLs: https://github.com/xinntao/Real-ESRGAN ·
  https://huggingface.co/moonbox-dev/Real-ESRGAN-ONNX (ONNX builds, BSD-3)
- License: BSD-3-Clause (models); ncnn-vulkan binary MIT.
- Does: Anime-tuned upscaling/restoration; `realesr-animevideov3` is the
  small video model (1–3×), `RealESRGAN_x4plus_anime_6B` for stills.
- CPU feasibility: ncnn build needs Vulkan GPU. ONNX/PyTorch CPU = tiling,
  very slow per frame; feasible for a cover frame / thumbnail / one hero
  still, not a 900-frame reel.
- Taste integration: Rescue a low-res hero clip or cover only, *before*
  grade, then re-check line consistency against neighbouring clips — an
  upscaled clip that looks sharper than the rest breaks the one-world rule.

### 10. Anime4K / waifu2x — line-art upscale shaders/models
- URLs: https://github.com/bloc97/Anime4K ·
  https://github.com/nagadomi/waifu2x
- License: MIT (both).
- Does: Real-time anime upscaling/denoising (GLSL shaders / CNN models).
- CPU feasibility: Anime4K is GPU shaders; waifu2x-ncnn-vulkan is Vulkan.
  Same GPU caveat as RIFE/Real-ESRGAN.
- Taste: Prefer Anime4K restore+upscale at modest strength for crunchy
  sources; over-sharpened halos read as "AI edit" and fail taste. Later.

### 11. Depth Anything V2 — Small only (parallax / 2.5D push-in)
- URL: https://github.com/DepthAnything/Depth-Anything-V2
- License: ⚠️ Split — **Small (24.8M params) Apache-2.0; Base/Large/Giant
  CC-BY-NC-4.0 (non-commercial).** Use Small only.
- CPU/size: ~100 MB weights; ONNX CPU on keyframes/stills feasible,
  per-frame video slow.
- Taste integration: Depth-based parallax on a still/hero frame for the
  ONE push-in, or foreground/background separation to place lyric text
  between layers. Anime depth can be wrong on flat colour — verify on
  contact sheet; a bad depth map looks worse than a clean 2D zoom.

### 12. Robust Video Matting (RVM) — temporally stable person matte
- URL: http://github.com/PeterL1n/RobustVideoMatting
- License: GPL-3.0 (code and weights; copyleft — fine to *use* for making
  reels, do not bundle into a proprietary distributed product without review).
- Does: Recurrent human video matting, temporally coherent (no per-frame
  flicker like rembg).
- CPU/size: MobileNetV3 ONNX ~15 MB, designed real-time; CPU at reduced
  resolution/downsample is plausible for short clips. Human-trained —
  anime characters are out-of-distribution, test before trusting.
- Taste integration: If rembg cutouts flicker in motion, RVM is the upgrade
  for text-behind-subject / background-swap shots. Later, after rembg path
  proves the shot type.

### 13. MODNet — portrait matting, license conflict
- URL: https://github.com/ZHKKKe/MODNet
- License: ⚠️ Repo metadata/README claim Apache-2.0 (code+models), but other
  sources state official pretrained weights are CC BY-NC-SA 4.0
  (non-commercial). Treat as **unresolved** — do not adopt until verified
  from the official repo at download time. rembg/BiRefNet-lite covers this.

### 14. lut-match — fit a .cube from reference stills
- URL: https://github.com/Lumonopolis/lut-match
- License: MIT.
- Does: Fits smooth 3D LUTs/HaldCLUTs from unrelated reference film stills,
  skin protection, FFmpeg/DaVinci export.
- CPU/size: Python CLI, trivial compute.
- Taste integration: Reference-reel breakdown → extract 1–5 stills → fit LUT
  → apply via `lut3d` (#7) → contact-sheet A/B vs. reference. This is
  "match the reference colour world" as a measurable step. Later because
  hand-tuned preset grades already exist; adopt when reference-matching is
  the explicit ask. (Very new repo, 2026-11 — vet before trusting.)

### 15. Demucs — stem separation (vocal/instrumental) for lyric timing
- URL: https://github.com/facebookresearch/demucs
- License: ⚠️ Code MIT, but maintainer states pretrained weights are **not
  covered by MIT / scientific purposes only** (trained on non-commercial
  MUSDB). Do not ship commercially; personal reel analysis only, with eyes
  open. Repo also unmaintained (fork exists).
- CPU/size: CPU ≈ 1.5× track duration; feasible for one song.
- Taste integration: Vocal stem → cleaner vocal-onset/lyric alignment and
  beat tracking without vocal interference; instrumental → check phonk bass
  hits. Useful but license-flagged, so Later/optional, never a dependency.

### 16. RAFT optical flow
- URL: https://github.com/princeton-vl/RAFT/
- License: BSD-3-Clause code; weights/training-data terms less clear.
- CPU feasibility: PyTorch/CUDA-oriented, heavy on CPU at 1080×1920.
- Taste integration: Motion-direction/magnitude per clip could score
  "energy" and match cut direction (match-on-action) in clip selection.
  Cheaper CPU flow (OpenCV Farneback/DIS) likely enough for scoring; RAFT
  only if precision proves necessary. Later.

---

## SKIP (why)

- **Video2X** https://github.com/k4yt3x/video2x — AGPL-3.0 wrapper around
  the same ncnn/Vulkan tools (Real-ESRGAN/Real-CUGAN/RIFE/Anime4K). GPU-bound
  and copyleft; use the MIT/BSD components directly if hardware appears.
- **The Anime Scripter** — AGPL-3.0, explicitly GPU-pass oriented
  (CUDA/TensorRT/DirectML). Wrong hardware, wrong license for embedding.
- **BRIA RMBG-2.0 / bria-rmbg** (rembg default) — paid commercial agreement /
  CC BY-NC. Use BiRefNet-lite (MIT) instead. Same caution for RMBG-1.4.
- **Depth Anything V2 Base/Large/Giant** — CC-BY-NC-4.0. Small only.
- **BiRefNet-V2 (DINOv3 backbone)** — HF cards show MIT code but weights
  carry the Meta DINOv3 license obligations; v1 BiRefNet-lite is clean MIT.
  Skip v2 until license is unambiguous.
- **DAIN / research-only interpolators** — superseded by RIFE, restrictive
  licenses.
- **madmom** — BSD code but non-commercial model weights and stale Python
  support; Beat This! (MIT) supersedes it.
- **Paid APIs** (PhotoRoom, hosted background-removal/ASR/beat APIs) — task
  constraint is free/open; also per-call cost + upload of user media.
- **Random LUT packs / community upscale models with unclear licenses**
  (e.g. some chaiNNer/Upscale-A-Video models, S-Lab non-commercial) —
  provenance risk, taste risk.

---

## Lessons integrated into the workflow

1. **Order of operations stays taste-first:** reference breakdown →
   PySceneDetect shot list → beat/downbeat grid (librosa/Beat This!
   cross-check) → clip choice inside shots → lyric alignment
   (faster-whisper + real lyrics) → ONE LUT grade → cutout/depth accents
   (rembg) → taste gate. Enhancement (RIFE/upscale) is *last and optional*,
   per hero clip, never a blanket pass.
2. **Interpolation fits velocity ramps, not whole reels.** Slow point on the
   beat hit may be interpolated; holds, impact frames and fast sections stay
   native. Blanket 60fps = taste failure.
3. **Upscale fits rescue, not polish.** Low-res hero/cover only, before
   grade, then consistency-checked against neighbours.
4. **Matting fits depth accents:** cutout slide-in on beat, text-behind-
   subject. Keyframe matte + alpha interpolation on CPU; re-grade cutout
   with the same LUT; halo check in taste gate.
5. **Every new tool reports a number into the taste gate:** scene-cut
   distance from window edges, beat/downbeat offset ms, lyric word onset
   offset ms, matte edge score. No number, no adoption.
6. **License gate before download:** code + weights + training-data terms
   checked separately; explicit model name pinned (never rembg default);
   NC/paid/gated = skip or flag to user first. No installs without approval
   (standing user rule).
7. **CPU budget:** analysis tools must run in seconds on a 60s reel and keep
   total pipeline near the current ~59s; anything per-frame-neural is
   keyframe-only or Later.

---

## Batch 2 (2026-12-16 continuous integration)

Researched 2026-12-16 via browser search; no code/models downloaded, nothing
installed, no untrusted code run. URLs verbatim from search results.
Code license ≠ weights/voice license — re-check exact checkpoint/voice before
commercial use. Colab Tesla T4 noted where it changes feasibility; default
assumption remains CPU VM.

### ADOPT (CPU-feasible, permissive, direct win)

#### B2-1. pysubs2 + libass (ASS) — lyric/caption styling engine
- URLs: https://github.com/tkarabela/pysubs2 · https://github.com/libass/libass
- License: pysubs2 MIT; libass ISC. Fonts are separate — only use fonts with
  a clear license, never bundle a random display font.
- Does: pysubs2 authors/edits ASS (karaoke `\k` timing, per-word colour,
  `\pos/\move/\fad/\t` pop/scale, outline/shadow, safe-area positioning);
  libass is the reference ASS renderer, usually already inside FFmpeg
  (`subtitles=`/`ass=` filter — verify build, do not assume).
- CPU/size: Pure Python authoring + C renderer in the existing single-FFmpeg
  pass; negligible vs. render. No model.
- Integrate: Replace hand-rolled drawtext caption code in templates
  (`lyrics-pop`, `slow-smooth-lyrics`, voice word-pop) with a generated `.ass`
  per reel: real lyrics (user rule) + faster-whisper word times (Batch 1 #2)
  → `\k` karaoke fill / word-pop scale on the vocal onset, key word in accent
  colour, one style block per preset so caption look is a preset parameter,
  not code. Taste gate: render 3 caption contact frames (hook/drop/outro),
  check safe-area (no UI-zone overlap), max 1–3 words/line, word onset offset
  ms reported. This is the reference-caption-style fix, not a new effect.

#### B2-2. pyloudnorm — LUFS loudness gate (voice-over-music balance)
- URL: https://github.com/csteinmetz1/pyloudnorm/blob/master/pyproject.toml
- License: MIT. Deps numpy/scipy only; pure Python.
- Does: ITU-R BS.1770-4 integrated loudness (LUFS), loudness range (LRA),
  loudness/peak normalisation helpers.
- CPU/size: Seconds on a 60s reel; no model.
- Integrate: Taste gate, final mix check in `fast_reel.py`: measure integrated
  LUFS + true-peak proxy of the finished reel and, for voice reels, LUFS of
  voice stem vs. music bed separately (target: voice clearly above bed;
  record the dB gap as a number, fail if gap collapses). Also normalise
  batch reels to one LUFS target so a 10-reel batch doesn't jump in volume
  reel-to-reel. Never loudness-normalise a phonk edit so hard the drop's
  dynamics (LRA) flatten — report LRA, cap gain.

#### B2-3. MediaPipe (Face/Pose Landmarker) — framing / smart-crop anchor
- URL: https://github.com/google-ai-edge/mediapipe-samples/blob/main/examples/holistic_landmarker/python/holistic_landmarker.py
- License: Apache-2.0 code; face-landmarker weights reported Apache-2.0 in
  search results — verify the exact `.task` bundle card before download.
- Does: BlazeFace face box + 478 face landmarks, 33 pose landmarks, CPU
  (XNNPACK) real-time class; small TFLite `.task` bundles.
- CPU/size: Keyframe sampling (2–6 fps) on CPU is feasible; per-frame at
  1080×1920 unnecessary. Human-trained — anime faces are out-of-distribution:
  expect misses on stylised/profile/chibi faces, so treat as a *hint* with
  fallback, never ground truth.
- Integrate: 9:16 crop anchor in `fast_reel.py` clip prep: sample keyframes,
  face/pose centre → crop window that keeps face in upper-third and eyes off
  the caption zone; smooth crop path (no jitter) for push-ins. Taste gate:
  % sampled frames with face inside safe area; if detection rate is low
  (anime miss), fall back to motion/saliency centre and say so in the report
  instead of silently centre-cropping. Also cover-frame pick: largest clear
  face + eyes-open-ish landmark score as one cover candidate signal.

#### B2-4. Kokoro-82M — free TTS for voice reels (English-first)
- URL: https://huggingface.co/hexgrad/Kokoro-82M/blob/ad865fa460b4ca202b7e460cb0a514acfd2dcfaf/README.md
- License: Weights Apache-2.0 (82M params, v1.0: 8 languages / 54 voices per
  card); inference code MIT lineage; ⚠️ espeak-ng phonemiser dependency is
  GPLv3 — fine to *use* to render reels, do not bundle into a distributed
  closed product without review. Trained on permissive/non-copyrighted audio
  per card.
- CPU/size: ~300 MB fp32 / ~80 MB quantized class (per downstream research
  note in results); CPU synthesis of 40s dialogue is feasible, faster on
  Colab T4. No Hindi/Telugu voice guarantee in the 8-language set — check
  voice list before promising Hindi voice; English Ayanokoji-style lines are
  the fit.
- Integrate: Voice-reel mode only (never pure edits): script → Kokoro line
  takes → pick take by ear → duck Montagem bed under voice (B2-2 gap check)
  → word-pop captions from the known script aligned to the rendered audio.
  Taste: calm/cold delivery comes from script punctuation + take selection +
  slight pitch/tempo, not from claiming a character voice clone. Do not
  clone a real voice actor/character voice.

#### B2-5. imagededup (hash methods only) — duplicate / near-duplicate frames
- URL: https://github.com/idealo/imagededup
- License: Apache-2.0.
- Does: Exact/near-duplicate image finding via PHash/DHash/WHash/AHash and
  optional CNN embeddings.
- CPU/size: Hash path is CPU-trivial. ⚠️ Do NOT pull its TensorFlow CNN path
  (heavy, unnecessary); use hashing only, or reimplement pHash in ~30 lines
  with PIL/numpy if install weight matters — the *method* is the adoption.
- Integrate: (a) Clip-library hygiene: hash keyframes of the separated clip
  library to flag duplicate clips across folders before batch edits reuse
  the same shot twice. (b) Taste gate: hash the chosen windows' hero frames
  in one reel — two near-identical hero frames in one 30s reel = repetition
  failure, swap one. (c) Loop check: first vs. last frame hash distance as a
  loop-seam number for loop-ending templates.

### LATER (good, but heavy / narrow / license-flagged)

#### B2-6. PaddleOCR (PP-OCR tiny/small) — burned-in subtitle / text detection
- URL: https://github.com/PaddlePaddle/PaddleOCR
- License: Apache-2.0 code and PP-OCR model weights per repo/model cards in
  results (re-verify exact tier).
- CPU/size: PP-OCRv6 tiny 1.5M / small 7.7M params, sub-second CPU per frame
  class in results; but the PaddlePaddle runtime is the bulk and a heavy
  install. Sample frames (1 fps), never per-frame. Colab T4 trivialises it.
- Integrate: Reject/flag source clips with burned-in subtitles, watermarks or
  channel logos before they enter a reel (a top taste failure: someone
  else's captions under ours); also breakdown mode — OCR a reference reel's
  caption zone to learn its caption placement/text. Later because install
  weight + approval gate; a cheap pre-filter (edge/texture density in the
  bottom band) can shortlist suspect clips first.

#### B2-7. All-In-One (mir-aidj) — music structure: sections + downbeats
- URL: https://github.com/mir-aidj/all-in-one
- License: MIT code and weights per repo/results. ⚠️ Pipeline depends on
  Demucs stems (Batch 1 #15 weight-license flag) + NATTEN + madmom
  (Batch 1 skip: non-commercial weights) in the reference install — the
  *model* is clean, the *stack* is not; an inference fork/ONNX path that
  drops madmom is the only acceptable route, verify before any install.
- CPU/size: PyTorch; slow on CPU, practical on Colab T4 for one song.
- Integrate: Song-form map for full-song lyric reels and drop placement:
  intro/verse/chorus boundaries snapped to downbeats → choose the reel's
  start at a section boundary, put the strongest clip on the chorus/drop
  boundary, outro on a section end (loop/cliffhanger). Taste gate: cut
  distance to nearest section boundary reported. Later: Beat This! (Batch 1
  #5) covers beats/downbeats with a cleaner stack; adopt All-In-One only
  when section labels are the missing decision.

#### B2-8. vid.stab — stabilization for shaky source clips
- URL: https://github.com/georgmartius/vid.stab
- License: ⚠️ Version-dependent — releases ≤v1.1.2 GPL; current tree
  LGPL-2.1-or-later after relicensing (see its LICENSE/RELICENSE in results).
  FFmpeg must be built `--enable-gpl --enable-libvidstab`; check whether the
  VM's FFmpeg already has `vidstabdetect/vidstabtransform` before planning.
- CPU/size: Two-pass FFmpeg filters, CPU-feasible on short clips; crops
  borders (zoom) to hide correction.
- Integrate: Rescue only: a great-action clip with camera shake that breaks
  the smooth push-in look → stabilise that one clip pre-grade, then check
  crop loss doesn't cut the face (B2-3). Never stabilise intentional anime
  camera moves / impact shake — that shake is the edit's energy. Later/narrow.

#### B2-9. Piper TTS — Hindi/Telugu offline voice, voice-license trap
- URLs: https://freakyjolly.com/piper-tts-local/ · https://aihubhq.com/software/piper/
- License: ⚠️ Maintained engine (piper1-gpl) GPL-3.0-or-later (original
  rhasspy/piper was MIT, archived). Voices: **no blanket grant** — each
  voice's MODEL_CARD/training chain decides; popular lessac-based voices are
  research/non-commercial. Only voices whose full chain is CC0/CC-BY/etc.
  (results name a CC0 base and a CC BY 4.0 base) are commercial-safe.
- CPU/size: Excellent — ONNX VITS, ~10× real-time on plain CPU, voices
  ~20–100 MB, Hindi/Telugu among 40+ languages per results.
- Integrate: The Hindi/Telugu voice-reel candidate Kokoro can't cover —
  *only* with a named, license-verified voice pinned in the preset, recorded
  in the reel's credits/notes. Quality is flatter than Kokoro; user has
  repeatedly rejected robotic voice, so A/B one line before any batch.
  Later/flagged, never default, never lessac-derived for published reels.

### SKIP / FLAG (license or fit)

- **Ultralytics YOLO (v5/v8/11/26)** https://github.com/ultralytics/ultralytics
  — AGPL-3.0 or paid Enterprise license, and Ultralytics' stated position
  covers even self-trained models/internal tools. Skip for character/object
  detection; MediaPipe (Apache-2.0, B2-3) covers framing. If a detector is
  ever essential, evaluate an Apache-2.0 detector (e.g. YOLOX/RT-DETR class
  named in results) as a fresh Batch entry — do not quietly adopt YOLO.
- **Essentia** https://github.com/MTG/essentia — AGPL-3.0 (dual commercial
  license on request) and pretrained model weights CC BY-NC-SA
  (non-commercial). Skip; librosa (ISC) + Beat This! (MIT) already cover
  onset/beat/key needs without NC weights.
- **aubio** https://github.com/shauneccles/aubio — GPL-3.0, last tagged
  release 0.4.9 (2019) per results; onset/pitch/tempo overlap librosa.
  Skip as a dependency; its onset methods are a reference if hand-rolled
  spectral-flux ever needs a second opinion — reimplement, don't link.
- **gifski** https://github.com/ImageOptim/gifski — AGPL-3.0-or-later or paid
  commercial license. Skip for GIF/loop exports; FFmpeg palettegen/paletteuse
  (already in pipeline) is the free route, and reels ship as MP4 anyway —
  GIF is only a preview/share format.

### Batch 2 lessons for the workflow

1. Captions move to ASS (B2-1): preset = style block + timing source; the
   taste gate gains caption safe-area + word-onset-ms numbers.
2. Every finished reel reports LUFS + voice/music gap (B2-2); batch reels
   share one loudness target.
3. Framing is measured, not assumed: face-in-safe-area % (B2-3) with an
   honest anime-detection fallback; duplicates/loop seam are hash numbers
   (B2-5), not vibes.
4. Voice stack is split by language/license: Kokoro (Apache weights, EN)
   adopt; Piper (GPL engine, per-voice license, Hindi/Telugu) flagged-later
   with pinned verified voice only. No voice cloning.
5. License traps this round were mostly *weights/voices/stacks*, not code:
   YOLO AGPL+Enterprise, Essentia NC weights, Piper lessac voices,
   All-In-One's madmom/Demucs stack, vid.stab version-dependent GPL→LGPL.
   Pin exact checkpoint/voice/version in the preset before any download,
   and no installs without user approval (standing rule).

---

## Batch 3 (2026-12-16 continuous integration)

Researched 2026-12-16 via browser search; no code/models downloaded, nothing
installed, no untrusted code run, no paid APIs, no copyrighted downloads.
URLs verbatim from search results (several are secondary summaries of the
upstream repo/model card — re-verify license on the upstream card at download
time). Code license ≠ weights/voice license. Default CPU VM; Colab T4 noted
where it changes feasibility. Areas are new vs. Batch 1+2 (no repeats).

### ADOPT (CPU-feasible or offline-batch, permissive, direct win)

#### B3-1. skytnt anime-seg (ISNet, ONNX) — anime-specific character cutout
- URLs: https://huggingface.co/skytnt/anime-seg/tree/main ·
  https://huggingface.co/VioletXF/manga-character-parts-coreml
- License: foreground ISNet weights declared Apache-2.0 in results
  (176 MB `isnetis.onnx`, 1024px). ⚠️ Neighbouring anime parsers in the same
  results (StyleAnime parts, AnimeSeg v3) have **no explicit checkpoint
  license — unresolved, do not use those**; only the skytnt ISNet foreground
  model is cleared here. This is also rembg's `isnet-anime` source (Batch 1
  #6 covered rembg generally; the anime-tuned model was not pinned there).
- CPU/T4: ONNX Runtime, keyframes/stills on CPU feasible; per-frame video
  still keyframe-matte + alpha interpolation. T4 trivialises it.
- Integrate: Make `isnet-anime`/skytnt ISNet the default matte for anime
  cutout slide-in and text-behind-subject shots instead of general
  BiRefNet-lite when the subject is drawn (flat colour/clean lineart is its
  training domain); A/B both on the contact sheet, keep the cleaner edge,
  record matte edge/halo score in the taste gate. Re-grade cutout with the
  reel's one LUT (Batch 1 #7).

#### B3-2. Colour-palette extraction (Pylette / color-thief method) — one colour world, measured
- URLs: https://pypi.org/project/pylette/ ·
  https://deepwiki.com/fengsp/color-thief-py
- License: color-thief JS MIT; Python port reported BSD, Pillow-only.
  Pylette's license was not stated in results — **verify before installing,
  or reimplement the method** (median-cut / k-means on downscaled pixels
  with PIL+numpy/sklearn, ~50 lines); the method is the adoption, not a
  dependency. No model, no weights.
- CPU/T4: Trivial CPU, milliseconds per still.
- Integrate: (a) Reference breakdown: extract 5–8 colour palette + frequencies
  from reference stills → preset's accent/caption colours and LUT-fit target
  (feeds Batch 1 #14 lut-match). (b) Clip choice: palette distance between a
  candidate clip's hero frame and the reel's target palette as a scoring
  term, so clips from different episodes/seasons don't break the one colour
  world. (c) Taste gate number: mean palette distance of chosen clips;
  outlier clip = re-grade harder or swap. (d) Cover/caption accent colour
  auto-picked from the hero frame palette with contrast check vs. caption
  safe area.

#### B3-3. Basic Pitch (Spotify) — audio-to-MIDI / melody & bassline contour
- URL: https://huggingface.co/spotify/basic-pitch/blob/main/README.md
- License: Apache-2.0 code and model (HF card `license: apache-2.0`);
  ships TensorFlow/CoreML/TFLite/ONNX variants — use the ONNX variant.
- CPU/T4: Lightweight model, CPU-feasible on a 30–60s track; mono 22050 Hz.
- Integrate: Not a beat tracker (Batch 1 #4/#5 own that) — use note
  onsets/pitch contour as a *phrasing* signal: vocal melody note starts to
  sanity-check lyric word onsets, phonk bassline note hits as extra
  transition-centre candidates when they coincide with downbeats, and
  drop/build detection from note-density change. Taste gate: report
  bassline-hit vs. cut offset only where a cut claims to hit the bass.
  ⚠️ Dense distorted phonk is out-of-distribution; treat output as hints,
  never ground truth, and never use transcription to recreate/copy a
  copyrighted track's melody as a "new" song.

#### B3-4. SigLIP 2 base / OpenCLIP + sqlite-vec (or FAISS) — text search over the clip library
- URLs: https://savrn.com/models/compare/clip-vit-b-32-laion2b-s34b-b79k-vs-siglip2-base-patch16-224 ·
  https://www.xerj.org/compare/faiss-vs-sqlite-vec-2026
- License: SigLIP 2 weights Apache-2.0 (base ~375M params, multilingual);
  OpenCLIP code MIT, LAION CLIP checkpoints mostly MIT (check exact
  checkpoint — results note a few declare none). sqlite-vec dual
  MIT/Apache-2.0, pure C, no dependencies; FAISS MIT. No gate on the named
  checkpoints.
- CPU/T4: Embedding is an **offline batch job**, not per-reel: ~2,929 clips
  × 2–3 keyframes ≈ 6–9k images. CPU: hours-class, run once, resumable;
  Colab T4: the right place for the first index build. Query embedding +
  sqlite-vec/FAISS search on CPU is instant. Store vectors + clip path +
  shot boundaries in one SQLite file beside the existing catalog.
- Integrate: This is the fix for the 2,208 unknown clips and for taste in
  clip choice: query by text ("character crying rain close-up", "sword
  slash impact frame") or by a reference still (image-to-image) → ranked
  candidate windows, then existing motion/beat/palette scoring picks inside
  the shot. Also near-duplicate detection across the library via embedding
  cosine (stronger than Batch 2 hash check for same-scene-different-crop).
  Taste gate: chosen clip's similarity rank/score logged; if top candidates
  all score low, say "library has no good match" instead of forcing a clip.

#### B3-5. FFmpeg denoise filters (hqdn3d adopt; nlmeans/bm3d hero-only) + deinterlace check
- URL: https://ffmpeglab.com/articles/ffmpeg-video-denoising.html
- License: FFmpeg's own (LGPL/GPL by build; invoked as subprocess, already
  the pipeline engine). Verify filters exist in the VM build
  (`ffmpeg -filters`) before planning; do not assume.
- CPU/T4: `hqdn3d` fast/real-time class on CPU; `nlmeans` ~1 fps at 1080p
  in results; `bm3d` slowest, archival/hero only. T4 doesn't help CPU
  filters (Vulkan variants exist in newer FFmpeg — verify, don't assume).
- Integrate: Rescue pass only, pre-grade, per bad clip: light `hqdn3d` for
  compression mosquito noise on low-bitrate source clips before upscale/LUT
  (denoise → grade, never grade → denoise); `nlmeans`/`bm3d` only for a
  hero/cover frame. ⚠️ Anime flat colour + lineart: over-denoising melts
  lines and banding appears after grade — A/B on contact sheet at 100%,
  mild settings, and skip entirely on clean sources. Same rescue slot:
  check interlaced sources (`idet`) and deinterlace only if actually
  interlaced — most anime clips are progressive; never deinterlace by
  default.

#### B3-6. OpenCV CSRT/KCF trackers — follow-the-subject crop & text anchor
- URL: https://docs.opencv.org/3.4.5/d9/df8/group__tracking.html
- License: OpenCV Apache-2.0 (contrib trackers: verify the VM build actually
  exposes `TrackerCSRT`/`TrackerKCF` — availability varies by build).
- CPU/T4: CPU real-time class (KCF very fast, CSRT slower/more accurate in
  results). No model download.
- Integrate: Seed a box from MediaPipe face hint (Batch 2 B2-3) or the
  anime-seg mask centroid (B3-1) on the hero frame, track through the chosen
  window → smoothed crop path for 9:16 reframing and push-ins that actually
  follow the character, plus an anchor point for lyric text/cutout placement
  that moves with the subject. Taste gate: % frames tracker reports success
  + crop-path jitter number; on tracker loss, fall back to static crop and
  say so — a drifting crop is worse than a still one.

### LATER (good, but T4-batch / narrow / consent- or license-flagged)

#### B3-7. Florence-2 base — caption/OCR/object tagging for unknown clips (BLIP = flag)
- URLs: https://bestllmfor.com/guide/florence-2-detection-objets-local/ ·
  https://huggingface.co/Salesforce/blip-image-captioning-base/blob/main/README.md
- License: Florence-2 weights MIT (base 0.23B / large 0.77B per results),
  caption + dense caption + object boxes + OCR in one model. BLIP card says
  BSD-3-Clause **but also "research purposes only"** — conflicting signals;
  prefer Florence-2, treat BLIP/BLIP-2 as flagged, not adopted.
- CPU/T4: Base on CPU = seconds per keyframe → library-scale tagging is a
  Colab T4 batch job (same session as B3-4 indexing); per-reel use limited
  to a handful of hero frames.
- Integrate: Tag the unknown-clip library (caption + OCR text + object
  labels per keyframe) into the catalog so B3-4 search has text metadata as
  well as embeddings; OCR channel doubles as burned-in-subtitle/watermark
  detection (the job Batch 2 gave PaddleOCR — one model instead of two).
  ⚠️ Captions are hints for search, never published as facts about a clip;
  anime characters will be misnamed — keep "unknown" unknown (standing rule).

#### B3-8. Indic Parler-TTS + IndicF5 — Hindi/Telugu TTS beyond Piper
- URLs: https://huggingface.co/ai4bharat/indic-parler-tts ·
  https://huggingface.co/ai4bharat/IndicF5/blob/main/README.md ·
  https://www.sonexlabs.com/blog/best-open-source-hindi-tts
- License: Indic Parler-TTS Apache-2.0 weights (~0.94B, 21 languages incl.
  Hindi/Telugu, 69 named voices, voice described in text) but **gated on
  HF** (accept terms) and output-terms question noted unanswered in results
  — verify before commercial publishing. IndicF5 MIT weights (~0.35B, 11
  Indian languages incl. Hindi/Telugu) but also **gated**, needs a reference
  clip + exact transcript, and its terms allow cloning **only voices you
  have explicit permission for**. Both cards now point to a newer
  Indic-Speak under its own license — not evaluated here, do not assume.
- CPU/T4: Both are T4-class for practical line rendering (0.35–0.94B
  autoregressive); CPU only for a short test line. Quality reports in
  results are mixed (skipped/garbled words, Telugu glitches) — A/B one line
  against Kokoro/Piper before any batch; user rejects robotic voice.
- Integrate: Hindi/Telugu voice-reel mode only: Parler named voice (no
  cloning) is the safer default; IndicF5 only with the user's own consented
  reference voice. Script → line takes → ear-pick → duck bed (Batch 2 B2-2
  gap check) → word-pop captions from known script. Record model+voice+
  license in the reel notes.

#### B3-9. Voice conversion: RVC / OpenVoice V2 — MIT code, consent is the real license
- URL: https://ledevaugmente.com/en/articles/free-open-source-elevenlabs-voice-alternatives-2026
- License: RVC MIT, OpenVoice V2 MIT code+weights per results; so-vits-svc
  AGPL-3.0 and Seed-VC GPL-3.0 (skip those two). ⚠️ A trained RVC voice
  model inherits the rights of its training voice — MIT code grants nothing
  over someone else's voice.
- CPU/T4: RVC training/inference is GPU work (T4 feasible, CPU painful);
  OpenVoice tone-colour transfer lighter but still torch.
- Integrate — **ethics/consent gate, hard rules**: only the user's own voice
  or a voice with explicit written permission; never clone a voice actor,
  anime character voice, or any real person to imply they said something;
  label AI-converted voice in caption/credits. Legit use here: convert the
  user's own recorded Hindi/Telugu/English performance into a consistent
  original narrator timbre for story reels, keeping their real emotion and
  timing (which TTS lacks). If consent isn't documented, this stays Skip.

#### B3-10. SAM 2 (tiny/small) — promptable video mask propagation
- URL: https://pypi.org/project/sam2/
- License: Apache-2.0 code and checkpoints per results (demo fonts OFL —
  irrelevant if we don't ship the demo).
- CPU/T4: GPU-oriented (torch); tiny checkpoint on T4 for short clips,
  CPU only for stills/short tests. Real-video trained — anime is
  out-of-distribution, verify masks on contact sheet.
- Integrate: Upgrade path when B3-1 keyframe mattes flicker in motion:
  prompt on hero frame (point/box from B3-6 tracker), propagate mask through
  the window for text-behind-subject / background-swap shots. Later because
  B3-1 + alpha interpolation should be tried first on CPU.

#### B3-11. Anime2Sketch — line extraction for manga/transition accents
- URL: https://hysenlabs.com/projects/mukosame-anime2sketch
- License: MIT per results; pretrained weights manual download, fixed
  512×512 resize noted.
- CPU/T4: Small PyTorch model; CPU feasible for stills/keyframes.
- Integrate: Narrow taste moves only: sketch→colour reveal on the beat
  (lineart frame crossfading into the graded clip), manga-panel cover art,
  or line overlay accent on impact frames. Never a whole-reel filter.
  Verify weight provenance/license in the repo before download.

#### B3-12. Real-CUGAN — anime super-resolution, conservative mode (APISR = skip)
- URLs: https://www.cloudspress.com/best-open-source-video-upscalers-in-2026/ ·
  https://raw.githubusercontent.com/aria1th/APISR/main/README.md
- License: Real-CUGAN MIT (ncnn-Vulkan build and models per results).
  ⚠️ APISR is GPL-3.0 **and** "academic use only" — skip APISR.
- CPU/T4: ncnn build needs Vulkan GPU (same caveat as Batch 1 RIFE/
  Real-ESRGAN); ONNX/PyTorch CPU = tiling, hero stills only. T4 via
  PyTorch/ONNX is the practical route for a short hero clip.
- Integrate: Same slot as Batch 1 #9 (rescue, not polish): low-res hero clip
  or cover, `conservative` denoise mode to keep original colours/lines,
  before grade, consistency-checked against neighbouring clips. Prefer
  whichever of Real-CUGAN/Real-ESRGAN-anime wins an A/B on the actual clip;
  don't stack both.

#### B3-13. ACE-Step — original background music generation (quality/license flagged)
- URL: https://money-lab.app/blog/open-source-ai-music-models-commercial-use-ace-step-yue-diffrhythm-musicgen-licence-2026
- License: ⚠️ Version-dependent and results disagree: ACE-Step v1 reported
  Apache-2.0, ACE-Step 1.5 reported MIT (code+weights, commercial output
  permitted, disclose AI use, check originality). DiffRhythm song model
  Apache-2.0 **but its audio decoder is under the Stability AI Community
  License** (<US$1M revenue + registration) — a stacked-license trap.
  Pin exact version/checkpoint and re-read its LICENSE before any use.
- CPU/T4: GPU model (results cite <4 GB VRAM for 1.5 without planner, more
  for XL); Colab T4 plausible for short loops, CPU not practical.
- Integrate: Only for **original underscore** under story/voice reels
  (dialogue-first, low bed — the user's formula), never as a fake Montagem
  phonk replacement for pure edits (generated phonk will fail the taste bar
  and the user wants the actual named track, user-supplied). Generate at a
  set BPM/key so the beat grid is known by construction; loudness-check
  (B2-2); disclose AI-generated music where the platform requires it.
  Quality flag: audition against silence/low drone — a mediocre generated
  bed is worse than a minimal one.

### SKIP / FLAG (license, consent, or fit)

- **MusicGen / AudioGen (AudioCraft)** — code MIT, **weights CC-BY-NC-4.0**
  (non-commercial); also 16 GB GPU guidance for medium.
  https://www.clintjohnson.cloud/patchbay/ai-music/ai-music-model-licenses/
- **Stable Audio Open / Small (music + SFX)** — Stability AI Community
  License, **gated on HF**, free commercial only under US$1M annual revenue
  with registration; conditional, not clean-open. Same URL as above.
- **Tango / AudioLDM (SFX generation)** — Tango CC-BY-NC-SA-4.0;
  AudioLDM CC-BY-NC-SA-4.0; AudioLDM2 license reports conflict
  (CC-BY-SA-4.0 vs Apache-2.0 by checkpoint/wrapper) — unresolved, skip
  until a specific checkpoint's card is verified.
  https://www.promptlayer.com/models/tango/
  → No clean open SFX generator adopted this round; use user-supplied /
  properly licensed SFX files, or synthesize simple hits (sine drop, noise
  whoosh) in FFmpeg/numpy where the sound is ours by construction.
- **MMS forced aligner / MMS-TTS / ctc-forced-aligner weights** —
  **CC-BY-NC-4.0** despite MIT/BSD code; covers Hindi/Telugu but
  non-commercial. https://huggingface.co/AxonPod/voxalign-mms-300m
- **Montreal Forced Aligner** — MIT code, models CC BY 4.0/CC0, but heavy
  Kaldi setup and results state **no Hindi model** (Tamil only South Asian
  entry); not a Hindi/Telugu lyric solution. Keep faster-whisper word times
  + real-lyrics force-align (Batch 1 #2).
  https://www.speechdata.ai/blog/forced-alignment-speech-data
- **aeneas** — AGPL-3.0, dormant since ~2017, audiobook sentence sync, not
  word-level lyric timing. Same URL as above.
- **CoTracker / CoTracker3** — code and checkpoints **CC-BY-NC-4.0**;
  point tracking is covered cleanly enough by OpenCV CSRT/KCF (B3-6) +
  SAM 2 (B3-10, Apache-2.0).
  https://huggingface.co/facebook/cotracker3/blob/main/README.md
- **frei0r plugin collection** — GPL-2.0, 100+ effects, needs
  `--enable-gpl` FFmpeg; effects overlap native FFmpeg filters we already
  have. Skip as a dependency; only use a plugin if the VM FFmpeg already
  ships it and the specific effect wins an A/B.
  https://en.wikipedia.org/wiki/Frei0r
- **XTTS-v2 / F5-TTS / ChatTTS weights** — non-commercial terms (CPML /
  CC-BY-NC) in results despite permissive-looking code; IndicF5 (B3-8) is
  the MIT Hindi/Telugu route instead. Same voice-alternatives URL as B3-9.
- **StyleAnime / AnimeSeg v3 parsers, APISR, so-vits-svc, Seed-VC** —
  unresolved checkpoint license / GPL+academic / AGPL / GPL respectively
  (see B3-1, B3-12, B3-9).

### Batch 3 lessons for the workflow

1. **The clip library becomes searchable** (B3-4 + B3-7): one T4 batch
   session embeds/tags all ~2,929 clips (SigLIP 2 + Florence-2), then every
   future reel starts from text/reference-still search + palette/beat
   scoring instead of folder browsing. This is the biggest taste lever in
   this batch — clip choice is where edits are won.
2. **Colour world gets numbers**: palette extraction (B3-2) feeds LUT fit,
   clip scoring, caption accent, and a taste-gate palette-distance figure.
3. **Anime-specific beats general**: skytnt ISNet (B3-1) over general
   matting for drawn subjects; Real-CUGAN conservative (B3-12) as the
   A/B rival to Real-ESRGAN-anime for rescue upscale.
4. **Hindi/Telugu voice finally has a clean-ish path** (B3-8): Indic
   Parler-TTS (Apache-2.0, gated, named voices) / IndicF5 (MIT, gated,
   consented-clone only) on T4 — but quality must beat the robotic-voice
   bar in an A/B before adoption, and Piper/Kokoro stay the CPU defaults.
5. **Consent is a license**: RVC/OpenVoice/IndicF5 are MIT/Apache in code
   and still forbidden for unconsented voices (B3-9). Own voice or written
   permission, labelled, or it doesn't ship.
6. **Music/SFX generation is mostly NC/gated** (MusicGen, Tango, AudioLDM,
   Stable Audio conditional); ACE-Step is the only permissive candidate and
   only for original underscore, never fake phonk (B3-13). Named tracks
   remain user-supplied (standing rule).
7. License traps this round: gated-but-permissive (Indic models),
   stacked decoder license (DiffRhythm), research-only disclaimer under a
   BSD card (BLIP), NC weights under MIT code (MMS, MusicGen, CoTracker),
   unresolved anime-parser checkpoints. Pin exact checkpoint + read its
   card; no installs/downloads without user approval (standing rule).

## Batch 4 (2026-12-16 continuous integration)

Automation & caption/clip pipelines. Research/text only — no installs,
downloads, paid APIs, or untrusted code executed. CPU VM first, Colab T4
for batch/hero work. Licenses below are code **and** weights where both
exist; a permissive repo does not clear its checkpoints.

### ADOPT (CPU-feasible, permissive, direct win)

#### B4-1. whisper.cpp — dependency-light CPU ASR fallback / second opinion
- What: plain C/C++ Whisper inference, CPU-only support, AVX x86, integer
  quantization, SRT/VTT/JSON output; small ggml model ~466 MiB file /
  ~852 MB RAM in one guide. Code MIT; Whisper weights MIT (converted).
- Fit: not a replacement for faster-whisper (Batch 1 #2) — a no-Python-stack
  fallback and cross-check when word times look wrong, and a portable
  binary for Colab/phone-side checks. Feed its segments into the same
  real-lyrics force-align + pysubs2 ASS path (B2-1); never trust raw ASR
  text as lyrics.
- https://raw.githubusercontent.com/ggml-org/whisper.cpp/master/README.md
- https://reveneau.com/open-source/whisper-cpp

#### B4-2. stable-ts — word-timestamp stabilisation layer (pin + flag)
- What: MIT library wrapping Whisper / faster-whisper / HF backends to
  produce more reliable segment/word timestamps, regrouping and alignment.
- Flag: results conflict on maintenance — PyPI 2.19.1 (2025-08-16) in one
  source, "development indefinitely paused / repo archived" in another.
  Adopt the *method* as an optional A/B against faster-whisper word times
  on one Kalyani-style lyric clip; pin exact version, do not make it a
  hard dependency until it wins that test.
- https://whipscribe.com/tools/stable-ts
- https://tubemarket.io/blog/best-ai-caption-tools-youtube/

#### B4-3. TransNetV2 — neural shot-boundary check beside PySceneDetect
- What: shot-transition network (hard + gradual), tiny 27x48 input,
  ~30 MB checkpoint; original and PyTorch port both MIT, weights included
  under MIT per results. CPU-feasible at that input size; T4 trivial.
- Fit: second opinion where PySceneDetect (Batch 1 #1) misses dissolves /
  whip transitions in reference-reel breakdowns and clip mining. Merge
  rule: PySceneDetect = primary, TransNetV2 flags gradual transitions
  PySceneDetect scored low; disagreements go to contact-sheet review,
  never auto-cut on one model alone.
- https://pypi.org/project/transnetv2-pytorch/1.0.3/
- https://tubemarket.io/blog/best-skills-for-youtube-scene-detection/

#### B4-4. Auto-Editor (WyattBlue) — silence/motion/black-frame rough cut
- What: CLI cutting by loudness, motion, black frames; margin/pace
  controls; exports timelines to Premiere/Resolve/Kdenlive. Repo Unlicense
  (public domain); **flag:** release binaries / online+desktop app assets
  carry separate terms, and bundled FFmpeg is LGPL — read what is actually
  installed, prefer building/using source terms.
- Fit: story/voice reels only — strip dead air from voice takes before
  beat/caption work. Never on pure Montagem edits (silence there is
  musical). Known risk: threshold cuts can clip word starts; keep margin
  generous and diff against the uncut take.
- https://hysenlabs.com/projects/wyattblue-auto-editor
- https://pypi.org/project/auto-editor/22.27.1/

#### B4-5. ffmpeg-python — readable filtergraph builder (stale, vendor-aware)
- What: Apache-2.0 Python bindings building complex FFmpeg filtergraphs
  without shell-escaping bugs. Flag: original had no release since 0.2.0
  (2019); a continuation (ffmpeg-python-ng, same Apache-2.0) is in
  development. It does not install FFmpeg itself.
- Fit: optional ergonomics for multi-input graphs (xfade chains, overlay +
  ASS burn + loudnorm in one pass). Current hand-written filter strings
  stay canonical; adopt only where graph complexity is causing bugs, and
  always log the exact generated command for reproducibility.
- https://pypi.org/project/ffmpeg-python-ng/
- https://insights.linuxfoundation.org/project/kkroening-ffmpeg-python

#### B4-6. OFL caption fonts + Lucide icons — licensed type/icon shelf
- Fonts (SIL OFL 1.1, commercial use allowed): Anton / Bebas Neue for
  1–2 punchy words, Montserrat ExtraBold for short phrases, Poppins
  Bold/ExtraBold for English **and Devanagari Hindi** in one family,
  Mukta/Hind/Noto Sans Devanagari as Hindi alternatives. Keep each
  font's OFL text with the project; check Reserved Font Name before
  modifying/renaming a font. Avoid "free font" sites — many are
  personal-use only.
- Icons: Lucide, ISC (Feather-derived icons MIT), 2000+ SVGs, no brand
  logos. Rasterise only the few icons a caption/end-card needs
  (play, flame-adjacent shapes are *not* guaranteed — check glyph exists);
  keep licence notice in credits/third-party file.
- Fit: one locked caption type system per colour world instead of
  per-reel font hunting; Devanagari coverage stops Hindi captions falling
  back to a mismatched default font in libass.
- https://captionkit.in/legal/licences
- https://pulkitediting.com/blog/captions-for-reels/
- https://github.com/lucide-icons/lucide

#### B4-7. Aegisub karaoke/ASS conventions — adopt the format craft, not a GUI dependency
- What: BSD-style-licensed ASS editor (official Win/mac builds GPLv2 via
  bundled FFTW); syllable karaoke timing, Lua automation, visual
  typesetting. No ASR.
- Fit: borrow its karaoke model programmatically — `\k`/`\kf` syllable
  fills generated by pysubs2 from word times (B2-1) for lyric reels,
  instead of only whole-word pop. Aegisub itself is a manual fix-up tool
  for the user if wanted, not a pipeline dependency on the VM.
- https://blablascribe.ai/blog/aegisub-tutorial
- https://www.linuxlinks.com/Aegisub/

#### B4-8. Colour-transfer method (Reinhard / histogram) — implement, don't import AGPL
- What: match a clip's Lab/lαβ mean+std or histogram to a reference still
  to pull mixed-source clips into one colour world; then bake the result
  as a `.cube` for FFmpeg `lut3d` (Batch 1 #7) so renders stay one-pass.
- License trap: ready packages found are AGPLv3 (chromasoul) or
  source-available FSL (build-color) — skip those; the published
  Reinhard algorithm itself is simple numpy/OpenCV maths we can write
  and own. Validate with palette distance (B3-2) before/after; cap
  strength (alpha < 1) so skin/line-art don't go neon.
- https://pypi.org/project/colortrans/1.0.0/
- https://pypi.org/project/chromasoul_color_transfer/

### LATER (good, but T4-batch / narrow / license-flagged)

#### B4-9. Lighthouse (LINE) — moment retrieval + highlight detection
- Apache-2.0 code; six MR-HD models, CLIP / CLIP+SlowFast (+PANNs audio)
  features, QVHighlights/TVSum. Max ~150 s videos; CPU users told to use
  CLIP-only because SlowFast/PANNs are very slow without GPU. Checkpoint/
  feature provenance must be pinned per model before use.
- Fit: T4 batch experiment — "find the fight peak / emotional turn" query
  over long source clips to *propose* highlight windows. Trained on
  real-world video, not anime; treat as candidate generator scored by
  beat/palette/SigLIP (B3-4), never as taste. If it doesn't beat simple
  motion+audio-energy peaks on anime clips, drop it.
- https://arxiv.org/html/2408.02901v1
- https://topairepos.com/repos/line/lighthouse

#### B4-10. PANNs CNN14 — audio-event tagging (527 AudioSet classes)
- Code MIT, **weights CC-BY-4.0** (attribution required); CNN14 ~81M
  params, decision-level variants give time-varying event scores.
  CPU: feasible offline on short reels, slow at library scale; T4 batch
  preferred. Smaller CNN6-class variants exist if CPU-only.
- Fit: tag clip audio (explosion, scream, music, speech, silence) to
  score highlight candidates and to detect dialogue hiding in "music"
  clips before cutting. Attribution line goes in project credits.
- https://huggingface.co/litert-community/PANNs-CNN14-AudioSet-LiteRT
- https://huggingface.co/Rukosenpa/soundwalker-panns-cnn14-onnx

#### B4-11. MoviePy — Python compositing for data-driven overlays only
- MIT, active 2.x. Flag: composites frame-by-frame in Python and streams
  raw pixels to FFmpeg — one measured template render took ~86 s vs
  ~7.5 s for bare FFmpeg. Bundles its own FFmpeg via imageio-ffmpeg
  unless pointed at system binary.
- Fit: only where composition is genuinely data-driven (per-word caption
  cards, generated end screens) and FFmpeg filter strings become
  unreadable. Never the main render path for beat edits — speed and
  frame-exactness lose to filtergraphs.
- https://vawe.dev/programmatic-video-editing
- https://www.videobycode.com/articles/open-source-video-automation-repos-on-github-run-and-measured/

#### B4-12. Remotion — React video, free for this user, flagged forever
- **Not open source.** Custom license: free for individuals and teams of
  up to 3 people including commercial use; 4+ people need a paid Company
  License ($25/seat/mo creators, or $0.01/render automators with
  $100/mo minimum). Renders via headless browser — CPU-heavy.
- Fit: Later/optional for animated caption/end-card templates if ASS +
  FFmpeg can't reach the look. Record the headcount condition wherever
  it's used; if the channel becomes a 4+ person operation, this stops
  being free. Do not build the core pipeline on it.
- https://www.remotion.dev/docs/license/faq
- https://www.remotion.dev/docs/license/pricing

#### B4-13. GMFSS Fortuna / FILM — anime/large-motion interpolation, T4 hero clips
- GMFSS Fortuna: anime-tuned GMFlow interpolation, reported MIT in
  aggregator listings — **verify exact repo/checkpoint licence before
  any use** (community checkpoints vary); heavy VRAM, slow, CUDA-leaning
  (cupy dependency breaks installs). FILM (Google): Apache-2.0 code +
  models, large-motion specialist, TensorFlow, ~10x RIFE compute,
  multi-GB VRAM at 1080p.
- Fit: T4-only A/B rivals to RIFE (Batch 1 #8) for one hero slow-mo shot
  where RIFE smears line art. Never interpolate across a scene cut;
  2x only for anime. CPU VM: no.
- https://www.videohelp.com/software/FFmpeg-Forge/version-history
- https://aiunderstanding.org/learn/video-frame-interpolation

#### B4-14. LaMa inpainting (ONNX) — own-material cleanup only, ethics-gated
- Apache-2.0 code and big-lama weights (Places2-trained); ONNX ports
  exist for CPU/CUDA. Single-frame model: good on static anime
  backgrounds/line structure, flickers on moving video without temporal
  handling.
- **Ethics gate:** only for material the user owns or has rights to
  clean (their own generated frames, their own burned-in text, sensor
  dirt / unwanted object in their own shot). Not for removing watermarks,
  credits, or subtitles from others' work to repost it — that use is
  out of scope regardless of licence. Log mask + reason per use.
- https://huggingface.co/smile-forge/big-lama-onnx
- https://deepforgehub.com/subtitle-removal-models-report-2026/

#### B4-15. OpenColorIO — colour-management shelf, probably overkill
- BSD-3-Clause; LUT-format-agnostic, ACES configs, `ociobakelut` etc.
  CPU processors fine.
- Fit: Later only if grades must match across Blender/FFmpeg/other apps
  exactly. For reels, own `.cube` + `lut3d` (Batch 1 #7, B4-8) is the
  simpler truth. Adopting OCIO configs without a multi-app need adds
  failure modes, not taste.
- https://sparkles-docs.pages.dev/research/images/opencolorio
- https://opencolorio.readthedocs.io/en/rb-1.1/FAQ.html

### SKIP / FLAG (license, ethics, or fit)

- **auto-subtitle / auto-subs wrappers** — MIT wrappers around Whisper
  that duplicate faster-whisper + pysubs2 we already have; AutoSubs'
  optional MMS alignment weights are CC-BY-NC-4.0 (already flagged
  Batch 3). No new capability, new dependency. Skip.
  https://fossshelf.com/tools/auto-subs
- **Editly** — MIT declarative JSON editor, but stale (npm 0.14.2,
  native `gl`/canvas pins that fail to install in measured tests).
  FFmpeg filtergraphs + B4-5 cover this. Skip.
  https://reelsdk.com/best/open-source-video-editing-libraries
- **BTC chord recognition weights** — code MIT, but checkpoints trained
  on CC-BY-NC-SA chord annotations; at least one distributor gates them
  as non-commercial. Chord/key labels are low-value for beat edits
  (beat/downbeat already covered); skip until a clean-weights model is
  verified. A chroma-template estimate in librosa is enough for
  "what key is this bed in" if ever needed.
  https://huggingface.co/cstr/btc-chords-GGUF/blob/main/README.md
- **libKeyFinder / KeyFinder** — GPL-3.0-or-later. Usable as a separate
  external CLI in principle, but key detection doesn't move reel taste;
  not worth a GPL dependency in the pipeline. Skip (essentia already
  skipped in earlier batches for the same family of reasons).
  https://build.opensuse.org/projects/openSUSE/packages/libkeyfinder/files/libkeyfinder.spec?expand=0
- **ProPainter** — NTU S-Lab License 1.0, **non-commercial**, ~25 GB VRAM
  at 720p, authors removed watermark-removal demos to discourage misuse.
  Skip; LaMa (B4-14, own-material only) is the clean inpainting route.
  https://www.everydev.ai/tools/propainter
- **LLM highlight clippers (HotClip/SupoClip/Vinci class)** — AGPL and/or
  cloud-LLM dependent in results; transcript-based talking-head clipping
  doesn't transfer to anime beat edits. Skip; B4-9 + energy peaks instead.
  https://raw.githubusercontent.com/ColinGPT9/clips-studio/main/docs/platform/research-notes/ecosystem-projects.md
- **Watermark/subtitle-removal pipelines as a category** — flagged, not
  adopted. Removing others' watermarks/credits/subs for reposting is an
  ethics/rights problem no licence fixes. Own-material cleanup only
  (B4-14).

### Batch 4 lessons for the workflow

1. **Caption stack is now redundant in a good way**: faster-whisper
   (primary) + whisper.cpp (fallback) + stable-ts (timestamp A/B) +
   pysubs2/libass (style) + Aegisub karaoke conventions (`\kf` fills) +
   OFL fonts with Devanagari. The remaining caption risk is taste
   (style/placement), not tooling.
2. **Shot/highlight proposals get three cheap signals** before any model
   is trusted: PySceneDetect + TransNetV2 boundaries, motion/audio-energy
   peaks, PANNs event tags; Lighthouse only if those plateau, on T4.
3. **Render path stays FFmpeg filtergraphs.** MoviePy/Editly/Remotion are
   overlay/template niches with speed or licence flags — measured, not
   assumed (MoviePy ~10x slower on a template render).
4. **Licence traps this round:** Unlicense repo vs proprietary app assets
   (Auto-Editor), MIT code vs NC-SA-trained weights (BTC), CC-BY weights
   needing attribution (PANNs), custom headcount licence (Remotion),
   AGPL colour-transfer packages vs own implementation, GPL key finder.
5. **Ethics is a gate, not a licence:** inpainting adopted only for
   own-material cleanup with a logged mask/reason; watermark/credit
   removal from others' work stays out of scope.

## Batch 5 (2026-12-16 continuous integration) — editing agent skills/playbooks

Scope: text study only — nothing downloaded, cloned, or installed. Checked
against `custom-skills/INDEX.md` + installed dirs first: cinetic,
motionmaxxing, beat-synced-edit, whisperx, reanimate, godmotion,
anime-edit-master, muse-super-studio, rea-video, remotion-* family,
captions, ffmpeg-toolkit/transitions already exist, so everything below is
new or a named upgrade path, not a repeat. Verdicts: **adopt-as-skill**
(candidate to integrate later, with approval), **lesson-only** (paraphrase
the idea into our own playbooks, do not take code/assets), **skip**.

### Adopt-as-skill candidates (permissive licence, direct workflow win)

- **B5-1 kajisho5/ffmpeg-skill — MIT.** Agent Skill (SKILL.md + 41 typed
  Python tools, stdlib only, local FFmpeg, MCP surface). Core discipline:
  probe first (decide from measured duration/fps/colour/audio, never the
  filename), typed tools instead of raw shell/filtergraph strings,
  re-probe and verify every output before reporting success, platform
  delivery presets + PASS/WARN/FAIL check, karaoke/pop captions, loudness,
  safe-area review page. Explicitly does *not* decide taste/cuts — it is
  the hands, our TASTE/ROUTING stays the brain.
  Integration: strongest candidate this round. Adopt its probe→edit→check→
  verify contract + JSON reporting as the verification layer under
  fast_reel/godmotion/render_template; borrow caption-pop and reels-preset
  checks into pre-post checklist. Needs install approval; audit scripts
  before any run (untrusted code rule).
  https://github.com/kajisho5/ffmpeg-skill
- **B5-2 YildizDikme/claude-video-edit — MIT.** Claude Code skill:
  word-accurate cuts snapped to measured word edges/energy envelope
  (10 ms), graphics+SFX triggered from one shared timeline clock, voice
  left unprocessed except linear gain, persistent creator profile +
  taste file learned from approvals/rejections, shorts formula = double
  hook (giant title frame 1 + strongest line first), one animation per
  sentence. Caveats: macOS-tested, SFX fetched from a free library whose
  files may not be redistributed — do not bundle those assets.
  Integration: lesson-adopt the energy-snapped cut + one-clock rule into
  voice/lyrics mode, and the approved/rejected taste-file pattern already
  matches our verdict log — formalise it. Skill itself optional.
  https://github.com/YildizDikme/claude-video-edit
- **B5-3 JosiahSiegel/claude-plugin-marketplace (ffmpeg-kinetic-captions /
  viral-video-animated-captions) — MIT.** ASS kinetic-caption playbook:
  word-grow karaoke, CapCut-style pop/bounce with spring/overshoot
  parameters, shake/pulse/slam emphasis, typewriter, colour sweep;
  thin SKILL.md orchestrator + heavy reference file; key trap documented —
  ASS karaoke tags count centiseconds, animation tags milliseconds;
  word animations need ~80–250 ms appear, 200–600 ms dwell.
  Integration: adopt as caption-preset reference for lyrics mode
  (pop/karaoke/sweep presets + timing-unit guard) feeding pysubs2/libass
  stack from Batch 4. Paraphrase parameters into our templates.
  https://www.agskills.dev/JosiahSiegel/claude-plugin-marketplace/ffmpeg-kinetic-captions
  https://www.agskills.dev/JosiahSiegel/claude-plugin-marketplace/viral-video-animated-captions
- **B5-4 EditAtlas/skills — Apache-2.0 (skills only).** Seven agent skills
  (transcribe, talking-head-cut, sound-design, video-breakdown,
  video-check, media-picker, editable-export) over a technique/template/
  style library with named techniques and parameterised prompts; footage
  never uploaded, agent edits locally. Licence split is the catch: skills
  are Apache-2.0, but the animation-style packs and sound library are
  **not** open source and sounds carry no rights grant — never take
  assets from it.
  Integration: lesson-adopt video-check (black/frozen/stray frames,
  loudness, clipping, phone-size frame sheets for a reviewer who has not
  seen the plan) into pre-render QC, and technique-naming discipline into
  rea breakdowns. Skills adoptable later; assets skip.
  https://github.com/EditAtlas/skills
- **B5-5 Pranav-Conova/video-reverse-engineer (`editast`) — MIT.** Offline
  CPU tool that reverse-engineers a finished edit into a structured
  Edit AST (JSON + readable EditScript + HTML report): cuts, transitions,
  zoom/pan/whip, speed ramps, flash, grade, OCR captions, BPM/beat grid/
  drop/sections; the AST then re-renders as a template on own clips/song
  — a self-made CapCut template from any reference.
  Integration: direct upgrade/complement to rea-video breakdowns: store
  reference breakdowns as a reusable AST/template instead of prose only.
  Adopt candidate after code audit + install approval; OCR extra has
  Python-version limits. Only ever template from references, render with
  user's own clips/music.
  https://pypi.org/project/editast/0.1.1/
- **B5-6 frankShan001/CutVoke — MIT source (bundled FFmpeg GPLv3).**
  Local-first desktop editor + stdio MCP server: agent and human share
  one non-destructive multi-track timeline (captions as objects,
  keyframes, masks, speed ramps), same project model across GUI/CLI/HTTP/
  MCP, editing lease so agent and human don't fight. Alpha/prerelease,
  unsigned builds, single maintainer.
  Integration: lesson now (shared declarative timeline + edit lease is
  the right shape for muse-super-studio), adopt later only if it
  stabilises. Do not install unsigned builds.
  https://github.com/frankShan001/CutVoke

### Lesson-only (idea transfers, code/assets/licence do not)

- **B5-7 vidmoat/skills beat-sync — licence unclear, tied to a paid
  hosted editor (credits).** Playbook shape is exactly our domain:
  measured beat grid (bpm/offset/beat+downbeat times), window-relative →
  timeline-time conversion, frames-per-beat math, grouped snapping,
  last cut on the beat, dedicated AMV/fan-edit reference, velocity/
  CapCut-style phonk/drop transitions.
  Integration: paraphrase grouped-snapping + last-cut-on-beat +
  timebase-conversion checklist into beat-synced-edit; do not copy text
  or depend on the service.
  https://www.vibeindex.ai/skills/vidmoat/skills/beat-sync
- **B5-8 itsdannyt/music-edit — no licence declared.** TikTok-style music
  edit skill (AMV/anime/fan edit): cuts on the beat, cut-out overlays
  between shots, push-in transitions. No licence = all rights reserved
  by default.
  Integration: lesson-only — cut-out overlay between shots + push-in as
  named transition pair for pure-edit presets; write our own version.
  https://cultofclaude.com/skills/itsdannyt-music-edit-music-edit/
- **B5-9 ashishbagh/anime-video-claude-skill (anime-music-video) — no
  licence declared.** Song file + pasted lyrics → word-split/synced
  anime lyric video with local open models; user supplies song+lyrics
  (matches our copyright route).
  Integration: lesson-only — lyric-split/sync step order for full-lyrics
  reels; our faster-whisper/stable-ts stack already covers timing.
  https://cultofclaude.com/skills/ashishbagh-anime-video-claude-skill-anime-music-video/
- **B5-10 Merserk/BeatSync-Engine — GPL-3.0, Windows portable bundle.**
  Auto AMV/GMV builder: percussive beat grid, per-beat curves (RMS,
  brightness, flux, kick/clap/bass/hat strength, impact score, phrase
  anchors), visual library scored for scene/motion/quality/action with
  optional local VLM tags (bundled model weights = separate licence
  question), NVENC/Vulkan/CPU/ProRes export.
  Integration: lesson-only — per-beat impact/energy curves + phrase
  anchors for clip-to-beat matching in godmotion; GPL + Windows bundle
  + bundled weights keep it out of the stack.
  https://opendeer.net/en/repo/merserk/beatsync-engine
- **B5-11 MarioRodrigues10/shorts — MIT code, NC model inside.** CapCut-
  style local editor: transcript editing, silence/retake removal,
  word-highlight/karaoke captions, 1080×1920 export at −14 LUFS + SRT/
  transcript sidecars, bundled agent skill that checks its own work by
  re-listening. Flag: its identity-check model is non-commercial
  research only, and setup downloads fonts/models.
  Integration: lesson-only — export sidecar pack (MP4+SRT+transcript)
  and self-check-by-retranscription; never the NC model.
  https://github.com/MarioRodrigues10/shorts
- **B5-12 Victorgm21/subwizard — MIT.** Desktop subtitler: karaoke /
  word-pop / zoom-in ASS styles, batch processing. Duplicates our
  caption stack; auto-downloads FFmpeg on first launch (no).
  Integration: lesson-only — three named ASS style presets as a sanity
  baseline for caption templates.
  https://github.com/Victorgm21/subwizard
- **B5-13 openyard-cloud/autoclip-studio — MIT code, paid-service deps.**
  Topic/link → short video studio: approve hook/scene list before
  generation, learn a format from a reference link, save as series
  template, multi-aspect re-render, layer export for CapCut/Premiere/
  Resolve. Depends on Claude subscription + optional ElevenLabs.
  Integration: lesson-only — approve-before-render gate (already our
  taste checkpoint), series-template + layer-export ideas for
  muse-super-studio; no paid deps.
  https://github.com/openyard-cloud/autoclip-studio
- **B5-14 sasateguh/awesome-ai-video-for-creators — CC0-1.0 list.**
  Ranked index of open short-video tools (captions/clipping/reframing/
  programmatic). Useful as a discovery source for future batches;
  verify every entry's own licence before use (list licence ≠ tool
  licence).
  https://github.com/sasateguh/awesome-ai-video-for-creators
- **B5-15 scherroman/mugen — licence not verified in sources found.**
  Rhythm-based CLI music-video generator: beat/onset sync, beat grouping
  by type/time slice, beep+flash preview to fine-tune timing before
  render, Python API for segment replacement.
  Integration: lesson-only — beep/flash timing-preview render is a cheap
  beat-grid sanity check before a full render; adopt nothing until
  licence is confirmed from the repo itself.
  https://themecobra.com/scherroman-mugen

### Skip / flag (licence, paid, or fit)

- **appariciojunior/video-editor-skills — CC BY-NC 4.0 + paid deps.**
  Twelve first-pass-edit skills, but non-commercial only, needs DaVinci
  Resolve **Studio** (paid; free version has no external scripting) and
  a billed speech-to-text API. NC + paid = skip entirely; generic
  first-pass discipline already covered by B5-1/B5-2.
  https://github.com/appariciojunior/video-editor-skills
- **francozanardi/tscaps — AGPL-3.0.** Browser animated-caption editor,
  50+ CSS caption templates, agent-editable HTML/CSS. AGPL network
  copyleft + talking-head focus; caption-template *idea* noted, code
  and templates not taken.
  https://github.com/francozanardi/tscaps
- **nuzkyapp/nuzky — GPL-3.0, alpha.** CapCut alternative with MCP,
  transcript cutting, style-learning into an EDIT.md agents follow,
  CapCut-draft/OTIO import. GPL + alpha + platform limits (macOS Apple
  silicon focus) = skip; EDIT.md style-file idea already matches our
  TASTE.md approach.
  https://github.com/nuzkyapp/nuzky
- **kara-templater — mixed/separate licence notices** for project vs
  bundled native components; typed Python karaoke-to-ASS with particles/
  gradients. Overkill vs pysubs2/libass and licence needs a full audit
  first. Skip unless a hero lyric reel needs particle karaoke.
  https://pypi.org/project/kara-templater/1.0.0/

### Batch 5 lessons for the workflow

1. **Verification is the new differentiator, not more effects.** B5-1 +
   B5-4 + B5-11 converge: probe before, typed operations, re-probe/
   re-transcribe/frame-sheet after, platform PASS/WARN/FAIL. Wire that
   contract under fast_reel/godmotion before adding any new transition.
2. **Reference → reusable template, not prose.** B5-5's Edit AST is the
   missing middle layer between rea breakdown and render_template:
   breakdowns should emit a timed, diffable template re-rendered on the
   user's own clips/song.
3. **Beat playbook refinements are free:** grouped snapping, last cut on
   the beat, window→timeline timebase conversion (B5-7), per-beat
   impact curves + phrase anchors (B5-10), beep/flash timing preview
   (B5-15) — all paraphrasable into beat-synced-edit/godmotion.
4. **Caption presets need parameters, not adjectives:** spring/overshoot
   values, appear/dwell windows, centisecond-vs-millisecond guard
   (B5-3) turn "exciting captions" into repeatable templates.
5. **Licence traps this round:** no-licence skills (B5-8/B5-9, all rights
   reserved), CC BY-NC skills + paid host app, Apache skills over closed
   asset packs (B5-4), MIT code with an NC model inside (B5-11), MIT
   source with GPL bundled binary (B5-6), AGPL/GPL editors. Skill text,
   code, assets, and weights each need their own licence check.
6. **Taste stays ours.** Every good repo this round says the same thing
   B5-1/B5-2 state plainly: tools measure and execute, the human/agent
   taste file decides. Adopt hands, keep our brain (TASTE/ROUTING/
   verdict log).

---

## Batch 6 / 33C (2026-12-16) — beat/structure, anime tagging, Indic alignment, loudness QC, lightweight matting

Research/text only — no installs, downloads, paid APIs, copyrighted
downloads, or untrusted code executed. Checked against Batches 1–5 above:
Beat This!/librosa/All-In-One, PySceneDetect/TransNetV2, SigLIP/Florence-2,
faster-whisper/WhisperX/stable-ts, MMS (NC), pyloudnorm, rembg/BiRefNet-lite,
skytnt anime-seg, SAM2, RVM and MODNet are **not** repeated as candidates.
Engine context: 49 presets, ffmpeg heroes/overlays/split layouts; a tool
earns adoption only if it improves a decision those presets make (which
clip, which beat/bar, which caption time, pass/fail QC) or a hero/overlay
edge — not by adding another effect. Licences are as reported in the
sources below; **unverified = not checked on the upstream card/repo in
this round**, re-check exact checkpoint before any download/commercial use.

### 1. Beat / downbeat + structure (beyond Beat This! / All-In-One)

#### B6-1. BeatNet — joint beat+downbeat+tempo+meter, second-opinion tracker
- URLs: https://hysenlabs.com/projects/mjhydri-beatnet ·
  https://docs.rs/crate/beatnet-rs/latest
- Licence: CC BY 4.0 for code/weights per sources (commercial use with
  attribution; unusual for software — attribution must travel with any
  redistribution). ⚠️ Its offline DBN inference derives from madmom
  (Batch 1 skip: non-commercial weights) — the *inference code* lineage
  needs a licence read before bundling; particle-filter (PF) online mode
  is the cleaner path. Flagged, not cleared for bundling.
- Size/compute: small CRNN, 22.05 kHz input, 3 pretrained models;
  real-time-class on CPU per sources (exact MB not verified this round).
  A Rust/ONNX port exists per second source — provenance unverified,
  do not adopt the port on that claim alone.
- Gap it closes: meter estimation (2/3/4 beats per bar) that neither
  hand-rolled grid nor Beat This! phrase logic explicitly reports.
  Use as a *third vote* only when Beat This! and librosa/hand-rolled
  disagree on phase/octave: majority phase wins, disagreement is logged
  in the taste gate instead of silently cutting off-bar. Heroes/drop
  cuts stay on downbeats; split-layout swaps can alternate bars.
- Verdict: **Later** — only if octave/phase disputes actually occur on
  phonk tracks; Beat This! (MIT) remains primary.

#### B6-2. MSAF — classical music-structure segmentation (boundaries + grouping)
- URLs: https://pypi.org/project/zigify-msaf/ ·
  https://musictechlab.io/blog/music-data/automatic-song-structure-analysis-how-ai-detects-intro-verse-chorus
- Licence: MIT (framework and the wrapper above). No neural weights.
- Size/compute: pure Python + librosa features, CPU seconds–minutes per
  full song (unverified timing); ⚠️ effectively unmaintained since
  ~2020 per second source — dependency rot (old numpy/librosa pins) is
  the real cost, likely needs an isolated venv.
- Gap it closes: section boundaries (intro/verse/chorus as abstract
  A/B/C groups, not semantic labels) without All-In-One's
  Demucs/madmom stack (B2-7 flag). For full-song lyric reels: start the
  reel on a boundary, strongest hero clip on the chorus-group return,
  outro/loop on a group end.
- Verdict: **Later / method-adopt** — prefer reimplementing its
  novelty/self-similarity boundary idea on our own chroma features
  (tens of lines, no stale dependency) over installing MSAF; install
  only in a throwaway venv to A/B boundary quality once.

#### B6-3. SongFormer — neural song-structure segmentation (2025)
- URLs: http://githot.net/projects/ASLP-lab/SongFormer ·
  https://arxiv.org/html/2510.02797v1 ·
  https://huggingface.co/ASLP-lab/SongFormer/blob/main/musicfm/LICENSE
- Licence: code CC BY 4.0 per sources; bundled MusicFM component
  MIT/Apache-2.0 dual. ⚠️ **Checkpoint/weights licence and dataset
  terms unverified this round** — CC BY code does not clear weights
  trained on SongFormDB. Gated status unverified.
- Size/compute: GPU-oriented (sources describe single-GPU/local and
  24 kHz input, long-window 420 s representations); checkpoint size
  unverified. CPU VM: not practical; Colab T4 batch only.
- Gap it closes: semantic section labels (intro/verse/chorus/bridge)
  at full-song scale — the one structure signal All-In-One promised
  with a flagged stack. Would drive full-song lyric-reel chaptering
  and drop placement across all 49 presets' audio-start choice.
- Verdict: **Later, licence-gated** — revisit only after weights terms
  are read on the upstream HF card; until then MSAF-method (B6-2) +
  downbeats cover the decision.

#### B6-4. mir_eval — beat/segmentation scoring for our own trackers
- URLs: https://pypi.org/project/mir-eval/ ·
  https://archives.ismir.net/ismir2014/paper/000320.pdf
- Licence: MIT. No weights. Deps numpy/scipy/scikit-learn class.
- Size/compute: trivial CPU; pure scoring functions.
- Gap it closes: we currently *assert* beat accuracy; mir_eval gives
  standard beat F-measure/continuity and segmentation scores against a
  small hand-tapped reference set (e.g. 5 user songs, taps marked once).
  That turns "Beat This! vs BeatNet vs hand-rolled" and every future
  grid change into a number in the taste gate, per preset family
  (phonk vs slow-lyrics grids scored separately).
- Verdict: **Adopt (method)** — or reimplement the two metrics used;
  do not add the dependency until a reference tap set exists.

### 2. Anime clip tagging / scene-cut quality

#### B6-5. WD14 tagger v3 (SmilingWolf, ONNX) — anime-native clip tags
- URLs: https://imgtagger.com/credits ·
  https://imgtagger.com/guides/wd14-tagger-models
- Licence: Apache-2.0 on the ViT/SwinV2/ConvNeXt v3 model cards per
  sources. ⚠️ Trained on Danbooru images/tags — weights licence is
  Apache-2.0, training-data provenance is the user's risk call for
  commercial publishing; tags are internal metadata, never published.
- Size/compute: ViT v3 ONNX ~379 MB (448×448 input, 10,861 tags incl.
  2,751 character tags per source); an 8-bit copy ~99 MB is reported
  by a third party — unverified, prefer upstream. CPU: offline batch
  over keyframes only (same T4 session as SigLIP indexing, B3-4);
  per-reel use = a handful of hero frames.
- Gap it closes: SigLIP/Florence-2 (B3-4/B3-7) speak general English;
  WD14 speaks anime — expression, pose, hair/eye, shot composition
  tags that map directly onto preset needs (close-up for lyric heroes,
  action pose for drop heroes, duo tags for split-duo, panel-like
  frames for manga-panels). Character tags are *hints with a strict
  threshold* (sources use ~0.85 for characters vs ~0.35 general) —
  never rename an unknown clip from a tag (standing rule).
  ⚠️ Filter rating/adult tags out of the catalog schema entirely;
  they are noise and a safety liability in a shared library.
- Verdict: **Adopt (offline batch, later session)** — highest-value
  tagging addition this round; runs beside, not instead of, SigLIP.

#### B6-6. lbpcascade_animeface — 2 MB anime face detector (crop hint)
- URLs: https://deepwiki.com/nagadomi/lbpcascade_animeface ·
  https://pypi.org/project/animeface/2.0.2/
- Licence: MIT per secondary sources (verify in upstream repo before
  download). The separate `animeface` Python package is Apache-2.0
  wrapper over an NYSL-licensed library — different artifact, do not
  confuse the two.
- Size/compute: single OpenCV LBP cascade XML, ~2 MB per sources,
  CPU real-time class, no torch. Accuracy is explicitly lower than
  modern detectors and it is frontal-face biased (2011-era model).
- Gap it closes: MediaPipe (B2-3) misses drawn faces; this is trained
  on them. Cheap first vote for 9:16 crop anchor, cover-frame pick,
  and "face must clear caption zone / overlay centre" checks in
  split and overlay presets — as a *hint* fused with MediaPipe +
  anime-seg centroid, with detection-rate reported, never ground truth.
- Verdict: **Adopt (hint only)** — near-zero cost; A/B detection rate
  on our own library before trusting any crop to it.

#### B6-7. FFmpeg QC detectors: scdet / blackdetect / freezedetect / blurdetect / signalstats / siti
- URLs: https://ffmpeglab.com/articles/ffmpeg-scene-detection-automated-editing.html ·
  https://dev.to/demovexa/catch-black-frozen-and-silent-gaps-in-a-demo-video-with-ffmpeg-4a5g ·
  https://www.agskills.dev/JosiahSiegel/claude-plugin-marketplace/ffmpeg-video-analysis
- Licence: FFmpeg's own (LGPL/GPL by build, subprocess — already the
  engine). Verify each filter exists in the VM build
  (`ffmpeg -filters`) before planning; do not assume.
- Size/compute: zero download, one decode pass at proxy resolution;
  metadata/stderr parsing only.
- Gap it closes: scene-cut *quality*, not just detection — `scdet`
  score/time as a third vote beside PySceneDetect/TransNetV2 on
  chosen windows (a high scdet score inside a window = hidden cut =
  taste-gate fail); `blackdetect`/`freezedetect` reject dead heads/
  tails and accidental stills (freeze heroes must be *intentional*
  preset freezes, not source freezes); `blurdetect`/`signalstats`/
  `siti` give per-clip sharpness/brightness/spatial-temporal numbers
  for hero-vs-filler ranking across presets. Also final-reel QC:
  unintended black/freeze/silence spans fail the render.
- Verdict: **Adopt** — cheapest QC numbers available; wire into
  taste_check as report-only first, hard-fail only on black/freeze
  spans the preset did not ask for.

### 3. Caption / lyric alignment — Hindi / Telugu / Malayalam

#### B6-8. IndicWav2Vec (AI4Bharat) — Indic CTC acoustic models hi/te/ml
- URLs: https://raw.githubusercontent.com/AI4Bharat/IndicWav2Vec/main/readme.md ·
  https://aikosh.indiaai.gov.in/home/models/details/ai4bharat_indicwav2vec_speech_model_for_marathi.html
- Licence: MIT per repo README and catalogue entry. Per-language
  checkpoints listed for Hindi, Telugu and Malayalam in the README
  table (fairseq format; HF route was "coming soon" in that README —
  current HF availability unverified).
- Size/compute: wav2vec2-base/large class (exact MB unverified this
  round); fairseq stack is heavy and dated — CPU alignment of a
  30–60 s lyric clip is feasible, full-song is a T4/batch job.
  Community int8 ONNX exports of the Hindi model exist per earlier
  search results — provenance unverified, do not adopt a repack
  without checking it against the upstream checkpoint.
- Gap it closes: the missing *acoustic* half of Indic lyric timing.
  Whisper word times (Batch 1 #2) drift on sung Hindi/Telugu/
  Malayalam; a CTC model in the actual script + ctc-segmentation
  (B6-10) force-aligns the *real known lyrics* character-by-character
  for lyrics-pop presets. Sung vocals remain out-of-distribution for
  speech models — report alignment confidence, fall back to Whisper
  times + vocal onset when confidence is low.
- Verdict: **Later** — first Indic aligner to A/B on one Kalyani-style
  (Malayalam) and one Hindi clip; adoption needs the fairseq/ONNX
  route proven, not assumed.

#### B6-9. IndicConformer (AI4Bharat) via sherpa-onnx repacks — 22 languages
- URLs: https://huggingface.co/NiranjanYadavIN/indicconformer-sherpa-onnx ·
  https://huggingface.co/Dineshoct/voctalk-indic-conformer
- Licence: source models MIT (AI4Bharat) per repack cards, **but the
  upstream per-language HF repos are gated** (accept terms once per
  language) per first source. ⚠️ Repacks are third-party quantized
  ONNX (~190 MB/language claimed, unverified) — using a repack to
  dodge the upstream gate would be a licence/terms violation in
  spirit; go through the official gated repos or not at all.
- Size/compute: Conformer CTC/RNNT hybrid, ONNX int8 claimed
  CPU/mobile-feasible; language must be specified (no auto-ID).
- Gap it closes: one maintained family covering hi/te/ml (and more)
  with CTC outputs usable by B6-10, likely stronger than 2022-era
  IndicWav2Vec on clean speech. Same sung-vocal caveat as B6-8.
- Verdict: **Later, gated** — evaluate only via official repos with
  user-approved HF terms acceptance; repacks = skip.

#### B6-10. ctc-segmentation — forced alignment algorithm (model-agnostic)
- URLs: https://awesome.ecosyste.ms/projects/github.com%2Flumaku%2Fctc-segmentation ·
  https://www.speechdata.ai/blog/forced-alignment-speech-data
- Licence: Apache-2.0. No weights — needs any CTC acoustic model
  (B6-8/B6-9 supply emissions; MMS emissions are CC BY-NC, Batch 3
  skip, and stay skipped).
- Size/compute: pure Python/numpy trellis backtracking; CPU fine for
  reel-length audio, single-thread bound; word-level timing by
  treating each word as an utterance over character tokens, with a
  per-utterance confidence score.
- Gap it closes: turns Indic CTC emissions + real lyrics into word
  onsets with a confidence number per line — exactly the taste-gate
  metric lyric presets lack for hi/te/ml (caption onset offset ms +
  alignment confidence; low confidence = show the line, don't pop
  words on guessed times).
- Verdict: **Adopt (method)** alongside whichever Indic CTC model
  wins B6-8 vs B6-9; useless alone, essential with one.

#### B6-11. uroman — romanisation bridge (aligner input only)
- URLs: https://pypi.org/project/uroman/1.3.1/ ·
  https://aclanthology.org/P18-4003.pdf
- Licence: ⚠️ upstream licence not stated in sources found this round
  (acknowledgement requirement is documented; a Dart port claims MIT
  for itself, which does not clear upstream data tables). Unverified
  — read the upstream LICENSE before any use.
- Size/compute: tiny rule tables, instant CPU, language-code aware
  (hin/tel/mal), handles Indic vowelisation/schwa deletion per sources.
- Gap it closes: only needed if the chosen aligner's alphabet is
  Latin/romanised while lyrics are in Devanagari/Telugu/Malayalam
  script. Romanise for *alignment input*, map times back to the
  original-script words for captions — captions always show the real
  lyrics in the user's chosen script, never romanised-by-default.
- Verdict: **Later / flag** — adopt only if B6-8/B6-9 alphabets force
  it, and only after licence verification.

### 4. Loudness / true-peak QC (beyond pyloudnorm)

#### B6-12. FFmpeg `loudnorm` two-pass + `ebur128=peak=true` — true-peak gate
- URLs: https://dankdev.com/Blog/ffmpeg-loudnorm-normalize-audio ·
  https://gleamaudio.com/blog/ffmpeg-normalize-audio/
- Licence: FFmpeg's own (subprocess, already the engine).
- Size/compute: zero download; measurement pass decodes audio only.
  Traps from sources: defaults are broadcast (−24 LUFS/−2 dBTP/LRA 7),
  not social; dynamic mode upsamples to 192 kHz (pin `-ar 48000`);
  `linear=true` silently falls back to dynamic if target LRA < source
  LRA or gain would breach TP — check `normalization_type` in JSON.
- Gap it closes: pyloudnorm (B2-2) measures LUFS but the gate has no
  *true-peak* (inter-sample) number — phonk drops + AAC encode can
  clip on playback even with sample peak < 0 dBFS. `ebur128 peak=true`
  reports integrated LUFS, LRA and true peak in one summary;
  two-pass loudnorm then applies one linear gain to a preset target
  (e.g. −14 LUFS / −1.5 dBTP — platform target is a preset choice,
  not a universal constant; verify current platform guidance before
  hard-coding). Voice presets: measure voice/bed gap *before*
  loudnorm, loudnorm the sum only.
- Verdict: **Adopt** — report-only in taste gate first (I/TP/LRA per
  reel), then linear two-pass gain as the final audio step.

#### B6-13. ffmpeg-normalize — two-pass loudnorm wrapper (batch)
- URLs: https://github.com/slhck/ffmpeg-normalize ·
  https://pypi.org/project/ffmpeg-normalize/1.25.3/
- Licence: MIT. Python ≥3.10 + FFmpeg ≥4.2 per sources.
- Size/compute: tiny wrapper; cost is the two FFmpeg passes it drives.
  ⚠️ Default target −23 LUFS (broadcast) — must pass explicit
  target/TP/LRA per preset or it will quietly make reels too quiet.
- Gap it closes: batch consistency — a 10/100-reel batch normalised
  to one LUFS/TP target with before/after summary, instead of
  hand-rolling loudnorm JSON parsing per render.
- Verdict: **Later** — adopt only if batch rendering outgrows a
  ~30-line in-house two-pass wrapper (B6-12); one less dependency is
  worth more than the convenience today.

#### B6-14. libebur128 / pyebur128 — reference loudness meter library
- URLs: https://insights.linuxfoundation.org/project/jiixyj-libebur128 ·
  https://pypi.org/project/pyebur128/
- Licence: MIT (C library and Python Cython binding per sources).
- Size/compute: small C library; true-peak needs libspeexdsp per EBU
  source. ⚠️ pyebur128 is a Cython build — wheel availability for our
  Python unverified; source builds of untrusted code need approval
  and audit (standing rule).
- Gap it closes: in-process momentary/short-term loudness series
  (not just integrated) — e.g. loudness curve vs beat grid to check
  the drop actually lands louder, voice intelligibility dips under
  the bed. FFmpeg ebur128 (B6-12) already covers integrated/TP/LRA.
- Verdict: **Skip for now** — B6-12 covers the gate; revisit only if
  per-second loudness curves become a preset input.

### 5. Lightweight matting for anime (beyond anime-seg / BiRefNet-lite)

#### B6-15. PyMatting — trimap alpha refinement + foreground decontamination
- URLs: https://pypi.org/project/PyMatting/1.1.13/ ·
  https://joss.theoj.org/papers/10.21105/joss.02481.pdf
- Licence: MIT. No weights, no training data.
- Size/compute: numpy/scipy sparse solvers; CPU seconds per hero
  still at 1080×1920 (unverified timing — closed-form on full frame
  may need downscale/crop-to-subject). Keyframes only, like all
  CPU matting here.
- Gap it closes: anime-seg (B3-1) gives a good mask with imperfect
  edges; erode/dilate that mask into a trimap and let closed-form/
  KNN matting solve the unknown band + closed-form foreground
  estimation remove background colour spill. That is the difference
  between a cutout that halos over a split/overlay background and
  one that sits in the reel's one colour world (then re-grade with
  the preset LUT). Also the cleanest path for text-behind-subject
  heroes where edge quality is the whole shot.
- Verdict: **Adopt (refinement stage)** — A/B edge/halo score vs raw
  anime-seg alpha on contact sheet; keep whichever wins per shot type.

#### B6-16. InSPyReNet / transparent-background — salient-object matte
- URLs: https://huggingface.co/PinkPixel/inspyrenet-onnx ·
  https://faun.dev/toolbox/transparent-background/review/
- Licence: code MIT (upstream + wrapper per sources); ⚠️ **weights
  licence not separately verified** — one ONNX repack claims
  Apache-2.0 for itself and MIT upstream, which is exactly the kind
  of stacked claim to re-check on the official repo. Repack sizes
  (357 MB fp32 Swin-B @1024², int8 ~99 MB) are third-party claims.
- Size/compute: Swin-B class = heavier than BiRefNet-lite; CPU
  keyframes only, T4 comfortable. A smaller "fast" mode is reported
  but its size/quality here are unverified.
- Gap it closes: salient-object (not portrait, not anime) prior —
  candidate when anime-seg fails on non-character heroes (weapons,
  vehicles, creatures) for overlay cutouts. Static-resize mode is
  reported more temporally stable for video, at detail cost.
- Verdict: **Later** — only for shot types anime-seg/BiRefNet-lite
  demonstrably fail, after weights licence is verified upstream.

#### B6-17. PP-MattingV2 (STDC1 human, ONNX) — tiny portrait matte
- URLs: https://huggingface.co/t04glovern/ppmattingv2-human-onnx ·
  https://arxiv.org/abs/2204.09433
- Licence: Apache-2.0 (PaddleSeg code and this ONNX export per card;
  export is third-party — verify hash/provenance against upstream
  PaddleSeg release before use).
- Size/compute: STDC1 backbone, short-side 512 (288 claimed usable
  for video), dynamic H×W multiples of 32, ONNX CPU checked by the
  exporter at portrait sizes. Exact MB unverified this round —
  do not quote a size until the file is inspected. Avoids the full
  PaddlePaddle runtime that made PaddleOCR heavy (B2-6).
- Gap it closes: a genuinely lightweight per-keyframe matte for
  *human-proportioned* subjects where BiRefNet-lite is overkill —
  but it is photo-human trained, so anime is out-of-distribution
  exactly like RVM/MODNet. Value is speed for overlay previews/
  contact sheets, not final hero edges.
- Verdict: **Later / preview-only** — final cutouts stay
  anime-seg + PyMatting (B6-15); adopt only if preview latency
  becomes a real bottleneck.

### Skip / flag this round

- **MODNet licence update (not a new candidate):** Batch 1 #13 left
  MODNet unresolved (Apache-2.0 claims vs CC BY-NC-SA weight claims).
  New sources repeat the Apache-2.0 repo claim
  (https://huggingface.co/Xenova/modnet/blob/main/README.md) but do
  not resolve the conflict — status stays **unresolved/skip**;
  PP-MattingV2 (B6-17) covers the tiny-portrait slot cleanly.
- **Third-party repacks as licence laundering:** IndicConformer
  sherpa-onnx repacks (B6-9), int8 IndicWav2Vec exports (B6-8),
  InSPyReNet ONNX quantizations (B6-16) and WD14 8-bit copies
  (B6-5) — a repack's licence tag does not override upstream terms
  or gates. Download from upstream, verify hash, or skip.
- **torchaudio `forced_align` + MMS_FA:** API deprecated/removed in
  recent torchaudio per sources and MMS weights remain CC BY-NC
  (Batch 3) — do not build the Indic lyric path on it; B6-10 with
  Indic CTC emissions is the clean route.
  https://docs.pytorch.org/audio/main/tutorials/ctc_forced_alignment_api_tutorial.html
- **Broadcast loudness defaults:** loudnorm/ffmpeg-normalize default
  to −23/−24 LUFS; shipping that default would make every preset
  quieter than intended. Target LUFS/TP/LRA are explicit preset
  parameters, always.

### Batch 6 lessons for the workflow

1. **QC numbers before new models:** FFmpeg detectors (B6-7) +
   ebur128 true-peak (B6-12) + mir_eval scoring (B6-4) close the
   biggest gate holes (hidden cuts, dead frames, inter-sample
   clipping, unmeasured beat accuracy) for zero downloads.
2. **Anime-native beats general, again:** WD14 tags (B6-5) +
   lbpcascade face hint (B6-6) join anime-seg as the drawn-domain
   stack; general models (MediaPipe, PP-Matting, InSPyReNet) are
   hints/previews/fallbacks, never final judges.
3. **Indic lyric timing has a clean path, finally:** Indic CTC
   (B6-8 MIT / B6-9 MIT-but-gated) + ctc-segmentation (B6-10,
   Apache-2.0, confidence per line) force-aligns real hi/te/ml
   lyrics; uroman (B6-11) only if alphabets demand it, licence
   first. Sung-vocal drift is reported, not hidden.
4. **Structure without the flagged stack:** MSAF's method (B6-2,
   reimplement) now; SongFormer (B6-3) only after weights terms
   are read. BeatNet (B6-1) is a tie-breaker vote, not a new grid.
5. **Matting = mask + refinement:** anime-seg mask → trimap →
   PyMatting alpha/foreground (B6-15) is the hero/overlay edge
   pipeline; lightweight photo matting (B6-17) is preview-only.
6. Licence traps this round: CC BY code with unverified weights
   (SongFormer), gated MIT (IndicConformer), repack licence tags
   (four cases), madmom lineage inside BeatNet's DBN mode,
   Danbooru training provenance under Apache-2.0 WD14 weights,
   and broadcast-default loudness targets. Pin checkpoint + read
   its card; no installs/downloads without user approval.

---

## Batch 7 / 47C (2026-12-16) — font verification/shaping, ASS/libass tooling, colour/LUT, stem/ducking measurement, thumbnail/cover

Research/text only — no installs, downloads, paid APIs, copyrighted
downloads, or untrusted code executed. Checked against Batches 1–6 above:
pysubs2 + libass (B2-1), OFL caption-font shelf (B4-6), Aegisub karaoke
conventions (B4-7), FFmpeg `lut3d`/`haldclut` (Batch 1 #7), lut-match
(Batch 1 #14), palette extraction (B3-2), Reinhard colour transfer
(B4-8), OpenColorIO (B4-15), Demucs (Batch 1 #15), pyloudnorm (B2-2),
FFmpeg loudnorm/ebur128 (B6-12), MediaPipe/animeface cover hints
(B2-3/B6-6) and imagededup (B2-5) are **not** repeated as candidates.
This round fills the verification gaps around them: is the font that
renders the font we asked for, does the `.ass`/`.cube` file parse and
mean what we think, how many dB did the bed actually duck, and is the
cover legible at feed size. Licences are as reported in the sources
below; **unverified = not checked on the upstream card/repo in this
round**, re-check the exact checkpoint/font/model before any download
or commercial use. Verdicts: **adopt / later / skip**.

### 1. Font verification / shaping (beyond the B4-6 OFL shelf)

#### B7-1. fontTools — cmap coverage + name/weight audit before a font enters a preset
- URLs: https://sparkles-docs.pages.dev/research/font-libraries/fonttools ·
  https://pypi.org/project/fonttools/4.4.2/
- Licence: MIT. No weights; the *font file* keeps its own licence
  (OFL text travels with it, B4-6) — fontTools clears nothing about
  the font itself.
- Size/compute: pure-Python OpenType parser (`TTFont`, `ttx`,
  subsetter); milliseconds per font on CPU. Explicitly **no shaping
  and no rasterizer** per first source — that is B7-2's job.
- Gap it closes: B4-6 picked fonts by family reputation; nothing
  verifies the actual file on the VM. Pre-flight per preset font:
  (a) every codepoint in the reel's real lyrics/captions exists in
  the font's `cmap` (missing glyph = tofu box or silent fallback
  mid-word, worst in Devanagari/Telugu/Malayalam conjuncts);
  (b) `name` table family/full-name matches the string written into
  the ASS style (a mismatch is how libass quietly substitutes);
  (c) OS/2 weight class matches the `\b`/style weight requested, so
  "ExtraBold" is not synthetic-bolded Regular; (d) variable-font
  axes/instances pinned, not left at a default weight.
- Verdict: **Adopt (method)** — a ~40-line audit script over
  `TTFont` tables; report missing-codepoint count (must be 0) and
  resolved family/weight into the taste gate. Subsetting
  (`pyftsubset`) only for packaging a proof, never to modify a
  Reserved-Font-Name OFL font for redistribution.

#### B7-2. HarfBuzz (`hb-shape`) / uharfbuzz — shaping proof + caption width measurement
- URLs: https://github.com/harfbuzz/harfbuzz ·
  https://deepwiki.com/harfbuzz/uharfbuzz ·
  https://harfbuzz.github.io/what-does-harfbuzz-do.html
- Licence: HarfBuzz MIT(-style COPYING); uharfbuzz Python binding
  Apache-2.0 per second source. Fonts separate, as above.
- Size/compute: C++ shaping engine, CPU-trivial per line; `hb-shape`
  / `hb-view` CLIs if present, else the Python binding. Verify what
  the VM/libass build already links before adding anything —
  libass shapes through HarfBuzz-class machinery, so this is a
  *measurement* adoption, not a second renderer.
- Gap it closes: cmap coverage (B7-1) proves glyphs exist, not that
  they *join* correctly. Shape one test line per script in the reel
  (Hindi/Telugu/Malayalam lyric line + the English hook): any
  `.notdef` glyph, broken conjunct cluster, or missing mark
  positioning fails the font before render. Second win: shaped
  advance widths give true caption line width in px *before* the
  FFmpeg pass, so 1–3-words-per-line and safe-area checks (B2-1)
  are computed, not eyeballed from contact frames. Third: cluster
  mapping warns where per-character karaoke `\k` splits would break
  a conjunct — karaoke units must follow grapheme clusters, never
  raw codepoints, in Indic scripts.
- Verdict: **Adopt** — shaping proof + width number per caption
  style; a font that fails shaping is swapped at preset level, not
  patched per reel.

#### B7-3. fontconfig (`fc-match` / `fc-list` / `fc-query`) — silent-fallback detector
- URLs: https://en.wikipedia.org/wiki/Fontconfig ·
  https://www.linuxlinks.com/fontconfig-library-configuring-customizing-font-access/
- Licence: MIT. System library on Linux; likely already present as
  a libass/FFmpeg dependency — probe, do not assume, and do not
  install for this alone.
- Size/compute: CLI queries, instant. `fc-match` returns the font
  fontconfig *would* substitute for a requested family/pattern;
  `fc-list`/`fc-query` enumerate families, styles, files and
  Unicode coverage.
- Gap it closes: the classic caption failure is not a missing font
  error, it is a *silent substitution* — ASS asks for the preset
  family, the VM resolves a lookalike default, and the reel ships
  in the wrong typeface with wrong widths. Gate: for every family
  named in the generated `.ass`, `fc-match "<family>"` must resolve
  to the intended file (and weight/style); anything else is a
  hard fail with the resolved path printed. Also the audit trail
  for B7-1/B7-2: record family → file → licence per preset.
- Verdict: **Adopt (probe)** — zero-download if present; if absent,
  B7-1 name-table checks plus explicit font paths in the render
  command are the fallback, and the gap is logged, not hidden.

#### B7-4. FontBakery — full font-project QA, shelf-entry only
- URL: https://pypi.org/project/fontbakery/
- Licence: Apache-2.0.
- Size/compute: Python CLI with a large check suite aimed at font
  *projects* (OpenType binaries + Google-Fonts-style metadata);
  heavier dependency tree than B7-1, run once per font, never per
  reel.
- Gap it closes: when a *new* font joins the B4-6 shelf, its
  upstream checks (name table sanity, OS/2/fsType embedding bits,
  glyph-set/metadata consistency) catch a broken or mislabelled
  download better than our 40-line audit. For fonts already on the
  shelf it adds nothing per render.
- Verdict: **Later** — shelf-entry ceremony for new fonts only;
  B7-1 + B7-2 + B7-3 are the per-reel gate.

### 2. ASS / libass tooling (beyond pysubs2 B2-1 + Aegisub craft B4-7)

#### B7-5. ffsubsync — global/piecewise offset check for imported subtitle files
- URLs: https://pypi.org/project/ffsubsync/0.4.28/ ·
  https://raw.githubusercontent.com/smacke/ffsubsync/master/README.md
- Licence: MIT code. No model weights in the classic VAD path
  (optional Whisper path inherits faster-whisper terms, Batch 1 #2).
- Size/compute: Python + FFmpeg audio extraction + FFT correlation
  of speech-activity envelopes; CPU seconds–minutes on a song.
  `--split-penalty` enables alass-style piecewise alignment (offset
  may change across the timeline) per README.
- Gap it closes: narrow but real — when a timing file arrives from
  outside (user-supplied `.srt`/`.ass`, a reference breakdown's
  caption track) its *global* offset/framerate drift vs. our audio
  is unknown. ffsubsync estimates that offset language-agnostically
  before we trust any line time. It does **not** replace word-level
  lyric alignment (faster-whisper + real lyrics, B6-8–B6-10):
  envelope correlation is line-level at best and sung vocals blur
  VAD. Report estimated offset ms; apply only if it is stable
  across split segments.
- Verdict: **Later** — adopt the first time an external timing file
  actually enters a reel; until then it is a named tool, not a
  dependency. (alass itself: not separately verified this round —
  ffsubsync's piecewise mode covers the need under MIT.)

#### B7-6. ASS structural lint + libass golden-frame regression — implement, don't import
- URLs: https://glama.ai/mcp/servers/meomeo-dev/shell-as-mcp/tools/ass__lint ·
  https://www.dazlarus.dev/posts/2026-07-25-the-ass-subtitle-format-everything-that-can-go-wrong-will.html ·
  https://docsearch.algolia.com/mcp/docs/repo/libass/libass
- Licence: method only. ⚠️ The lint tool above is an MCP wrapper of
  unverified provenance and the online ASS validators found this
  round are websites, not adoptable code — **skip both as
  dependencies**; the rule list is the value. libass itself stays
  ISC (B2-1); its `compare` utility (rendered subtitles vs.
  baseline PNGs, per third source) is the golden-frame idea.
- Size/compute: ~100 lines of Python over the generated `.ass`
  text + 3 still renders through the existing FFmpeg/libass pass.
- Gap it closes: ASS has no schema validator and libass "silently
  renders whatever you give it" (second source) — a malformed line
  fails as a *taste* defect on screen, not an error. Lint the
  generated file before render: PlayRes matches 1080×1920; every
  Dialogue style name exists; field counts sane; colours are
  `&HAABBGGRR&` (BGR, not RGB — the classic swap); karaoke `\k/\kf`
  centisecond sums ≈ event duration; no overlapping events on one
  layer unless intended; margins keep text out of platform UI
  zones; override tags are from the known libass set (unknown tags
  are silently ignored); `\fn` families pass B7-3. Then golden
  frames: render hook/drop/outro caption stills once per preset,
  store as baselines, diff future renders so a font/libass change
  that shifts captions is caught as a number, not by eye.
- Verdict: **Adopt (method)** — own linter + baseline stills;
  no new dependency, no online validator (user lyrics never leave
  the VM for a lint check).

#### B7-7. go-astisub — second ASS parser, duplicate of pysubs2
- URL: https://hysenlabs.com/projects/asticode-go-astisub
- Licence: MIT per source; no tagged releases (master-branch
  module, old Go version declared) per same source.
- Gap it closes: none today — parsing/writing/syncing ASS is
  pysubs2's job (B2-1) in the language the pipeline already speaks.
  A second parser only earns its place as a differential test if
  pysubs2 output is ever suspected corrupt, and B7-6's linter +
  golden frames catch that cheaper.
- Verdict: **Skip** — duplicate capability, unpinned releases.

### 3. Colour / LUT tools (beyond lut3d #7, lut-match #14, palette B3-2, transfer B4-8, OCIO B4-15)

#### B7-8. colour-science — ΔE2000 numbers for palette/LUT decisions
- URLs: https://zenodo.org/records/17837391 ·
  https://pypi.org/project/colour-science/0.4.3/
- Licence: BSD-3-Clause (New BSD). Core needs numpy; optional
  extras (OpenColorIO/OpenImageIO bindings etc.) stay uninstalled.
- Size/compute: pure Python/numpy colourimetry; palette-sized
  inputs are instant, full-frame use is unnecessary.
- Gap it closes: B3-2 extracts palettes and B4-8 transfers colour,
  but "distance" between palettes/grades has been ad-hoc RGB
  maths. CIEDE2000 ΔE is the perceptually honest metric: reference
  palette vs. graded-clip palette (mean/max ΔE per swatch),
  clip-to-clip palette spread inside one reel (the one-colour-world
  number), caption accent vs. background ΔE as a legibility proxy
  beside contrast ratio, and LUT identity-deviation (B7-9) in ΔE
  instead of raw RGB error. Thresholds are preset choices to
  calibrate on accepted reels, not universal constants — report
  first, hard-fail later.
- Verdict: **Adopt (measurement)** — or implement CIEDE2000
  directly (~50 lines, published formula) if the dependency weight
  matters; either way ΔE replaces RGB distance in the taste gate.

#### B7-9. `.cube` LUT validator — implement the format checks, no library
- URLs: https://www.rawcut.art/learn/what-is-a-cube-file ·
  https://chromamimic.nunik.co/guides/what-is-a-cube-lut
- Licence: method only; `.cube` is a plain-text format (Adobe/
  IRIDAS spec) — our own parser, our own code. LUT files
  themselves keep whatever licence/provenance they arrived with
  (Batch 1 #7: own LUTs, no random packs).
- Size/compute: text parse of 17³–33³ lines, instant.
- Gap it closes: `lut3d` will happily apply a truncated,
  mis-ordered or NaN-poisoned LUT and the failure looks like a
  taste problem. Validate every preset `.cube` once, cache the
  verdict by file hash: `LUT_3D_SIZE` present; data lines exactly
  size³; every value finite and in [0,1] (or declared domain);
  red-fastest ordering sanity via corner entries (black→near-black,
  white→near-white unless the look deliberately lifts/crushes);
  grey-ramp neutrality (R≈G≈B inputs stay near-neutral unless a
  tint is the look); monotonicity along each axis (inversions =
  banding/posterisation risk); mean/max ΔE vs. identity (B7-8) as
  the grade-strength number, so "stronger grade" is measured
  before it is argued about.
- Verdict: **Adopt (method)** — a LUT that fails validation never
  reaches a render; grade strength joins the preset record.

#### B7-10. LittleCMS (lcms2) — ICC handling for cover stills, plugin licence trap
- URLs: https://sparkles-docs.pages.dev/research/images/lcms2 ·
  https://pypi.org/project/python-lcms2/0.4.6/
- Licence: ⚠️ core MIT, but the `fast_float` and `threaded`
  plug-ins are GPL-3.0 with a paid alternative (first source) —
  core-only use, never bundle the plug-ins. The python-lcms2
  wrapper above is MIT per its page but is a young third-party
  binding; verify before trusting.
- Size/compute: small C library; stills-only transforms are
  instant. First check whether the existing Pillow build already
  exposes `ImageCms` (lcms-backed) — if so, zero new dependency.
- Gap it closes: narrow — cover/hero stills arriving as
  Display-P3 or Adobe RGB images get treated as sRGB by naive
  pipelines and shift hue/saturation against the reel's grade.
  ICC-aware conversion to sRGB *before* LUT/palette work keeps the
  cover in the same colour world as the video. Video frames
  themselves stay on the FFmpeg/`lut3d` path; this is stills
  hygiene, not a second colour pipeline (OCIO B4-15 already
  covers the multi-app case and was judged overkill).
- Verdict: **Later** — only when a P3/Adobe-RGB still actually
  enters a cover; core MIT only, GPL plug-ins skipped.

#### B7-11. OpenImageIO (`oiiotool` / `idiff`) — VFX stills toolset, overkill here
- URLs: https://raw.githubusercontent.com/AcademySoftwareFoundation/OpenImageIO/master/README.md ·
  https://pypi.org/project/OpenImageIO/
- Licence: Apache-2.0 for original code (relicensed from
  BSD-3-Clause, ~0.1% BSD remainder, docs CC BY 4.0) per README.
- Size/compute: large C++ toolset + format plug-ins; CPU fine for
  stills, install weight is the cost.
- Gap it closes: format-agnostic still I/O (EXR/DPX/HDR), metadata
  inspection and perceptual image diff (`idiff`) for hero-frame
  comparisons. Our stills are PNG/JPG frames from FFmpeg; Pillow +
  B7-6 golden-frame diffs + ΔE (B7-8) cover the need. Revisit only
  if HDR/EXR hero stills (e.g. from a Blender render) enter the
  cover pipeline and Pillow handling proves lossy.
- Verdict: **Later** — clean licence, wrong weight class today.

### 4. Audio stem / ducking measurement (beyond Demucs #15, loudness B2-2/B6-12)

#### B7-12. FFmpeg `sidechaincompress` + `astats` — ducking as a measured number
- URLs: https://dankdev.com/Blog/ffmpeg-duck-music-under-voice ·
  https://ffmpeglab.com/articles/ffmpeg-sidechain-compression.html
- Licence: FFmpeg's own (subprocess, already the engine); verify
  the filter exists in the VM build before planning.
- Size/compute: zero download, one extra audio-only render pass
  for measurement.
- Gap it closes: voice presets currently *assert* "voice above
  bed" (B2-2 LUFS gap on the finished mix). Ducking makes that gap
  time-varying, so measure it: render the ducked bed alone, use
  `astats` over 10 ms blocks split into speech vs. gap spans
  (first source's method) and report **duck depth dB** (bed level
  in gaps minus bed level under speech), recovery time after
  phrase ends, and pumping (bed level variance inside gaps).
  Traps the sources document: input order is music-first,
  voice-second (swap = voice ducks under music); `amix` halves
  levels unless `normalize=0`; threshold is linear, not dB, and
  interacts with voice loudness (`level_sc` compensates); defaults
  (threshold 0.125, ratio 2, release 250 ms) are not voice-ducking
  settings — measured starting point in sources is around
  threshold 0.03–0.05, ratio 8, attack 10–20 ms, release
  250–500 ms, then tune by the numbers above, per preset. Pure
  Montagem edits never duck (no voice); story/voice presets duck
  the bed, then loudnorm the sum (B6-12 order stands).
- Verdict: **Adopt** — duck depth + recovery + pumping join the
  taste gate for every voice reel; parameters are preset data,
  not folklore.

#### B7-13. audio-separator (UVR MDX-Net wrapper) — stem route, per-model licence gate
- URLs: https://pypi.org/project/audio-separator/0.12.3/ ·
  https://hysenlabs.com/projects/nomadkaraoke-python-audio-separator
- Licence: ⚠️ wrapper MIT; the MDX-Net models it downloads are
  UVR-project assets — the wrapper asks integrators to credit UVR
  under MIT, but per-model training provenance/terms were **not
  verified this round**. A MIT wrapper does not clear its models
  (same trap as Demucs #15 / All-In-One B2-7).
- Size/compute: ONNX models, CPU-feasible for one song, T4
  comfortable; model files are downloads requiring approval and a
  pinned name+hash, never "latest".
- Gap it closes: a maintained CLI/Python route to vocal/
  instrumental stems for lyric-onset cleaning and beat tracking
  without vocals — the job Demucs was flagged for. MDX-Net vocal
  models are the karaoke-grade option; quality vs. Demucs on
  phonk/Malayalam vocals is an A/B question, not a claim.
- Verdict: **Later, licence-gated** — evaluate one pinned model
  only after its upstream terms are read; stems are analysis
  inputs (timing/onsets), never published audio, which lowers but
  does not erase the licence question.

#### B7-14. Mel-Band RoFormer (Kim vocal model) — best stems, conflicting licence reports
- URLs: https://huggingface.co/Ryan5453/unblend ·
  https://huggingface.co/audiojs/mel-roformer ·
  https://huggingface.co/mlx-community/mel-roformer-kim-vocal-2-mlx
- Licence: ⚠️ **sources conflict** — one HF card labels the
  RoFormer weights CC-BY-NC-SA-4.0 (non-commercial, share-alike);
  others state the Kim checkpoint is MIT, reportedly relicensed
  from GPL-3.0 in 2026, with matching SHA-256 across cards.
  Conflict = unresolved. Repack/conversion cards (ONNX/MLX/int8)
  inherit upstream terms; their licence tags settle nothing
  (B6 repack rule).
- Size/compute: ~228M params; fp16 ONNX ~464 MB per second
  source — T4 batch for one song, CPU only as a slow offline job.
  Vocal-only stem; instrumental = mixture − vocal.
- Gap it closes: currently the strongest open vocal-separation
  quality (vocal SDR ~12 claimed in sources vs. ~6–7 for
  Open-Unmix class) — cleaner vocal stem means cleaner lyric
  onsets for the hardest case (full-song Malayalam/Hindi lyric
  reels) and a bed stem for ducking measurement (B7-12) when no
  separate bed exists.
- Verdict: **Later, licence-gated** — read the upstream
  KimberleyJSN model card at download time and pin revision+hash;
  if the card says NC, it stays analysis-only with user approval
  or is skipped. Do not adopt on a repack's MIT tag.

### 5. Thumbnail / cover generation (beyond face hints B2-3/B6-6, dedup B2-5)

#### B7-15. smartcrop.py — content-aware cover crop with boost maps
- URLs: https://pypi.org/project/smartcrop/ ·
  https://deepwiki.com/smartcrop/smartcrop.py/6.2-license-and-credits
- Licence: MIT; Pillow (PIL licence) + numpy dependencies.
- Size/compute: pure Python/numpy edge+saturation+skin-tone
  scoring over downscaled stills; CPU instant per cover candidate.
- Gap it closes: cover crop is currently face-box-or-centre.
  smartcrop scores crop windows by visual energy and accepts a
  **boost weight map** — feed it animeface boxes (B6-6) and/or the
  anime-seg subject mask (B3-1) so the crop keeps the character
  *and* the high-energy region, at both 9:16 cover and the
  profile-grid square crop. ⚠️ Its skin-tone term is photo-tuned;
  on anime it may chase skin-coloured backgrounds — boost maps
  must dominate, and the chosen crop is A/B'd on the contact sheet
  against face-anchored crop, never trusted blind.
- Verdict: **Adopt (hint)** — third vote for cover framing beside
  face box and subject centroid; disagreement = show both crops.

#### B7-16. resvg (+ Satori flag) — SVG cover templates, text stays vector-crisp
- URLs: https://github.com/linebender/resvg ·
  https://snapsbrew.com/blog/best-open-source-image-generation-api
- Licence: resvg Apache-2.0 OR MIT (dual, your choice).
  ⚠️ Satori (JSX→SVG layout, the usual pairing) is MPL-2.0 and
  resvg-js bindings are MPL-2.0 per sources — file-level copyleft,
  usable unmodified with notices, but a different obligation than
  resvg's permissive dual licence; do not conflate them. Fonts in
  templates keep their OFL terms (B4-6).
- Size/compute: Rust SVG rasterizer, CPU instant at cover sizes;
  no browser. Satori adds a Node layout step if adopted.
- Gap it closes: cover text/icons drawn with Pillow raster text
  can look soft and layout is hand-placed pixels. An SVG template
  (title, episode/part badge, accent shapes from the preset
  palette) rasterized by resvg gives crisp type, exact safe-zone
  geometry and one template per series (Ike Dragon / College Bhai
  / Veer-Adi) with palette+text as parameters. Text width inside
  the template still gets the B7-2 shaping proof for Indic titles.
  Pillow remains fine for photo-frame + simple title covers; SVG
  earns its place when templates multiply.
- Verdict: **Later** — adopt resvg when cover templates become a
  series system; Satori only with its MPL-2.0 terms recorded, or
  hand-author the SVG and skip the layout engine.

#### B7-17. LAION aesthetic predictor — cover tie-breaker only, photo-biased
- URLs: https://api.github.com/repos/LAION-AI/aesthetic-predictor ·
  https://laion.ai/blog/laion-aesthetics/
- Licence: code MIT per GitHub API result; ⚠️ predictor weights
  are a linear/MLP head on CLIP ViT-L/14 embeddings trained on
  human photo ratings (SAC/AVA/logos) — weights/training-data
  terms not separately verified this round, and the CLIP backbone
  is a second large download with its own card to check.
- Size/compute: head is tiny; ViT-L/14 embedding extraction is
  the cost — T4 batch over cover candidates, CPU only for a
  handful of stills. Note our SigLIP index (B3-4) embeddings are
  **not** interchangeable with the CLIP ViT-L/14 space this head
  was trained on.
- Gap it closes: one extra ranking signal when 5–10 cover
  candidates tie on face/eyes/palette/contrast. ⚠️ It rates
  *photographic* appeal; anime frames, impact frames and
  deliberate dark grades are out-of-distribution and may score
  low for exactly the qualities the reel wants. It must never
  outrank face clarity, caption-safe composition, palette match
  (ΔE, B7-8) or text contrast.
- Verdict: **Later / tie-breaker only** — adopt only if cover
  choice is demonstrably the bottleneck, after weights terms are
  read; otherwise skip and trust the measured signals.

### Skip / flag this round

- **Spleeter weights** — code MIT, but sources conflict on the
  pretrained models: JOSS paper says MIT, README licenses only
  "the code", and the weights-licence issue is open/unanswered
  (https://huggingface.co/Best-Practice/spleeter-4stems-onnx ·
  https://joss.theoj.org/papers/10.21105/joss.02154.pdf).
  Unresolved + older quality + TensorFlow weight = skip; B7-13/
  B7-14 are the stem routes if licence clears.
- **Open-Unmix UMXL** — CC BY-NC-SA 4.0 non-commercial weights
  (the package default variant, a trap); UMX/UMXHQ terms are
  murkier (MUSDB-trained) and quality is a generation behind
  (https://npm.io/package/@audio/neural-separate). Skip both;
  do not let a default variant name choose NC weights.
- **Online ASS/LUT validators and unlicensed subtitle-audit
  skills** — uploading user lyrics/LUTs to a website for a lint
  check is a privacy and provenance failure when B7-6/B7-9 do it
  locally in ~100 lines. Skip as dependencies; rule lists only.
- **LittleCMS GPL plug-ins** (`fast_float`, `threaded`) — GPL-3.0
  / paid alternative inside an MIT library (B7-10). Core only.
- **Satori/resvg-js MPL-2.0 by association** — resvg itself is
  Apache-2.0 OR MIT; the JS layout/binding layer is MPL-2.0
  (B7-16). Record which layer is actually adopted.
- **RoFormer repack licence tags** — ONNX/MLX/int8 conversions
  claiming MIT do not resolve the upstream MIT-vs-CC-BY-NC-SA
  conflict (B7-14). Upstream card + pinned hash, or skip.

### Batch 7 lessons for the workflow

1. **Fonts are verified, not trusted:** cmap coverage (B7-1) +
   shaping proof and true line widths (B7-2) + `fc-match`
   fallback detection (B7-3) run before render; missing glyph,
   broken conjunct or silent substitution is a preset-level fail
   with the resolved font file printed. Karaoke units follow
   grapheme clusters in Indic scripts.
2. **Generated files get linted:** ASS structural lint + golden
   caption frames (B7-6) and `.cube` validation (B7-9) catch the
   silent-render failures libass/`lut3d` will never report.
   Colour BGR-vs-RGB and LUT red-fastest ordering are named
   checks, not tribal knowledge.
3. **Colour decisions get ΔE:** palette spread, reference match,
   accent legibility and LUT strength are CIEDE2000 numbers
   (B7-8), calibrated on accepted reels; ICC stills hygiene
   (B7-10) and OIIO (B7-11) stay later/narrow.
4. **Ducking is measured:** duck depth dB, recovery and pumping
   from the ducked-bed render (B7-12) join LUFS/true-peak in the
   gate; stem models (B7-13/B7-14) remain licence-gated analysis
   inputs, with Spleeter/Open-Unmix skipped on unresolved/NC
   weights.
5. **Cover = measured composite:** smartcrop+boost hint (B7-15)
   beside face/subject votes, palette ΔE to the reel, text
   contrast ratio and shaping-checked title width, grid-crop
   safe zones; SVG templates (B7-16) when series covers
   systematise; aesthetic predictor (B7-17) never outranks the
   measured signals on anime frames.
6. Licence traps this round: MIT wrapper vs. unverified UVR
   models, RoFormer MIT-vs-NC-SA conflict across cards, Spleeter
   paper-vs-README weights, UMXL NC default variant, GPL plug-ins
   inside MIT LittleCMS, MPL-2.0 JS layer around permissive
   resvg, and font files whose OFL terms no tool clears for you.
   Pin file + hash + licence per preset; no installs/downloads
   without user approval.
