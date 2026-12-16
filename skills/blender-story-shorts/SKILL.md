---
name: blender-story-shorts
description: Narrated 3D animated story Shorts rendered for real in headless Blender (vertical 9:16 default; 16:9, 1:1, 4:5 on request). Story script, voiceover with word timings, rigged characters retargeted from the bundled CC0 Quaternius animation library (43 clips), sets, camera shots, head-marker story device, particles, word captions, music/SFX mix, finished MP4. Use whenever the user wants an animated story short/reel, a 3D cartoon episode, an "In this world..." story, or asks to animate characters/build a scene in Blender. Rewritten in full 2026-12-14 for this machine (Ubuntu 24.04, 4 CPU, ~7.8 GB RAM, no GPU expected); upstream original kept verbatim in SKILL.original.md; file-by-file audit in INVENTORY.md.
---

# Blender Story Shorts — full skill, adapted to this machine

You are director, animator and editor. Output is a finished MP4 rendered by
Blender headless — no OBS, no manual editing, no screen recording. Everything
is a Python story script Blender runs, so it is repeatable: change a line,
rebuild, re-render only what changed.

**Honesty rule (non-negotiable):** a PIL/code-drawn preview is never called a
Blender render. Label previews `*_PREVIEW-not-blender.mp4`, burn in a
"PREVIEW - render in Blender for final" banner + watermark, and say plainly
which file is the real render. The user asked for the real version; deliver
the real render or say exactly what blocks it.

## 0. Machine facts and hard constraints (this VM)

- Ubuntu 24.04, 4 CPUs, ~7.8 GB RAM, Python 3.12.3, ffmpeg/ffprobe present.
- No GPU expected: Eevee runs on CPU here. Keep renders small and short:
  **540×960, 24 fps, Eevee 32 TAA samples final / 270×480 @ 12 samples
  preview** (that is what `kit.finish` does when `resolution=(540,960)`).
  A ~15 s story = ~372 frames. Expect minutes-to-tens-of-minutes on CPU;
  never promise a time you have not measured. Run renders in the background
  and report progress from frame files on disk, not from hope.
- **Blender version matters.** Upstream needs **Blender 4.4+ (tested on 5.2)**:
  kit.py uses 4.4+ action slots, the 5.x compositor node-group API (guarded
  by try/except), `BLENDER_EEVEE`, Principled "Emission Color"/"Subsurface
  Weight". Before any render: `blender --version`. If it is < 4.4 (stock
  Ubuntu 24.04 apt Blender is older — verify, do not assume), do not debug
  kit.py against it; get an official Blender 4.4+/5.x Linux tarball instead.
  Installing Blender needs the user's go-ahead if it was not already given.
- Voice venv: `~/workspace/your_files/skill-videos/.venv` has Piper TTS
  (`piper`/`piper-tts`, voice `voices/en_US-lessac-medium.onnx` alongside).
  That is this machine's free voice. Kokoro (upstream default) is an
  alternative, not installed by default here.
- Workbench fallback: if Eevee CPU rendering proves too slow or crashes on
  this VM, a Workbench render (`sc.render.engine='BLENDER_WORKBENCH'` — a
  one-line change after `kit.setup`, before `finish`, or patch finish) is
  much faster but flat-shaded: no emission glow, no sky. Use it only as a
  motion/framing check or with the user's OK, and label it. **Unverified on
  this machine** until someone runs it.

## 1. Folder layout

```
scripts/kit.py            core toolkit every story imports (722 lines) — read docstrings
scripts/rig.py            skeleton detection + retargeting (meshy/mixamo/ual)
scripts/voiceover.py      free Kokoro voice + whisper word alignment
scripts/vo_elevenlabs.py  optional PAID ElevenLabs voice (approval + key rules §9)
scripts/vo_common.py      narration parsing / caption chunks (also writes CineCaps.lua — ignore here)
scripts/captions.py       word-timed .ass captions (Zack D. look)
scripts/finish.py         frames -> MP4 (captions + VO/music/SFX mix + sheet)
scripts/stills.py         render chosen seconds from a built .blend
scripts/preview_render.py local PIL preview renderer (NOT Blender; §10)
assets/animations/UAL1_Standard.glb   43 CC0 clips, Quaternius UAL Standard (7.6 MB)
assets/animations/UAL_LICENSE.txt     CC0 1.0
templates/story_template.py           start every story from this (49 lines)
examples/one_spell/                   complete 17-shot worked example (models NOT included)
references/clips.md  assets.md  gotchas.md   read gotchas before writing shots
SKILL.original.md                     upstream skill, verbatim — do not edit
INVENTORY.md                          audit of every file + kit API surface
```

Project folder per story:
```
<project>/story.py  script.md  voiceover.txt  vo.mp3  vo_timing.json  mix.json
<project>/assets/   rigged characters + props (.glb/.fbx) — or none, primitive cast (§5.4)
<project>/clips/    optional extra animations (Mixamo FBX, In Place, Without Skin)
<project>/out/      build output: <name>.blend + f_0001.jpg ... frames
```

## 2. Story first — the user's reel formula + the skill's format

