#!/usr/bin/env python3
"""
render_template.py — reusable reel-template engine (anime-edit-master).

One engine, many presets (presets/*.json): lyrics-pop, montagem-phonk,
voice-motivational, outfit-change, quote-portrait, fast-beat,
slow-smooth-lyrics, story-cliffhanger, best-moments-montage,
transformation-loop.

Every preset shares the non-negotiables from ../SKILL.md:
measured beat grid (never guessed), transition CENTER on a beat,
real moving clips, one character focus, loudnorm -14 LUFS,
cover + contact sheet + JSON verify report. Only user-supplied /
original / authorized audio and clips. Never downloads anything.

Examples:
  python3 render_template.py --list
  python3 render_template.py --template lyrics-pop \
    --character-dir ~/workspace/your_files/reels-separated/Jujutsu-Kaisen/Satoru-Gojo \
    --clips-file ../verified/gojo.json \
    --audio <user-supplied.mp3> --duration 18 \
    --title "KALYANI" --lines-file lyrics.txt \
    --out ~/workspace/your_files/like-this-reel/lyrics-pop.mp4
  # voice template: music low + voice ducked on top
  python3 render_template.py --template voice-motivational \
    --character-dir <dir> --clips-file <verified.json> \
    --audio <music.mp3> --voice <voice.mp3> --lines-file lines.txt \
    --out out.mp4
  # preview size / dry run (plan + filter graph, no render)
  ... --width 540 --height 960 --dry-run

Variable slot lengths (CapCut-style long build -> short burst):
  A preset may set optional "beats_pattern": [4,4,2,2,1,1,1,2] — beats
  per slot, cycled in order. Each entry must be a number 0.5-16 and a
  multiple of 0.5, so every transition centre still lands on the measured
  beat grid (half-beat subdivisions allowed). --duration interaction: the
  pattern cycles slot by slot until the requested duration is filled,
  keeping whichever stopping point (with/without the last slot) lands
  closest to --duration; it may end mid-cycle and slots are never
  truncated, so total can differ from --duration by up to half the last
  slot (more if slots are very long: minimum 2 slots). Absent/null =
  uniform beats_per_clip exactly as before. beats_per_clip stays required
  as the fallback. CLI overrides: --beats-pattern "4,4,2,1" beats the
  preset pattern; --beats-per-clip beats both (forces uniform slots).
  --preset-file <path.json> loads a preset JSON from any path instead of
  presets/<--template>.json (e.g. a one-off pattern experiment in /tmp).

Ordered / duo (1v1) clip slots — style/structure only, our own clips:
  Default --clips is seeded-shuffled (legacy). Two opt-in modes preserve
  the caller's order exactly and cycle in order when slots outnumber clips:
    --clips a.mp4,b.mp4,c.mp4 --clips-ordered
        slots = a,b,c,a,b,c,... (never shuffled; --seed ignored)
    --duo "a1.mp4,a2.mp4|b1.mp4,b2.mp4"
        slots alternate sides A,B,A,B,... starting with A; each side
        cycles its own list in order independently (unequal lengths OK,
        e.g. A of 1 + B of 3 -> a1,b1,a1,b2,a1,b3,a1,b1,...).
  --duo is exclusive with --clips/--character-dir/--clips-file/
  --clips-ordered; --clips-ordered requires --clips and excludes
  --character-dir/--clips-file. Paths are comma-separated (so a path
  cannot contain a comma or, for --duo, a '|'); empty entries/sides are
  errors. Unlike legacy picking, ordered/duo NEVER substitutes or skips
  a clip: a missing/unreadable/too-short clip (needs duration >
  longest slot + transition + 0.2s) aborts naming the slot, so the
  intended order/alternation cannot silently break. Reusing a clip
  (cycle or deliberate repeat) takes a later window of it each time.
  Report/dry-run JSON carries clip_order_mode + clip_order
  [{slot, side, source_index, path}] (side null outside duo) and each
  clips[] entry gains slot/side/source_index in these modes.

Still-photo slots (CapCut photo/birthday/recap shapes — style only):
  An image file (.jpg/.jpeg/.png/.webp) anywhere a clip is accepted
  (--clips, --clips-ordered, --duo, --character-dir scan, --clips-file
  entries) becomes a still slot: the photo fills its slot (incl. the
  transition overlap) with a slow push-in zoom (1.00 -> 1.12, centred,
  supersampled zoompan so it does not jitter), then the preset's grade,
  transitions and beat centres apply exactly as for a moving clip.
  Mixed stills + clips in one reel are fine. A still has no duration,
  so the too-short check does not apply; it must exist and probe as a
  readable image (ffprobe video stream with width/height > 0).
  Ordered/duo aborts naming the slot on a missing/unreadable still,
  like a bad clip; legacy picking skips an unreadable still, like a
  too-short clip. Reusing a still repeats the same push-in (no later
  window exists). Report/dry-run JSON marks stills: clips[] and
  clip_order[] entries gain still (bool) + kind ("still"/"video"),
  plus a top-level still_slots list of slot indices.

Shake / velocity heroes (CapCut style only, see ../CAPCUT-SHAKE-VELOCITY.md):
  Optional preset fields, absent/null = legacy behaviour unchanged:
    "shake":    {"amp": 14, "decay": 6.0, "freq": 12.5, "angle_deg": 65,
                 "heroes": 3, "min_gap_beats": 4}
    "velocity": {"slow": 0.45, "floor": 0.25, "fast": 1.6, "heroes": 3,
                 "min_slot_beats": 2, "min_gap_beats": 4}
    "hero_priority": "velocity" | "shake"   (default "velocity")
  Shake is a decaying cosine crop displacement whose peak frame is the
  slot's incoming beat (1.04x overscan, yuv444p crop for true 1px steps;
  merged into the push_in crop when push_in is on). Velocity is a
  piecewise setpts rush->brake->slow-floor->brake->rush per hero slot,
  slow-floor centre on an internal beat, output slot duration invariant:
  the input window is source_needed seconds, and a clip that cannot
  supply it aborts (ordered/duo) or is skipped (legacy) naming the slot
  -- never a silent wrong speed. Heroes are selected deterministically
  (longest eligible slots first, after a >=2-beat hold preferred,
  min gap between hero beats/centres); a slot that is both hero types
  keeps only the hero_priority winner if the shake would reach the
  velocity brake. Still-photo slots are never heroes (demoted, reported).
  Mode gates: lyrics shake amp<=8 and no velocity; voice neither.
  amp=0 / slow=1.0 / heroes=0 is an explicit no-op. Report/dry-run JSON
  gains shake_slots/velocity_slots (with peak/centre offset vs the beat
  grid in ms), hero_warnings and hero_demoted when either field is set.

Freeze-frame accents (CapCut phonk/freeze shape, style only):
  Optional preset field, absent/null = legacy behaviour unchanged:
    "freeze": {"heroes": 2, "beats": 1.0, "min_gap_beats": 4}
  A freeze hero slot plays normally, then holds its action frame for
  the final `beats` beats of the slot (the hold continues through the
  outgoing transition overlap). Total slot duration and every beat
  centre are unchanged; the clip simply supplies less source
  (source_needed_s = segment - hold). beats is 0.5-4 in 0.5 steps (so
  the freeze start stays on the half-beat grid; integer beats on an
  integer-beat slot start exactly on a beat), heroes 0-5 (default 2,
  taste cap 3 is a warning), and a slot needs at least 1 beat of
  motion before the hold. Selection is deterministic like the other
  heroes (longest eligible slots first, after a >=2-beat hold
  preferred, min_gap_beats between freeze starts). Freeze never
  shares a slot with velocity (both retime the slot) and never with a
  shake whose decay would reach the freeze start; selection skips
  such slots for the next best. Still-photo slots are never freeze
  heroes (demoted, reported). Mode gate: no active freeze in voice
  mode; lyrics is allowed (caption/audio timing is untouched).
  beats=0 or heroes=0 is an explicit no-op. CLI: --freeze-slots
  "2,5" names exact slots instead of hero selection (ineligible,
  velocity/shake-overlap or still slots are errors naming the slot,
  never silent demotion; ranking/min-gap do not apply to named
  slots), and --freeze-beats X sets/overrides the hold length
  (alone, it enables freeze heroes with defaults; 0 disables a
  preset freeze). Report/dry-run JSON gains freeze_slots (start time
  + offset vs the beat grid in ms, beats/seconds, moving beats,
  source_needed_s, explicit flag) whenever any hero field is set.

RGB-split glitch accents (CapCut glitch shape, style only):
  Optional preset field, absent/null = legacy behaviour unchanged:
    "glitch": {"heroes": 3, "beats": 0.5, "rgb_shift": 8,
               "slice": false, "min_gap_beats": 4}
  A glitch hero slot gets ffmpeg rgbashift (rh=+px, bh=-px,
  edge=smear; px = rgb_shift at 1080-wide reference, scaled by
  W/1080) time-gated to a window of `beats` beats CENTRED on the
  slot's incoming beat (the cut), so the split hits exactly on the
  beat and is gone half a window later; slot 0's window clamps at
  t=0 (opening hit, gated_s reports the visible part). beats is
  0.25-1 in 0.25 steps, rgb_shift an int 2-16 px; taste warnings
  (not errors) past the CAPCUT-EFFECTS caps of 10px / 0.3s per hit
  / 3 heroes. The forward half-window must fit inside the slot, and
  selection skips a freeze slot whose hold the window would reach;
  shake/velocity may share the slot (shake+RGB is the documented
  combo; the gate is output time, after any velocity setpts).
  Still-photo slots CAN be glitch heroes (channel split needs no
  motion, unlike shake/velocity/freeze). Mode gate: pure-edit only
  -- no active glitch in lyrics (caption readability) or voice
  (dialogue timing) mode. beats=0 / rgb_shift=0 / heroes=0 is an
  explicit no-op (rgb_shift=0 with slice=true is slice-only, still
  active). slice=true adds horizontal-band slice glitch in the
  same window, before the RGB split so the fringe follows the
  displaced bands: 8 bands over the height, even bands displaced
  +dx and odd bands -dx (dx = 2*max(rgb_shift,8) px at the
  1080-wide reference, scaled by W/1080, even, min 2; edges
  smear-clamped, never wrapped). slice=false/absent is the legacy
  rgbashift-only chain, bit-for-bit. Report/dry-run JSON gains
  glitch_slots (beat time + centre offset vs the beat grid in ms,
  beats/seconds,
  window start/end, gated_s, rgb_shift, slice) whenever any hero
  field is set.

White-flash accents (CapCut impact shape, style only):
  Optional preset field, absent/null = legacy behaviour unchanged:
    "flash": {"heroes": 3, "beats": 0.5, "strength": 0.35,
              "min_gap_beats": 4}
  A flash hero slot gets a per-frame eq brightness envelope
  (eval=frame) over a window of `beats` beats CENTRED on the
  slot's incoming beat (the cut): a raised cosine
  strength * 0.5*(1+cos(2*PI*(t-centre)/window)), so brightness
  is exactly 0 at both window edges, peaks at `strength` (the
  peak eq brightness add, CAPCUT-EFFECTS cap 0.6) exactly on
  the beat, and is 0 outside the window; slot 0's window clamps
  at t=0 (opening hit, peak on frame 1, gated_s reports the
  visible part). beats is 0.25-1 in 0.25 steps, strength
  0.05-0.6; taste warnings (not errors) past 0.5 strength /
  0.3s per hit / 3 heroes. The forward half-window must fit
  inside the slot, and selection skips a freeze slot whose hold
  the window would reach; shake/velocity/glitch may share the
  slot (the envelope is output time, after any velocity setpts,
  applied after grade+glitch so the final colours flash).
  Still-photo slots CAN be flash heroes (brightness needs no
  motion, unlike shake/velocity/freeze). Mode gates: no active
  flash in voice mode (dialogue timing is sacred); lyrics caps
  strength at 0.35 (caption readability; one climax hit is the
  preset author's heroes=1). beats=0 / strength=0 / heroes=0 is
  an explicit no-op. Report/dry-run JSON gains flash_slots
  (beat time + centre offset vs the beat grid in ms,
  beats/seconds, window start/end, gated_s, strength) whenever
  any hero field is set.

Dark-beat accents (villain/attitude/drop pre-hit shape, style only):
  Optional preset field, absent/null = legacy behaviour unchanged:
    "dark": {"heroes": 3, "beats": 0.5, "strength": 0.5,
             "min_gap_beats": 4}
  A dark hero slot gets a brightness MULTIPLIER envelope over a
  window of `beats` beats CENTRED on the slot's incoming beat:
  factor = 1 - strength * 0.5*(1+cos(2*PI*(t-centre)/window)),
  so the factor is exactly 1 at both window edges and outside
  the window, and dips to 1-strength exactly on the beat (peak
  darkness on the beat frame); slot 0's window clamps at t=0
  (opening dip, peak on frame 1, gated_s reports the visible
  part). Implemented as a time-gated geq scaling limited-range
  Y toward black (16) and chroma toward neutral (128) by the
  factor, so colours dim toward black without a hue shift and
  frames outside the window are pixel-exact legacy. beats is
  0.25-1 in 0.25 steps, strength 0-1 (0 = explicit no-op, as
  are beats=0 / heroes=0); taste warnings (not errors) past
  0.85 strength (near-black blink, face lost) / 0.3s per hit /
  3 heroes. The forward half-window must fit inside the slot,
  and selection skips a freeze slot whose hold the window would
  reach; shake/velocity/glitch may share the slot (the envelope
  is output time, after any velocity setpts, applied after
  grade+glitch+flash so the final colours dip). Flash + dark on
  the SAME slot compose multiplicatively in that order: flash
  adds first, then dark multiplies the flashed frame by its
  factor (the dip dims the flash; a taste warning names shared
  slots -- separate slots give cleaner hits). Still-photo slots
  CAN be dark heroes (dimming needs no motion). Mode gates: no
  active dark in voice mode (dialogue timing is sacred); lyrics
  caps strength at 0.35 (caption readability). Report/dry-run
  JSON gains dark_slots (beat time + centre offset vs the beat
  grid in ms, beats/seconds, window start/end, gated_s,
  strength) whenever any hero field is set.

Split-panel layout (CapCut split/grid/manga style only, see
../CAPCUT-SPLIT.md):
  Optional preset field, absent/null = legacy slot/xfade behaviour:
    "layout": {"type": "duo-stack"|"manga3"|"grid4"|"tier4",
               "gutter": 12, "gutter_color": "black"|"white"}
  CLI: --split duo-stack|manga3|grid4|tier4 enables/overrides the
  preset layout (--split off disables a preset layout);
  --split-gutter PX overrides the gutter (even int 0-64, default
  12). Split mode is ONE composition for the whole (beat-rounded)
  duration, not slots: the first N ordered --clips fill the cells
  in cell order (duo-stack: top,bottom; manga3: hero, bottom-left,
  bottom-right; grid4: TL,TR,BL,BR; tier4: S,A,B,C full-width rows,
  one clip per tier, no header/label column/tiles yet; extra clips
  are reported unused, fewer than N is an error, clips start at 0
  and must cover the whole duration, stills allowed). Cells are
  cover-cropped to their cell, graded once, and xstacked with the
  gutter as fill. Beat reveal = black cover boxes lifting on
  measured beats (duo top->bottom; manga3 bottom-left ->
  bottom-right -> hero last; grid4 Z-order; tier4 C->B->A->S last),
  one cell per beat from t=0; clips play underneath their cover
  until revealed. Title/lines/
  ending/border still apply over the whole canvas. Prototype limits
  (explicit errors, never silent drops): no shake/velocity/freeze/
  glitch/flash/dark heroes, beats_pattern/--beats-*, --freeze-*,
  --transition,
  bw_first_ratio or center_portrait with a layout; --clips only (no
  --duo/--character-dir/--clips-file). Report/dry-run JSON gains a
  "layout" object (cells with clip + reveal_t, unused clips) only in
  split mode.

Whole-canvas overlay (film-look prototype, style only):
  Optional preset field, absent/null = legacy behaviour unchanged
  (no filter, no report key):
    "overlay": {"type": "grain"|"vignette"|"lightleak"|"particles"
                          |"speedlines"|"glow"|"confetti"|"retro"|"vhs"
                          |"aura",
                "opacity": 0.25}
  type and opacity are both required; opacity is 0-1 and 0 is an
  explicit no-op (except legacy glow, below). Applied ONCE to the
  finished canvas (after the
  xfade chain / split stack, blur-open and border, before text, so
  captions stay clean on top; it therefore also works in split
  mode). grain = temporal uniform noise, strength round(opacity*40)
  (min 1); vignette = angle opacity*PI/3 (corners darken, centre
  untouched; separate from the per-segment grade vignette);
  lightleak = warm orange glow falling off from the top-right
  corner, generated at quarter resolution, screen-blended in RGB
  (gbrp -- screen-blending YUV planes turns chroma purple) at
  all_opacity=opacity; particles = procedural warm dust/spark dots
  (geq hash grid at quarter resolution, one soft dot in ~60% of
  cells), screen-blended the same way and scrolled slowly upward
  (scroll v=0.0012 of canvas height per frame, after upscale so
  the step is not quantised away at quarter resolution);
  speedlines = procedural white manga rays (64 angular sectors,
  geq at half resolution, screen-blended the same way) radiating
  from the centre with per-line hashed start/strength, tapered
  thin toward the middle, and a face-clear ellipse (radii
  0.32W x 0.21H) no line enters, so eyes/face stay clean;
  glow = threshold bloom of the canvas itself (aura/eye highlights
  bloom in their own hue): per-channel lutrgb extract above
  "threshold" (glow-only optional fields: threshold 0-1 default
  0.72, soft "knee" 0-0.5 default 0.08, gblur "sigma" 0-200 px at
  1080-wide reference scaled by W/1080, default 18, 0 = pointwise;
  other types reject these keys) in gbrp, screen-blended the same
  way at all_opacity=opacity. "legacy": true pins the original
  hard threshold (val > threshold*255 keeps val, else 0) at
  full-strength screen, ignoring knee and opacity -- so legacy
  glow renders even at opacity 0; its pixels are pinned in tests;
  confetti = procedural falling coloured pieces (quarter-res geq
  hash grid like particles, one small axis-aligned rectangle in
  ~52% of cells, thinned to ~30% over the central face ellipse so
  a face is never buried, 4-colour palette via lutrgb, neighbour
  upscale so pieces stay crisp rectangles, screen-blended in gbrp
  at all_opacity=opacity; the field is evaluated at Y-fall*T so
  pieces fall at 0.18 canvas heights/s and sway sideways on a
  per-piece hashed phase -- procedural rectangles, no rotation,
  flutter or paper physics); retro = the combined film look in
  ONE overlay stage (one filter chain on the finished canvas,
  under text, split mode included): sepia/warm fade (the classic
  sepia colour matrix interpolated from identity by opacity, in
  gbrp so the matrix mixes RGB not YUV, plus saturation pulled
  down 0.2*opacity and a 0.015*opacity brightness lift) + slight
  contrast lift (1+0.15*opacity) + vignette (angle opacity*PI/4,
  gentler than the vignette type's PI/3 because it stacks with
  the rest) + temporal uniform grain (alls=round(opacity*24),
  min 1, gentler than the grain type's *40 for the same reason).
  Opacity scales every component together; 0 is the usual no-op.
  Honest limit: retro is a warm faded film grade with grain and
  vignette only -- NO VHS tracking lines, head-switching noise,
  tape dropout, scratches, flicker, chromatic fringing or date
  stamp. vhs = the tape look in ONE overlay stage (under text,
  split mode included): slight brightness flicker (eq eval=frame,
  0.7 Hz sine, amplitude 0.03*opacity capped at 0.03 --
  photosensitivity: slow and shallow, never a strobe) + chroma
  fringe (rgbashift rh=+px/bh=-px edge=smear, px =
  max(1, round(3*opacity*W/1080)), so 2px at 1080-wide/0.5) +
  scanlines (drawgrid black@0.35*opacity, one dark row every
  2 rows) + a tracking-noise band (~9% of canvas height,
  feathered alpha peaking at 0.7*opacity, temporal uniform
  noise on mid-grey) travelling DOWN the canvas at 0.12 canvas
  heights/s and wrapping in at the top. Opacity scales every
  component (the 1px fringe floor at tiny widths/low opacity
  is the one quantisation exception); 0 is the usual no-op.
  Honest limits: NO date/time stamp, head-switching noise at
  the bottom edge, tape dropout, scratches, horizontal tear/
  jog inside the band, tracking wobble or softness/chroma-bleed
  blur -- the band is a straight feathered noise strip and the
  fringe is a uniform channel shift. aura = a fixed-hue
  violet (purple/blue, AURA_COLOR) radial wash in ONE overlay
  stage (under text, split mode included): a static quarter-
  resolution geq field, screen-blended in gbrp at
  all_opacity=opacity, strongest at the edges and bottom
  (elliptical-radius ramp + bottom ramp) and exactly
  clear inside the central face ellipse (q<=0.85 of the
  0.32W x 0.21H ellipse the speedlines/confetti types use),
  ramping in outside it so a centred face stays untinted.
  Schema is {type,opacity} only -- the hue is fixed in the
  engine, there is no colour field. Honest limits: aura is a
  whole-canvas coloured wash, NOT a subject matte or rim
  light -- it does not detect/segment the subject, trace a
  silhouette, or wrap light around hair/shoulders; an
  off-centre face, or a subject reaching the edges/bottom,
  gets tinted like the background there. Confetti opacity >0.4,
  retro opacity >0.5 (proposed taste cap: past it the stacked
  sepia+grain+vignette washes out colour and buries the
  subject), vhs opacity >0.5 (proposed taste cap: past it
  scanlines+tracking noise bury faces/captions-under-text
  legibility of the picture itself) and aura opacity >0.5
  (proposed taste cap: past it the violet wash stops
  seasoning the edges and recolours the whole frame) are
  taste warnings
  (overlay_warnings(), report/dry-run JSON "overlay_warnings",
  only when they fire), not errors.
  Report/dry-run JSON gains the normalized
  "overlay" object whenever the field is set.

Master encode (--master, encoder only, filter graph unchanged):
  Default encode is the legacy tail bit-for-bit: libx264 preset
  ultrafast (or --preset X), crf 20, 30fps, AAC 192k, faststart.
  --master is the upload/master encode: x264 profile high, preset
  medium, crf 20 with VBV maxrate 14M / bufsize 28M, GOP pinned
  to 60 frames (2s at 30fps: -g 60 -keyint_min 60 -sc_threshold 0,
  so scene cuts cannot move keyframes), bt709 colour tags
  (primaries/transfer/matrix, in the codec tags and the x264 VUI
  via -x264-params, because frame props otherwise override
  -color_primaries/-color_trc -- tags only, no colour conversion;
  source clips are assumed bt709), AAC 192k at 48kHz, faststart
  kept. --master pins the preset, so --preset with any value other
  than medium alongside it is an error, never silently ignored.
  Dry-run and render report JSON both carry "encode_mode":
  "master" or "default".

Lines file: one caption per line. Optional timing per line:
  plain text                  -> auto-distributed over the reel
  2.5|text                    -> starts at 2.5s, ends at next line / +2.5s
  2.5|5.0|text                -> explicit start|end
Deps: ffmpeg/ffprobe, python3 + numpy (beat grid reused from ../fast_reel.py).
"""
import argparse, json, math, os, random, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))          # fast_reel.py (beat grid)
from fast_reel import decode_mono, measure_beat_grid, pick_audio_start, probe, esc  # noqa: E402

