---
name: megha-editor
description: Megha's own CapCut/Edits-style local video editor - visual timeline, beat markers, 303 presets, transitions, captions, ffmpeg export. Use for EVERY reel edit: build project JSON, check timeline/contact sheet visually before render, export, taste-check.
---

# Megha Editor

Built 2026-12-16 because Muse had only code, no editing app like Master's CapCut/Edits.
Location: `~/workspace/tools/megha-editor/` (`megha_editor.py` + `index.html`, zero deps: stdlib+ffmpeg+numpy).
OpenReel (MIT) patterns studied only; no code copied. No paid APIs, no copyrighted assets.

## Start
```bash
cd ~/workspace/tools/megha-editor && python3 megha_editor.py serve --port 8765
# http://127.0.0.1:8765  (add ?project=<name> to auto-load)
```

## Workflow for every edit (mandatory)
1. Pick clips from `workspace/your_files/reels-separated/Anime/Character/` and music from user's pack (user-supplied only; never download copyrighted tracks).
2. Detect beats: `python3 megha_editor.py beats song.mp3` (BPM + beat grid).
3. Write project JSON in `projects/<name>.json` (schema below) OR build it in the UI.
4. Apply a preset from anime-edit-master (303): UI preset list, or `apply_preset()` in Python - sets transitions/grade/bass.
5. Snap clips to beats: UI button or `snap_to_beats(project, start_beat)` - transition CENTRES land on beats. Set `audio.offset` to the beat before start_beat and relativize `audio.beats`.
6. **Visual check before render**: load project in UI, screenshot timeline; generate contact sheet `python3 megha_editor.py sheet projects/x.json sheet.jpg` and eye-check every clip (wrong character / rotated / subtitles = replace clip). This step is the whole point - never render blind.
7. Export: UI Export button or `python3 megha_editor.py export projects/x.json out.mp4`.
8. Run anime-edit-master `taste_check.py`, verify loudness ~-14 LUFS, send small preview first. Upload only on Master's yes.

## Project JSON
```json
{"name":"gojo-edit","width":540,"height":960,"fps":30,
 "audio":{"path":"/abs/song.mp3","offset":4.378,"volume":1.0,"bass_boost_db":4,"bpm":101.5,"beats":[0,0.591,1.182]},
 "clips":[{"path":"/abs/clip.mp4","name":"clip.mp4","in":0.5,"out":1.23,"speed":1,
           "effect":"push-in","transition":{"type":"slideleft","duration":0.14}}],
 "captions":[{"text":"beat sync","start":0.2,"end":1.4,"style":"pop-bold"}],
 "hook":{"text":"GOJO ON BEAT","duration":1.0},
 "preset":"capcut-card-stack","grade":{"contrast":1.16,"saturation":1.3,"brightness":-0.02}}
```
- Transitions (ffmpeg xfade): slide/smooth L/R/U/D, circleopen/close, zoomin, squeezeh/v, hblur, pixelize, wipe, cover, reveal, fade...
- Effects: push-in, punch-zoom, shake, flash-in, slow-mo/speed via `speed`, vignette, bw, warm, cool.
- Caption styles: pop-bold, lyrics-glow, minimal, karaoke, hook-big (ASS, pop animation, clear of centre face zone).
- UI: media browser (clip library + music pack), preset search, preview + playhead, video/audio/text tracks, clip thumbnails, waveform, beat markers, trim in/out, split, reorder, delete, hook + captions, save/load, export + contact sheet.

## API
`GET /api/meta|presets|browse|probe|thumb|waveform|beats|media|projects|project` ·
`POST /api/project|apply-preset|snap-beats|export`

## Honest limits
- Preview plays clips sequentially, not a real-time composited render (transitions/effects visible only after export).
- No drag-trim yet (numeric in/out), no keyframes/masks/multi-layer overlay track yet.
- Beat detection is energy-based; verify BPM against known tempo for phonk (half/double-time possible).
- Render is ffmpeg CPU: ~11s for a 4.3s 540x960 test; 1080x1920 masters take proportionally longer.

