---
name: megha-editor
description: Agentic video editor for AI agents — beat-sync reels, one-click templates, parametric transitions/filters, captions, AI bg removal, contact-sheet check, ffmpeg export via JSON CLI (agent_cli.py) + JSON projects. Use when an AI agent must create/edit a reel or short video programmatically, apply a template, sync cuts to beats, add lyric captions, or remove a video background. Local caller-supplied media only; never download copyrighted music/video or proprietary template files.
---

# Megha Editor (agentic editor for AI)

Full agent manual: `AGENTS.md` in this folder. Project format:
`project.schema.json` + `SCHEMA.md`. Recipes: `examples/`.

## Quick start (CLI only, no UI)

```bash
cd megha-editor
python3 agent_cli.py capabilities
python3 agent_cli.py project create --name reel1 --clips "a.mp4,b.mp4,c.mp4" \
  --audio song.mp3 --detect-beats --hook "WAIT FOR IT" --out projects/reel1.json
python3 agent_cli.py presets apply --project projects/reel1.json \
  --name trend-jjk-flash-reveal --template
python3 agent_cli.py project snap-beats --project projects/reel1.json
python3 agent_cli.py project validate --project projects/reel1.json
python3 agent_cli.py project sheet --project projects/reel1.json --out exports/reel1-sheet.jpg
python3 agent_cli.py project export --project projects/reel1.json --out exports/reel1.mp4
```

Contract: stdout = one JSON object (`{"ok":true,...}` /
`{"ok":false,"error":{"code","message","hint"}}`), logs on stderr, exit
2 usage · 3 not-found · 4 render. Machine input via `--json '{...}'`/`--stdin`.

## Must-do

1. Detect beats → snap transition centres onto beats; sanity-check BPM.
2. View the contact sheet before export (wrong character/rotation/subtitles).
3. Hook frame 1; pure-edit (music, no voice) vs story (voice on top) — never mix.
4. Real sung lyrics only, timed to audio; even-split lyric timing is a draft.
5. Caller-supplied/authorized media only. No copyrighted downloads, no
   proprietary CapCut files/assets, no upload without owner's explicit yes.
6. Small export first (540×960); master (1080×1920) after approval.