PRESET_DIR = HERE / "presets"
FONT_CANDIDATES = [
    str(Path.home() / "workspace/your_files/roblox-2d-mom/LilitaOne.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
# keys every preset must define (validated; tests/test_templates.py too)
REQUIRED = ["name", "description", "mode", "beats_per_clip", "transition_s",
            "transitions", "grade", "text", "audio", "ending_text"]
MODES = {"pure-edit", "voice", "lyrics"}
STILL_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS = (".mp4", ".mov", ".mkv", ".webm")
STILL_FPS = 30
STILL_ZOOM_END = 1.12       # push-in over the slot: 1.00 -> 1.12
STILL_SUPERSAMPLE = 2       # zoompan at 2x, downscale: kills jitter


def is_still(path):
    """True if path names a still-photo slot (by extension, any case).
    Accepts str or Path; anything else is not a still."""
    if not isinstance(path, (str, Path)):
        return False
    return Path(path).suffix.lower() in STILL_EXTS


def slot_kind(path):
    return "still" if is_still(path) else "video"


def probe_still(path):
    """ffprobe an image -> {width, height, codec} or None if the file
    is missing/unreadable or has no video (image) stream with real
    dimensions. (fast_reel.probe() needs a format duration, which a
    still does not have, so stills get their own probe.)"""
    p = Path(path).expanduser()
    if not p.is_file():
        return None
    try:
        r = run(["ffprobe", "-v", "error", "-show_entries",
                 "stream=codec_type,codec_name,width,height",
                 "-of", "json", str(p)])
    except OSError:
        return None
    if r.returncode != 0:
        return None
    try:
        streams = json.loads(r.stdout).get("streams", [])
    except (ValueError, AttributeError):
        return None
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v or not v.get("width") or not v.get("height"):
        return None
    return {"width": v["width"], "height": v["height"],
            "codec": v.get("codec_name")}


def still_frames(length, fps=STILL_FPS):
    """Frames a still slot of `length` seconds must generate (>= 1)."""
    if not isinstance(length, (int, float)) or isinstance(length, bool) \
            or not math.isfinite(length) or length <= 0:
        raise ValueError(f"still slot length must be > 0, got {length!r}")
    return max(1, int(round(length * fps)))


def still_filter_chain(length, W, H):
    """Filter chain (list) turning one input frame into a `length`-second
    WxH push-in: cover-crop at STILL_SUPERSAMPLE x output size, then
    zoompan 1.00 -> STILL_ZOOM_END centred over exactly still_frames()
    frames at STILL_FPS. Supersampling makes zoompan's integer crop
    steps sub-pixel at output size, so the zoom does not jitter.
    Grade/trim/setpts are appended by segment_filter, as for clips."""
    frames = still_frames(length)
    sw, sh = W * STILL_SUPERSAMPLE, H * STILL_SUPERSAMPLE
    zoom = (f"1+{STILL_ZOOM_END - 1:.3f}*on/{max(1, frames - 1)}")
    return [f"scale={sw}:{sh}:force_original_aspect_ratio=increase"
            ":flags=lanczos",
            f"crop={sw}:{sh}", "setsar=1",
            f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)'"
            f":y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={STILL_FPS}"]


def annotate_still_slots(chosen):
    """Mark each chosen entry still/kind from its path (the path is the
    truth, whatever picking set). Returns still slot indices."""
    still_slots = []
    for i, c in enumerate(chosen):
        c["still"] = is_still(c["path"])
        c["kind"] = "still" if c["still"] else "video"
        if c["still"]:
            still_slots.append(i)
    return still_slots


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def load_preset(name, preset_file=None):
    if preset_file:
        p = Path(preset_file).expanduser()
        if not p.exists():
            sys.exit(f"preset file not found: {p}")
        cfg = json.loads(p.read_text())
        validate(cfg, str(p))
        return cfg
    p = PRESET_DIR / f"{name}.json"
    if not p.exists():
        avail = sorted(f.stem for f in PRESET_DIR.glob("*.json"))
        sys.exit(f"unknown template '{name}'. Available: {', '.join(avail)}")
    cfg = json.loads(p.read_text())
    validate(cfg, name)
    return cfg


def validate_beats_pattern(pattern, name="<preset>"):
    """beats_pattern: non-empty list of numbers, each 0.5-16 beats and a
    multiple of 0.5 (so transition centres stay on the measured beat grid).
    Returns the pattern normalized to floats."""
    if not isinstance(pattern, list) or not pattern:
        raise ValueError(f"{name}: beats_pattern must be a non-empty list")
    if len(pattern) > 128:
        raise ValueError(f"{name}: beats_pattern too long (max 128 slots)")
    out = []
    for v in pattern:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"{name}: beats_pattern entries must be numbers, got {v!r}")
        if not (0.5 <= v <= 16):
            raise ValueError(f"{name}: beats_pattern entry {v} out of range 0.5-16")
        if abs(v * 2 - round(v * 2)) > 1e-9:
            raise ValueError(f"{name}: beats_pattern entry {v} must be a multiple "
                             "of 0.5 so centres land on the beat grid")
        out.append(float(v))
    return out


def parse_beats_pattern(text):
    """CLI form: '4,4,2,2,1,1,1,2' -> validated [4.0, 4.0, ...]."""
    try:
        raw = [float(p) for p in text.split(",") if p.strip()]
    except ValueError:
        raise ValueError(f"--beats-pattern: not a comma list of numbers: {text!r}")
    return validate_beats_pattern(raw, "--beats-pattern")


def _hero_number(cfg, key, name, field, lo, hi, default=None,
                 required=False, multiple=None, allow=()):
    """One numeric shake/velocity field: finite number (bool rejected),
    in [lo, hi] (or an exact `allow` no-op value), optional multiple."""
    if key not in cfg:
        if required:
            raise ValueError(f"{name}: {field}.{key} is required")
        return default
    v = cfg[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) \
            or not math.isfinite(v):
        raise ValueError(f"{name}: {field}.{key} must be a number, got {v!r}")
    v = float(v)
    if v in allow:
        return v
    if not (lo <= v <= hi):
        extra = f" or {'/'.join(str(a) for a in allow)}" if allow else ""
        raise ValueError(f"{name}: {field}.{key} {v} out of range "
                         f"{lo}-{hi}{extra}")
    if multiple and abs(v / multiple - round(v / multiple)) > 1e-9:
        raise ValueError(f"{name}: {field}.{key} {v} must be a multiple "
                         f"of {multiple}")
    return v


def _hero_count(cfg, name, field, default=3):
    """heroes: int 0-5 (taste cap 3 is a report warning, not an error)."""
    v = cfg.get("heroes", default)
    if isinstance(v, bool) or not isinstance(v, int) or not (0 <= v <= 5):
        raise ValueError(f"{name}: {field}.heroes must be an int 0-5, "
                         f"got {v!r}")
    return v


def validate_shake(cfg, name="<preset>", mode=None):
    """Optional shake{amp,decay,freq,angle_deg,heroes,min_gap_beats}.
    None -> None (off, legacy). Returns the normalized dict with
    defaults filled. Unknown keys are errors (a typo must not silently
    no-op). amp=0 or heroes=0 is an explicit no-op. Mode gates are
    errors, not clamps: lyrics amp<=8, voice no active shake."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: shake must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"amp", "decay", "freq", "angle_deg",
                                 "heroes", "min_gap_beats"})
    if unknown:
        raise ValueError(f"{name}: shake unknown keys {unknown}")
    out = {
        "amp": _hero_number(cfg, "amp", name, "shake", 4, 16,
                            required=True, allow=(0.0,)),
        "decay": _hero_number(cfg, "decay", name, "shake", 3, 10,
                              required=True),
        "freq": _hero_number(cfg, "freq", name, "shake", 8, 14.5,
                             default=12.5),
        "angle_deg": _hero_number(cfg, "angle_deg", name, "shake",
                                  -180, 180, default=65.0),
        "heroes": _hero_count(cfg, name, "shake"),
        "min_gap_beats": _hero_number(cfg, "min_gap_beats", name, "shake",
                                      2, 16, default=4.0, multiple=0.5),
    }
    if out["amp"] > 0 and out["heroes"] > 0:
        if mode == "voice":
            raise ValueError(f"{name}: shake is not allowed in voice mode "
                             "(dialogue timing is sacred)")
        if mode == "lyrics" and out["amp"] > 8:
            raise ValueError(f"{name}: shake.amp {out['amp']} exceeds the "
                             "lyrics-mode cap of 8")
    return out


def validate_velocity(cfg, name="<preset>", mode=None):
    """Optional velocity{slow,floor,fast,heroes,min_slot_beats,
    min_gap_beats}. None -> None (off, legacy). floor is the slow-floor
    duration as a fraction of slot output duration. slow=1.0 or
    heroes=0 is an explicit no-op. Mode gates: no active velocity in
    lyrics or voice mode."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: velocity must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"slow", "floor", "fast", "heroes",
                                 "min_slot_beats", "min_gap_beats"})
    if unknown:
        raise ValueError(f"{name}: velocity unknown keys {unknown}")
    out = {
        "slow": _hero_number(cfg, "slow", name, "velocity", 0.25, 0.8,
                             required=True, allow=(1.0,)),
        "floor": _hero_number(cfg, "floor", name, "velocity", 0.10, 0.45,
                              required=True),
        "fast": _hero_number(cfg, "fast", name, "velocity", 1.2, 2.0,
                             default=1.6),
        "heroes": _hero_count(cfg, name, "velocity"),
        "min_slot_beats": _hero_number(cfg, "min_slot_beats", name,
                                       "velocity", 2, 8, default=2.0),
        "min_gap_beats": _hero_number(cfg, "min_gap_beats", name,
                                      "velocity", 2, 16, default=4.0,
                                      multiple=0.5),
    }
    if out["fast"] <= out["slow"]:
        raise ValueError(f"{name}: velocity.fast {out['fast']} must be "
                         f"> velocity.slow {out['slow']}")
    if out["slow"] < 1.0 and out["heroes"] > 0 and mode in ("lyrics",
                                                             "voice"):
        raise ValueError(f"{name}: velocity is not allowed in {mode} mode")
    return out


def validate_freeze(cfg, name="<preset>", mode=None):
    """Optional freeze{heroes,beats,min_gap_beats}. None -> None (off,
    legacy). beats (required) is the hold length in beats: 0.5-4 in
    0.5 steps so the freeze start stays on the half-beat grid, or 0 as
    an explicit no-op. heroes defaults to 2 (a freeze is a stronger
    accent than shake/velocity). Mode gate: no active freeze in voice
    mode (dialogue timing is sacred); lyrics is allowed because
    caption/audio timing does not move."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: freeze must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"heroes", "beats", "min_gap_beats"})
    if unknown:
        raise ValueError(f"{name}: freeze unknown keys {unknown}")
    out = {
        "heroes": _hero_count(cfg, name, "freeze", default=2),
        "beats": _hero_number(cfg, "beats", name, "freeze", 0.5, 4,
                              required=True, multiple=0.5, allow=(0.0,)),
        "min_gap_beats": _hero_number(cfg, "min_gap_beats", name,
                                      "freeze", 2, 16, default=4.0,
                                      multiple=0.5),
    }
    if out["beats"] > 0 and out["heroes"] > 0 and mode == "voice":
        raise ValueError(f"{name}: freeze is not allowed in voice mode "
                         "(dialogue timing is sacred)")
    return out


def validate_glitch(cfg, name="<preset>", mode=None):
    """Optional glitch{heroes,beats,rgb_shift,slice,min_gap_beats}.
    None -> None (off, legacy). beats is the glitch window length
    in beats (0.25-1, 0.25 steps, centred on the slot's incoming
    beat), rgb_shift the channel offset in px at 1080-wide reference
    (int 2-16); beats=0 or heroes=0 is an explicit no-op, as is
    rgb_shift=0 with slice=false. slice=true adds horizontal-band
    displacement in the same window (see glitch_filter); with
    rgb_shift=0 it is slice-only and still active. Mode gate: no
    active glitch in lyrics or voice mode (pure-edit only)."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: glitch must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"heroes", "beats", "rgb_shift",
                                 "slice", "min_gap_beats"})
    if unknown:
        raise ValueError(f"{name}: glitch unknown keys {unknown}")
    rgb_shift = _hero_number(cfg, "rgb_shift", name, "glitch", 2, 16,
                             default=8.0, allow=(0.0,))
    if rgb_shift != int(rgb_shift):
        raise ValueError(f"{name}: glitch.rgb_shift must be an int px, "
                         f"got {cfg.get('rgb_shift')!r}")
    slice_ = cfg.get("slice", False)
    if not isinstance(slice_, bool):
        raise ValueError(f"{name}: glitch.slice must be a bool, "
                         f"got {slice_!r}")
    out = {
        "heroes": _hero_count(cfg, name, "glitch"),
        "beats": _hero_number(cfg, "beats", name, "glitch", 0.25, 1,
                              default=0.5, multiple=0.25, allow=(0.0,)),
        "rgb_shift": int(rgb_shift),
        "slice": slice_,
        "min_gap_beats": _hero_number(cfg, "min_gap_beats", name,
                                      "glitch", 2, 16, default=4.0,
                                      multiple=0.5),
    }
    if out["beats"] > 0 and out["heroes"] > 0 \
            and (out["rgb_shift"] > 0 or out["slice"]) \
            and mode in ("lyrics", "voice"):
        raise ValueError(f"{name}: glitch is not allowed in {mode} mode "
                         "(pure-edit only)")
    return out


def validate_flash(cfg, name="<preset>", mode=None):
    """Optional flash{heroes,beats,strength,min_gap_beats}. None ->
    None (off, legacy). beats is the brightness-envelope window
    length in beats (0.25-1, 0.25 steps, centred on the slot's
    incoming beat), strength the peak eq brightness add on the
    beat (0.05-0.6, the CAPCUT-EFFECTS white-flash cap); either
    0, or heroes=0, is an explicit no-op. Mode gates: no active
    flash in voice mode; lyrics caps strength at 0.35."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: flash must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"heroes", "beats", "strength",
                                 "min_gap_beats"})
    if unknown:
        raise ValueError(f"{name}: flash unknown keys {unknown}")
    out = {
        "heroes": _hero_count(cfg, name, "flash"),
        "beats": _hero_number(cfg, "beats", name, "flash", 0.25, 1,
                              default=0.5, multiple=0.25, allow=(0.0,)),
        "strength": _hero_number(cfg, "strength", name, "flash",
                                 0.05, 0.6, default=0.35, allow=(0.0,)),
        "min_gap_beats": _hero_number(cfg, "min_gap_beats", name,
                                      "flash", 2, 16, default=4.0,
                                      multiple=0.5),
    }
    if out["beats"] > 0 and out["strength"] > 0 and out["heroes"] > 0:
        if mode == "voice":
            raise ValueError(f"{name}: flash is not allowed in voice "
                             "mode (dialogue timing is sacred)")
        if mode == "lyrics" and out["strength"] > 0.35:
            raise ValueError(f"{name}: flash.strength {out['strength']} "
                             "exceeds the lyrics-mode cap of 0.35")
    return out


def validate_dark(cfg, name="<preset>", mode=None):
    """Optional dark{heroes,beats,strength,min_gap_beats}. None ->
    None (off, legacy). beats is the dark-envelope window length
    in beats (0.25-1, 0.25 steps, centred on the slot's incoming
    beat), strength the peak darkness fraction on the beat:
    brightness is multiplied by 1-strength there, so strength is
    0-1 (1 = one pure-black beat frame; >0.85 is a taste warning
    at plan time, not an error). beats=0 / strength=0 / heroes=0
    is an explicit no-op. Mode gates mirror flash: no active
    dark in voice mode; lyrics caps strength at 0.35."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: dark must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"heroes", "beats", "strength",
                                 "min_gap_beats"})
    if unknown:
        raise ValueError(f"{name}: dark unknown keys {unknown}")
    out = {
        "heroes": _hero_count(cfg, name, "dark"),
        "beats": _hero_number(cfg, "beats", name, "dark", 0.25, 1,
                              default=0.5, multiple=0.25, allow=(0.0,)),
        "strength": _hero_number(cfg, "strength", name, "dark",
                                 0, 1, default=0.5),
        "min_gap_beats": _hero_number(cfg, "min_gap_beats", name,
                                      "dark", 2, 16, default=4.0,
                                      multiple=0.5),
    }
    if out["beats"] > 0 and out["strength"] > 0 and out["heroes"] > 0:
        if mode == "voice":
            raise ValueError(f"{name}: dark is not allowed in voice "
                             "mode (dialogue timing is sacred)")
        if mode == "lyrics" and out["strength"] > 0.35:
            raise ValueError(f"{name}: dark.strength {out['strength']} "
                             "exceeds the lyrics-mode cap of 0.35")
    return out


SPLIT_CELLS = {"duo-stack": 2, "manga3": 3, "grid4": 4, "tier4": 4}


