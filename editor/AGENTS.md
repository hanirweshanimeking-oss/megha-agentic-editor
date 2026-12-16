# Megha Editor — AGENTS.md (for any AI agent)

**Megha Editor is an agentic video editor for AI agents.** Humans get an
optional web UI (`python3 megha_editor.py serve --port 8765`); agents edit
through **`agent_cli.py`** (JSON in / JSON out) and plain-JSON project files.
No network, no paid APIs, no uploads. Dependencies: Python 3 stdlib +
ffmpeg/ffprobe (+ numpy for beats, Pillow for masks/sheets; optional local
rembg venv for AI background removal).

## Agent contract

- stdout is **always one JSON object**. Logs go to stderr. Parse stdout only.
- Success: `{"ok": true, "command": "...", ...}`.
  Failure: `{"ok": false, "error": {"code", "message", "hint"}}` and exit code
  `2` usage/validation · `3` not found · `4` render/tool · `1` other.
- Every command accepts flags **or** machine input:
  `agent_cli.py project create --json '{"name":"r1","clips":["a.mp4"],"out":"projects/r1.json"}'`
  or pipe the same object with `--stdin`. Explicit flags win over JSON.
- Start with `python3 agent_cli.py capabilities`, then `features` for honest
  partials. `--help` on any (sub)command is authoritative.

## Canonical agent workflow (never skip the visual check)

```bash
cd megha-editor
python3 agent_cli.py beats --input song.mp3                      # BPM + beat times
python3 agent_cli.py presets list --query jjk --limit 10          # find a template
python3 agent_cli.py project create --name reel1 \
  --clips "gojo1.mp4,gojo2.mp4,gojo3.mp4" --audio song.mp3 \
  --detect-beats --hook "WAIT FOR IT" --out projects/reel1.json
python3 agent_cli.py presets apply --project projects/reel1.json \
  --name trend-jjk-flash-reveal --template                        # one-click
python3 agent_cli.py project snap-beats --project projects/reel1.json
python3 agent_cli.py project validate --project projects/reel1.json
python3 agent_cli.py project sheet --project projects/reel1.json \
  --out exports/reel1-sheet.jpg                                  # VIEW this image
python3 agent_cli.py project export --project projects/reel1.json \
  --out exports/reel1.mp4 --sheet exports/reel1-sheet.jpg
```

Rules that make edits good (learned, not optional):
1. **Beat sync is measured, not guessed.** Detect beats, then `snap-beats`
   so transition *centres* land on beats. Beat detection is energy/autocorr
   and can half/double-time phonk — sanity-check BPM (phonk ≈ 120–160).
2. **Check every clip visually** (contact sheet) for wrong character,
   rotation, burned-in subtitles, text/wallpaper frames before export.
3. **Hook in frame 1**, one focus, one colour world, loop/cliffhanger ending.
4. **Pure edit ≠ story reel.** Music fast-cuts have no voice; story reels
   keep voice clear above a low underscore (`voice` track + ducking).
5. **Lyrics captions must be the real sung lyrics**, timed to the audio.
   `captions-lyrics` only even-splits timing; for word accuracy supply ASR
   onsets via `captions-add` / edit ops. Never invent lyric timing as exact.
6. Export small (540×960) for review; re-export 1080×1920 (`--width/--height`)
   only after approval.

## Commands

| Command | Purpose |
|---|---|
| `capabilities` / `features` / `schema` | Discover tool, honest partials, project schema |
| `probe --input F` | duration/width/height/fps |
| `beats --input F [--max-s N]` | BPM, beat times, period, phase |
| `presets list [--query Q] [--mode M] [--limit N]` | Search 300+ recreated templates/presets |
| `presets show --name NAME` | One preset's full JSON |
| `presets apply --project P --name NAME [--template] [--out P2]` | Preset styling; `--template` = full one-click (beats/clip + ending caption) |
| `project create --name N --clips a,b,c [--audio F] [--detect-beats] [--snap-beats] [--hook T] [--preset NAME] [--ratio 9:16] --out P` | New project |
| `project show / validate / summary --project P` | Inspect; validation errors block export |
| `project edit --project P --ops '[...]'` | Declarative edits (below) |
| `project snap-beats --project P [--start-beat N]` | Transition centres onto beats |
| `project captions-add / captions-lyrics / captions-srt` | Captions (single / lyric text / SRT-VTT import) |
| `project sheet --project P --out sheet.jpg` | Contact-sheet visual check |
| `project export --project P --out out.mp4 [--export-mode preview\|fast\|master] [--width W --height H] [--sheet S]` | FAST export: preview=540 ultrafast/no loudnorm, fast=540 ultrafast+loudnorm −14 LUFS (default), master=ultrafast crf19 (1080, bigger file). Progress % on stderr, seconds+path_type in JSON |
| `transitions catalog / random --seed N / preview --clip-a A --clip-b B --out F [--beat S]` | Parametric transitions (crores of combos, generated on demand) |
| `filters catalog / random --seed N / preview --clip A --out F` | Parametric filters + named filters/LUTs |
| `bg-remove status / run --input F [--bg green\|transparent\|blur\|color:#RRGGBB\|image:PATH] [--width 540] [--dur S]` | One-click AI bg removal (local rembg ISNet-Anime; CPU-slow, short clips) |

