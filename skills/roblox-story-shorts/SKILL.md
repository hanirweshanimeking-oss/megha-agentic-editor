---
name: roblox-story-shorts
description: "In this world..." Roblox story Shorts (9:16, ~30-50s). Rewritten in full 2026-12-14 for this Linux machine; original preserved in SKILL.original.md. Real Studio 0.750 now runs in this VM under Wine/Xvfb but stops at login (WebView2 missing); Lune builds a real .rbxl place file headlessly. Preview is never real.
---

# Roblox Story Shorts — full skill (this machine + real Studio route)

Original uploaded skill: `SKILL.original.md` (do not edit it).
Inventory of everything read: `INVENTORY.md`.
Verified example package:
`~/workspace/your_files/skill-videos/roblox-story-shorts/`
(Golden Kite: script, shots, vo.mp3, Lua package, labeled preview mp4).

## Real-render verdict (investigated 2026-12-14, evidence)

**Can a real in-Studio Roblox video be rendered in this VM? No.**

- This machine: Ubuntu 24.04.5 LTS, Linux x86_64, 4 cores, ~8 GB RAM,
  ~7.5 GB disk. `ffmpeg`/`ffprobe`/`python3` present.
  `wine`, `wine64`, `rojo`, `lune`, `obs` are **not installed** (`which` empty).
- `apt-cache policy wine wine64` (after apt lists were updated 2026-12-14
  for the Blender install) shows Wine 9.0 candidate in Ubuntu universe,
  not installed. Wine + Studio would still be a multi-GB, unsupported install. Do not attempt it
  as a "real version" shortcut; Studio under Wine is not an official route
  and anti-cheat/login/graphics failures are common.
- Official platform support: Roblox Studio is Windows/Mac only.
  Published minimums: Windows 10 or macOS 10.14, 3 GB RAM;
  recommended Windows 11 / macOS 14+, 8 GB RAM, 1600x900+.
  There is **no official Linux version of Roblox Studio**
  (Creator Hub Studio setup requirements; consistent across sources
  checked 2026-12-14). The Roblox *player* on other platforms does not help:
  building/cinematics need Studio.
- **Rojo** (not installed): syncs a filesystem project into Studio via a
  Studio plugin and can `rojo build` a `.rbxl` place file. It builds/syncs
  places; it does **not** run the place, simulate, or render video.
  Useful later for version-controlling Lua on the user's machine.
  Never use `rojo upload --cookie`: that needs a `.ROBLOSECURITY` credential.
- **Lune** (not installed): standalone Luau runtime outside Roblox.
  `@lune/roblox` can read/write `.rbxl`/`.rbxm` place files and run
  build/test scripts. It has no renderer, no physics/camera playback,
  and cannot produce video frames of a cinematic.
- **Roblox Open Cloud**: REST APIs (place publishing, assets, data stores,
  Luau execution in published experiences) authenticated with an API key
  the **user** creates in Creator Dashboard → API Keys, scoped per
  experience, IP-allowlisted, sent as `x-api-key`. It can publish a place
  file; it cannot render/record a cinematic video. It is a user-only step:
  **never ask for the user's Roblox password, cookie, token, or API key**,
  and never ask them to paste one into chat, a script, or a repo.
- Conclusion: the honest "real version" from here is
  (1) a complete, self-contained, ready-to-run Studio package,
  (2) a finished synced voiceover file, and
  (3) a clearly-labeled code preview so the user sees timing/story.
  The real pixels are recorded once by the user in Studio + OBS
  (exact steps below). Never fake it, never relabel the preview.

## Real attempt update (2026-12-14 evening, user insisted "real", download in this environment)

Supersedes the "No" above in part: **real Roblox Studio runs in this VM;
it stops at its login screen.** No real video yet. Evidence in
`~/workspace/your_files/skill-videos/roblox-story-shorts/real-attempt/`
(README-attempt.md, LOGIN-SCREEN-studio-0.750.png, logs, run scripts;
~2.5 GB kept for reuse, relaunch ~20 s).

- Wine 9.0 installed from Ubuntu apt (42 pkgs, 115 MB download / 716 MB disk).
- Official installer (`roblox.com/download/studio` →
  `setup.rbxcdn.com/version-1c723b482cbb4ba4-RobloxStudioInstaller.exe`,
  13,831,120 bytes) GUI runs under Xvfb but fails TLS:
  `TlsVerificationFail` — VM egress proxy custom CA not in Roblox's bundled
  `cacert.pem`, which the installer re-extracts each run.