## Research notes (2026-12-16, clean-room)
Full exhaustive notes: ~/workspace/your_files/megha-editor-research/REPORT.md
Checklist: ~/workspace/tools/megha-editor/FEATURES.json
- Apps studied feature-by-feature: CapCut, Instagram Edits, VN, Alight Motion,
  Premiere Rush (discontinued 2025/2026). Feature ideas only; never copy code/
  assets/fonts/music/Pro items, never decompile, never bypass paywalls.
- rea-video explicitly on every reference: decompose -> VIDEO/rhythm/timeline/
  sound -> BPM/phase, cut frames, transition type+duration, beats pattern ->
  rebuild original -> verify transition centres <50ms on beat. Example run:
  rea-dgzuh-v2/ (120.2 BPM, 16 detected shots vs 14 clips, slide/blur/whip).
- Reference clones (read text only, run nothing without scan+approval):
  openreel-video MIT, opencut-app MIT, indiecut MIT (postinstall flagged),
  react-video-editor OpenVideo licence pattern-only; Kdenlive/Shotcut/Olive
  GPL study-only, never copy code in.
- Next P0: preset beats_pattern/text wiring, velocity curves JSON, offset-ms
  readout, hit-list syncopation. P1: drag trim/ripple/undo, overlay track,
  transform keyframes, LUT/effects, ducking, transcript captions.

## v2 (2026-12-16): all editing-app features + templates
- **Template Gallery one-click**: UI left panel, search + categories + preview thumbnails, click = apply (transitions/grade/bass/hook/caption style/beat-snap by beats_per_clip/ending caption). 303 recreated presets + imported. CLI: `templates`, `apply-template project.json <name>`.
- **Import template (rea flow)**: CapCut/Edits/IG template VIDEO file -> rea-video decompose (core, no VLM/OCR/ASR) + scene cuts + beat detection + grade estimate -> written notes `templates_imported/<name>-notes.md` (+ rea output dir) -> recreated preset JSON in `templates_imported/` -> appears in gallery one-click. UI Import box or CLI `import-template video.mp4 --name x`. Style only; no proprietary assets/music/fonts/Pro. **Honest limit: CapCut proprietary template files/links cannot import directly** - user supplies template video (screen-record/export); link import returns that instruction.
- Clip fields: `keyframes:[{t,scale,x,y,opacity,rotation}]` (t=seconds in clip, x/y fraction), `velocity:"bullet|hero|ramp-up|ramp-down|flash-in|montage-pulse"` or `{points:[[frac,speed]]}`, `mask:{type:circle|rect|linear-left|linear-right|split-top|split-bottom,feather,w,h,x,y,invert}`, `chroma:{color,similarity,blend,bg}`, `reverse:true`, `freeze:{at,duration}`, `crop:{x,y,w,h}` fractions, `rotate_deg`, `opacity`, `filter:<named>`, `lut:<file.cube>`.
- Project fields: `overlays:[{path,start,duration,in,x,y,w,opacity,fade,chroma}]` (PIP), `stickers:[{type:text|image,...}]`, `adjustments:[{start,end,grade,filter}]`, `filter`, `lut`, canvas via width/height (9:16,1:1,4:5,16:9), `voice:{path,volume}` + `audio:{fade_in,fade_out,eq:{bass,mid,treble},ducking:{enabled,amount}}` (sidechain ducking music under voice).
- Captions: `anim:pop|fade|slide-up|bounce|shake|typewriter|karaoke`. SRT/VTT import UI/API. **Auto captions honest OFF** until local ASR (faster-whisper) installed; **AI bg removal honest OFF** until rembg installed - chroma key works now.
- UI: undo/redo (Ctrl+Z/Y), drag yellow clip edges to trim, transition/filter/LUT browsers, overlay track, advanced clip panel (velocity/mask/chroma/reverse/freeze/crop/rotate/opacity/keyframes).
- API added: `GET /api/templates|template-thumb|transitions|filters|features`, `POST /api/apply-template|import-template|autocaptions|import-srt`.
- Tests: `tests_features.py` - mega export + one-click template + rea import all PASS (2026-12-16), outputs in `exports/feature-*.mp4`, checklist `FEATURES.md`.