def validate_layout(cfg, name="<preset>", mode=None):
    """Optional layout{type,gutter,gutter_color} (CAPCUT-SPLIT.md).
    None -> None (off, legacy). type is required; gutter is an even
    int 0-64 px (even so every cell stays even for yuv420p at any
    even canvas size), default 12; gutter_color black (cinematic) or
    white (manga paper), default black. Unknown keys are errors."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: layout must be an object, got {cfg!r}")
    unknown = sorted(set(cfg) - {"type", "gutter", "gutter_color"})
    if unknown:
        raise ValueError(f"{name}: layout unknown keys {unknown}")
    if cfg.get("type") not in SPLIT_CELLS:
        raise ValueError(f"{name}: layout.type must be one of "
                         f"{sorted(SPLIT_CELLS)}, got {cfg.get('type')!r}")
    gutter = cfg.get("gutter", 12)
    if isinstance(gutter, bool) or not isinstance(gutter, int) \
            or not (0 <= gutter <= 64) or gutter % 2:
        raise ValueError(f"{name}: layout.gutter must be an even int "
                         f"0-64, got {gutter!r}")
    color = cfg.get("gutter_color", "black")
    if color not in ("black", "white"):
        raise ValueError(f"{name}: layout.gutter_color must be 'black' "
                         f"or 'white', got {color!r}")
    return {"type": cfg["type"], "gutter": gutter,
            "gutter_color": color}


OVERLAY_TYPES = {"grain", "vignette", "lightleak", "particles",
                 "speedlines", "glow", "confetti", "retro", "vhs",
                 "aura"}
# confetti: 4-colour party palette (pink/gold/cyan/green) and the
# opacity taste cap -- past 0.4 the pieces stop seasoning the
# celebration and start burying the subject (warning, not error).
CONFETTI_PALETTE = ((255, 64, 160), (255, 200, 40),
                    (40, 200, 255), (110, 255, 120))
CONFETTI_OPACITY_CAP = 0.4
# retro: classic sepia matrix (rows R/G/B) interpolated from
# identity by opacity in overlay_filters, so opacity is the one
# strength knob for the whole combined look. Proposed taste cap
# 0.5 -- past it sepia+grain+vignette stack into a wash (warning
# via overlay_warnings, not an error;
# mirrored in taste_check.py OVERLAY_CAPS).
RETRO_SEPIA = ((0.393, 0.769, 0.189), (0.349, 0.686, 0.168),
               (0.272, 0.534, 0.131))
RETRO_OPACITY_CAP = 0.5
# vhs: proposed taste cap 0.5 (warning via overlay_warnings,
# not an error; mirrored in taste_check.py OVERLAY_CAPS).
# Flicker is capped slow+shallow for photosensitivity: a
# 0.7 Hz sine whose eq-brightness amplitude is
# VHS_FLICKER_MAX*opacity, so even opacity=1 peaks at 0.03
# (eq brightness quantises near 0.01 steps, so a smaller cap
# would barely register; 0.03 at 0.7 Hz is still shallow).
# The tracking band travels down at VHS_TRACKING_SPEED canvas
# heights/s (wrapping in at the top), ~9% of the height tall.
VHS_OPACITY_CAP = 0.5
# aura: fixed violet (purple/blue) hue -- schema is {type,
# opacity} only, no colour field, so the hue lives here.
# Proposed taste cap 0.5 (warning via overlay_warnings, not an
# error; mirrored in taste_check.py OVERLAY_CAPS).
AURA_COLOR = (150, 70, 255)
AURA_OPACITY_CAP = 0.5
VHS_FLICKER_HZ = 0.7
VHS_FLICKER_MAX = 0.03
VHS_TRACKING_SPEED = 0.12
# glow-only optional fields (threshold bloom); sigma is px at the
# 1080-wide reference, scaled by W/1080 in overlay_filters like
# glitch rgb_shift, so a preview render blooms the same width.
GLOW_DEFAULTS = {"threshold": 0.72, "knee": 0.08, "sigma": 18.0,
                 "legacy": False}


def vhs_rgb_shift_px(opacity, W):
    """VHS chroma-fringe offset: 3px at the 1080-wide reference
    at opacity=1, scaled by opacity and W/1080 (like glitch
    rgb_shift), min 1px so a preview/low opacity still fringes
    -- the one component opacity cannot scale below 1px."""
    return max(1, round(3 * opacity * W / 1080.0))


def vhs_tracking_band_px(H):
    """Tracking-noise band height: ~9% of canvas height, even
    (yuv420p strip), at least 2px and never taller than the
    canvas (even part), so tiny canvases still crop."""
    return max(2, min(H // 2 * 2 or 2, round(H * 0.045) * 2))


def validate_overlay(cfg, name="<preset>", mode=None):
    """Optional overlay{type,opacity} (whole-canvas film look).
    None -> None (off, legacy). type and opacity are both required;
    opacity is a finite number 0-1 (bool rejected), 0 an explicit
    no-op. Unknown keys/types are errors, never a silent no-op.
    Glow additionally accepts threshold (0-1), knee (0-0.5), sigma
    (0-200) and legacy (bool), normalized with GLOW_DEFAULTS filled
    in; every other type rejects those keys. legacy=true pins the
    original hard-threshold, full-strength screen (knee/opacity
    ignored by the graph, kept in the normalized dict/report).
    Confetti, retro, vhs and aura take only {type,opacity}
    like the other non-glow types (aura's violet hue is fixed
    in the engine, AURA_COLOR -- no colour field); opacity
    past CONFETTI_OPACITY_CAP / RETRO_OPACITY_CAP /
    VHS_OPACITY_CAP / AURA_OPACITY_CAP is a taste warning
    (overlay_warnings), never a validation error. No mode gate:
    the overlay sits under the text layer, so lyrics and voice
    captions/dialogue timing are untouched."""
    if cfg is None:
        return None
    if not isinstance(cfg, dict):
        raise ValueError(f"{name}: overlay must be an object, got {cfg!r}")
    if cfg.get("type") not in OVERLAY_TYPES:
        raise ValueError(f"{name}: overlay.type must be one of "
                         f"{sorted(OVERLAY_TYPES)}, "
                         f"got {cfg.get('type')!r}")
    allowed = {"type", "opacity"}
    if cfg["type"] == "glow":
        allowed |= set(GLOW_DEFAULTS)
    unknown = sorted(set(cfg) - allowed)
    if unknown:
        raise ValueError(f"{name}: overlay unknown keys {unknown}")
    out = {"type": cfg["type"],
           "opacity": _hero_number(cfg, "opacity", name, "overlay",
                                   0, 1, required=True)}
    if cfg["type"] == "glow":
        legacy = cfg.get("legacy", GLOW_DEFAULTS["legacy"])
        if not isinstance(legacy, bool):
            raise ValueError(f"{name}: overlay.legacy must be a bool, "
                             f"got {legacy!r}")
        out.update(
            threshold=_hero_number(
                cfg, "threshold", name, "overlay", 0, 1,
                default=GLOW_DEFAULTS["threshold"]),
            knee=_hero_number(cfg, "knee", name, "overlay", 0, 0.5,
                              default=GLOW_DEFAULTS["knee"]),
            sigma=_hero_number(cfg, "sigma", name, "overlay", 0, 200,
                               default=GLOW_DEFAULTS["sigma"]),
            legacy=legacy)
    return out


def overlay_warnings(overlay):
    """Taste warnings for a (raw or normalized) overlay, [] when
    absent/invalid/at-cap. Engine-side caps: confetti opacity >
    CONFETTI_OPACITY_CAP (0.4) warns that the pieces will bury
    the subject, retro opacity > RETRO_OPACITY_CAP (0.5, proposed
    cap) warns that the stacked sepia/grain/vignette will wash
    out colour, vhs opacity > VHS_OPACITY_CAP (0.5, proposed
    cap) warns that scanlines + tracking noise will bury the
    picture, and aura opacity > AURA_OPACITY_CAP (0.5, proposed
    cap) warns that the violet wash will recolour the whole
    frame -- warnings, not errors, so the render still
    happens exactly as authored. Other types return [] (their
    caps live only in taste_check.py OVERLAY_CAPS, which also
    mirrors the confetti/retro/vhs/aura caps above); callers
    surface a non-empty list in the report/dry-run
    JSON, so legacy and at-cap reports gain no new key."""
    try:
        overlay = validate_overlay(overlay)
    except ValueError:
        return []
    if overlay is None:
        return []
    if overlay["type"] == "confetti" \
            and overlay["opacity"] > CONFETTI_OPACITY_CAP:
        return [f"overlay confetti@{overlay['opacity']:g} exceeds "
                f"taste cap {CONFETTI_OPACITY_CAP:g} -- falling pieces "
                "will bury the subject/face; 0.25-0.4 seasons a "
                "celebration"]
    if overlay["type"] == "retro" \
            and overlay["opacity"] > RETRO_OPACITY_CAP:
        return [f"overlay retro@{overlay['opacity']:g} exceeds "
                f"taste cap {RETRO_OPACITY_CAP:g} -- stacked "
                "sepia/grain/vignette will wash out colour and "
                "bury the subject; 0.25-0.5 seasons a film look"]
    if overlay["type"] == "vhs" \
            and overlay["opacity"] > VHS_OPACITY_CAP:
        return [f"overlay vhs@{overlay['opacity']:g} exceeds "
                f"taste cap {VHS_OPACITY_CAP:g} -- scanlines + "
                "tracking noise will bury the subject; "
                "0.25-0.5 seasons a tape look"]
    if overlay["type"] == "aura" \
            and overlay["opacity"] > AURA_OPACITY_CAP:
        return [f"overlay aura@{overlay['opacity']:g} exceeds "
                f"taste cap {AURA_OPACITY_CAP:g} -- the violet "
                "wash will recolour the whole frame and bury "
                "the subject; 0.2-0.5 seasons the edges/bottom"]
    return []


def _partition(total, n, gutter):
    """Split `total` px into n even cells separated by `gutter`:
    [(offset, size), ...] tiling total exactly (remainder 2px steps
    go to the earliest cells)."""
    avail = total - (n - 1) * gutter
    if avail < 2 * n:
        raise ValueError(f"canvas {total}px too small for {n} cells "
                         f"with gutter {gutter}")
    base = (avail // n) // 2 * 2
    extra = (avail - base * n) // 2     # cells that get +2px
    out, pos = [], 0
    for i in range(n):
        size = base + (2 if i < extra else 0)
        out.append((pos, size))
        pos += size + gutter
    return out


def split_cells(layout, W, H):
    """Cell geometry for a normalized layout on a WxH canvas, in clip
    assignment order: [{id,x,y,w,h,reveal_index}]. Reveal order is
    CAPCUT-SPLIT.md §7 (duo top->bottom; manga3 bottom-left ->
    bottom-right -> hero last; grid4 Z-order; tier4 bottom row ->
    S last), one cell per beat from t=0. All dims even; cells +
    gutters tile the canvas."""
    if not isinstance(W, int) or not isinstance(H, int) \
            or W <= 0 or H <= 0 or W % 2 or H % 2:
        raise ValueError(f"split canvas must be even WxH, got {W}x{H}")
    g = layout["gutter"]
    kind = layout["type"]
    if kind == "duo-stack":
        (y0, h0), (y1, h1) = _partition(H, 2, g)
        cells = [("top", 0, y0, W, h0, 0), ("bottom", 0, y1, W, h1, 1)]
    elif kind == "manga3":
        (y0, h0), (y1, h1) = _partition(H, 2, g)
        (x0, w0), (x1, w1) = _partition(W, 2, g)
        cells = [("hero", 0, y0, W, h0, 2),
                 ("bottom-left", x0, y1, w0, h1, 0),
                 ("bottom-right", x1, y1, w1, h1, 1)]
    elif kind == "grid4":
        (y0, h0), (y1, h1) = _partition(H, 2, g)
        (x0, w0), (x1, w1) = _partition(W, 2, g)
        cells = [("top-left", x0, y0, w0, h0, 0),
                 ("top-right", x1, y0, w1, h0, 1),
                 ("bottom-left", x0, y1, w0, h1, 2),
                 ("bottom-right", x1, y1, w1, h1, 3)]
    elif kind == "tier4":
        # simple tier rows: one full-width clip per S/A/B/C row, in
        # that assignment order (first clip = S tier, like manga3's
        # hero); reveal rises C -> B -> A -> S last (§7 countdown).
        # No header/label column/tiles yet -- title/lines overlay.
        rows = _partition(H, 4, g)
        cells = [(f"tier-{tier}", 0, y, W, h, 3 - i)
                 for i, (tier, (y, h)) in enumerate(
                     zip("sabc", rows))]
    else:
        raise ValueError(f"unknown split layout {kind!r}")
    return [{"id": cid, "x": x, "y": y, "w": w, "h": h,
             "reveal_index": r} for cid, x, y, w, h, r in cells]


def split_stack_filters(cells, period, gutter_color="black"):
    """Filter list stacking [c0]..[cN-1] (already normalized to their
    cells) via xstack, then black cover boxes over each cell until
    its reveal beat (reveal_index * period). Returns (filters, cur)
    with cur='split'. The frame at t=reveal_t is uncovered."""
    layout = "|".join(f"{c['x']}_{c['y']}" for c in cells)
    ins = "".join(f"[c{i}]" for i in range(len(cells)))
    filters = [f"{ins}xstack=inputs={len(cells)}:layout={layout}"
               f":fill={gutter_color}:shortest=1[split0]"]
    cur, n = "split0", 0
    for c in cells:
        reveal_t = c["reveal_index"] * period
        if reveal_t <= 0:
            continue
        filters.append(
            f"[{cur}]drawbox=x={c['x']}:y={c['y']}:w={c['w']}:h={c['h']}"
            f":color=black:t=fill:enable='lt(t,{reveal_t:.3f})'"
            f"[split{n + 1}]")
        cur, n = f"split{n + 1}", n + 1
    if cur != "split":
        filters.append(f"[{cur}]null[split]")
    return filters, "split"


def parse_freeze_slots(text):
    """CLI form: '2,5' -> [2, 5] (sorted). Empty entries, duplicates,
    negatives and non-integers are errors, never silently dropped."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("--freeze-slots: expected a comma-separated "
                         "list of slot indices, e.g. '2,5'")
    out = []
    for part in text.split(","):
        part = part.strip()
        try:
            v = int(part)
        except ValueError:
            raise ValueError(f"--freeze-slots: not a slot index: "
                             f"{part!r} in {text!r}")
        if str(v) != part.lstrip("+") or v < 0:
            raise ValueError(f"--freeze-slots: slot indices must be "
                             f"non-negative integers, got {part!r}")
        out.append(v)
    if len(set(out)) != len(out):
        raise ValueError(f"--freeze-slots: duplicate slots in {text!r}")
    return sorted(out)


def shake_gate_s(amp, decay):
    """Seconds until the decaying shake falls below 1px (capped 0.50):
    D = min(0.50, ln(amp)/decay). amp is at 1080-wide reference."""
    if amp <= 1:
        return 0.0
    return min(0.50, math.log(amp) / decay)


def _fmt(x):
    """Compact number for ffmpeg expressions (0.367500 -> 0.3675)."""
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def velocity_plan(length, centre, slow, floor, fast,
                  floor_s=None, brake_s=None):
    """Piecewise velocity curve for one segment (CAPCUT-SHAKE-VELOCITY
    §2): output-first construction. `length`/`centre` are segment-local
    output seconds (centre = slow-floor centre, on a beat); floor is a
    fraction of `length` unless floor_s (seconds) is given; each brake
    is 18.75% of length capped 0.30s unless brake_s is given. Speeds:
    fast -> sqrt(fast*slow) -> slow -> sqrt(fast*slow) -> fast.
    Returns {segments, source_needed_s, brake_speed, floor_s, brake_s,
    expr} where expr is the setpts filter mapping input T (seconds) to
    output time; source_needed_s is the input window that fills exactly
    `length` of output."""
    for label, v in (("length", length), ("centre", centre),
                     ("slow", slow), ("floor", floor), ("fast", fast)):
        if isinstance(v, bool) or not isinstance(v, (int, float)) \
                or not math.isfinite(v):
            raise ValueError(f"velocity {label} must be a number, got {v!r}")
    if length <= 0 or not (0 < centre < length):
        raise ValueError(f"velocity centre {centre} must lie inside "
                         f"segment length {length}")
    if not (0 < slow < fast):
        raise ValueError(f"velocity needs 0 < slow < fast, got "
                         f"slow={slow} fast={fast}")
    floor_w = floor * length if floor_s is None else float(floor_s)
    brake_w = min(0.1875 * length, 0.30) if brake_s is None \
        else float(brake_s)
    if floor_w <= 0 or brake_w <= 0:
        raise ValueError("velocity floor/brake width must be > 0")
    brake_v = math.sqrt(fast * slow)
    bounds = [0.0, centre - floor_w / 2 - brake_w, centre - floor_w / 2,
              centre + floor_w / 2, centre + floor_w / 2 + brake_w,
              float(length)]
    if bounds[1] <= 0 or bounds[4] >= length:
        raise ValueError(
            f"velocity floor+brakes ({floor_w + 2 * brake_w:.3f}s) leave "
            f"no rush wing in segment length {length:.3f}s centred at "
            f"{centre:.3f}s")
    speeds = [fast, brake_v, slow, brake_v, fast]
    segments, in_acc = [], 0.0
    for i, speed in enumerate(speeds):
        out_dur = bounds[i + 1] - bounds[i]
        segments.append({"out_start_s": bounds[i],
                         "out_end_s": bounds[i + 1], "speed": speed,
                         "in_start_s": in_acc,
                         "in_end_s": in_acc + out_dur * speed})
        in_acc += out_dur * speed
    # piecewise-linear input->output map, nested if() like the doc §2.2
    expr = (f"{_fmt(bounds[4])}+(T-{_fmt(segments[4]['in_start_s'])})"
            f"/{_fmt(fast)}")
    for i in (3, 2, 1, 0):
        seg = segments[i]
        piece = (f"T/{_fmt(speeds[i])}" if i == 0 else
                 f"{_fmt(bounds[i])}+(T-{_fmt(seg['in_start_s'])})"
                 f"/{_fmt(speeds[i])}")
        expr = f"if(lt(T,{_fmt(seg['in_end_s'])}),{piece},{expr})"
    return {"segments": segments, "source_needed_s": in_acc,
            "brake_speed": brake_v, "floor_s": floor_w,
            "brake_s": brake_w, "expr": f"setpts='({expr})/TB'"}


def velocity_setpts(length, centre, slow, floor, fast):
    """-> (setpts expression, source_needed_s); see velocity_plan()."""
    p = velocity_plan(length, centre, slow, floor, fast)
    return p["expr"], p["source_needed_s"]