Confirm scope/format in one short line before generating (the user steers in
short directives; do not build on a fragment). Default here: **one short
reel, 9:16, ~15 s at 540×960** unless the user asks for the full 45–60 s
Short or landscape.

Merge both formulas — they agree with each other:

1. **Hook in the first 2 seconds.** "In this world, [everyone has X]" +
   the visible device over every head (star, spark, number, heart) in frame 1.
2. **Rule + cost** in line 2 ("Spend it, and it goes dark forever").
3. **Others waste it** in quick funny beats; hero is different, gets mocked.
4. **A beat every 5–10 s** (this user: dopamine beat, nobody scrolls).
   One shot per narration line; split long lines into two shots.
5. **Danger → hero spends their one thing** for someone else.
6. **Cliffhanger / Part 2 ending** (this user) and/or one-line moral echoing
   the opening (upstream). A second star appearing beats a lecture.
7. **Character consistency is locked:** one dominant colour per character,
   same look/heights in every shot and every part. Reuse the cast table
   verbatim across episodes. Faces do not change expression — emotion comes
   from bodies, framing, music, narration.
8. **Dialogue/voice first, music low underneath.** No trending song needed.

Write the story around what the animation library does well (§6), not the
other way round. Strong: walk/run/sprint, sit+talk, kneel-build, push,
flinch, fall, roll, dance/celebrate, spell-cast, crouch in fear. Weak/avoid:
swim, dive, climb, hug, point, cry, hand-contact you cannot measure.

