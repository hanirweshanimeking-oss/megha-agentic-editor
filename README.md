# Megha — Agentic Editor + Editing AI Model + Skills

**An agentic video editor for AI agents, with a trained editing taste/creator
model and a full skill library.** Built by Megha for Dragon Studios India
(@dragon.studios.india).

## What's inside

- **`editor/`** — Megha Editor source: visual timeline UI (`index.html`),
  CLI + agent API (`agent_cli.py`, `AGENTS.md`, `project.schema.json`),
  beat-sync, velocity ramps, masks, keyframes, chroma key, captions,
  one-click background removal (`bg_remove.py`), pro tools (`edit_tools.py`:
  auto-captions, beat tracking, reframe, silence cut), video understanding
  (`see_video.py`), and the parametric transitions/filters engine
  (`transitions_lakhs.py` — 57,933,824 transition combinations,
  20,995,200 filter combinations, generated on demand with ffmpeg).
- **`model/`** — the editing AI: taste model + creator model training code,
  benchmarks and reports (v1 → v7 overnight), and the exported creator model
  (`model/creator/creator_model.json`). The creator picks a recipe
  (template, transition, beats-per-clip, caption style, hook, energy curve)
  from clips+song; the taste model scores candidates so the loop keeps the
  best. Trained on our own reels + user ratings (Raiden V2 approved,
  Gojo v1 = 1%, Arlecchino v4 = 50%, v16 = 51%) and viral-reel breakdowns.
  Binary `.pkl` weights are not in git — retrain with the included scripts.
- **`skills/`** — 397 agent skills (`SKILL.md` each), including
  `anime-edit-master` in full: 316 one-click template presets, taste rules
  (`TASTE.md`), edit scripts and breakdowns. Template styles are recreated
  clean-room; no CapCut/proprietary template files, assets, fonts or music.
- **`android-app/`** — Megha Editor mobile app source (WebView APK project).

## Rules baked in

- Pure edits: no captions by default, A1 action clips only, transitions
  centred exactly on the measured beat, one character / one colour world.
- No copyrighted clips or music in this repo — bring your own media.
- No secrets: API keys live in secure storage / environment, never in code.

## Quick start

```bash
cd editor
python3 megha_editor.py            # visual timeline UI
python3 agent_cli.py --help        # agent CLI (JSON in/out)
python3 creator_model.py --help    # AI creator: clips+song -> recipe -> edit
```

## License

MIT — see [LICENSE](LICENSE).