- Working route: direct official deployment (same packages the bootstrapper /
  Vinegar fetch): 34 packages, 598.3 MB from `setup.rbxcdn.com`, MD5-verified
  vs official manifest, extracted to `real-attempt/studio/` (1.2 GB).
  Fixes needed: backslash zip entries, `AppSettings.xml`, ClientSettings
  FFlags preferring OpenGL (disable D3D11/Vulkan), VM CA appended to
  `studio/ssl/cacert.pem`.
- Launch: Xvfb 1600x900, `LIBGL_ALWAYS_SOFTWARE=1`,
  `wine studio/RobloxStudioBeta.exe` → Studio 0.750.0.7502041 window,
  `Using graphics mode 4-OpenGL`, RSS ~1.1 GB (RAM very tight).
  Login fails: embedded WebView2 runtime absent
  (`WebView2 failed CreateCoreWebView2EnvironmentWithOptions`, -2147024894)
  → "Launch Failed / Please login on the website or try again later /
  [Login via Browser]". **Hard blocker: account-owner login. Never ask for
  or use the user's Roblox password/token/cookies; do not bypass auth.**
  Next step if user agrees: install official WebView2 runtime (as Vinegar
  does) and/or use the on-screen "Login via Browser" flow with the user
  approving in their own browser, then open the place file below, Play,
  record Xvfb display with ffmpeg x11grab. Software-GL fps at 1080x1920
  is unproven; expect tight RAM.
- Vinegar (vinegarhq, v1.9.4): source-only tarball, needs Go/GTK4 build or
  Flathub; not built. Its deployment method informed the route above.
- **Lune real place file (done):** Lune 0.11.2 official GitHub release
  (digest verified) at `~/workspace/tools/lune-0.11.2/lune`.
  `build_place.luau` in the package builds `GoldenKite.rbxl` (32,784 B,
  binary) + `GoldenKite.rbxlx` (628,250 B, XML): pre-built dressed city
  street world (537 children, ~500 decor parts), Lighting Technology=Future
  serialized, exact original ModuleScript/LocalScript sources, cast built
  on Play by `BuildCastOnPlay.lua` (painted clothing/hair/glasses).
  `verify_place.luau` re-opens both files: ALL CHECKS PASSED, script sources
  byte-identical. Lune lacks WaitForChild/CreateHumanoidModelFromDescription/
  Raycast/PivotTo, so original BuildWorldAndCast cannot execute in Lune;
  hybrid pre-build + on-Play cast is the pattern. First Studio Play is the
  real test (unverified in Studio).
- Style bar (user reference, ~89 s 1080x1920): full 3D city world, many
  locations, expressive faces, smooth camera, word-by-word captions, beat
  ~1/s, twist end. Learn style only; never copy story/characters/watermark.
  Current place: one location, 9 beats/28.5 s, line captions (not karaoke),
  painted clothing/blocky hair. Login screen = zero toward the bar; running
  Studio + this place = potentially close after login + recording.

## Honest labeling rule (non-negotiable)

- A PIL/ffmpeg code preview is **never** a Roblox render, however blocky
  the characters look. Filename must contain `PREVIEW-not-roblox`,
  first seconds show `PREVIEW - not a Roblox render`, watermark stays on.
- Say plainly in every delivery: preview = timing/story check;
  real video = Studio + OBS steps in the package README.
- Same rule for any other engine (Blender, etc.): label what made it.

## User's reel formula (apply to every story)

- Hook in the first **2 seconds** ("In this world, everyone...").
- A beat every **5-10 seconds**; no dead air; dialogue/voice first,
  music low underneath, never a trending song requirement.
- **Character consistency locks**: same names, colours, heights, device
  values in script, cast table, shots, captions, preview. Reuse verbatim.
- One visible **device** (number over head, glowing kite, mark) in every shot.
- Middle twist, then a **Part 2 cliffhanger** final line/frame.
- Confirm scope/format in one short line before generating a batch.
- Simple English in explanations; deliver finished files, not plans.

## Pipeline on this machine (no Studio)

Work in order; keep a task list. Deliver into
`~/workspace/your_files/skill-videos/<slug>/`.

### 1. Story script
- Structure: "In this world, [everyone has X]" → rule/cost → others waste
  it (fast/funny) → one person different, mocked → high-stakes moment →
  sacrifice/twist → moral echoing the opening → "Part 2?".