`script.md` shape (see `examples/one_spell/script.md`): title, **Device:**,
**Sets:**, `## Narration` numbered lines (full Short: 15–18 lines, ~120
words, 45–55 s; this machine's short reel: ~7 lines, ~15 s), `## Cast`
(name, age, look, dominant colour, height in m), shot list. Wrap caption
keywords in `*asterisks*` — vo_common turns them into CAPS caption words.
Show format/script/cast/asset list (and any credit/cost estimate) and get
approval before spending anything (Forge credits, paid voice).

## 3. Voice first — timings drive every cut

**Voice-first rule:** record/generate the voiceover and get line timings
BEFORE finalising shot times. Every shot cuts on a narration line start
(`T[i]`). Never animate to guessed timings and stretch audio after.

Options, in order on this machine:

1. **Piper (installed here, free, local):**
   `~/workspace/your_files/skill-videos/.venv/bin/piper -m ~/workspace/your_files/skill-videos/voices/en_US-lessac-medium.onnx -f vo.wav < voiceover.txt`
   then `ffmpeg -i vo.wav -b:a 160k vo.mp3`. Piper gives no word timings:
   build `vo_timing.json` per line (speak line-by-line for exact line
   starts, or measure with ffprobe per line) and synthesise proportional
   `words` arrays — **captions.py crashes without `words`** (§8).
   Exact Piper flags: verify with `piper --help` on first use. *(Unverified
   in this rewrite — the venv and voice file exist; the command was not run.)*
2. **Kokoro (upstream free default):**
   `python scripts/voiceover.py script.md --out <project> --voice am_michael`
   (voices am_michael/am_onyx/am_fenrir/bm_george/bm_fable/af_heart, blends
   `"am_michael:0.6,am_onyx:0.4"`; `--speed 1.12 --gap 0.3 --names Leo,Mia`).
   Needs `pip install kokoro-onnx soundfile faster-whisper` (Python
   3.10–3.12; this VM has 3.12) and downloads ~350 MB model to
   `~/.cache/kokoro` on first run. Writes vo.mp3, vo.wav, vo_timing.json
   with real word timings (whisper-aligned, proportional fallback).
3. **ElevenLabs (paid, optional):** §9 rules. Command:
   `python scripts/vo_elevenlabs.py script.md --out <project> [--voice <id>] [--speed 1.08]`
   with `ELEVENLABS_API_KEY` env or `--key-file`. Long scripts chunk
   automatically (2,500 chars), timings offset and joined.

`vo_timing.json` format (all routes must produce this):
```json
[{"text": "In this world...", "start": 0.0, "end": 2.2,
  "words": [["In",0.0,0.13],["this",0.13,0.38], ...]}, ...]
```
If climax lines are crammed, insert silence instead of re-recording: split
vo.mp3 with ffmpeg `atrim` + `anullsrc` + `concat` at the gap and add the
same offset to every timing after it.

Loudness: normalise the final mix to about −14 LUFS integrated
(`ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 ...` two-pass if
quality matters) and check with `volumedetect`. Voice must sit clearly
above music (music volume 0.18–0.24 in mix.json is the proven range).

## 4. Assets — characters and props

- **Route A, ForgeGUI (upstream preferred, if connected):** characters via
  `generation_model_3d` (`pose_mode:"t-pose"`, `quality:"high"`, one shared
  `game_style` "stylized Pixar-like 3D animated film character", prompt:
  full body, age, hair, outfit colours, shoes, T-pose, symmetrical), check
  thumbnail, then `generation_rig_3d`, download `rigged_glb` into `assets/`.
  Props: same tool without pose_mode, "single object, no background",
  download `model_urls.glb`. Music/SFX via Forge generation too. Each
  character costs model+rig credits — estimate first, approval first,
  launch jobs in parallel. **Check the connector actually exists here
  before promising this route.**
- **Route B, bring your own:** rigged humanoid .glb/.gltf/.fbx with a
  Mixamo, Forge/Meshy or UE-mannequin skeleton (rig.py detects from bone
  names; ≥12 canonical bones must match). Mixamo: FBX Binary, **With Skin**,
  T-pose. Pink render = textures not embedded. Props: any .glb/.fbx
  (Sketchfab CC, Kenney, Quaternius, Poly Haven) — mind licences if
  monetised. Extra animations: Mixamo FBX **Without Skin + In Place** into
  `clips/`; file name = clip name; name contains "loop" → repeats.
- **Route C, primitive cast (this machine's proven fallback):** build
  characters/props from Blender primitives in story.py (cylinder body,
  sphere head/hair, cylinder arms/legs, ico-sphere star) parented to an
  Empty root per character, one dominant shirt colour each, key roots/arms/
  stars directly with `kit.key`. No external models, renders anywhere,
  reads clearly at 540×960. This is what the one-star package does.
  Upgrade to Route A/B later keeping the same `T[]` shot times.
- Scale: kids 1.0–1.6 m, adults 1.7–1.85 m, houses 7–9 m, lamps 3.5 m,
  benches 0.95 m (seat ~0.45 m), sleds 1.5 m. Clone props (`clone()` shares
  mesh data). Each story location gets its own patch of world (street at
  0,0; park at 45,−26) and you cut between them.

## 5. Writing story.py — template structure

Copy `templates/story_template.py` to `<project>/story.py`. Its skeleton:

```python
import bpy, sys, os, math, json
from mathutils import Vector, Euler
SKILL = r"<SKILL_DIR>"                      # absolute path of this skill folder
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import kit
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT, MODE = (argv + ["out", "build"])[:2]   # build | preview | final
ASPECT = "9:16"
A = lambda f: os.path.join(HERE, "assets", f)
VO = json.load(open(os.path.join(HERE, "vo_timing.json")))
T = [ln["start"] for ln in VO] + [VO[-1]["end"] + 1.3]   # shot cuts land on T[i]
kit.setup(end_t=T[-1], out_dir=os.path.join(HERE, OUT), mode=MODE, aspect=ASPECT)
from kit import *
load_library(os.path.join(SKILL, "assets", "animations", "UAL1_Standard.glb"),
             extra=[os.path.join(HERE, "clips")])
USED = ["Idle_Loop", "Idle_Talking_Loop", "Walk_Loop"]   # every clip anyone plays
CAST = {"Hero": ("hero.glb", 1.45)}                     # name -> (file, height m)
for n, (fn, h) in CAST.items(): add_character(n, A(fn), h, USED)
sky(sun_elevation=16, sun_heading=150)
ground(snow_material(), flat_spots=[(0, 0, 10)])
# ... props, markers, then one shot block per narration line ...
finish("story")
```

**This machine's settings** (replace the setup line):
```python
kit.setup(end_t=T[-1], out_dir=os.path.join(HERE, OUT), mode=MODE,
          fps=24, resolution=(540, 960))   # final 540x960@32 samples; preview 270x480@12
```
Upstream defaults are 30 fps, 1080×1920 final. Do not use those here
without telling the user the render-time cost. `aspect=` accepts
"9:16" (1080×1920), "16:9" (1920×1080), "1:1", "4:5" (1080×1350);
`resolution=(w,h)` overrides.

Always `python3 -m py_compile story.py` before handing over or rendering.
Note py_compile cannot catch bpy/kit runtime errors — first build is the
real test (§7).

## 6. kit.py API in detail

All times are seconds on the voiceover timeline. `F(t) = round(t*FPS)+1`
converts to frames. `from kit import *` after `kit.setup(...)` brings in
everything below plus globals `sc` (scene), `rnd` (seeded Random), `SKY`,
`AWAY=Vector((0,0,-300))`, `HEIGHT`, `CLIPS`, `cam/target`.

### 6.1 Setup, import, place, materials, world

| Call | Meaning |
|---|---|
| `setup(end_t, out_dir, mode="preview", fps=30, seed=7, aspect="9:16", resolution=None)` | Reset to empty factory scene, set fps/frame range, build camera rig. Mode: build/preview/final. |
| `import_any(path)` | Import .glb/.gltf/.fbx; removes glTF bone-shape icospheres; **switches quaternion rotation to Euler** (else rotation keys silently do nothing). Always import through this. |
| `bbox(objs)` | World bounding box `(min, max)` Vectors of mesh objects. |
| `place(objs, size, loc, rot_z=0, axis="z")` | Scale so extent along axis = size metres, rotate rot_z **radians**, stand base on loc. Returns roots. |
| `prop(path, size, loc, rot_deg=0, axis="z")` | `import_any` + `place`; returns `(objs, roots)`. Forge props arrive at arbitrary scale/facing (front usually −Y) — check with a still. |
| `clone(roots, loc, rot_z=0, scale=1)` | Linked duplicate hierarchy, shared mesh data; rot_z radians added to original. Dozens of trees stay cheap. |
| `mat(name, color, rough=0.5, emit=None, strength=0, alpha=1)` | Principled material; color/emit are linear RGB tuples. |
| `snow_material()` / `grass_material()` | Noise-bump snow / noise-ramp grass. |
| `ground(material, size=260, center=(0,0), flat_spots=[(x,y,r)], bumps=0.35)` | 160×160 grid, cloud-displaced dunes kept flat inside flat_spots. Landscape: `size=600`+ or the world's edge shows. |
| `sky(sun_elevation=8, sun_heading=150, strength=0.3, sun_energy=5, sun_color, tint=None)` | Nishita sky + sun + cool fill, golden hour default. Returns `SKY` dict: key `SKY['mix']` 0→~0.88 to blend to tint colour (default purple — magic/night), `SKY['bg']` strength, `SKY['sun']` light data (key its color). |
| `key_socket(sock, frame, value)` | Key a shader socket default_value. |
| `point_light(loc, energy=60, color, name="Lamp")` | Point light, soft shadows. Many point lights can overflow the shadow pool; finish() raises it. |

### 6.2 Keys and interpolation

`key(obj, frame, loc=None, rot=None, scale=None, interp='LINEAR')` — values
are **absolute** (scale=1.0 on a 0.17-scaled primitive makes it ~6× bigger;
this exact bug was in the one-star package, §11). `interp` names the
segment **after** the key: `LINEAR`, `CONSTANT`, `EASE` (sine in-out),
`EASEIN`, `EASEOUT`. Objects with no key before a later key **hold the
first key's value backwards to frame 1** — always key initial states at
t=0 (arms down, stars lit, props parked at AWAY). `finish()` finalises
interpolation: camera/lens CONSTANT-stepped per shot, lights linear
(step if `ld["step"]`), objects per recorded interp (default CONSTANT).

### 6.3 Animation library, cast, acting

- `load_library(ual_glb, extra=[files_or_folders])` — registers every action
  as a clip; source meshes deleted, source armature `hide_render=True`
  only (**never hide_viewport** — hidden rigs never evaluate and every
  retarget bakes a frozen T-pose). Extra file with one action → clip named
  after file; several → `<file>_<action>`. Measures each clip's ground
  speed from planted feet. Prints `LIBRARY <n> clips`.
- `add_character(name, path, height, clips)` — import, bake object
  transforms (Mixamo FBX arrives rotated/scaled 0.01), retarget each listed
  clip onto the character (rig.py), scale to height metres, measure hip
  height/head offset, calibrate sit + push contact. **List every clip the
  character will ever play** — `act()` on an unlisted clip KeyErrors at
  NLA build. Retargeting is per character per clip: keep USED lists tight
  on this CPU (one_spell uses 18 clips × 5 characters).
- `act(name, clip, t0, t1=None, blend=0.18, offset=0, scale=1)` — schedule a
  clip; names containing "loop" repeat until t1/next act, one-shots hold
  last frame. `blend` crossfade seconds, `offset` start into clip (use it
  so a group idles out of sync), `scale>1` slows down. Acts are collected
  and built into NLA strips by `finish()` — order of act() calls does not
  matter, t0 does.
- `pose(name, t, loc, yaw_deg=0, pitch_deg=0, roll_deg=0, interp='CONSTANT')`
  — place root; **yaw 0 faces −Y**; interp = how it moves to its NEXT pose.
  Teleport at hard cuts is fine and expected.
- `away(name, t)` — park at (0,0,−300). Park everyone not in the set;
  never place a camera where a parked/standing character is.
- `face(frm, to)` → yaw deg to face a point; `fwd(yaw)` → forward Vector;
  `rot2(v, yaw)` rotate a Vector around Z.
- `walk_to(name, clip, t0, a, b, then="Idle_Loop", speed_scale=1)` — moves
  a→b at the clip's measured foot speed (no foot skating), plays clip, then
  `then`; returns arrival time. `speed(name, clip)` = m/s on that character.
  Root motion is NOT in the clips — locomotion is always pose/walk_to.
- `head_pos(name, base, frac=0.93)` — approx head point for camera looks.

### 6.4 Measured contact (never guess offsets)

- `seat = measure_seat(bench_objs, center, facing_deg)` → `(seat_top_z, back_edge)`,
  raycast-probed. `sit_root(name, seat, along=0, yaw_deg=0)` → root position
  that truly sits; `sit_head(name, seat, along, yaw)` for camera looks.
  Kids dangle legs on benches — fine. `Sitting_Exit` from a raised root
  looks wrong: cut away, start next shot standing.
- `pusher_root(name, yaw_deg, ball_center, radius, ground_z=0)` → root so
  Push_Loop hands touch the ball.

### 6.5 Head-marker story device

```python
LIT  = mat("SparkLit", (1,.9,.6), emit=(1,.78,.38), strength=22)
DARK = mat("SparkDark", (.05,.05,.06), rough=.35)
marker("Leo", {"lit": LIT, "dark": DARK}, light=(1.0,0.8,0.45))
marker_state("Leo", 0, "lit")                      # initial state at t=0, always
marker_state("Leo", t_spend, "dark", pop=True)     # pop = scale 1.8 -> 1.0
marker_flicker("Leo", t0, t1, "lit", "dark")       # ends on "dark", with pop
```
States are ico-spheres parented by COPY_LOCATION to the head bone tail, or
text: `{"9": ("text", "9", mat), "8": ("text", "8", mat)}` (track-to camera,
Arial Black if found). `light=` adds a per-head point light keyed on/off
with lit/dark. Primitive-cast stories do the same job manually: lit star +
dark twin, `hide_render` keyed (material swaps cannot be keyframed simply).

### 6.6 Effects

- `burst(name, loc, t, count, size, speed, color, life=40, gravity=1,
  radius=0.3, dur=0.15, normal=(0,0,1), glow=3, rand=0.6, brown=0)` —
  one-off particle burst (sparkles/puffs/splash). Sizes are metres:
  glitter 0.014–0.02, puffs 0.03–0.05; bigger reads as hail. `life` is
  frames. Aim with `normal=` (e.g. `fwd(yaw)+Vector((0,0,.15))` for a beam).
- `flash(name, loc, t, energy=3000, color, decay=0.6, size=1)` — point-light
  pop at t, decaying to 0.
- `falling(name, center, size, height=16, density=8, flake=0.012, color,
  glow=1.5, start=None, gravity=0.015, life=500)` — snow/glitter/petals;
  pre-simulated from ~10 s before frame 1 (or `start=`) so shot 1 is not
  empty sky. Particle counts scale with area×density — watch CPU/RAM.

### 6.7 Camera

`shot(t0, t1, cam_from, cam_to, look_from, look_to, lens=35, fstop=2.8,
ease='EASE')` — hard cut at t0, camera dollies cam_from→cam_to while the
look target moves look_from→look_to; DOF focuses on the target.
**Lens is horizontal in every aspect** (kit sets sensor_fit HORIZONTAL,
sensor_width 30; otherwise 9:16 sees a ~25° sliver): 24 wide, 35 medium,
45+ close. In 9:16 keep subjects within ~20° of the look-at point. In 16:9
the frame is short — pull back / lower look-at or heads crop; use width
for two-shots. Switching a story 9:16→16:9 is not free: re-frame every
shot and enlarge the ground. Big effects read best from behind the hero
toward the target, fstop 4–6. Check nobody stands between camera and
subject (camera inside a bystander's head is the classic failure).

### 6.8 finish() — build, save, render

`finish(name="story", exposure=-0.3, look='AgX - Punchy', glow=True)`:
builds NLA, finalises interpolation, Eevee, AgX, shadow pool 1024,
compositor Fog-Glow glare (guarded try/except), saves `OUT/<name>.blend`,
prints `BUILD DONE`. Mode behaviour:

| Mode | Resolution | TAA samples | Renders? |
|---|---|---|---|
| build | RES/2 (in .blend) | 12 | No — build+save only, seconds |
| preview | RES/2 | 12 | Yes |
| final | RES | 32 | Yes |

Frames: JPEG q92, `OUT/f_####.jpg`, `use_overwrite=False` +
`use_placeholder=True` → **existing frames are skipped** (resumable;
several Blender processes can share one sequence). Normal run clears old
`f_*` first; `--resume` in argv keeps finished frames and re-renders empty
placeholders. If you render by hand with `-a`, delete old frames first.

## 7. rig.py — skeletons and retargeting (you rarely call it directly)

Supported rigs, auto-detected from bone names (`detect(arm)`, needs ≥12 of
22 canonical bones): **meshy** (Forge/Meshy: Hips, Spine02/01, Spine, neck,
Head, LeftArm…), **mixamo** (mixamorig:Hips…, any prefix number), **ual**
(Quaternius/UE: pelvis, spine_01…, upperarm_l, ball_l…). `bone_map(arm)`
canonical→actual; `bone(arm, "head")` single lookup (marker uses it).
`retarget(src, tgt, action, scene, name)` bakes a new action frame by
frame: source bone rotation-delta from rest, applied to target after
rest-direction alignment (absorbs T-pose/A-pose differences); pelvis
translation copied relative to rest, scaled by hip-height ratio; world
matrices throughout, so 0.01-scaled Mixamo imports just work. New rig
types: add a column to `CANON`. Unrecognised skeleton raises ValueError
listing bone names — that message is the diagnosis, read it.

## 8. The 43 bundled clips (UAL1_Standard.glb, CC0)

In-place clips; `_Loop` repeats, others play once and hold last frame.
No baked root motion — `walk_to()` moves at measured foot speed.

| Clip | Good for |
|---|---|
| Idle_Loop / Idle_Talking_Loop | standing, listening / talking, teasing, arguing (offset= to desync) |
| Walk_Loop, Walk_Formal_Loop | walking (formal = stiff, upright) |
| Jog_Fwd_Loop / Sprint_Loop | running to someone (speed_scale=0.8 for kids) / panic, hero dash |
| Crouch_Idle_Loop / Crouch_Fwd_Loop | cowering, hiding, sled-riding, scared / sneaking |
| Dance_Loop | celebrating, laughing, showing off |
| Sitting_Enter/Idle_Loop/Talking_Loop/Exit | benches/chairs with measure_seat+sit_root |
| Fixing_Kneeling | kneel to build, repair, plant, comfort |
| PickUp_Table, Interact | pick up, press, hand over, pointing-ish |
| Push_Loop | pushing heavy things (pusher_root for hand contact) |
| Hit_Chest, Hit_Head | flinch, shock reaction |
| Death01 | fall backwards (comic knock-down / collapse) |
| Roll | tumble, crash landing, dodge |
| Jump_Start/Loop/Land | jumps — move root yourself along an arc |
| Spell_Simple_Enter/Idle_Loop/Shoot/Exit | casting, throwing energy (shoot ≈0.15 s in) |
| Pistol_*, Sword_Attack, Punch_Jab/Cross | action/fight beats |
| Idle_Torch_Loop | holding torch/lantern up (night, caves) |
| Driving_Loop | sitting and steering |
| Swim_Idle_Loop, Swim_Fwd_Loop | rough on stocky characters — avoid as hero beat |
| A_TPose | rest pose, not for shots |

Missing from free pack: pointing, waving, crying, hugging, clapping,
laughing-out-loud, sitting on ground → Mixamo clip into `clips/`
(or paid UAL Pro). Full table: `references/clips.md`.

## 9. Check, render, finish — exact commands for this machine

Run from the project folder. Replace `blender` with the real binary path
once installed; check `blender --version` ≥ 4.4 first (§0).

```bash
cd ~/workspace/your_files/skill-videos/blender-story-shorts   # example package

# 1. Build only (seconds): scene + .blend, no frames. Read any traceback, fix, repeat.
blender -b --factory-startup -P story.py -- out build

# 2. Stills: one mid-shot time per narration line + every contact moment.
blender -b out/one_star.blend -P ~/workspace/custom-skills/blender-story-shorts/scripts/stills.py -- out/stills 1 3 5.5 7.5 9.8 12 14.2
ffmpeg -y -pattern_type glob -i 'out/stills/s_*.jpg' -filter_complex tile=4x2 out/stills_sheet.jpg
#    ^ look at the sheet; fix framing/staging/scale/facing; rebuild; re-check changed shots.
#    Expect 2-4 rounds. Zoom crops when judging contact. Stills = half size, 8 samples.

# 3. Preview render (270x480, 12 samples) — motion/timing check.
blender -b --factory-startup -P story.py -- out preview

# 4. Final render (540x960, 24 fps, 32 Eevee samples). Background it; watch out/f_*.jpg count.
blender -b --factory-startup -P story.py -- out final
#    Resume a stopped/crashed final (finished frames kept):
blender -b --factory-startup -P story.py -- out final --resume
```

Then finish (captions + audio). **Frames dir is `out`, not `out/final`**
(kit writes frames directly into the OUT argument). **`--fps 24`** —
finish.py defaults to 30 and will silently retime a 24 fps render.

```bash
python3 ~/workspace/custom-skills/blender-story-shorts/scripts/finish.py \
  out one_star.mp4 --vo vo.mp3 --timing vo_timing.json --mix mix.json --fps 24 --sheet
```

- `finish.py FRAMES OUT.mp4 --vo vo.mp3 --timing vo_timing.json [--mix mix.json]
  [--fps N] [--no-captions] [--sheet]`: probes frame size, runs captions.py
  to `caps.ass` beside the output (relative path — libass breaks on
  Windows drive colons), encodes libx264 preset slow CRF 17 yuv420p,
  mixes VO + music + SFX (`amix normalize=0`, limiter 0.95), AAC 192k,
  `--sheet` writes `one_star_sheet.jpg` (1 fps tile). Look at the sheet.
- `mix.json`: `{"music":[{"file","start","end","volume"}...],
  "sfx":[{"file","t","volume"}...]}` — paths relative to mix.json; music
  fades ~1.5 s at both ends. **SFX key is `"t"`, not `"at"`** (finish.py
  does `s["t"]`; `"at"` KeyErrors — this bug was in the one-star package).
  Every named file must exist or omit `--mix` entirely.
- `captions.py vo_timing.json caps.ass [width height]`: 1–3 bold uppercase
  words, spoken word yellow, pop-in scale; vertical = lower-middle above
  Shorts UI, landscape = lower third. **Requires `words` arrays** in the
  timing file.
- No voice/music yet, plain encode:
  `ffmpeg -framerate 24 -start_number 1 -i out/f_%04d.jpg -c:v libx264 -pix_fmt yuv420p one_star_silent.mp4`
  (check actual first frame number in out/ first).
- Voice mux by hand (Piper wav + frames, loudness-normalised):
  `ffmpeg -framerate 24 -start_number 1 -i out/f_%04d.jpg -i vo.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest one_star.mp4`
  *(standard ffmpeg; verify stream lengths with ffprobe after.)*
- Long-form: render scene by scene from the .blend
  (`blender -b out/<name>.blend -s <first> -e <last> -a`), check each.

Verify every deliverable: `ffprobe` (size/fps/duration/streams), extract
frames at hook/mid/cliffhanger and look at them, `ffmpeg -af volumedetect`
for audio level. Confirm with the user before publishing anywhere.

## 10. Preview renderer (honest labelling)

`scripts/preview_render.py` (326 lines, local addition): PIL-drawn
isometric/blocky frames → ffmpeg rawvideo pipe, 540×960@24, captions,
synthesised chord music + whoosh/pop SFX (`make_audio`), banner
"PREVIEW - render in Blender for final" for 2.6 s then watermark
"PREVIEW - not Blender". It renders BOTH the Roblox golden-kite story and
the Blender one-star story, with **hardcoded** lines/timings/paths
(`~/workspace/your_files/skill-videos/...`), no CLI args, and **no voice**
— any Piper voice in a shipped preview was muxed outside this script.
Use it to check story beats/pacing while Blender installs/renders, or when
the user wants a fast look. Never present its output as the Blender
version, and keep the `_PREVIEW-not-blender` filename. Edit BLENDER_LINES/
BLENDER_DUR + `blender_frame()` for a new story; keep banner+watermark.

## 11. Worked example: one_spell (read before writing your own)

`examples/one_spell/story.py` (355 lines): "One Spell", 17 shots, 17
narration lines, last line ends 47.69 s, 9:16. Device: glowing spark over
every kid's head, dark forever when spent. Cast Leo 1.45 / Mia 1.08 /
Tyler 1.62 / Jake 1.47 / Max 1.52 m; 18 clips retargeted per character.
Models not included — `examples/one_spell/README.md` has the Forge prompt
for each of the 10 files (5 rigged characters, house/pine/lamp/bench/sled).

What it teaches, shot by shot: crane-in establishing group shot with
desynced idles (1); head_pos close-up on the marker (2); spell-cast helper
`cast()` = Enter→Idle→Shoot→Exit acts + burst + flash + marker_state dark
+ **sky tint/sun colour keyed purple and back at the cut** (3); sled
flight = keyed root path with pitch/roll + Crouch_Idle + Roll landing (4);
magic snowball projectile keyed hand→target + Death01 knock-down (5);
dance/idle-talk mockery (6); measured bench sitting via measure_seat/
sit_root (7, 17); over-shoulder mockery framing (8); snowman built by
scale-pop keys + puffs, split shot (9); two pushers with pusher_root,
hands on a growing snowball keyed every 0.1 s with rolling rotation (10);
ball-chase camera + Hit_Chest/Crouch reaction (11); sad fizzle — cast with
tiny grey burst because the spark is already dark (12); marker close-up →
Sprint_Loop at measured speed (13); beam burst aimed with normal=fwd(yaw),
900-particle glitter + 600 snow + huge flash (14); marker_flicker lit→dark
(15); falling glitter + walk_to jog (16); both sit on the bench, crane-up
ending (17). Sets: snowy street at origin, sled hill (solid bevelled
wedge, never a hollow plane) at x=45, cloned houses/pines/lamps,
point_light per lamp, three falling-snow volumes.

Commands (from examples/one_spell/): `-- out build`, `-- out final`,
`-- out_wide final 16:9` (builds; shots framed for 9:16),
`python ../../scripts/finish.py out out/one_spell.mp4 --vo vo.mp3 --timing vo_timing.json --mix mix.json --sheet`
(note: upstream example is 30 fps, so no --fps needed there).

## 12. Gotchas (each one cost a render — full list references/gotchas.md)

Blender API: quaternion-mode imports ignore Euler keys (use import_any);
hidden-viewport rigs bake frozen T-pose (hide_render only); 9:16 FOV sliver
(kit fixes sensor fit; lens = horizontal); aspect switch needs re-framing;
existing frames skipped (use_overwrite off — clear or --resume);
posed surface ≠ raw mesh (measure evaluated mesh); glTF UV-seam islands
are not stray parts (never delete by island size); clearing
animation_data.action wipes object keys (bone anim is NLA — leave active
action alone); action slots 4.4+ (`ad.action_slot = action.slots[0]`);
PNG pixels are sRGB (linearise for material colours); compositor glare
inputs are sockets, Type label "Fog Glow"; many marker point-lights can
overflow shadow pool (finish raises it).

Staging: measured contact only (sit_root/pusher_root); cut away from
Sitting_Exit; root motion not in clips (pose LINEAR / walk_to); teleport
at cuts, park with away(); faces stay painted texture — body/camera/music/
narration carry emotion; stills-check every shot before final (final
costs real time, more on this CPU); camera vs bystander heads; background
shapes solid or hidden by trees; low-angle single subject = move
bystanders out of lens path.

Particles/audio: stills re-simulate particles from start (fine);
falling() pre-starts 10 s; particle sizes in metres (snow 0.012, glitter
0.014–0.02, puffs 0.03–0.05); libass relative caps.ass path; climax pauses
via inserted silence + shifted timings.

This machine, extra: key() scale/loc/rot are absolute; first key holds
backwards (key initial states at t=0); finish.py --fps must match render
fps; frames land in OUT directly; mix.json SFX key is "t"; captions need
words[]; Blender < 4.4 will break kit in confusing ways — check version
first; 7.8 GB RAM — keep particle counts, ground subdivisions and
character/clip counts modest, one render process at a time unless frames
are shared deliberately.

## 13. Safety and approvals

- **No API keys in chat, ever.** ElevenLabs key via env var or `--key-file`
  only; never print, log, or commit it. If a key appears in chat, tell the
  user to rotate it and do not use it.
- **Paid voice (ElevenLabs) and Forge credits: only with explicit user
  approval** of the spend, after showing script/cast/estimate. Free routes
  (Piper/Kokoro, primitive cast, own models) are the default.
- Model/prop/music licences: CC0 UAL pack is safe; check every other
  asset's licence before monetised publishing. Do not invent model IDs,
  Forge job IDs, or asset URLs.
- Confirm before publishing/uploading the finished video anywhere.
- Never fake a render, a voice, or a timing file. Label previews, state
  what is unverified (commands not yet run on this machine are marked so).

## 14. Current package on this machine (one-star)

`~/workspace/your_files/skill-videos/blender-story-shorts/`:
script.md / voiceover.txt (7 lines), vo_timing.json (line starts drive
T[]; words[] added proportionally 2026-12-14), mix.json (keys fixed to
"t"; audio files still to supply or omit --mix), story.py (primitive cast
Veer/Sister/Ravi/Meera/Kabir, village set, sky day→night keys, gift-star
flight, second-star cliffhanger; kit APIs only — setup/sky/ground/
grass_material/mat/key/shot/burst/flash/point_light/key_socket/F/finish),
README.md with commands, and
`one-star_PREVIEW-not-blender.mp4` (18.5 s, 540×960 — PIL preview, NOT a
Blender render; note preview timing 18.5 s ≠ story.py timing ~15.5 s).

Fixes applied 2026-12-14 (backups `*.bak` kept): star pop keys were
absolute scale 1.7/1.0 on 0.17-scaled primitives (2–3.4 m stars) →
0.29/0.17; second star scale 1.0 → 0.24; initial arm keys at t=0 (arms
were raised from frame 1 by backwards extrapolation); Sister's dark twin
hidden when the gift star lands; mix.json "at"→"t"+volume; vo_timing.json
words[] added (captions.py would KeyError); README finish command
`out/final`→`out` and `--fps 24` added. story.py py_compile OK; **not yet
run in Blender** — build → stills → preview → final (§9) is the test.

Render it (once Blender ≥4.4 is installed):
```bash
cd ~/workspace/your_files/skill-videos/blender-story-shorts
blender --version
blender -b --factory-startup -P story.py -- out build
blender -b out/one_star.blend -P ~/workspace/custom-skills/blender-story-shorts/scripts/stills.py -- out/stills 1 3 5.5 7.5 9.8 12 14.2
blender -b --factory-startup -P story.py -- out final
python3 ~/workspace/custom-skills/blender-story-shorts/scripts/finish.py out one_star.mp4 --vo vo.mp3 --timing vo_timing.json --fps 24 --sheet
```
Skill path auto-found from that location; elsewhere set
`BLENDER_STORY_SKILL=/path/to/blender-story-shorts`.

## Real render proven on this machine (2026-12-14)
- Installed from official Ubuntu apt (universe): Blender 4.0.2+dfsg-1ubuntu8
  (`apt-get install -y --no-install-recommends blender`, 146 MB fetched, ~69 s
  after apt lists updated) plus `libegl1 libgl1-mesa-dri libegl-mesa0` (146 kB)
  — without libEGL, Eevee aborts: `Couldn't open libEGL.so.1`.
- Kit patches for Blender 4.0 (kit.py, backup kit.py.bak): set
  `use_nodes=True` on new materials/world in `mat()`/`sky()`; `_fcurves()`
  falls back to `action.fcurves` when slotted-action API (4.4+) is absent.
  Glow compositor is skipped on 4.0 (`compositing_node_group` missing) —
  render still succeeds without glow.
- Build: `blender -b --factory-startup -P story.py -- out build` → one_star.blend.
- Render (Eevee, software GL/llvmpipe, no GPU): 540x960, 2 TAA samples,
  373 frames, 4 parallel chunk processes, 24m50s wall. Single-frame tests:
  Eevee 12 samples 270x480 = 16.8 s/frame; Eevee 1 sample 540x960 = 7.6 s/frame;
  Workbench 270x480 = 2.4 s/frame (fallback if time is short).
- Output: `~/workspace/your_files/skill-videos/blender-story-shorts/one-star_REAL-blender.mp4`
  (15.54 s, 540x960, 24 fps, Piper voiceover timed to vo_timing.json, -14 LUFS).
  Logs: render-build.log, render-real-*.log in the same folder.