### `project edit` ops (JSON list, applied in order)

```json
[
 {"op":"set","path":"grade.saturation","value":1.4},
 {"op":"add_clip","path":"gojo4.mp4","in":0.5,"out":1.5,"effect":"punch-zoom","index":1},
 {"op":"remove_clip","index":0},
 {"op":"move_clip","from":2,"to":0},
 {"op":"set_clip","index":1,"fields":{"velocity":"bullet","filter":"neon-night"}},
 {"op":"set_all_clips","fields":{"transition":{"type":"slideleft","duration":0.18}}},
 {"op":"add_caption","text":"DOMAIN EXPANSION","start":2.0,"end":3.0,"style":"hook-big","anim":"pop"},
 {"op":"clear_captions"},
 {"op":"set_hook","text":"WAIT FOR IT","duration":1.0},
 {"op":"set_audio","path":"song.mp3","offset":12.5,"detect_beats":true},
 {"op":"set_grade","fields":{"contrast":1.2,"saturation":1.3}},
 {"op":"apply_preset","name":"trend-jjk-flash-reveal"},
 {"op":"apply_template","name":"trend-jjk-flash-reveal"},
 {"op":"detect_beats"},
 {"op":"snap_beats","start_beat":4}
]
```

Agents may also edit project JSON directly — schema: `project.schema.json`,
human guide: `SCHEMA.md`. Always `project validate` after direct edits.

## Media & rights rules (hard)

- **Local, caller-supplied media only.** Never download copyrighted/trending
  music or video, CapCut/Edits proprietary template files, assets, fonts or
  Pro items — even if a user claims permission. Working routes: a file the
  user supplies, authorized/CC media, or adding music from the platform
  library (e.g. Instagram) at upload time.
- Templates here are **clean-room recreations of public styles** (mechanics
  only). To import a new style: supply the template as a *video file*;
  breakdown → written notes → recreated preset. Links/proprietary files are
  refused by design.
- Never upload/publish an export without the owner's explicit yes for that
  exact file. This CLI never uploads anything itself.

## Honest limits

- Preview in the web UI is canvas composite over cached 270px proxies
  (hook/captions/grade shown, transitions approximated slide/fade);
  export is exact. Contact sheet still mandatory before export.
- Beat detection may half/double-time; auto-captions need a local ASR install
  (honest OFF otherwise — SRT import always works).
- AI bg removal: default fast preset (512 model, step 5, parallel+cache) ~9s per 1s of clip; quality preset (1024) ~40s per 1s. Extreme close-ups can grey-mask at any preset.
- Parametric transition/filter counts are combinations generated on demand,
  not stored files; many look similar/bad — pick with taste, preview first.

## Files

`agent_cli.py` agent layer · `megha_editor.py` engine+UI · `transitions_lakhs.py`
parametric engine · `bg_remove.py` bg removal · `project.schema.json`/`SCHEMA.md`
project format · `examples/` agent recipes · `projects/` project JSON ·
`exports/` renders · `FEATURES.md` tested checklist.

## Pro tools (2026-12-16)
`python3 agent_cli.py pro status|captions|beats|reframe|silence --input F`
faster-whisper (MIT, .venv-edit, tiny default, word timestamps) · librosa
(ISC, .venv-beats, real beat tracking - slower, ~60-80s first run under load) ·
OpenCV (Apache-2.0, .venv-cv, centre-x track, anime face hit low, motion
fallback) · silence ranges via ffmpeg. Colour-science (BSD) + auto-editor
(Unlicense) cloned in ~/workspace/tools/ for reference, not yet wired.

## See-video (2026-12-16)
`python3 see_video.py VIDEO --out DIR` -> REPORT.md/report.json/sheet.jpg: cuts, beat offsets, OCR captions, transcript, BPM/drop/LUFS, energy, palette, loop, score. Agent MUST eye-check sheet and fill action timeline + transition audit (nice/bad why at exact timestamps). Skill: ~/workspace/custom-skills/see-video/SKILL.md. RapidOCR installed in .venv-cv.

## Creator model (2026-12-16)
`creator_model.py train|create --clips ... --song ... --name X --out DIR` (.venv-beats): measures clip/song context, predicts recipe (template/transition/beats-per-clip/caption/hook/energy, ExtraTrees 6 heads, JSON-exported), renders best-of-3 ~12s candidates, taste model picks winner, small+sheet+creator-report.json. No upload.
Trained more 2026-12-16 night (user Arlecchino v4 = 50% nice, clips A1, NO captions, varied transitions; Raiden approved; Gojo 1%): taste v3 dataset `your_files/ai-model-training/v3-more/dataset_v3.npz` (537 windows, held-out MAE 0.899, good/bad 86.9%), calibration +0.889 variety / -0.4 captions-on-pure-edit in `taste_score()`. Creator rules: pure edit caption=`none`, transition=`varied-mix`, hook=`action-hook` (mean acc 95.4% vs distilled rules). Whole-env+Reddit+harsh-loop: `your_files/ai-model-training/v4-env-reddit-iterate10/` (397 skills, 316 presets, TASTE/breakdowns/ratings, Reddit-insight summary; v1-v20 harsh loop, curated transition family > grab-bag per TASTE/Reddit). Honest: not master level; LOVO weak, needs user ratings/views labels + velocity/internal-sync features.