## One-click BG Remove (2026-12-16)
- Engine: rembg (MIT) + ISNet-Anime model, local CPU, no paid API. Lives in `~/workspace/tools/megha-editor/.venv-bg/` + `bg_remove.py`; editor calls it as subprocess.
- UI: select clip -> mode (Green screen / Transparent WebM / Blur bg / Dark / White) -> ✨ BG Remove (1-click). Clip path swaps to cutout, preview sheet saved in exports/.
- CLI: `python3 megha_editor.py bg-remove in.mp4 out.mp4 --bg green|transparent|blur|color:#RRGGBB|image:PATH --width 540 --start S --dur D`
- API: POST /api/bg-remove {path,bg,width,start,dur}
- Temporal mask smoothing (EMA 0.45) + feather + S-curve to reduce flicker/haze.
- Honest speed: CPU ISNet-Anime is slow (seconds/frame at 540w) - use short clip windows, width 360-540 for preview, final only when needed. Transparent = WebM VP9 alpha.
- Measured 2026-12-16: ISNet-Anime ~5.8s/frame full-step, ~3.3s/frame effective at step=5 (mask interpolation) on shared CPU - SLOW, minutes per clip. Fast models tested: u2netp 1.1s/frame but partial mask, silueta 3.4s, u2net_human_seg fails on anime. Quality: normal shots good cutout; extreme close-ups/chibi can miss (grey mask = colour tint). Scene-cut mask reset included. Use short windows only.

## Media delivery rule (2026-12-16)
User phone showed "Can't load media" for editor exports. Always deliver: small faststart mp4 (540 wide, crf28, +faststart, in workspace/your_files/) + frame sheet jpg. Never send only master/exports path.

## v3 FAST preview+export (2026-12-16, 1-minute edit target)
- Export modes: `preview` 540 ultrafast crf23 no loudnorm | `fast` (default) 540 ultrafast crf21 + loudnorm -14 | `master` ultrafast crf19 + loudnorm (bigger file) (set 1080x1920). CLI `megha_editor.py export proj.json out.mp4 --mode fast`, agent_cli `project export --export-mode fast`, UI ⚡Preview/Fast/Master buttons with progress % bar (async `/api/export-async` + `/api/export-status?id=`).
- Simple reels (typical template edit) render ONE ffmpeg graph = one encode (was segment encodes + final re-encode). Complex clips (velocity/mask/chroma/keyframes/freeze/reverse) render segments in parallel (3) with unchanged-clip cache `.cache/segments/`. Untouched single clip = stream copy. Bilinear scale ≤540, input-seek decode, piece concat stream-copy.
- Preview: cached 270px proxies `.cache/proxies/` (`/api/proxy?path=`), canvas composite in UI (hook/captions/stickers/grade + slide/fade transition approx; export exact), range-served media, cached waveform/beats/thumbnails/contact-sheet (parallel).
- Hardware encode test-encoded: nvenc/vaapi/qsv none usable in this VM (no GPU) — libx264 CPU; `fast-status` CLI/API reports encoder+caches. Chunk-parallel long reels measured slower (CPU quota), disabled.
- Benchmark: `python3 bench_fast.py` → `exports/bench-fast-results.json` (15/20/30s Gojo e2e clips+song→reel). Use fast 540 for review, master 1080 only after approval.
- Clip source shared by user 2026-12-16: https://animeclips.online/clips/ (free pre-cut anime clips, no login, grain overlay on preview). Browse/search there when library lacks a character; download only clips user picks / for their edit, no bulk scrape.
- Clip source shared by user 2026-12-16: https://animeclipsraw.fr/ (raw anime clips). Use for editing downloads as user authorized for clip sites; no bulk scrape, respect terms/rate limits.
- User rating 2026-12-16: improving, now 20% of expectations (was lower). Keep improving taste/quality/speed; do not claim done.
- TechXplain playbook mastered 2026-12-16: skill ~/workspace/custom-skills/techxplain-antigravity-playbook/ (Style Bible numbers, storyboard approve, swarm roles, draft 8->10 scoring, recipes A-E). Use in Megha workflow.
- MASTER SYSTEM 2026-12-16: read ~/workspace/custom-skills/megha-master-system/SKILL.md first — routing + integrated workflow (plan-approve-make, style bible numbers, word/beat sync via pro edit_tools, taste scoring 8->10). Pro tools live: agent_cli.py pro status|captions|beats|reframe|silence (faster-whisper/librosa/OpenCV).