def plan_heroes(cfg, plan, period, transition_s, freeze_slots=None):
    """Deterministic shake/velocity/freeze/glitch/flash/dark hero
    selection over plan_slots() output. Eligible slots ranked by
    slot_beats descending, slots after a >=2-beat hold preferred,
    then slot index; greedy with the preset
    min gap between hero beats (shake) / floor centres (velocity).
    Shake must fit its slot (t0 + gate <= slot duration, t0 =
    transition/2 for incoming slots, 0 for the hook); velocity needs an
    internal beat for the floor centre and a >=0.6s slot. A slot that
    is both keeps one hero (hero_priority, default velocity) when the
    shake decay would reach the velocity brake. Entries carry report
    fields plus _-prefixed internals (stripped before reporting)."""
    shake = validate_shake(cfg.get("shake"), cfg.get("name", "<preset>"),
                           cfg.get("mode"))
    velocity = validate_velocity(cfg.get("velocity"),
                                 cfg.get("name", "<preset>"),
                                 cfg.get("mode"))
    freeze = validate_freeze(cfg.get("freeze"),
                             cfg.get("name", "<preset>"), cfg.get("mode"))
    glitch = validate_glitch(cfg.get("glitch"),
                             cfg.get("name", "<preset>"), cfg.get("mode"))
    flash = validate_flash(cfg.get("flash"),
                           cfg.get("name", "<preset>"), cfg.get("mode"))
    dark = validate_dark(cfg.get("dark"),
                         cfg.get("name", "<preset>"), cfg.get("mode"))
    if freeze_slots is not None and freeze is None:
        # CLI-named slots without a preset freeze field: default hold
        freeze = validate_freeze({"heroes": max(1, len(freeze_slots)),
                                  "beats": 1.0},
                                 cfg.get("name", "<preset>"),
                                 cfg.get("mode"))
    priority = cfg.get("hero_priority", "velocity")
    if priority not in ("velocity", "shake"):
        raise ValueError(f"{cfg.get('name', '<preset>')}: hero_priority "
                         f"must be 'velocity' or 'shake', got {priority!r}")
    slot_beats, slot_durs = plan["slot_beats"], plan["slot_durs_s"]
    n = len(slot_beats)
    starts_beats, acc = [], 0.0
    for b in slot_beats:
        starts_beats.append(acc)
        acc += b
    warnings, demoted = [], []
    if shake and shake["heroes"] > 3:
        warnings.append(f"shake heroes {shake['heroes']} exceeds the "
                        "taste cap of 3 per reel")
    if velocity and velocity["heroes"] > 3:
        warnings.append(f"velocity heroes {velocity['heroes']} exceeds "
                        "the taste cap of 3 per reel")
    if freeze and freeze["heroes"] > 3:
        warnings.append(f"freeze heroes {freeze['heroes']} exceeds the "
                        "taste cap of 3 per reel")
    if freeze and freeze["beats"] * period > 1.0 \
            and freeze["heroes"] > 0:
        warnings.append(f"freeze hold {freeze['beats'] * period:.2f}s "
                        "> 1s: static span (taste freeze gate)")
    if glitch and glitch["heroes"] > 3:
        warnings.append(f"glitch heroes {glitch['heroes']} exceeds the "
                        "taste cap of 3 per reel")
    if glitch and glitch["rgb_shift"] > 10 and glitch["heroes"] > 0:
        warnings.append(f"glitch rgb_shift {glitch['rgb_shift']}px "
                        "> 10px cap (CAPCUT-EFFECTS): face-shredding "
                        "risk")
    if glitch and glitch["beats"] * period > 0.3 \
            and glitch["heroes"] > 0 \
            and (glitch["rgb_shift"] > 0 or glitch["slice"]):
        warnings.append(f"glitch window {glitch['beats'] * period:.2f}s "
                        "> 0.3s per hit (CAPCUT-EFFECTS cap)")
    if flash and flash["heroes"] > 3:
        warnings.append(f"flash heroes {flash['heroes']} exceeds the "
                        "taste cap of 3 per reel")
    if flash and flash["strength"] > 0.5 and flash["heroes"] > 0:
        warnings.append(f"flash strength {flash['strength']} > 0.5: "
                        "near the 0.6 white-flash cap "
                        "(CAPCUT-EFFECTS), clipped-face risk")
    if flash and flash["beats"] * period > 0.3 \
            and flash["heroes"] > 0 and flash["strength"] > 0:
        warnings.append(f"flash window {flash['beats'] * period:.2f}s "
                        "> 0.3s per hit: flash spam risk")
    if dark and dark["heroes"] > 3:
        warnings.append(f"dark heroes {dark['heroes']} exceeds the "
                        "taste cap of 3 per reel")
    if dark and dark["strength"] > 0.85 and dark["heroes"] > 0:
        warnings.append(f"dark strength {dark['strength']} > 0.85 "
                        "taste cap: near-black blink, face lost")
    if dark and dark["beats"] * period > 0.3 \
            and dark["heroes"] > 0 and dark["strength"] > 0:
        warnings.append(f"dark window {dark['beats'] * period:.2f}s "
                        "> 0.3s per hit: dip spam risk")
    if velocity and velocity["slow"] < 0.35 and velocity["heroes"] > 0:
        warnings.append(f"velocity slow {velocity['slow']} < 0.35: "
                        "judder on a 30fps source (needs 60fps source "
                        "or approved interpolation)")

    def rank_key(i):
        after_hold = i > 0 and slot_beats[i - 1] >= 2
        return (-slot_beats[i], 0 if after_hold else 1, i)

    def select(candidates, heroes, min_gap, pos_key):
        chosen, positions = [], []
        for entry in sorted(candidates, key=lambda e: rank_key(e["slot"])):
            if len(chosen) >= heroes:
                break
            pos = pos_key(entry)
            if all(abs(pos - p) >= min_gap - 1e-9 for p in positions):
                chosen.append(entry)
                positions.append(pos)
        return sorted(chosen, key=lambda e: e["slot"])

    def offset_ms(t):
        return round((t - round(t / period) * period) * 1000, 1)

    shake_slots = []
    if shake and shake["amp"] > 0 and shake["heroes"] > 0:
        gate = shake_gate_s(shake["amp"], shake["decay"])
        cands = []
        for i in range(n):
            t0 = 0.0 if i == 0 else transition_s / 2
            if slot_durs[i] < gate + t0 - 1e-9:
                continue            # decay would bleed into next join
            beat_t = starts_beats[i] * period
            cands.append({"slot": i, "beat_t": round(beat_t, 3),
                          "peak_offset_ms": offset_ms(beat_t),
                          "amp": shake["amp"], "decay": shake["decay"],
                          "freq": shake["freq"],
                          "angle_deg": shake["angle_deg"],
                          "gate_s": round(gate, 3),
                          "_t0": t0, "_beat_pos": starts_beats[i]})
        shake_slots = select(cands, shake["heroes"],
                             shake["min_gap_beats"],
                             lambda e: e["_beat_pos"])

    velocity_slots = []
    if velocity and velocity["slow"] < 1.0 and velocity["heroes"] > 0:
        cands = []
        for i in range(n):
            if slot_beats[i] < velocity["min_slot_beats"] \
                    or slot_durs[i] < 0.6:
                continue
            internal = [b for b in range(1, math.ceil(slot_beats[i]))
                        if b < slot_beats[i]]
            if not internal:
                continue            # no internal beat for the floor
            centre_beats = min(internal,
                               key=lambda b: (abs(b - slot_beats[i] / 2), b))
            pre = transition_s / 2 if i > 0 else 0.0
            post = transition_s / 2 if i < n - 1 else 0.0
            seg_len = slot_durs[i] + pre + post
            centre_local = pre + centre_beats * period
            floor_s = velocity["floor"] * slot_durs[i]
            brake_s = min(0.1875 * slot_durs[i], 0.30)
            try:
                vp = velocity_plan(seg_len, centre_local,
                                   velocity["slow"], velocity["floor"],
                                   velocity["fast"], floor_s=floor_s,
                                   brake_s=brake_s)
            except ValueError:
                continue            # no rush wing: not a velocity slot
            centre_t = (starts_beats[i] + centre_beats) * period
            cands.append({"slot": i, "centre_t": round(centre_t, 3),
                          "centre_offset_ms": offset_ms(centre_t),
                          "slow": velocity["slow"],
                          "floor": velocity["floor"],
                          "fast": velocity["fast"],
                          "floor_s": round(floor_s, 3),
                          "brake_s": round(brake_s, 3),
                          "brake_speed": round(vp["brake_speed"], 3),
                          "segment_s": round(seg_len, 3),
                          "source_needed_s":
                              round(vp["source_needed_s"], 3),
                          "_expr": vp["expr"],
                          "_source_needed_s": vp["source_needed_s"],
                          "_centre_local_s": centre_local,
                          "_brake_start_local_s":
                              centre_local - floor_s / 2 - brake_s,
                          "_centre_pos": starts_beats[i] + centre_beats})
        velocity_slots = select(cands, velocity["heroes"],
                                velocity["min_gap_beats"],
                                lambda e: e["_centre_pos"])

    # never shake the slow floor: overlap -> hero_priority winner only
    vel_by_slot = {e["slot"]: e for e in velocity_slots}
    kept_shake = []
    for e in shake_slots:
        v = vel_by_slot.get(e["slot"])
        if v is not None and e["_t0"] + e["gate_s"] \
                > v["_brake_start_local_s"] + 1e-9:
            if priority == "velocity":
                demoted.append({"slot": e["slot"], "kind": "shake",
                                "reason": "shake decay reaches the "
                                          "velocity brake; "
                                          "hero_priority=velocity"})
                continue
            velocity_slots.remove(v)
            del vel_by_slot[e["slot"]]
            demoted.append({"slot": e["slot"], "kind": "velocity",
                            "reason": "shake decay reaches the "
                                      "velocity brake; "
                                      "hero_priority=shake"})
        kept_shake.append(e)

    # freeze heroes: hold the final `beats` beats of the slot. Never
    # shares a slot with velocity, nor with a shake whose decay would
    # reach the freeze start; selection skips to the next best slot,
    # CLI-named slots error instead (author intent, never silent).
    freeze_entries = []
    if freeze and freeze["beats"] > 0 and \
            (freeze["heroes"] > 0 or freeze_slots):
        shake_by_slot = {e["slot"]: e for e in kept_shake}

        def freeze_entry(i, explicit):
            # entry for slot i, or a reason string if ineligible
            if not (0 <= i < n):
                return f"slot {i} out of range (reel has {n} slots)"
            moving_beats = slot_beats[i] - freeze["beats"]
            if moving_beats < 1 - 1e-9:
                return (f"slot {i} is {slot_beats[i]:g} beats; a "
                        f"{freeze['beats']:g}-beat freeze needs at "
                        "least 1 beat of motion before the hold")
            if i in vel_by_slot:
                return (f"slot {i} is a velocity hero; freeze and "
                        "velocity never share a slot")
            pre = transition_s / 2 if i > 0 else 0.0
            post = transition_s / 2 if i < n - 1 else 0.0
            freeze_s = freeze["beats"] * period
            moving_s = pre + moving_beats * period   # source supplied
            hold_s = freeze_s + post     # incl. outgoing xfade overlap
            shake_e = shake_by_slot.get(i)
            if shake_e is not None and shake_e["_t0"] + \
                    shake_e["gate_s"] > moving_s + 1e-9:
                return (f"slot {i} shake decay reaches the freeze "
                        "start; freeze and shake must not overlap")
            start_t = (starts_beats[i] + moving_beats) * period
            return {"slot": i, "freeze_start_t": round(start_t, 3),
                    "freeze_start_offset_ms": offset_ms(start_t),
                    "freeze_beats": freeze["beats"],
                    "freeze_s": round(freeze_s, 3),
                    "hold_s": round(hold_s, 3),
                    "moving_beats": moving_beats,
                    "slot_beats": slot_beats[i],
                    "segment_s": round(slot_durs[i] + pre + post, 3),
                    "source_needed_s": round(moving_s, 3),
                    "explicit": explicit,
                    "_moving_s": moving_s, "_hold_s": hold_s,
                    "_freeze_start_pos": starts_beats[i] + moving_beats}

        if freeze_slots is not None:
            for i in freeze_slots:
                entry = freeze_entry(i, explicit=True)
                if isinstance(entry, str):
                    raise ValueError(f"freeze {entry} "
                                     "(--freeze-slots)")
                freeze_entries.append(entry)
        else:
            cands = [e for e in (freeze_entry(i, explicit=False)
                                 for i in range(n))
                     if not isinstance(e, str)]
            freeze_entries = select(cands, freeze["heroes"],
                                    freeze["min_gap_beats"],
                                    lambda e: e["_freeze_start_pos"])
            if len(freeze_entries) < freeze["heroes"]:
                warnings.append(
                    f"freeze heroes requested {freeze['heroes']}, only "
                    f"{len(freeze_entries)} eligible slot(s) (needs "
                    f">= {freeze['beats'] + 1:g} beats, no velocity/"
                    "shake overlap, min gap "
                    f"{freeze['min_gap_beats']:g} beats)")
    elif freeze_slots:
        raise ValueError("freeze beats=0 disables freeze; it cannot "
                         "be combined with --freeze-slots")

    # glitch heroes: rgbashift (+ optional band slice) window centred
    # on the slot's incoming beat. Forward half-window must fit the
    # slot (no bleed into the
    # next join) and must not reach a freeze hold on the same slot;
    # shake/velocity may share (gate is output time). Slot 0 clamps
    # at t=0. Stills are eligible (demote_still_heroes skips glitch).
    glitch_entries = []
    if glitch and glitch["beats"] > 0 and glitch["heroes"] > 0 \
            and (glitch["rgb_shift"] > 0 or glitch["slice"]):
        freeze_by_slot = {e["slot"]: e for e in freeze_entries}
        dur_s = glitch["beats"] * period
        cands = []
        for i in range(n):
            if dur_s / 2 > slot_durs[i] + 1e-9:
                continue            # half-window would cross next join
            pre = transition_s / 2 if i > 0 else 0.0
            start_local = max(0.0, pre - dur_s / 2)
            end_local = pre + dur_s / 2
            fr = freeze_by_slot.get(i)
            if fr is not None and end_local > fr["_moving_s"] + 1e-9:
                continue            # window would reach the freeze hold
            beat_t = starts_beats[i] * period
            win_start = max(0.0, beat_t - dur_s / 2)
            win_end = beat_t + dur_s / 2
            cands.append({"slot": i, "beat_t": round(beat_t, 3),
                          "centre_offset_ms": offset_ms(beat_t),
                          "beats": glitch["beats"],
                          "duration_s": round(dur_s, 3),
                          "gated_s": round(win_end - win_start, 3),
                          "window_start_t": round(win_start, 3),
                          "window_end_t": round(win_end, 3),
                          "rgb_shift": glitch["rgb_shift"],
                          "slice": glitch["slice"],
                          "slot_beats": slot_beats[i],
                          "_t0": pre,
                          "_window_start_local_s": start_local,
                          "_window_end_local_s": end_local,
                          "_beat_pos": starts_beats[i]})
        glitch_entries = select(cands, glitch["heroes"],
                                glitch["min_gap_beats"],
                                lambda e: e["_beat_pos"])
        if len(glitch_entries) < glitch["heroes"]:
            warnings.append(
                f"glitch heroes requested {glitch['heroes']}, only "
                f"{len(glitch_entries)} eligible slot(s) (forward "
                f"half-window {dur_s / 2:.3f}s must fit the slot, no "
                f"freeze-hold overlap, min gap "
                f"{glitch['min_gap_beats']:g} beats)")

    # flash heroes: brightness-envelope window centred on the slot's
    # incoming beat, peak on the beat. Same fit/freeze rules as
    # glitch; shake/velocity/glitch may share (envelope is output
    # time). Slot 0 clamps at t=0 (peak on the opening frame).
    # Stills are eligible (demote_still_heroes skips flash).
    flash_entries = []
    if flash and flash["beats"] > 0 and flash["strength"] > 0 \
            and flash["heroes"] > 0:
        freeze_by_slot = {e["slot"]: e for e in freeze_entries}
        dur_s = flash["beats"] * period
        cands = []
        for i in range(n):
            if dur_s / 2 > slot_durs[i] + 1e-9:
                continue            # half-window would cross next join
            pre = transition_s / 2 if i > 0 else 0.0
            start_local = max(0.0, pre - dur_s / 2)
            end_local = pre + dur_s / 2
            fr = freeze_by_slot.get(i)
            if fr is not None and end_local > fr["_moving_s"] + 1e-9:
                continue            # window would reach the freeze hold
            beat_t = starts_beats[i] * period
            win_start = max(0.0, beat_t - dur_s / 2)
            win_end = beat_t + dur_s / 2
            cands.append({"slot": i, "beat_t": round(beat_t, 3),
                          "centre_offset_ms": offset_ms(beat_t),
                          "beats": flash["beats"],
                          "duration_s": round(dur_s, 3),
                          "gated_s": round(win_end - win_start, 3),
                          "window_start_t": round(win_start, 3),
                          "window_end_t": round(win_end, 3),
                          "strength": flash["strength"],
                          "slot_beats": slot_beats[i],
                          "_t0": pre,
                          "_centre_local_s": pre,
                          "_window_start_local_s": start_local,
                          "_window_end_local_s": end_local,
                          "_duration_s": dur_s,
                          "_beat_pos": starts_beats[i]})
        flash_entries = select(cands, flash["heroes"],
                               flash["min_gap_beats"],
                               lambda e: e["_beat_pos"])
        if len(flash_entries) < flash["heroes"]:
            warnings.append(
                f"flash heroes requested {flash['heroes']}, only "
                f"{len(flash_entries)} eligible slot(s) (forward "
                f"half-window {dur_s / 2:.3f}s must fit the slot, no "
                f"freeze-hold overlap, min gap "
                f"{flash['min_gap_beats']:g} beats)")

    # dark heroes: brightness-multiplier dip window centred on the
    # slot's incoming beat, peak darkness on the beat. Same
    # fit/freeze rules as flash; shake/velocity/glitch may share
    # (envelope is output time), and flash may share too: the two
    # compose multiplicatively, flash first, dark multiplying the
    # flashed frame (segment_filter order) -- shared slots are
    # warned, never silently cancelled. Slot 0 clamps at t=0
    # (peak on the opening frame). Stills are eligible
    # (demote_still_heroes skips dark).
    dark_entries = []
    if dark and dark["beats"] > 0 and dark["strength"] > 0 \
            and dark["heroes"] > 0:
        freeze_by_slot = {e["slot"]: e for e in freeze_entries}
        dur_s = dark["beats"] * period
        cands = []
        for i in range(n):
            if dur_s / 2 > slot_durs[i] + 1e-9:
                continue            # half-window would cross next join
            pre = transition_s / 2 if i > 0 else 0.0
            start_local = max(0.0, pre - dur_s / 2)
            end_local = pre + dur_s / 2
            fr = freeze_by_slot.get(i)
            if fr is not None and end_local > fr["_moving_s"] + 1e-9:
                continue            # window would reach the freeze hold
            beat_t = starts_beats[i] * period
            win_start = max(0.0, beat_t - dur_s / 2)
            win_end = beat_t + dur_s / 2
            cands.append({"slot": i, "beat_t": round(beat_t, 3),
                          "centre_offset_ms": offset_ms(beat_t),
                          "beats": dark["beats"],
                          "duration_s": round(dur_s, 3),
                          "gated_s": round(win_end - win_start, 3),
                          "window_start_t": round(win_start, 3),
                          "window_end_t": round(win_end, 3),
                          "strength": dark["strength"],
                          "slot_beats": slot_beats[i],
                          "_t0": pre,
                          "_centre_local_s": pre,
                          "_window_start_local_s": start_local,
                          "_window_end_local_s": end_local,
                          "_duration_s": dur_s,
                          "_beat_pos": starts_beats[i]})
        dark_entries = select(cands, dark["heroes"],
                              dark["min_gap_beats"],
                              lambda e: e["_beat_pos"])
        if len(dark_entries) < dark["heroes"]:
            warnings.append(
                f"dark heroes requested {dark['heroes']}, only "
                f"{len(dark_entries)} eligible slot(s) (forward "
                f"half-window {dur_s / 2:.3f}s must fit the slot, no "
                f"freeze-hold overlap, min gap "
                f"{dark['min_gap_beats']:g} beats)")
        flash_slot_set = {e["slot"] for e in flash_entries}
        for e in dark_entries:
            if e["slot"] in flash_slot_set:
                warnings.append(
                    f"slot {e['slot']}: flash+dark share the slot; "
                    "dark multiplies the flashed frame "
                    "(separate slots give cleaner hits)")
    return {"shake_slots": kept_shake, "velocity_slots": velocity_slots,
            "freeze_slots": freeze_entries,
            "glitch_slots": glitch_entries,
            "flash_slots": flash_entries,
            "dark_slots": dark_entries,
            "warnings": warnings, "demoted": demoted}


def demote_still_heroes(hero_plan, chosen):
    """Still-photo slots are never shake/velocity/freeze heroes (no
    motion to retime, the zoompan is the still's motion): demote +
    report, never silent. Glitch/flash/dark heroes are exempt: an
    RGB channel split / brightness envelope needs no motion, so a
    still keeps its glitch/flash/dark.
    A CLI-named (--freeze-slots) freeze on a still is an error: the
    author named that slot, so it must not silently lose its accent."""
    for kind in ("shake_slots", "velocity_slots", "freeze_slots"):
        kept = []
        for e in hero_plan.get(kind, []):
            if chosen[e["slot"]].get("still"):
                if e.get("explicit"):
                    raise ValueError(
                        f"freeze slot {e['slot']} is a still-photo "
                        "slot (--freeze-slots); stills cannot freeze")
                hero_plan["demoted"].append(
                    {"slot": e["slot"],
                     "kind": kind.replace("_slots", ""),
                     "reason": "still-photo slot"})
                hero_plan["warnings"].append(
                    f"slot {e['slot']}: {kind.replace('_slots', '')} "
                    "hero demoted (still-photo slot)")
            else:
                kept.append(e)
        hero_plan[kind] = kept
    return hero_plan