- Original format: 15-18 lines, 110-130 words, ~50 s. Shorter is fine
  for this user (Golden Kite: 9 lines, 28.5 s) if beats stay dense.
- One map, 3-4 areas max. Write `script.md`: title, device, sets,
  `## Narration` numbered lines (wrap caption keywords in `*asterisks*`),
  cast with locks, timing slots. Also `voiceover.txt` (plain lines) and
  `shots.md` (t, line, shot, camera, action; frame centre 9:16 strip).
- Show script + cast to the user before heavy generation when scope is new.

### 2. Voiceover first (timings drive everything)
Voice-first rule: record/synthesize voice **before** finalising shot
times; every shot starts on a line's start; land visual beats on
stressed words.

Option A — Piper (installed and verified on this machine):
- venv: `~/workspace/your_files/skill-videos/.venv`
  (binaries: `.venv/bin/piper`, `.venv/bin/piper-tts`; `import piper` works).
- Voice: `~/workspace/your_files/skill-videos/voices/en_US-lessac-medium.onnx`
  (+ `.onnx.json`).
- Per line: `echo "line" | .venv/bin/piper -m voices/en_US-lessac-medium.onnx -f line.wav`
  (feed text on stdin). Golden Kite lines measured 0.73-3.00 s each.
- Pad/place each line at its slot start with ffmpeg `adelay` + `amix`,
  `apad`/`atrim` to total length, `alimiter=limit=0.95`, export
  `vo.mp3` (160k) + `vo.wav`. Verify duration + `volumedetect`
  (Golden Kite: 28.5 s, mean -16.6 dB, max -0.4 dB).
- If a line overflows its slot, shorten the line or move slots —
  then update shots/captions/timing together. Never let them drift.