def adjust_velocity_starts(hero_plan, chosen, probe_fn=None):
    """Centre each velocity hero's source window on the picked window's
    centre (no peak metadata: the action peak is assumed at the picked
    segment's centre, §2.2 step 5), so start shifts by
    -(source_needed - segment)/2, clamped inside the clip. Aborts
    (ValueError naming the slot) if the clip cannot supply
    source_needed at all -- never a silent wrong speed. Records
    start_s / source_available_s on the hero entry; a clamp that moves
    the peak off centre is warned, not hidden."""
    probe_fn = probe_fn or probe
    for e in hero_plan["velocity_slots"]:
        slot = e["slot"]
        info = probe_fn(chosen[slot]["path"])
        need = e["_source_needed_s"]
        if not info or info["duration"] < need:
            got = f"{info['duration']:.2f}s" if info else "unreadable"
            raise ValueError(
                f"velocity slot {slot}: clip {chosen[slot]['path']} is "
                f"{got}, source_needed is {need:.2f}s")
        avail = info["duration"]
        desired = chosen[slot]["start"] - (need - e["segment_s"]) / 2
        start = min(max(desired, 0.0), avail - need)
        if abs(start - desired) > 0.001:
            hero_plan["warnings"].append(
                f"velocity slot {slot}: source window clamped to "
                f"start {start:.2f}s (peak off centre by "
                f"{abs(start - desired) * 1000:.0f}ms of source time)")
        chosen[slot]["start"] = round(start, 3)
        e["start_s"] = round(start, 3)
        e["source_available_s"] = round(avail, 3)
    return hero_plan


def encode_mode(master):
    """Report value for the encode tail: 'master' or 'default'."""
    return "master" if master else "default"


def resolve_encode_preset(master=False, preset=None):
    """x264 preset for the encode tail. Default: --preset if given,
    else ultrafast (legacy). Master pins medium; an explicit
    --preset other than medium with --master is an error, never
    silently ignored or silently overriding the master spec."""
    if master:
        if preset is not None and preset != "medium":
            raise ValueError(f"--master pins x264 preset medium; "
                             f"--preset {preset} conflicts "
                             "(drop one)")
        return "medium"
    return preset if preset is not None else "ultrafast"


def encode_args(total, out, master=False, preset=None):
    """Encode tail of the ffmpeg command (after -map [vout]/audio).

    Default (master=False) is the legacy tail bit-for-bit. Master
    adds profile high, VBV maxrate/bufsize, a GOP pinned to 60
    frames (keyint_min + sc_threshold 0, so scene cuts cannot move
    keyframes), bt709 colour tags and 48kHz audio; crf 20, 30fps,
    AAC 192k and faststart are kept in both modes. The bt709 tags
    ride in both -color_* and -x264-params: frame props override
    -color_primaries/-color_trc, so without the VUI pin ffprobe
    sees only color_space=bt709 (verified in tests)."""
    x264_preset = resolve_encode_preset(master, preset)
    if not master:
        return ["-c:v", "libx264", "-preset", x264_preset, "-crf", "20",
                "-r", "30", "-c:a", "aac", "-b:a", "192k",
                "-t", f"{total:.3f}", "-movflags", "+faststart",
                str(out)]
    return ["-c:v", "libx264", "-profile:v", "high",
            "-preset", x264_preset, "-crf", "20",
            "-maxrate", "14M", "-bufsize", "28M",
            "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709",
            "-x264-params",
            "colorprim=bt709:transfer=bt709:colormatrix=bt709",
            "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-t", f"{total:.3f}", "-movflags", "+faststart",
            str(out)]


def report_header(cfg):
    """Identity fields shared by the dry-run and render report JSON:
    template name + preset mode (pure-edit/lyrics/voice). Mode is
    top-level so taste_check.py's voice/lyrics hero gates can key off
    it; both report shapes must carry it, hence one shared helper."""
    return {"template": cfg["name"], "mode": cfg["mode"]}


def hero_report(hero_plan):
    """Report/dry-run fields: hero entries without _-internals."""
    def clean(entries):
        return [{k: v for k, v in e.items() if not k.startswith("_")}
                for e in entries]
    return {"shake_slots": clean(hero_plan["shake_slots"]),
            "velocity_slots": clean(hero_plan["velocity_slots"]),
            "freeze_slots": clean(hero_plan.get("freeze_slots", [])),
            "glitch_slots": clean(hero_plan.get("glitch_slots", [])),
            "flash_slots": clean(hero_plan.get("flash_slots", [])),
            "dark_slots": clean(hero_plan.get("dark_slots", [])),
            "hero_warnings": hero_plan["warnings"],
            "hero_demoted": hero_plan["demoted"]}


def plan_slots(duration, period, beats_per_clip, pattern=None):
    """Slot timing plan -> {slot_beats, slot_durs_s, centers_s, total_s}.

    No pattern: legacy uniform behaviour, identical to before (n slots of
    beats_per_clip, n = max(2, round(duration / clip_dur))).
    Pattern: cycle it slot by slot until duration is filled, keeping the
    stopping point closest to duration (may end mid-cycle, min 2 slots,
    slots never truncated). Centers are cumulative slot boundaries, i.e.
    exact multiples of the beat period (half-beat if pattern uses .5)."""
    if pattern:
        target_beats = duration / period
        slot_beats, acc, i = [], 0.0, 0
        while acc < target_beats or len(slot_beats) < 2:
            b = pattern[i % len(pattern)]
            slot_beats.append(b)
            acc += b
            i += 1
        # drop the last slot if that lands closer to --duration
        if len(slot_beats) > 2 and \
                abs(acc - slot_beats[-1] - target_beats) < abs(acc - target_beats):
            acc -= slot_beats.pop()
    else:
        clip_dur = beats_per_clip * period
        n = max(2, int(round(duration / clip_dur)))
        slot_beats = [float(beats_per_clip)] * n
    slot_durs = [b * period for b in slot_beats]
    centers, acc = [], 0.0
    for d in slot_durs[:-1]:
        acc += d
        centers.append(round(acc, 3))
    return {"slot_beats": slot_beats, "slot_durs_s": slot_durs,
            "centers_s": centers, "total_s": sum(slot_durs)}


def validate(cfg, name="<preset>"):
    missing = [k for k in REQUIRED if k not in cfg]
    if missing:
        raise ValueError(f"{name}: missing keys {missing}")
    if cfg["mode"] not in MODES:
        raise ValueError(f"{name}: mode must be one of {sorted(MODES)}")
    if not (1 <= cfg["beats_per_clip"] <= 16):
        raise ValueError(f"{name}: beats_per_clip out of range")
    if not (0.05 <= cfg["transition_s"] <= 1.0):
        raise ValueError(f"{name}: transition_s out of range")
    if not cfg["transitions"]:
        raise ValueError(f"{name}: transitions empty")
    if cfg.get("beats_pattern") is not None:
        cfg["beats_pattern"] = validate_beats_pattern(cfg["beats_pattern"], name)
    # optional shake/velocity heroes: absent/null stays absent (legacy);
    # present is validated + normalized in place, mode gates included
    if cfg.get("shake") is not None:
        cfg["shake"] = validate_shake(cfg["shake"], name, cfg["mode"])
    if cfg.get("velocity") is not None:
        cfg["velocity"] = validate_velocity(cfg["velocity"], name,
                                            cfg["mode"])
    if cfg.get("freeze") is not None:
        cfg["freeze"] = validate_freeze(cfg["freeze"], name, cfg["mode"])
    if cfg.get("glitch") is not None:
        cfg["glitch"] = validate_glitch(cfg["glitch"], name, cfg["mode"])
    if cfg.get("flash") is not None:
        cfg["flash"] = validate_flash(cfg["flash"], name, cfg["mode"])
    if cfg.get("dark") is not None:
        cfg["dark"] = validate_dark(cfg["dark"], name, cfg["mode"])
    if cfg.get("overlay") is not None:
        cfg["overlay"] = validate_overlay(cfg["overlay"], name,
                                          cfg["mode"])
    if cfg.get("hero_priority") is not None \
            and cfg["hero_priority"] not in ("velocity", "shake"):
        raise ValueError(f"{name}: hero_priority must be 'velocity' or "
                         f"'shake', got {cfg['hero_priority']!r}")
    if cfg.get("layout") is not None:
        cfg["layout"] = validate_layout(cfg["layout"], name, cfg["mode"])
        # split prototype: hero accents / slot-only looks do not
        # combine with a layout yet -- error, never a silent drop
        for field in ("shake", "velocity", "freeze", "glitch",
                      "flash", "dark"):
            if cfg.get(field) is not None:
                raise ValueError(f"{name}: layout does not combine with "
                                 f"{field} yet (split-panel prototype)")
        for field in ("bw_first_ratio", "center_portrait"):
            if cfg.get(field):
                raise ValueError(f"{name}: layout does not combine with "
                                 f"{field} yet (split-panel prototype)")
    return cfg


def parse_lines(path, total, hook_s):
    """-> [(start, end, text)] ; auto-distribute plain lines after the hook."""
    if not path:
        return []
    raw = [ln.strip() for ln in Path(path).expanduser().read_text().splitlines()
           if ln.strip() and not ln.strip().startswith("#")]
    timed, plain = [], []
    for ln in raw:
        parts = ln.split("|")
        try:
            if len(parts) >= 3:
                timed.append((float(parts[0]), float(parts[1]),
                              "|".join(parts[2:]).strip()))
            elif len(parts) == 2:
                timed.append((float(parts[0]), None, parts[1].strip()))
            else:
                plain.append(ln)
        except ValueError:
            plain.append(ln)
    out = []
    for i, (s, e, t) in enumerate(timed):
        if e is None:
            e = timed[i + 1][0] if i + 1 < len(timed) else min(total, s + 2.5)
        out.append((s, min(e, total), t))
    if plain:
        span = max(1.0, total - hook_s - 0.4)
        step = span / len(plain)
        for i, t in enumerate(plain):
            s = hook_s + i * step
            out.append((s, min(total, s + step), t))
    return sorted(out)


def parse_clip_list(text, flag="--clips"):
    """'a.mp4, b.mp4' -> ['a.mp4', 'b.mp4'] in order. Empty list/entry
    (incl. leading/trailing/doubled commas) is a ValueError, not a
    silently dropped slot."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{flag}: expected a non-empty comma-separated "
                         "list of clip paths")
    parts = [p.strip() for p in text.split(",")]
    if any(not p for p in parts):
        raise ValueError(f"{flag}: empty entry in {text!r} "
                         "(check for leading/trailing/doubled commas)")
    return parts


def parse_duo(text):
    """'a1,a2|b1,b2' -> (['a1', 'a2'], ['b1', 'b2']). Exactly one '|',
    both sides non-empty."""
    if not isinstance(text, str) or text.count("|") != 1:
        raise ValueError('--duo: expected "a1,a2,...|b1,b2,..." with '
                         f"exactly one '|', got {text!r}")
    side_a, side_b = text.split("|")
    return (parse_clip_list(side_a, "--duo side A"),
            parse_clip_list(side_b, "--duo side B"))


def plan_clip_order(n_slots, clips=None, duo=None):
    """Pure slot -> clip assignment for ordered / duo modes.

    Exactly one of clips= (ordered list, cycled in order) or duo=
    ((side_a, side_b) lists, slots alternate A,B,A,B... from A, each
    side cycling independently). Returns n_slots dicts
    {slot, side, source_index, clip}; side is None for ordered,
    'A'/'B' for duo; source_index is the index within its own list."""
    if isinstance(n_slots, bool) or not isinstance(n_slots, int) \
            or n_slots < 1:
        raise ValueError(f"n_slots must be a positive int, got {n_slots!r}")
    if (clips is None) == (duo is None):
        raise ValueError("plan_clip_order: pass exactly one of clips=/duo=")
    lists = [clips] if clips is not None else list(duo) \
        if isinstance(duo, (list, tuple)) else None
    if lists is None or len(lists) != (1 if clips is not None else 2):
        raise ValueError("plan_clip_order: duo must be (side_a, side_b)")
    for lst in lists:
        if not isinstance(lst, (list, tuple)) or not lst or \
                any(not isinstance(c, str) or not c.strip() for c in lst):
            raise ValueError(f"plan_clip_order: bad clip list {lst!r}")
    out, used = [], [0] * len(lists)
    for slot in range(n_slots):
        side_i = 0 if clips is not None else slot % 2
        lst = lists[side_i]
        idx = used[side_i] % len(lst)
        used[side_i] += 1
        out.append({"slot": slot,
                    "side": None if clips is not None else "AB"[side_i],
                    "source_index": idx, "clip": lst[idx]})
    return out


def pick_clips(a, n_clips, seg_len, slot_source_lens=None,
               velocity_slots=()):
    """Verified list preferred; else dir scan in filename order (seeded shuffle).
    Automated scoring cannot detect rotated/wrong-character clips — always
    frame-check the contact sheet before sending (see ../SKILL.md).
    Ordered/duo modes (see module docstring) skip the shuffle entirely
    and abort rather than substitute a missing/too-short clip.
    slot_source_lens: per-slot source window seconds (velocity heroes
    need source_needed, which may exceed the segment length); a clip
    that cannot supply a velocity slot's window is skipped (legacy) or
    aborts naming the slot (ordered/duo) -- never a silent wrong speed.
    Absent = seg_len for every slot, exactly as before."""
    if slot_source_lens is not None and len(slot_source_lens) != n_clips:
        raise ValueError("slot_source_lens must have one entry per slot")
    velocity_slots = set(velocity_slots)

    def required(slot):
        return slot_source_lens[slot] if slot_source_lens else seg_len

    def need_note(slot):
        return (f" (velocity source_needed {required(slot):.2f}s)"
                if slot in velocity_slots else "")
    if getattr(a, "duo", None) or getattr(a, "clips_ordered", False):
        try:
            plan = plan_clip_order(
                n_clips, duo=parse_duo(a.duo)) if getattr(a, "duo", None) \
                else plan_clip_order(n_clips, clips=parse_clip_list(a.clips))
        except ValueError as e:
            sys.exit(str(e))
        chosen, uses = [], {}
        for entry in plan:
            f = Path(entry["clip"]).expanduser()
            where = f"slot {entry['slot']}" + \
                (f" (side {entry['side']})" if entry["side"] else "")
            if not f.is_file():
                sys.exit(f"clip not found for {where}: {f}")
            if is_still(f):             # no duration: probe as image
                if not probe_still(f):
                    sys.exit(f"still photo unreadable for {where}: {f}; "
                             "ordered/duo never substitutes another clip")
                chosen.append({**entry, "path": str(f), "start": 0.0,
                               "still": True, "kind": "still"})
                continue
            info = probe(f)
            req = required(entry["slot"])
            if not info or info["duration"] <= req + 0.2:
                got = f"{info['duration']:.2f}s" if info else "unreadable"
                sys.exit(f"clip too short for {where}: {f} is {got}, needs "
                         f"> {req + 0.2:.2f}s{need_note(entry['slot'])}; "
                         "ordered/duo never substitutes another clip")
            use = uses.get(str(f), 0)   # reuse -> later window, as legacy
            uses[str(f)] = use + 1
            start = min(2.0 + use * (seg_len + 1.0),
                        max(0.0, info["duration"] - req - 0.1))
            chosen.append({**entry, "path": str(f),
                           "start": round(start, 2),
                           "still": False, "kind": "video"})
        return chosen
    if a.clips:
        files = [Path(c).expanduser() for c in a.clips.split(",") if c.strip()]
        starts = {f: 2.0 for f in files}
    else:
        cdir = Path(a.character_dir).expanduser()
        files = sorted(p for p in cdir.iterdir()
                       if p.suffix.lower() in VIDEO_EXTS
                       or p.suffix.lower() in STILL_EXTS)
        starts = {}
        if a.clips_file:
            entries = json.loads(Path(a.clips_file).expanduser().read_text())
            by_name = {f.name: f for f in files}
            files = [by_name[e["file"]] for e in entries if e["file"] in by_name]
            starts = {by_name[e["file"]]: float(e.get("start", 2.0))
                      for e in entries if e["file"] in by_name}
    if not files:
        sys.exit("no clips found")
    rng = random.Random(a.seed)
    if not a.clips_file:
        rng.shuffle(files)
    chosen, i, attempts = [], 0, 0
    while len(chosen) < n_clips:            # cycle if fewer clips than slots
        slot = len(chosen)
        req = required(slot)
        f = files[i % len(files)]
        picked = False
        if is_still(f):                     # still: readable = usable
            if probe_still(f):
                chosen.append({"path": str(f), "start": 0.0,
                               "still": True, "kind": "still"})
                picked = True
        else:
            info = probe(f)
            if info and info["duration"] > req + 0.2:
                start = starts.get(f, 2.0)
                # later cycles take a different window of the same clip
                start += (i // len(files)) * (seg_len + 1.0)
                start = min(start,
                            max(0.0, info["duration"] - req - 0.1))
                chosen.append({"path": str(f), "start": round(start, 2),
                               "still": False, "kind": "video"})
                picked = True
            # else: too short for this slot's source window (velocity
            # heroes need source_needed) -- skip it for this slot
        i += 1
        attempts = 0 if picked else attempts + 1
        if slot_source_lens:
            if attempts > len(files) * 6:
                sys.exit(f"not enough usable clips for slot {slot}: no "
                         f"clip supplies > {req + 0.2:.2f}s"
                         f"{need_note(slot)}")
        elif i > len(files) * 6:
            sys.exit("not enough usable clips (too short?)")
    return chosen


def shake_crop_filter(shake, length, W, H, push_in=False):
    """Crop WxH from an overscan/push-in canvas with the decaying
    cosine shake displacement subtracted from the crop origin (crop
    +dx moves content -dx, so content displacement is +dx(tau) with
    tau = t - t0, peak on the beat frame, hard-gated at D). Amp scales
    by W/1080; fy = freq-2 decorrelates the axes. With push_in the
    shake merges into the pan crop instead of scaling twice. Caller
    puts format=yuv444p before this (true 1px steps, not even-pixel
    quantised) and format=yuv420p after."""
    scale = W / 1080.0
    angle = math.radians(shake["angle_deg"])
    ax = shake["amp"] * math.cos(angle) * scale
    ay = shake["amp"] * math.sin(angle) * scale
    t0 = shake.get("_t0", 0.0)
    gate = shake_gate_s(shake["amp"], shake["decay"])

    def disp(comp, freq):
        return (f"if(lt(t-{_fmt(t0)},0),0,"
                f"if(gt(t-{_fmt(t0)},{_fmt(gate)}),0,"
                f"{_fmt(comp)}*exp(-{_fmt(shake['decay'])}*(t-{_fmt(t0)}))"
                f"*cos(2*PI*{_fmt(freq)}*(t-{_fmt(t0)}))))")

    base_x = (f"(in_w-out_w)*(0.5+0.5*t/{length:.3f})" if push_in
              else "(in_w-out_w)/2")
    x = f"min(max({base_x}-({disp(ax, shake['freq'])}),0),in_w-out_w)"
    y = (f"min(max((in_h-out_h)/2-({disp(ay, shake['freq'] - 2)}),0),"
         "in_h-out_h)")
    esc = lambda e: e.replace(",", "\\,")  # noqa: E731
    return f"crop={W}:{H}:x='{esc(x)}':y='{esc(y)}'"


GLITCH_SLICE_BANDS = 8


def glitch_slice_px(glitch, W):
    """Band-slice displacement dx in px at width W: twice the RGB
    shift (floor 8px reference, so slice-only rgb_shift=0 still
    slices), scaled from the 1080-wide reference, kept even so the
    yuv420 chroma planes displace by exactly dx/2, min 2."""
    base = max(glitch.get("rgb_shift") or 0, 8)
    return 2 * max(1, round(base * W / 1080.0))


def glitch_filter(glitch, length, W, H=None):
    """Glitch chain time-gated to the hero window (segment-local
    output seconds, centred on the incoming beat). Legacy
    (slice=false/absent): rgbashift only, rh=+px, bh=-px,
    edge=smear, px = rgb_shift scaled from the 1080-wide reference
    (min 1px so a preview render still shows the split) -- the
    exact pre-slice filter string. slice=true prepends horizontal
    band displacement in the same window (H required): 8 bands
    over H, even bands +dx / odd bands -dx (glitch_slice_px),
    sample x clamped to the frame (smear edges, never wrap), via
    one gated geq on yuv420p (chroma at half scale: dx/2, band/2)
    so frames outside the window pass through untouched; the RGB
    split then fringes the displaced bands (skipped when
    rgb_shift=0, slice-only). The enable window must lie inside
    the segment; plan_heroes guarantees it, anything else is an
    error, never a silently shifted gate."""
    start = glitch.get("_window_start_local_s")
    end = glitch.get("_window_end_local_s")
    shift = glitch.get("rgb_shift")
    slice_ = glitch.get("slice", False)
    if not isinstance(slice_, bool) or start is None or end is None \
            or not (shift or slice_) \
            or not (0 <= start < end <= length + 0.002) \
            or (slice_ and not (isinstance(H, int) and H >= 2)):
        raise ValueError(f"glitch window {start!r}-{end!r} rgb_shift "
                         f"{shift!r} slice {slice_!r} H {H!r} must "
                         f"lie inside segment length {length} "
                         "(slice needs H)")
    gate = f"between(t,{start:.3f},{end:.3f})"
    parts = []
    if slice_:
        dx = glitch_slice_px(glitch, W)
        band = max(2, (H // GLITCH_SLICE_BANDS) // 2 * 2)

        def sample(dx_, band_, w_):
            sign = (f"if(lt(mod(Y,{2 * band_}),{band_}),"
                    f"-{dx_},{dx_})")
            return f"p(clip(X+({sign}),0,{w_ - 1}),Y)"

        parts.append(
            "format=yuv420p,geq="
            f"lum='{sample(dx, band, W)}'"
            f":cb='{sample(dx // 2, band // 2, (W + 1) // 2)}'"
            f":cr='{sample(dx // 2, band // 2, (W + 1) // 2)}'"
            f":interpolation=nearest:enable='{gate}'")
    if shift:
        px = max(1, round(shift * W / 1080.0))
        parts.append(f"rgbashift=rh={px}:bh=-{px}:edge=smear"
                     f":enable='{gate}'")
    return ",".join(parts)


def flash_envelope(t, centre, duration, strength):
    """Brightness add at segment-local time t for a flash window of
    `duration` seconds centred on `centre` (the incoming beat):
    raised cosine strength * 0.5*(1+cos(2*PI*(t-centre)/duration))
    inside the window, exactly 0 at both edges and outside, peak
    `strength` at t == centre. Python mirror of flash_filter()'s
    eq expression, so tests/report math cannot drift from pixels."""
    if duration <= 0:
        raise ValueError(f"flash duration must be > 0, got {duration!r}")
    if abs(t - centre) > duration / 2:
        return 0.0
    return strength * 0.5 * (1 + math.cos(
        2 * math.pi * (t - centre) / duration))


def flash_filter(flash, length):
    """eq brightness envelope (eval=frame) for one flash hero
    entry: raised cosine over the window centred on the incoming
    beat (segment-local output seconds; see flash_envelope).
    The gated window must lie inside the segment and the centre
    inside the window (slot 0: centre 0, window clamped at 0, so
    the peak is the opening frame and only the decay half shows);
    plan_heroes guarantees it, anything else is an error, never a
    silently shifted peak."""
    start = flash.get("_window_start_local_s")
    end = flash.get("_window_end_local_s")
    centre = flash.get("_centre_local_s", flash.get("_t0"))
    duration = flash.get("_duration_s", flash.get("duration_s"))
    strength = flash.get("strength")
    if start is None or end is None or centre is None \
            or not duration or not strength \
            or not (0 <= start < end <= length + 0.002) \
            or not (start - 0.002 <= centre <= end + 0.002) \
            or end - start > duration + 0.002:
        raise ValueError(f"flash window {start!r}-{end!r} centre "
                         f"{centre!r} duration {duration!r} strength "
                         f"{strength!r} must lie inside segment "
                         f"length {length}")
    expr = (f"{_fmt(strength)}*if(between(t,{_fmt(start)},"
            f"{_fmt(end)}),0.5*(1+cos(2*PI*(t-{_fmt(centre)})/"
            f"{_fmt(duration)})),0)")
    return f"eq=brightness='{expr}':eval=frame"


def dark_envelope(t, centre, duration, strength):
    """Brightness MULTIPLIER at segment-local time t for a dark
    window of `duration` seconds centred on `centre` (the
    incoming beat): 1 - strength * raised cosine inside the
    window, exactly 1 at both edges and outside, minimum
    1-strength at t == centre (peak darkness on the beat).
    Python mirror of dark_filter()'s geq factor, so tests/report
    math cannot drift from pixels."""
    if duration <= 0:
        raise ValueError(f"dark duration must be > 0, got {duration!r}")
    if abs(t - centre) > duration / 2:
        return 1.0
    return 1.0 - strength * 0.5 * (1 + math.cos(
        2 * math.pi * (t - centre) / duration))


def dark_filter(dark, length):
    """Time-gated geq brightness-multiplier dip for one dark hero
    entry: limited-range Y scaled toward black (16) and chroma
    toward neutral (128) by dark_envelope()'s factor over the
    window centred on the incoming beat (segment-local output
    seconds; geq T is the frame timestamp). A geq, not eq:
    eq's negative-brightness lut steps ~4 codes at any negative
    value, which would put a visible step at both window edges,
    and its contrast/saturation pivots are not black/neutral.
    The enable gate plus factor=1 at the edges makes frames
    at/outside the window pixel-exact legacy. The gated window
    must lie inside the segment and the centre inside the
    window (slot 0: centre 0, window clamped at 0, so the peak
    is the opening frame and only the decay half shows);
    plan_heroes guarantees it, anything else is an error, never
    a silently shifted peak. Cost: geq runs only on gated
    window frames (like the glitch band slice)."""
    start = dark.get("_window_start_local_s")
    end = dark.get("_window_end_local_s")
    centre = dark.get("_centre_local_s", dark.get("_t0"))
    duration = dark.get("_duration_s", dark.get("duration_s"))
    strength = dark.get("strength")
    if start is None or end is None or centre is None \
            or not duration or not strength or strength > 1 \
            or not (0 <= start < end <= length + 0.002) \
            or not (start - 0.002 <= centre <= end + 0.002) \
            or end - start > duration + 0.002:
        raise ValueError(f"dark window {start!r}-{end!r} centre "
                         f"{centre!r} duration {duration!r} strength "
                         f"{strength!r} must lie inside segment "
                         f"length {length}")
    factor = (f"(1-{_fmt(strength)}*if(between(T,{_fmt(start)},"
              f"{_fmt(end)}),0.5*(1+cos(2*PI*(T-{_fmt(centre)})/"
              f"{_fmt(duration)})),0))")
    return ("format=yuv420p,geq="
            f"lum='16+(p(X,Y)-16)*{factor}'"
            f":cb='128+(p(X,Y)-128)*{factor}'"
            f":cr='128+(p(X,Y)-128)*{factor}'"
            ":interpolation=nearest"
            f":enable='between(t,{_fmt(start)},{_fmt(end)})'")


def _glow_lut_expr(threshold, knee):
    """lutrgb table expression extracting one channel's bloom:
    knee=0 is the hard legacy gate (val > threshold*255 keeps val,
    else 0 -- gt, so a value exactly at threshold does not pass);
    knee>0 ramps val by a clip() factor across threshold+-knee
    (soft shoulder, never amplifies: factor <= 1). Per-channel
    extraction keeps a saturated aura/eye colour blooming in its
    own hue, and lutrgb is far cheaper than a geq max(r,g,b) gate
    at reel resolution. threshold=1 with knee>0 extracts nothing."""
    t = threshold * 255.0
    if knee == 0:
        return f"if(gt(val,{_fmt(t)}),val,0)"
    lo, hi = t - knee * 255.0, min(255.0, t + knee * 255.0)
    if hi <= lo:
        return "0"
    return f"val*clip((val-({_fmt(lo)}))/{_fmt(hi - lo)},0,1)"


def overlay_filters(cur, overlay, W, H):
    """Whole-canvas overlay -> (filters, out_label). None or
    opacity=0 -> ([], cur): the legacy graph is bit-for-bit
    unchanged (legacy glow is the one exception: it ignores
    opacity, so it renders even at opacity=0). Otherwise one pass
    over the finished canvas (caller
    places it after xfade/split/border, before text):
    grain = noise alls=round(opacity*40) (min 1), temporal+uniform
    so it moves like film grain instead of a fixed dirt pattern;
    vignette = angle opacity*PI/3 (0.5 -> PI/6, corners ~half
    brightness, centre untouched); lightleak = warm glow
    exp(-2.5*d) from the top-right corner (d in canvas fractions),
    geq-generated at quarter resolution (smooth gradient, 16x
    cheaper) and screen-blended at all_opacity=opacity;
    particles = same quarter-resolution geq/screen route, but the
    geq field is a hash grid (cell ~qw/18, one gaussian dot at a
    hashed offset in ~60% of cells, generated in gray -- one
    expression, not three -- then warmed to gold in gbrp) and the
    upscaled field scrolls up at v=0.0012/frame (rising dust;
    scroll after upscale, quarter-res steps would quantise to
    whole generation pixels). Generation height is rounded up to
    a whole number of cells so the field tiles when scroll wraps.
    speedlines = 64 procedural radial sectors in gray geq at half
    resolution (quarter would mush the thin cores; the field is
    static, so it is generated on frame 1 only -- trim+loop, blend
    shortest=1 -- instead of paying geq per frame, pixel-identical
    and flicker-free), screen-blended
    white: each sector is a triangular angular profile sharpened
    by pow(tri, 6->3 as radius grows) so lines taper to a point
    inward and thicken toward the edges, with a per-line hash
    varying where the line starts and how strong it is (uniform
    sectors read as a sunburst icon, not manga). Face-clear: q is
    the elliptical radius in units of (0.32W, 0.21H) around the
    centre and every line's ramp starts at q>=0.95, so the whole
    q<0.95 face ellipse is pixel-untouched (pixel-verified).
    glow = the canvas threshold-extracted per channel (lutrgb,
    _glow_lut_expr), gblurred at sigma*W/1080 (sigma=0 omits the
    blur: pointwise bloom), screen-blended back over itself, so
    only highlights bloom and screen(black) below threshold is an
    exact identity; legacy=true forces knee=0 + all_opacity=1
    (original pixels, pinned in tests). confetti = the particles
    quarter-res hash-grid route, but each cell holds one small
    axis-aligned rectangle (hashed offset/size, ~52% of cells,
    thinned to ~30% whose centre is inside the speedlines face
    ellipse 0.32W x 0.21H, so pieces fall over a face sparsely,
    never burying it) encoded in gray as a colour-bucket level
    (48/96/144/192, 0 = empty) and coloured by lutrgb from
    CONFETTI_PALETTE -- one geq expression, not three, and the
    neighbour upscale keeps the bucket levels exact (bilinear
    would invent in-between levels/colours) and the pieces crisp
    rectangles. Motion is in the field, not a scroll: cell rows
    are hashed at Y-fall*T (fall = 0.18*qh px/s, so pieces fall
    0.18 canvas heights/s and new rows enter at the top forever)
    and each piece sways +-0.08 cell sideways on its own hashed
    phase. Screen blend (not normal): the empty field is black,
    so screen is an exact identity between pieces and opacity
    mixes the colour in; a normal blend of a black field would
    darken the whole canvas toward black. Honest limit:
    procedural rectangles/dots -- no rotation, flutter, depth or
    paper physics, and screen pieces wash out on near-white
    backgrounds. retro = the combined film look as ONE chain on
    the finished canvas (no split/blend: it grades the canvas
    itself, so it composes under text and in split mode exactly
    like the other types): format=gbrp + colorchannelmixer with
    RETRO_SEPIA interpolated from identity by opacity (sepia/
    warm fade; gbrp so the matrix mixes RGB, not YUV planes),
    back to yuv420p, then eq contrast=1+0.15*opacity (slight
    lift) / saturation=1-0.2*opacity (fade) /
    brightness=0.015*opacity, vignette angle=opacity*PI/4, and
    temporal uniform grain noise alls=round(opacity*24) (min 1)
    LAST, so grain sits over the vignette like film. Every
    component scales with opacity and the vignette/grain are
    gentler than their standalone types (PI/3, *40) because they
    stack. Honest limit: no VHS tracking lines, head-switching
    noise, dropout, scratches, flicker, chromatic fringing or
    date stamp -- warm faded grade + grain + vignette only.
    vhs = split canvas: base gets the capped flicker (eq
    brightness VHS_FLICKER_MAX*opacity*sin(2*PI*VHS_FLICKER_HZ*t),
    eval=frame -- 0.7 Hz, amplitude <=0.03, slow+shallow for
    photosensitivity), rgbashift fringe (vhs_rgb_shift_px,
    edge=smear), then drawgrid scanlines (x=-1/w=W+2 pushes the
    vertical grid line off-canvas; h=2/t=1 darkens every other
    row at black@0.35*opacity, native filter -- a full-res geq
    scanline pass measured ~10x slower); the strip branch crops
    a vhs_tracking_band_px(H) strip, flattens it to mid-grey
    (lut), adds temporal uniform noise (alls=90), feathers its
    alpha (geq on the strip only, peak 0.7*opacity at band
    centre) and overlays it travelling down at
    VHS_TRACKING_SPEED heights/s, wrapping in at the top
    (overlay y expression, clipped at both edges). Every
    component scales with opacity except the 1px fringe floor.
    Honest limits: no date stamp, head-switching noise,
    dropout, scratches, band tear/jog, wobble or softness.
    aura = static radial wash: gray geq field at quarter
    resolution (generated on frame 1 only -- trim+loop, blend
    shortest=1, like speedlines), coloured to the fixed
    AURA_COLOR violet by colorchannelmixer in gbrp and
    screen-blended at all_opacity=opacity. The field is
    clip(face_ramp * (0.35 + 0.45*edge_ramp
    + 0.35*((Y+0.5)/H)^2),
    0, 1) where q is the elliptical radius in units of
    (0.32W, 0.21H) around the centre (the speedlines face
    ellipse), face_ramp = clip((q-0.85)/0.75, 0, 1) -- so
    q<=0.85 is exactly clear and a centred face stays
    untinted -- and edge_ramp = clip((q-1)/1.4, 0, 1), so the
    wash strengthens toward the edges and, via the bottom
    term, toward the bottom (bottom centre/corners saturate
    the field first). Honest limits: a whole-canvas wash,
    NOT a subject matte/rim light -- no segmentation or
    silhouette tracing, so an off-centre face or a subject
    reaching the edges/bottom is tinted like the background.
    The blend
    runs in gbrp: screen-blending yuv420p planes applies screen to
    chroma too and turns the leak purple (pixel-verified)."""
    overlay = validate_overlay(overlay)
    if overlay is None or (overlay["opacity"] == 0
                           and not overlay.get("legacy")):
        return [], cur
    if not isinstance(W, int) or not isinstance(H, int) \
            or W <= 0 or H <= 0:
        raise ValueError(f"overlay canvas must be positive WxH, "
                         f"got {W}x{H}")
    kind, opacity = overlay["type"], overlay["opacity"]
    if kind == "grain":
        strength = max(1, round(opacity * 40))
        return [f"[{cur}]noise=alls={strength}:allf=t+u[ovout]"], "ovout"
    if kind == "vignette":
        angle = _fmt(opacity * math.pi / 3)
        return [f"[{cur}]vignette=angle={angle}[ovout]"], "ovout"
    if kind == "particles":
        qw = max(2, W // 4 // 2 * 2)
        qh = max(2, H // 4 // 2 * 2)
        cell = max(5, round(qw / 18))
        qh_gen = math.ceil(qh / cell) * cell
        cx, cy = f"floor(X/{cell})", f"floor(Y/{cell})"

        def hashed(a, b, c):
            return f"mod(abs(sin(({cx})*{a}+({cy})*{b})*{c}),1)"

        margin, span = _fmt(cell / 6), _fmt(cell * 2 / 3)
        dx = (f"(X-({cx})*{cell}"
              f"-({margin}+{span}*({hashed(12.9898, 78.233, 43758.5453)})))")
        dy = (f"(Y-({cy})*{cell}"
              f"-({margin}+{span}*({hashed(26.651, 41.313, 28001.8384)})))")
        denom = _fmt(max(0.35, 2.5 * (cell / 15) ** 2))
        field = (f"if(gt({hashed(39.346, 11.135, 12543.123)},0.4),"
                 f"exp(-(pow({dx},2)+pow({dy},2))/{denom}),0)")
        return ([f"[{cur}]split[ovbase][ovsrc]",
                 "[ovbase]format=gbrp[ovbase2]",
                 f"[ovsrc]scale={qw}:{qh_gen},format=gray,"
                 f"geq=lum='255*{field}',format=gbrp,"
                 f"colorchannelmixer=rr=1:gg=0.86:bb=0.67,"
                 f"scale={W}:{H},scroll=v=0.0012[ovpart]",
                 f"[ovbase2][ovpart]blend=all_mode=screen"
                 f":all_opacity={_fmt(opacity)},format=yuv420p[ovout]"],
                "ovout")
    if kind == "confetti":
        qw = max(2, W // 4 // 2 * 2)
        qh = max(2, H // 4 // 2 * 2)
        cell = max(4, round(qw / 18))
        fall = _fmt(qh * 0.18)       # gen px/s = 0.18 heights/s
        # st/ld cache: 3 = cell col, 4 = cell row at Y-fall*T (the
        # falling shift), 0/1/2 = three sin hashes of the cell.
        # Presence/x-offset derive from hash 0, y-offset/colour
        # from hash 1, size/sway-phase from hash 2 (frac multiples
        # are cheap decorrelators; six sin hashes measured ~1.6x
        # this cost for no visible gain).
        def hashed(a, b, c):
            return f"mod(abs(sin(ld(3)*{a}+ld(4)*{b})*{c}),1)"
        stores = (f"st(3,floor(X/{cell}))*0"
                  f"+st(4,floor((Y-{fall}*T)/{cell}))*0"
                  f"+st(0,{hashed(12.9898, 78.233, 43758.5453)})*0"
                  f"+st(1,{hashed(26.651, 41.313, 28001.8384)})*0"
                  f"+st(2,{hashed(39.346, 11.135, 12543.123)})*0")
        lx = f"(X-ld(3)*{cell})"
        ly = f"(Y-{fall}*T-ld(4)*{cell})"
        # piece centre inside its cell (0.3-0.7) +- sway, sized so
        # it can never clip into a neighbouring cell
        px = (f"({cell}*(0.3+0.4*mod(ld(0)*7.13,1))"
              f"+{_fmt(cell * 0.08)}*sin(6.283185*"
              f"(0.6*T+mod(ld(2)*9.17,1))))")
        py = f"({cell}*(0.3+0.4*ld(1)))"
        pw = f"({cell}*(0.18+0.16*ld(2)))"
        ph = f"({cell}*(0.10+0.07*(1-ld(2))))"
        # face thinning: cell centre (canvas coords, gen res)
        # inside the 0.32W x 0.21H face ellipse -> presence 0.30
        # instead of 0.52 (sparse over a face, no hard hole)
        ex = f"((ld(3)*{cell}+{_fmt(cell / 2)}-W/2)/(0.32*W))"
        ey = (f"((ld(4)*{cell}+{_fmt(cell / 2)}+{fall}*T-H/2)"
              f"/(0.21*H))")
        thr = f"if(lt({ex}*{ex}+{ey}*{ey},1),0.3,0.52)"
        field = (f"({stores}+lt(ld(0),{thr})"
                 f"*lt(abs({lx}-{px}),{pw}/2)"
                 f"*lt(abs({ly}-{py}),{ph}/2)"
                 f"*(48+48*floor(mod(ld(1)*5.37,1)*4)))")
        luts = []
        for ch in range(3):
            expr = "0"
            for i, rgb in reversed(list(
                    enumerate(CONFETTI_PALETTE))):
                expr = f"if(eq(val,{48 + 48 * i}),{rgb[ch]},{expr})"
            luts.append(expr)
        return ([f"[{cur}]split[ovbase][ovsrc]",
                 "[ovbase]format=gbrp[ovbase2]",
                 f"[ovsrc]scale={qw}:{qh},format=gray,"
                 f"geq=lum='{field}',format=gbrp,"
                 f"lutrgb=r='{luts[0]}':g='{luts[1]}'"
                 f":b='{luts[2]}',"
                 f"scale={W}:{H}:flags=neighbor[ovconf]",
                 f"[ovbase2][ovconf]blend=all_mode=screen"
                 f":all_opacity={_fmt(opacity)},format=yuv420p[ovout]"],
                "ovout")
    if kind == "speedlines":
        qw = max(2, W // 2 // 2 * 2)
        qh = max(2, H // 2 // 2 * 2)
        dx, dy = "(X-W/2)", "(Y-H/2)"
        q = (f"sqrt(pow({dx}/(0.32*W),2)"
             f"+pow({dy}/(0.21*H),2))")
        ang = f"(atan2({dy},{dx})*64/6.283185)"
        # st/ld cache q (var 0) and ang (var 1) per pixel: repeating
        # the sqrt/atan2 subtrees verbatim measured 2x slower,
        # pixel-identical either way
        def hashed(a, b):
            return f"mod(abs(sin(floor(ld(1))*{a})*{b}),1)"
        field = (f"(st(0,{q})*0+st(1,{ang})*0+"
                 f"clip((ld(0)-(0.95+0.45*{hashed(12.9898, 43758.5453)}))"
                 f"/0.35,0,1)"
                 f"*pow(1-abs(2*(ld(1)-floor(ld(1)))-1),"
                 f"6-3*clip((ld(0)-1)/1.2,0,1))"
                 f"*(0.65+0.35*clip((ld(0)-1)/1.5,0,1))"
                 f"*(0.6+0.4*{hashed(78.233, 28001.8384)}))")
        return ([f"[{cur}]split[ovbase][ovsrc]",
                 "[ovbase]format=gbrp[ovbase2]",
                 f"[ovsrc]trim=end_frame=1,scale={qw}:{qh},format=gray,"
                 f"geq=lum='255*{field}',format=gbrp,"
                 f"scale={W}:{H},loop=loop=-1:size=1:start=0[ovspeed]",
                 f"[ovbase2][ovspeed]blend=all_mode=screen"
                 f":all_opacity={_fmt(opacity)}:shortest=1,"
                 f"format=yuv420p[ovout]"],
                "ovout")
    if kind == "glow":
        # legacy pins hard threshold + full screen (knee/opacity
        # ignored); sigma scales from the 1080-wide reference
        expr = _glow_lut_expr(overlay["threshold"],
                              0.0 if overlay["legacy"]
                              else overlay["knee"])
        sigma = overlay["sigma"] * W / 1080.0
        blur = f",gblur=sigma={_fmt(sigma)}" if sigma > 0 else ""
        strength = 1.0 if overlay["legacy"] else opacity
        return ([f"[{cur}]split[ovbase][ovsrc]",
                 "[ovbase]format=gbrp[ovbase2]",
                 f"[ovsrc]format=gbrp,"
                 f"lutrgb=r='{expr}':g='{expr}':b='{expr}'{blur}[ovglow]",
                 f"[ovbase2][ovglow]blend=all_mode=screen"
                 f":all_opacity={_fmt(strength)},format=yuv420p[ovout]"],
                "ovout")
    if kind == "retro":
        # one chain, no split/blend: sepia matrix interpolated
        # from identity by opacity (gbrp = RGB mixing), then the
        # eq fade/contrast lift, vignette, and grain last
        keys = (("rr", "rg", "rb"), ("gr", "gg", "gb"),
                ("br", "bg", "bb"))
        mix = ":".join(
            f"{keys[i][j]}="
            f"{_fmt((1.0 if i == j else 0.0) + opacity * (v - (1.0 if i == j else 0.0)))}"
            for i, row in enumerate(RETRO_SEPIA)
            for j, v in enumerate(row))
        grain = max(1, round(opacity * 24))
        return ([f"[{cur}]format=gbrp,colorchannelmixer={mix},"
                 f"format=yuv420p,"
                 f"eq=contrast={_fmt(1 + 0.15 * opacity)}"
                 f":saturation={_fmt(1 - 0.2 * opacity)}"
                 f":brightness={_fmt(0.015 * opacity)},"
                 f"vignette=angle={_fmt(opacity * math.pi / 4)},"
                 f"noise=alls={grain}:allf=t+u[ovout]"],
                "ovout")
    if kind == "vhs":
        # base: capped flicker -> fringe -> scanlines; strip:
        # feathered tracking-noise band overlaid travelling down
        px = vhs_rgb_shift_px(opacity, W)
        band = vhs_tracking_band_px(H)
        strip_w = max(2, W // 2 * 2) if W > 1 else 1
        return ([f"[{cur}]split[ovbase][ovsrc]",
                 f"[ovbase]eq=brightness="
                 f"'{_fmt(VHS_FLICKER_MAX * opacity)}"
                 f"*sin(2*PI*{_fmt(VHS_FLICKER_HZ)}*t)':eval=frame,"
                 f"rgbashift=rh={px}:bh=-{px}:edge=smear,"
                 f"format=yuv420p,"
                 f"drawgrid=x=-1:w={W + 2}:h=2:t=1"
                 f":c=black@{_fmt(0.35 * opacity)}[ovbase2]",
                 f"[ovsrc]crop={strip_w}:{band}:0:0,format=gray,"
                 f"lut=y=128,noise=alls=90:allf=t+u,"
                 f"format=yuva420p,"
                 f"geq=lum='p(X,Y)':cb='128':cr='128'"
                 f":a='255*{_fmt(0.7 * opacity)}"
                 f"*clip(1-abs(Y-H/2)/(H/2),0,1)'"
                 f":interpolation=nearest[ovstrip]",
                 f"[ovbase2][ovstrip]overlay=x=0"
                 f":y='mod(t*{_fmt(VHS_TRACKING_SPEED)}*main_h"
                 f"+0.25*main_h,main_h+overlay_h)-overlay_h'"
                 f":eval=frame,format=yuv420p[ovout]"],
                "ovout")
    if kind == "aura":
        # static violet wash: quarter-res gray field (face-clear
        # ellipse, edge + bottom ramps), mixer to the fixed
        # AURA_COLOR hue in gbrp, screen blend; trim+loop like
        # speedlines so geq runs once, not per frame
        qw = max(2, W // 4 // 2 * 2)
        qh = max(2, H // 4 // 2 * 2)
        # pixel-centre coords (+0.5): left/right edges match
        # even at tiny quarter-res generation sizes
        q = ("sqrt(pow((X+0.5-W/2)/(0.32*W),2)"
             "+pow((Y+0.5-H/2)/(0.21*H),2))")
        field = (f"(st(0,{q})*0+clip(clip((ld(0)-0.85)/0.75,0,1)"
                 f"*(0.35+0.45*clip((ld(0)-1)/1.4,0,1)"
                 f"+0.35*pow((Y+0.5)/H,2)),0,1))")
        mix = ":".join(
            f"{key}={_fmt(channel / 255)}"
            for key, channel in zip(("rr", "gg", "bb"),
                                    AURA_COLOR))
        return ([f"[{cur}]split[ovbase][ovsrc]",
                 "[ovbase]format=gbrp[ovbase2]",
                 f"[ovsrc]trim=end_frame=1,scale={qw}:{qh},"
                 f"format=gray,geq=lum='255*{field}',format=gbrp,"
                 f"colorchannelmixer={mix},scale={W}:{H},"
                 f"loop=loop=-1:size=1:start=0[ovaura]",
                 f"[ovbase2][ovaura]blend=all_mode=screen"
                 f":all_opacity={_fmt(opacity)}:shortest=1,"
                 f"format=yuv420p[ovout]"],
                "ovout")
    # lightleak
    qw = max(2, W // 4 // 2 * 2)
    qh = max(2, H // 4 // 2 * 2)
    fall = ("exp(-2.5*sqrt(((X-W)/W)*((X-W)/W)+(Y/H)*(Y/H)))")
    return ([f"[{cur}]split[ovbase][ovsrc]",
             "[ovbase]format=gbrp[ovbase2]",
             f"[ovsrc]scale={qw}:{qh},format=gbrp,"
             f"geq=r='255*{fall}':g='140*{fall}':b='40*{fall}',"
             f"scale={W}:{H}[ovleak]",
             f"[ovbase2][ovleak]blend=all_mode=screen"
             f":all_opacity={_fmt(opacity)},format=yuv420p[ovout]"],
            "ovout")


def segment_filter(i, length, cfg, W, H, bw, still=False,
                   shake=None, velocity=None, freeze=None, glitch=None,
                   flash=None, dark=None):
    """One clip -> normalized [v{i}] at WxH, graded, optional push-in/border.
    still=True: input is a single photo frame; still_filter_chain loops
    it for `length` with a push-in zoom (preset push_in pan does not
    apply — the zoom is the still's motion), grade/trim as for clips.
    shake=/velocity=/freeze=/glitch=/flash=/dark= are this slot's
    hero entries from plan_heroes() (None = plain slot, legacy
    chain bit-for-bit). Chain order with heroes: scale/crop-
    normalise -> velocity setpts+fps (shake/glitch/flash/dark t
    is then output time) -> shake crop -> grade -> glitch
    band-slice + rgbashift (after grade, so the split fringes
    the final colours) -> flash brightness envelope (after
    glitch, so the fringed colours flash) -> dark brightness-
    multiplier dip (after flash, so flash+dark on one slot
    compose multiplicatively: the dip dims the flashed frame;
    before trim/tpad, so a freeze hold can never carry either
    gate) -> trim. Freeze trims to the moving portion
    then tpad-clones the action frame for the hold (after
    grade/pan/shake, so the held frame is the final graded frame
    and cannot drift). Glitch/flash/dark are the heroes a still
    may keep.
    Output duration is `length` either way; velocity consumes
    source_needed of input, freeze consumes only its moving portion."""
    if still and (shake or velocity or freeze):
        raise ValueError("still-photo slots cannot be shake/velocity/"
                         "freeze heroes (demote via demote_still_heroes)")
    if freeze and velocity:
        raise ValueError("freeze and velocity never share a slot")
    if freeze:
        moving = freeze.get("_moving_s", freeze.get("source_needed_s"))
        hold = freeze.get("_hold_s", freeze.get("hold_s"))
        if not moving or not hold or moving <= 0 or hold <= 0 \
                or abs(moving + hold - length) > 0.002:
            raise ValueError(f"freeze moving {moving!r} + hold "
                             f"{hold!r} must fill segment length "
                             f"{length}")
    g = cfg["grade"]
    chain = [f"scale={W}:{H}:force_original_aspect_ratio=increase",
             f"crop={W}:{H}", "fps=30", "setsar=1"]
    if still:
        chain = still_filter_chain(length, W, H)
    elif shake or velocity:
        push_in = bool(cfg.get("push_in"))
        if push_in:                     # 1.10x canvas; shake merges in
            cw, ch = int(W * 1.10) // 2 * 2, int(H * 1.10) // 2 * 2
        elif shake:                     # fixed 1.04x overscan (§1.1)
            cw = round(W * 1.04 / 2) * 2
            ch = round(H * 1.04 / 2) * 2
        else:
            cw, ch = W, H
        chain = [f"scale={cw}:{ch}:force_original_aspect_ratio=increase",
                 f"crop={cw}:{ch}"]
        if velocity:
            chain += [velocity["_expr"], "fps=30", "setsar=1"]
        if shake:
            chain += ["format=yuv444p",
                      shake_crop_filter(shake, length, W, H, push_in),
                      "format=yuv420p"]
            if not velocity:
                chain += ["fps=30", "setsar=1"]
        elif push_in:
            chain.append(
                f"crop={W}:{H}:x='(in_w-out_w)*(0.5+0.5*t/{length:.3f})'"
                f":y='(in_h-out_h)/2'")
            if not velocity:
                chain += ["fps=30", "setsar=1"]
    elif cfg.get("push_in"):
        pw, ph = int(W * 1.10) // 2 * 2, int(H * 1.10) // 2 * 2
        chain = [f"scale={pw}:{ph}:force_original_aspect_ratio=increase",
                 f"crop={pw}:{ph}",
                 f"crop={W}:{H}:x='(in_w-out_w)*(0.5+0.5*t/{length:.3f})'"
                 f":y='(in_h-out_h)/2'", "fps=30", "setsar=1"]
    eq = (f"eq=contrast={g.get('contrast', 1.05)}"
          f":saturation={0 if bw else g.get('saturation', 1.12)}"
          f":brightness={g.get('brightness', 0.0)}")
    chain.append(eq)
    if g.get("hue"):
        chain.append(f"hue=h={g['hue']}")
    if g.get("warm"):
        chain.append("colorbalance=rs=0.08:gs=0.02:bs=-0.08")
    if g.get("cool"):
        chain.append("colorbalance=rs=-0.06:gs=0.0:bs=0.10")
    if g.get("sharpen"):
        chain.append("unsharp=5:5:0.6:5:5:0.0")
    if g.get("vignette"):
        chain.append("vignette=PI/4.5")
    if glitch:
        chain.append(glitch_filter(glitch, length, W, H))
    if flash:
        chain.append(flash_filter(flash, length))
    if dark:
        chain.append(dark_filter(dark, length))
    if freeze:
        chain += [f"trim=duration={moving:.3f}", "setpts=PTS-STARTPTS",
                  f"tpad=stop_mode=clone:stop_duration={hold:.3f}",
                  f"trim=duration={length:.3f}", "setpts=PTS-STARTPTS"]
    else:
        chain += [f"trim=duration={length:.3f}", "setpts=PTS-STARTPTS"]
    if cfg.get("center_portrait"):
        # blurred dark background + centred foreground (voice templates)
        fg_w = int(W * 0.84) // 2 * 2
        return (f"[{i}:v]{','.join(chain)},split[bg{i}][fg{i}];"
                f"[bg{i}]scale={W}:{H},gblur=sigma=28,eq=brightness=-0.18[bgb{i}];"
                f"[fg{i}]scale={fg_w}:-2[fgs{i}];"
                f"[bgb{i}][fgs{i}]overlay=(W-w)/2:(H-h)/2[v{i}]")
    return f"[{i}:v]{','.join(chain)}[v{i}]"


def text_filters(cur, cfg, a, total, lines, font, W, H):
    """Hook title/subtitle + caption lines (pop) + ending text."""
    if not font:
        return cur, []
    t = cfg["text"]
    scale = W / 1080.0
    filters, n = [], 0

    def add(text, size, y_frac, start, end, color="white", pop=False):
        nonlocal cur, n
        size = max(18, int(size * scale))
        alpha = (f"if(lt(t,{start + 0.15:.3f}),(t-{start:.3f})/0.15,"
                 f"if(gt(t,{end - 0.15:.3f}),({end:.3f}-t)/0.15,1))")
        fs = str(size)
        if pop:  # 55% -> 125% -> 100% in 0.22s (fontsize expr, verified)
            fs = (f"'{size}*if(lt(t-{start:.3f},0.22),"
                  f"0.55+0.7*(t-{start:.3f})/0.22,"
                  f"if(lt(t-{start:.3f},0.37),"
                  f"1.25-0.25*(t-{start:.3f}-0.22)/0.15,1))'")
        filters.append(
            f"[{cur}]drawtext=fontfile={font}:text='{esc(text)}':"
            f"fontsize={fs}:fontcolor={color}:borderw={max(2, int(4 * scale))}:"
            f"bordercolor=black@0.75:shadowx=2:shadowy=2:shadowcolor=black@0.6:"
            f"x=(w-text_w)/2:y=h*{y_frac}:alpha='{alpha}':"
            f"enable='between(t,{start:.3f},{end:.3f})'[tx{n}]")
        cur = f"tx{n}"
        n += 1

    hook = min(t.get("hook_s", 2.2), total * 0.4)
    if a.title:
        add(a.title, t.get("title_size", 92), t.get("title_y", 0.10), 0, hook,
            t.get("title_color", "white"), pop=t.get("pop", False))
    if a.subtitle:
        add(a.subtitle, t.get("subtitle_size", 60),
            t.get("title_y", 0.10) + 0.062, 0, hook, "white")
    colors = t.get("colors", ["white"])
    for i, (s, e, text) in enumerate(lines):
        add(text, t.get("line_size", 84), t.get("line_y", 0.72), s, e,
            colors[i % len(colors)], pop=t.get("pop", False))
    ending = a.ending_text if a.ending_text is not None else cfg.get("ending_text", "")
    if ending:
        add(ending, t.get("title_size", 92), t.get("ending_y", 0.80),
            max(0, total - 1.7), total, t.get("title_color", "white"),
            pop=t.get("pop", False))
    return cur, filters


def main():
    ap = argparse.ArgumentParser(description="Reusable reel templates")
    ap.add_argument("--list", action="store_true", help="list templates and exit")
    ap.add_argument("--template")
    ap.add_argument("--character-dir")
    ap.add_argument("--clips-file", help="verified [{file,start}] JSON in character-dir")
    ap.add_argument("--clips", help="comma-separated clip/still-photo paths "
                                    "(.jpg/.jpeg/.png/.webp = still slot with "
                                    "push-in zoom; instead of a dir); "
                                    "seeded-shuffled unless --clips-ordered")
    ap.add_argument("--clips-ordered", action="store_true",
                    help="use --clips in exact given order, cycling in order "
                         "(requires --clips; excludes --character-dir/--clips-file/--duo)")
    ap.add_argument("--duo", default=None,
                    help='1v1/duo alternating slots: "a1,a2,...|b1,b2,..." '
                         "(A,B,A,B... from A, each side cycles in order; "
                         "exclusive with --clips/--character-dir/--clips-file)")
    ap.add_argument("--audio", help="music (user-supplied/original/authorized only)")
    ap.add_argument("--voice", help="voice track; music sidechain-ducked under it")
    ap.add_argument("--duration", type=float, default=18.0)
    ap.add_argument("--out")
    ap.add_argument("--title", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--ending-text", default=None, help="override preset ending")
    ap.add_argument("--lines-file", help="lyrics/caption lines (see module docstring)")
    ap.add_argument("--beats-per-clip", type=int, default=None,
                    help="uniform slots; overrides any beats_pattern")
    ap.add_argument("--beats-pattern", default=None,
                    help='variable slots, beats per slot cycled, e.g. "4,4,2,2,1,1,1,2" '
                         "(overrides preset beats_pattern; cycles until --duration filled)")
    ap.add_argument("--preset-file", default=None,
                    help="load preset JSON from this path instead of presets/<template>.json")
    ap.add_argument("--freeze-slots", default=None,
                    help='freeze-frame accent on exact slots, e.g. "2,5" '
                         "(overrides preset freeze hero selection; "
                         "ineligible slots are errors)")
    ap.add_argument("--freeze-beats", type=float, default=None,
                    help="freeze hold length in beats, 0.5-4 in 0.5 steps "
                         "(sets/overrides preset freeze.beats; alone it "
                         "enables freeze heroes; 0 disables freeze)")
    ap.add_argument("--split", default=None,
                    choices=[*SPLIT_CELLS, "off"],
                    help="split-panel layout for the whole duration "
                         "(duo-stack/manga3/grid4/tier4; first N ordered "
                         "--clips fill the cells, beat-reveal covers; "
                         "off disables a preset layout)")
    ap.add_argument("--split-gutter", type=int, default=None,
                    help="split gutter px, even int 0-64 (default 12)")
    ap.add_argument("--transition", type=float, default=None)
    ap.add_argument("--audio-start", type=float, default=None)
    ap.add_argument("--bpm", type=float, default=None, help="override measured BPM")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--preset", default=None,
                    help="x264 preset (default ultrafast; "
                         "--master pins medium)")
    ap.add_argument("--master", action="store_true",
                    help="master encode: x264 profile high, preset "
                         "medium, crf 20, maxrate 14M/bufsize 28M, "
                         "GOP pinned 60, bt709 colour tags, AAC "
                         "192k at 48kHz, faststart (default encode "
                         "unchanged; --preset other than medium "
                         "conflicts)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print plan + filter graph, render nothing")
    a = ap.parse_args()

    if a.list or not (a.template or a.preset_file):
        for f in sorted(PRESET_DIR.glob("*.json")):
            c = json.loads(f.read_text())
            print(f"{c['name']:24s} [{c['mode']}] {c['description']}")
        return
    try:    # --master/--preset conflict fails before any render work
        resolve_encode_preset(a.master, a.preset)
    except ValueError as e:
        sys.exit(str(e))
    if not a.audio or not a.out or not (a.character_dir or a.clips or a.duo):
        sys.exit("--audio, --out and --character-dir/--clips/--duo are required")
    if a.duo and (a.clips or a.character_dir or a.clips_file
                  or a.clips_ordered):
        sys.exit("--duo is exclusive with --clips/--character-dir/"
                 "--clips-file/--clips-ordered")
    if a.clips_ordered and not a.clips:
        sys.exit("--clips-ordered requires --clips")
    if a.clips_ordered and (a.character_dir or a.clips_file):
        sys.exit("--clips-ordered is exclusive with "
                 "--character-dir/--clips-file")
    explicit_freeze = None
    try:    # fail on bad ordered/duo/freeze syntax before measuring beats
        if a.duo:
            parse_duo(a.duo)
        elif a.clips_ordered:
            parse_clip_list(a.clips)
        if a.freeze_slots is not None:
            explicit_freeze = parse_freeze_slots(a.freeze_slots)
    except ValueError as e:
        sys.exit(str(e))
    cfg = load_preset(a.template, a.preset_file)
    # ---- split-panel layout: preset field, CLI --split overrides/off
    layout_cfg = cfg.get("layout")
    if a.split == "off":
        layout_cfg = None
    elif a.split:
        layout_cfg = {"type": a.split,
                      "gutter": a.split_gutter if a.split_gutter
                      is not None else (layout_cfg or {}).get("gutter", 12),
                      "gutter_color": (layout_cfg or {}).get(
                          "gutter_color", "black")}
    elif a.split_gutter is not None and layout_cfg:
        layout_cfg = {**layout_cfg, "gutter": a.split_gutter}
    if a.split_gutter is not None and not layout_cfg:
        sys.exit("--split-gutter needs --split or a preset layout")
    split_unused = []
    if layout_cfg:
        try:
            layout_cfg = validate_layout(layout_cfg, cfg["name"],
                                         cfg["mode"])
        except ValueError as e:
            sys.exit(str(e))
        for field in ("shake", "velocity", "freeze", "glitch",
                      "flash", "dark"):
            if cfg.get(field) is not None:
                sys.exit(f"--split does not combine with preset {field} "
                         "yet (split-panel prototype); use a preset "
                         "without hero accents")
        for field in ("bw_first_ratio", "center_portrait"):
            if cfg.get(field):
                sys.exit(f"--split does not combine with preset {field} "
                         "yet (split-panel prototype)")
        if a.duo or a.character_dir or a.clips_file or not a.clips:
            sys.exit("--split needs ordered --clips (no --duo/"
                     "--character-dir/--clips-file)")
        # preset beats_per_clip/beats_pattern/transition_s are slot
        # timing, superseded by the layout; explicit CLI slot flags
        # are errors (they would otherwise be silently ignored)
        if a.beats_per_clip or a.beats_pattern \
                or a.freeze_slots is not None or a.freeze_beats is not None \
                or a.transition is not None:
            sys.exit("--split is one whole-duration composition: no "
                     "--beats-per-clip/--beats-pattern/"
                     "--freeze-*/--transition")
        try:
            split_clips = parse_clip_list(a.clips)
        except ValueError as e:
            sys.exit(str(e))
        need = SPLIT_CELLS[layout_cfg["type"]]
        if len(split_clips) < need:
            sys.exit(f"--split {layout_cfg['type']} needs {need} clips, "
                     f"got {len(split_clips)}")
        split_unused = split_clips[need:]
        a.clips_ordered = True      # first N, exact order, no shuffle
    if cfg["mode"] == "voice" and not a.voice and not a.dry_run:
        print("warning: voice template without --voice (music only)",
              file=sys.stderr)
    t0 = time.time()
    W, H = a.width, a.height
    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    font = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
    bpc = a.beats_per_clip or cfg["beats_per_clip"]
    trans = a.transition if a.transition is not None else cfg["transition_s"]

    # ---- measured beat grid from the music
    x, sr = decode_mono(Path(a.audio).expanduser())
    if len(x) == 0:
        sys.exit("audio decode failed")
    grid = measure_beat_grid(x, sr)
    bpm = a.bpm or grid["bpm"]
    period = 60.0 / bpm
    # precedence: --beats-per-clip (uniform) > --beats-pattern > preset pattern
    pattern = None
    if not a.beats_per_clip:
        if a.beats_pattern:
            try:
                pattern = parse_beats_pattern(a.beats_pattern)
            except ValueError as e:
                sys.exit(str(e))
        elif cfg.get("beats_pattern"):
            pattern = cfg["beats_pattern"]
    cells = []
    if layout_cfg:
        try:
            cells = split_cells(layout_cfg, W, H)
        except ValueError as e:
            sys.exit(str(e))
        # whole duration, beat-rounded; at least one beat per reveal
        n_beats = max(len(cells), int(round(a.duration / period)))
        total = n_beats * period
        pattern = None
        plan = {"slot_beats": [float(n_beats)], "slot_durs_s": [total],
                "centers_s": [], "total_s": total}
        trans = 0.0
    else:
        plan = plan_slots(a.duration, period, bpc, pattern)
    slot_durs, centers = plan["slot_durs_s"], plan["centers_s"]
    n_clips = len(cells) if layout_cfg else len(slot_durs)
    total = plan["total_s"]
    clip_dur = total / n_clips          # average slot (sheet/report only)
    if not layout_cfg:
        trans = min(trans, min(slot_durs) * 0.8)
    audio_start = a.audio_start if a.audio_start is not None else \
        pick_audio_start(x, sr, grid, total)
    # freeze CLI overrides: --freeze-beats sets the hold (enabling
    # freeze heroes if the preset has none); --freeze-slots names slots
    if a.freeze_slots is not None or a.freeze_beats is not None:
        freeze_cfg = dict(cfg.get("freeze") or {})
        if a.freeze_beats is not None:
            freeze_cfg["beats"] = a.freeze_beats
        freeze_cfg.setdefault("beats", 1.0)
        try:
            cfg = {**cfg, "freeze": validate_freeze(
                freeze_cfg, cfg["name"], cfg["mode"])}
        except ValueError as e:
            sys.exit(str(e))
    # shake/velocity/freeze/glitch/flash/dark heroes (absent -> empty,
    # split mode already rejected hero presets above)
    if layout_cfg:
        hero_plan = {"shake_slots": [], "velocity_slots": [],
                     "freeze_slots": [], "glitch_slots": [],
                     "flash_slots": [], "dark_slots": [],
                     "warnings": [], "demoted": []}
    else:
        try:
            hero_plan = plan_heroes(cfg, plan, period, trans,
                                    freeze_slots=explicit_freeze)
        except ValueError as e:
            sys.exit(str(e))
    seg_lens = [total] * n_clips if layout_cfg else \
        [slot_durs[i] + (trans if 0 < i < n_clips - 1
                         else trans / 2)
         for i in range(n_clips)]
    vel_by_slot = {e["slot"]: e for e in hero_plan["velocity_slots"]}
    slot_source_lens = [vel_by_slot[i]["_source_needed_s"]
                        if i in vel_by_slot else seg_lens[i]
                        for i in range(n_clips)] \
        if vel_by_slot else None
    chosen = pick_clips(a, n_clips, max(slot_durs) + trans,
                        slot_source_lens=slot_source_lens,
                        velocity_slots=vel_by_slot.keys())
    if layout_cfg:
        for c in chosen:    # cells play from clip start, under covers
            c["start"] = 0.0
    still_slots = annotate_still_slots(chosen)
    try:
        demote_still_heroes(hero_plan, chosen)
    except ValueError as e:
        sys.exit(str(e))
    vel_by_slot = {e["slot"]: e for e in hero_plan["velocity_slots"]}
    shake_by_slot = {e["slot"]: e for e in hero_plan["shake_slots"]}
    freeze_by_slot = {e["slot"]: e for e in hero_plan["freeze_slots"]}
    glitch_by_slot = {e["slot"]: e for e in hero_plan["glitch_slots"]}
    flash_by_slot = {e["slot"]: e for e in hero_plan["flash_slots"]}
    dark_by_slot = {e["slot"]: e
                    for e in hero_plan.get("dark_slots", [])}
    try:
        adjust_velocity_starts(hero_plan, chosen)
    except ValueError as e:
        sys.exit(str(e))
    heroes_set = cfg.get("shake") is not None \
        or cfg.get("velocity") is not None \
        or cfg.get("freeze") is not None \
        or cfg.get("glitch") is not None \
        or cfg.get("flash") is not None \
        or cfg.get("dark") is not None
    overlay_cfg = cfg.get("overlay")   # validated in load_preset
    ov_warnings = overlay_warnings(overlay_cfg)  # confetti/retro/vhs/aura caps
    clip_order_mode = "split-ordered" if layout_cfg else \
        "duo" if a.duo else \
        "ordered" if a.clips_ordered else "legacy"
    layout_report = None
    if layout_cfg:
        layout_report = {
            **layout_cfg, "reveal_mode": "cover-black",
            "cells": [{**cell, "clip": chosen[i]["path"],
                       "still": chosen[i]["still"],
                       "reveal_t": round(cell["reveal_index"] * period, 3)}
                      for i, cell in enumerate(cells)],
            "clips_unused": split_unused}
    clip_order = [{"slot": c.get("slot", i), "side": c.get("side"),
                   "source_index": c.get("source_index"),
                   "path": c["path"], "still": c["still"],
                   "kind": c["kind"]} for i, c in enumerate(chosen)]
    lines = parse_lines(a.lines_file, total, cfg["text"].get("hook_s", 2.2))
    slots_desc = (f"split {plan['slot_beats'][0]:g} beats whole-duration"
                  if layout_cfg else
                  f"pattern={pattern} slots_beats={plan['slot_beats']}"
                  if pattern else f"{clip_dur:.3f}s/slot")
    print(f"template={cfg['name']} mode={cfg['mode']} bpm={bpm:.2f} "
          f"period={period:.4f}s {slots_desc} clips={n_clips} "
          f"total={total:.2f}s audio_start={audio_start:.3f}s "
          f"transition={trans:.2f}s lines={len(lines)} "
          f"clip_order={clip_order_mode} still_slots={still_slots} "
          f"encode={encode_mode(a.master)}"
          + (f" layout={layout_cfg['type']} gutter={layout_cfg['gutter']} "
             f"reveals={[c['reveal_t'] for c in layout_report['cells']]} "
             f"unused_clips={len(split_unused)}" if layout_cfg else "")
          + (f" shake_slots={[e['slot'] for e in hero_plan['shake_slots']]}"
             f" velocity_slots="
             f"{[e['slot'] for e in hero_plan['velocity_slots']]}"
             f" freeze_slots="
             f"{[e['slot'] for e in hero_plan['freeze_slots']]}"
             f" glitch_slots="
             f"{[e['slot'] for e in hero_plan['glitch_slots']]}"
             f" flash_slots="
             f"{[e['slot'] for e in hero_plan['flash_slots']]}"
             f" dark_slots="
             f"{[e['slot'] for e in hero_plan.get('dark_slots', [])]}"
             if heroes_set else "")
          + (f" overlay={overlay_cfg['type']}@{overlay_cfg['opacity']:g}"
             if overlay_cfg is not None else "")
          + (f" overlay_warnings={ov_warnings}" if ov_warnings
             else ""))

    # ---- filter graph: segments -> xfade chain (centers on beats) -> text
    inputs, filters = [], []
    bw_ratio = cfg.get("bw_first_ratio", 0)
    for i, c in enumerate(chosen):
        length = seg_lens[i]
        if c["still"]:
            # single frame in; zoompan d= generates the slot's frames
            inputs += ["-i", c["path"]]
        else:
            # velocity heroes consume source_needed of input to fill
            # exactly `length` of output; freeze heroes consume only
            # their moving portion (tpad clones the held frame);
            # everyone else takes length
            in_t = vel_by_slot[i]["_source_needed_s"] \
                if i in vel_by_slot else \
                freeze_by_slot[i]["_moving_s"] \
                if i in freeze_by_slot else length
            inputs += ["-ss", str(c["start"]), "-t", f"{in_t:.3f}",
                       "-i", c["path"]]
        bw = False if layout_cfg else i < round(n_clips * bw_ratio)
        # split: each clip normalized to its CELL, not the canvas
        seg_w = cells[i]["w"] if layout_cfg else W
        seg_h = cells[i]["h"] if layout_cfg else H
        filters.append(segment_filter(i, length, cfg, seg_w, seg_h, bw,
                                      still=c["still"],
                                      shake=shake_by_slot.get(i),
                                      velocity=vel_by_slot.get(i),
                                      freeze=freeze_by_slot.get(i),
                                      glitch=glitch_by_slot.get(i),
                                      flash=flash_by_slot.get(i),
                                      dark=dark_by_slot.get(i)))
    if layout_cfg:
        # xstack needs one pixel format; then gutter fill + covers
        filters += [f"[v{i}]format=yuv420p[c{i}]" for i in range(n_clips)]
        stack, cur = split_stack_filters(cells, period,
                                         layout_cfg["gutter_color"])
        filters += stack
    else:
        cur = "v0"
        for i in range(1, n_clips):
            center = centers[i - 1]  # slot boundary, on beat grid
            tr = cfg["transitions"][(i - 1) % len(cfg["transitions"])]
            filters.append(f"[{cur}][v{i}]xfade=transition={tr}:"
                           f"duration={trans:.3f}:offset={center - trans / 2:.3f}[x{i}]")
            cur = f"x{i}"
    if cfg.get("blur_open_s"):
        # gblur sigma is a constant (no per-frame expression); blur holds,
        # then clears on the reveal cut — the outfit-change opening look.
        filters.append(f"[{cur}]gblur=sigma=18"
                       f":enable='lt(t,{cfg['blur_open_s']})'[blur]")
        cur = "blur"
    if cfg.get("border"):
        b = cfg["border"]
        bw_px = max(4, int(b.get("width", 18) * W / 1080))
        filters.append(f"[{cur}]drawbox=x=0:y=0:w=iw:h=ih:"
                       f"color={b.get('color', 'white')}@0.9:t={bw_px}[bord]")
        cur = "bord"
    # whole-canvas overlay once, under the text layer (absent/null/
    # opacity=0 adds no filter: legacy graph unchanged)
    ov_filters, cur = overlay_filters(cur, overlay_cfg, W, H)
    filters += ov_filters
    cur, tfilters = text_filters(cur, cfg, a, total, lines, font, W, H)
    filters += tfilters
    filters.append(f"[{cur}]format=yuv420p[vout]")

    # ---- audio: music (+ bass) loudnormed, or voice over ducked music
    au = cfg["audio"]
    music_idx = n_clips
    inputs += ["-ss", f"{audio_start:.3f}", "-t", f"{total:.3f}",
               "-i", str(Path(a.audio).expanduser())]
    af_music = []
    if au.get("bass_boost_db"):
        af_music.append(f"bass=g={au['bass_boost_db']}")
    af_music.append(f"volume={au.get('music_volume', 1.0)}")
    af_music.append(f"afade=t=in:d=0.15,afade=t=out:st={total - 0.7:.2f}:d=0.7")
    if a.voice:
        inputs += ["-t", f"{total:.3f}", "-i", str(Path(a.voice).expanduser())]
        filters.append(f"[{music_idx}:a]{','.join(af_music)}[mus]")
        filters.append(f"[{music_idx + 1}:a]aresample=48000,"
                       f"apad=whole_dur={total:.3f}[voc]")
        filters.append("[mus][voc]sidechaincompress=threshold=0.02:ratio=9:"
                       "attack=20:release=300[duck]")
        filters.append("[duck][voc]amix=inputs=2:duration=first:normalize=0,"
                       "loudnorm=I=-14:TP=-1:LRA=11[aout]")
        amap = "[aout]"
    else:
        filters.append(f"[{music_idx}:a]{','.join(af_music)},"
                       f"loudnorm=I=-14:TP=-1:LRA=11[aout]")
        amap = "[aout]"

    cmd = ["ffmpeg", "-y", "-v", "error", *inputs,
           "-filter_complex", ";".join(filters),
           "-map", "[vout]", "-map", amap,
           *encode_args(total, out, master=a.master, preset=a.preset)]
    if a.dry_run:
        print(json.dumps({**report_header(cfg),
                          "encode_mode": encode_mode(a.master),
                          "bpm": round(bpm, 2),
                          "beats_pattern": pattern,
                          "slot_beats": plan["slot_beats"],
                          "slot_durations_s": [round(d, 3) for d in slot_durs],
                          "clip_order_mode": clip_order_mode,
                          "clip_order": clip_order,
                          "still_slots": still_slots,
                          **({"layout": layout_report} if layout_cfg
                             else {}),
                          **({"overlay": overlay_cfg}
                             if overlay_cfg is not None else {}),
                          **({"overlay_warnings": ov_warnings}
                             if ov_warnings else {}),
                          **(hero_report(hero_plan) if heroes_set else {}),
                          "clips": chosen, "centers_s": centers,
                          "lines": lines, "total_s": round(total, 2)}, indent=2))
        print("filter_complex:\n" + ";".join(filters))
        return
    r = run(cmd)
    if r.returncode != 0:
        sys.exit("render failed:\n" + r.stderr[-3000:])

    # ---- cover + contact sheet + verify report
    cover = out.with_name(out.stem + "-cover.jpg")
    cf = f"scale={W}:{H}"
    if font and a.title:
        cf += (f",drawtext=fontfile={font}:text='{esc(a.title)}':"
               f"fontsize={max(24, int(100 * W / 1080))}:fontcolor=white:"
               f"borderw=4:bordercolor=black@0.7:x=(w-text_w)/2:y=h*0.80")
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, total - 1.0):.2f}",
         "-i", str(out), "-frames:v", "1", "-vf", cf, "-q:v", "3", str(cover)])
    sheet = out.with_name(out.stem + "-sheet.jpg")
    if layout_cfg:      # one tile per beat: reveal sequence visible
        sheet_interval = period
        sheet_tiles = max(2, min(8, int(round(total / period))))
    else:
        sheet_interval, sheet_tiles = clip_dur, n_clips
    run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf",
         f"fps=1/{sheet_interval:.3f},scale=270:480,tile={sheet_tiles}x1",
         "-frames:v", "1", "-q:v", "4", str(sheet)])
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
    offset_ms = ((ogrid["phase"] + period / 2) % period - period / 2) * 1000
    report = {**report_header(cfg),
              "encode_mode": encode_mode(a.master),
              "out": str(out), "cover": str(cover),
              "sheet": str(sheet), "duration_s": round(info["duration"], 2),
              "width": info["width"], "height": info["height"],
              "bpm_measured": round(bpm, 2), "audio_start_s": round(audio_start, 3),
              "beats_per_clip": bpc, "beats_pattern": pattern,
              "slot_beats": plan["slot_beats"],
              "slot_durations_s": [round(d, 3) for d in slot_durs],
              "transition_s": trans,
              "transition_centers_s": centers,
              "beat_offset_ms": round(offset_ms, 1),
              "mean_volume_db": mean_db, "max_volume_db": max_db,
              "clip_order_mode": clip_order_mode, "clip_order": clip_order,
              "still_slots": still_slots,
              **({"layout": layout_report} if layout_cfg else {}),
              **({"overlay": overlay_cfg}
                 if overlay_cfg is not None else {}),
              **({"overlay_warnings": ov_warnings}
                 if ov_warnings else {}),
              **(hero_report(hero_plan) if heroes_set else {}),
              "lines": lines, "clips": chosen,
              "render_total_s": round(time.time() - t0, 1)}
    out.with_suffix(".json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("clips", "lines", "clip_order")}, indent=2))


if __name__ == "__main__":
    main()