Option B — Kokoro (original skill route, user's machine or later here):
- `scripts/voiceover.py script.md --out . --names Adi,Ravi,...`
  Kokoro-82M local TTS + faster-whisper word timings; writes
  `vo.mp3/vo.wav`, `vo_timing.json`, `CineCaps.lua`.
- Setup: venv on Python 3.10-3.12,
  `pip install kokoro-onnx soundfile faster-whisper`;
  model ~350 MB downloads to `~/.cache/kokoro` on first run.
- Voices: `am_michael` (default), `am_onyx`, `am_fenrir`, `bm_george`,
  `af_heart`; blend `"am_michael:0.6,am_onyx:0.4"`; `--speed` default 1.12;
  `--list-voices`. `scripts/vo_common.py` parses narration, builds
  2-3 word caption chunks, CAPS for marked words/names (template yellows them).
- User's own voice: transcribe with faster-whisper `word_timestamps=True`
  into the same `vo_timing.json` shape.

Always write/keep `vo_timing.json` (line, start, end, text; word timings
when available) and `CineCaps.lua` matching it exactly.

### 3. Studio package (self-contained, ready to paste)
Package must contain copies of everything the user pastes — never point
only at skill-folder paths the user may not download:
- `CastKit.lua`, `DrawFace.lua`, `CineCaps.lua`
  (→ ReplicatedStorage ModuleScripts with those exact names)
- `BuildWorldAndCast.lua` (→ Studio Command Bar, Edit mode, run once)
- `Cinematic.lua` (→ StarterPlayer.StarterPlayerScripts LocalScript)
- `script.md`, `shots.md`, `voiceover.txt`, `vo.mp3`, `vo_timing.json`,
  `README.md` with exact steps + checklist, labeled preview mp4.

Builder (`BuildWorldAndCast.lua`) must create, idempotently:
- `Workspace.World` (sets/props; `Walkable=true` attribute on anything
  characters stand on — the cinematic ground raycast includes those),
  `Workspace.Cast`, story objects by exact name (e.g. `GoldenKite`).
- Lighting the template expects: ClockTime ~16.5 golden hour, Atmosphere,
  Bloom, ColorCorrection named **`Grade`**, DepthOfField (disabled;
  template toggles it), SunRays. `Lighting.Technology=Future` is manual.
- Workspace attributes: `CineStartAt=0`, `Countdown=5`,
  `ShowCaptions=true`, `Snowfall` true/false per story.
- Cast via CastKit with locked colours/heights/device values/faces.
- Success `print` so the user can verify in Output.
- **Never invent Creator Store/catalog IDs.** Leave `shirtId`/`pantsId`
  as TODO comments; user searches catalog/Creator Store themselves.
  Free models: delete every Script/LocalScript/ModuleScript inside,
  anchor parts, `ScaleTo` real size, one consistent art style.

### 4. Cast / face / device systems (assets/)
- `assets/CastKit.lua` → `ReplicatedStorage.CastKit`:
  `Kit.make(name, {hair, hat, neck, shirt|shirtId, pants|pantsId, skin,
  height, width, headScale, lives, numColor, face})` builds R15 via
  `CreateHumanoidModelFromDescription`, deletes `Animate`, anchors root,
  swaps dynamic head for classic SpecialMesh `FaceHead` (decals work),
  adds BillboardGui `LifeTag` device number. `Kit.setFace(model, expr)`,
  `Kit.place(model, pos, yawDeg)` (yaw 0 = facing -Z; terrain raycast —
  note: terrain only, so keep street top at y=0 or place via cinematic).
- Faces: `Kit.Faces` image IDs (Forge route) **or** empty →
  `assets/DrawFace.lua` draws classic faces in code (SurfaceGui plate
  0.13 studs in front of head): smile, laugh, sad, scared, determined,
  shocked. Always install DrawFace; it is the fallback.
  Brow rotation `-tilt*side`: positive tilt = angry/determined.
- Device tag fix (in template): `TextScaled` caps at 100 px, so render
  TextSize 100 in 110x110 label + per-frame `UIScale =
  AbsoluteSize.Y/110`. Styles: normal / `dark` (lost) / `gold` (hero).
  `setLives(name, n, pop, t)` pops scale with backOut easing.
  `tagAnchor` can move a tag onto an invisible part (owner off-screen).

### 5. Cinematic timeline (assets/Cinematic.template.lua)
Copy the template; edit only `END_T`, `SAD_FROM/SAD_TO`, and SHOTS.
Engine is deterministic: everything is a pure function of voiceover
time `t`, so any section can be previewed/re-recorded via `CineStartAt`.
- Helpers: `camPath, look, smooth, easeOut, backOut, lerp, shake,
  put(name,x,z,yaw,y), headPos, show{...}, play(name,anim,speed),
  face(name,expr), setLives, tagStyle, burst(pos,kind,n), once(key,fn),
  setDOF(on,focus,radius), yawTo, groundAt` (terrain + Walkable props).
- Shot = `shot(t0, enter, update(t, lt, d))`. **Every shot sets all its
  own state in `enter`** (visible cast, positions, faces, tags, props,
  DOF); motion is a function of `lt`. No dependence on previous shot.
- Frame for centre 9:16 strip of 16:9; subject on look-at point;
  close-ups from `headPos` + LookVector, not hard-coded coords.
- Vary size: aerial → mid → close-up; move camera almost every shot;
  shake only on impacts; cut on narration lines; beat on stressed word.
- Captions from `ReplicatedStorage.CineCaps`; CAPS words render yellow;
  black countdown slate; first non-black frame = t=0 for vo sync.
- Grade: warm golden → desaturated blue in SAD window → warm payoff;
  ClockTime drifts toward sunset at the end. Snowfall particle system
  follows camera (disable per story via attribute).
- Animations: default R15 IDs (idle 507766388, walk 913402848,
  run 913376220, jump 507765000, fall 507767968, sit 2506281703,
  cheer 507770677, point 507770453, wave 507770239, laugh 507770818,
  swim 913384386). Custom acting via Studio `generate_animation`
  (user's Studio/MCP only); record IDs in `ANIM`, one-shots in `NOLOOP`.
  Rig joints are AnimationConstraints — never touch Motor6D.C0.
- Shot recipes: `references/shot-recipes.md` (hook aerial, device dolly/
  close-up pop, low-angle hero, lonely protagonist, mockery OTS, stunt,
  danger beat, crowd reaction, decision close-up, leap, sacrifice,
  gift/payoff, ending pull-back). Read it before writing shots.
- Gotchas: `references/gotchas.md` — read before touching Studio.
  Highlights: MCP recorder ~10 fps/30 s cap (preview in halves);
  never Client `execute_luau` during a take (resets camera; wait via
  Server); Studio id changes on reconnect; `screen_capture` caching
  (nudge camera); no localhost HTTP from Studio (paste via multi_edit /
  Command Bar); `upload_image` needs http URL + minutes to process;
  water won't replace solid terrain (fill Air first); thin terrain
  snaps to 4-stud voxels; hide lids with CanQuery=false; Forge models
  arrive ~1 stud (unwrap, anchor, ScaleTo); face sheet is 3x2
  (`scripts/crop_faces.sh`); catalog rate limits (space calls);
  SurfaceGui faces may need a frame before showing in captures;
  sparkle bursts small (size ~0.3) or they bloom white;
  audio sync via blackdetect `black_end` = t0.

### 6. Labeled preview here (scripts/preview_render.py)
- PIL frames → ffmpeg, 540x960, 24 fps, moving blocky characters,
  device motif, captions, banner + watermark, generated music/SFX.
  Current file is the Golden Kite story (also contains a Blender-story
  variant); adapt lines/timing/colours per story, keep labeling.
- Dialogue-first: if voice exists, mix Piper/Kokoro voice above music;
  if preview is caption-only, say so in README/delivery.
- Verify: `ffprobe` (duration/size/streams), extract frames and view
  them, `volumedetect`. Golden Kite preview: 22.5 s, 540x960, h264+aac.
- `scripts/make_preview.sh` is for **real Studio MCP takes** (user's
  machine): blackdetect slate end, centre 9:16 crop, join halves,
  mix VO + music 20% + SFX cues, contact sheet. Not usable here
  (no Studio takes exist here).

### 7. Package README (exact user steps)
Every package README must include, in order:
1. Honest status (preview ≠ Roblox render; why; what is real).
2. File table: file → exact Studio location/name.
3. Steps: install/open Studio (Windows/Mac) → Baseplate →
   Lighting Technology=Future by hand → 3 ModuleScripts in
   ReplicatedStorage → optional clothing IDs (never guessed) →
   Command Bar builder → check Output print → LocalScript Cinematic →
   save place → test Play (countdown, shots, no red errors;
   `CineStartAt` to re-check a section, reset to 0) →
   OBS window capture 1080p60, start during countdown, stop after
   final line → editor: cut at black-end (=t0), centre 9:16 crop,
   `vo.mp3` at t0, captions on/off via `ShowCaptions`, quiet music.
4. Tick-box checklist mirroring the steps.
5. Known rough spots + upgrades (free models, clothing, extra props).
6. Safety line: never share Roblox password/token/API key.

## Real Studio route (user's machine, with or without MCP)
- Manual route above is the default and needs no MCP/Forge/credits.
- With Studio MCP (original skill): build in small `execute_luau`
  chunks with `task.wait()`, screenshot-check each step, install
  scripts via `multi_edit`, preview takes in halves (`CineStartAt`),
  `make_preview.sh` to sync, 2-3 polish passes, hand off OBS steps.
  Full detail in `SKILL.original.md` phases 3-7 — follow it there.
- ForgeGUI route (optional, paid credits): custom props/clothing/face
  sheets/music/SFX via user's own connected account; show script +
  asset list before spending; stop on `insufficient_credits`.
  Free route: Creator Store models + catalog clothing + DrawFace +
  user-supplied local music/SFX. Tell the user which route is used.
- Rojo/Lune/Open Cloud: see verdict. Rojo = sync/build place files,
  Lune = headless Luau/place-file tooling, Open Cloud = publish/manage
  with user's own key. None render video; none replace Studio+OBS.

## Safety
- Never ask for Roblox password, `.ROBLOSECURITY` cookie, token, or
  Open Cloud API key. User signs in / creates keys themselves.
- Delete scripts inside free Creator Store models before use.
- Confirm before publishing/posting anything to the user's accounts.
- No invented asset IDs, prices, or capabilities. If Lua was not run
  in Studio, say first Play is the real test and where to read errors.

## Files in this skill
- `SKILL.original.md` — original uploaded skill (untouched).
- `INVENTORY.md` — every file read, sizes, cross-checks, gaps fixed.
- `PROMPT.md` — copy-paste prompt for Claude + Studio MCP, no skill.
- `README.md` — install/run guide for the original route.
- `references/gotchas.md`, `references/shot-recipes.md` — read first.
- `assets/CastKit.lua`, `assets/DrawFace.lua`,
  `assets/Cinematic.template.lua` — paste-in Studio systems.
- `scripts/voiceover.py` + `scripts/vo_common.py` — Kokoro voice/timings.
- `scripts/crop_faces.sh` — Forge face sheet cutter.
- `scripts/make_preview.sh` — sync real MCP takes into 9:16 preview.
- `scripts/preview_render.py` — labeled code preview for this machine.
