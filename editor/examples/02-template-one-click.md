# Recipe 2 — Template one-click (300+ recreated presets)

Templates are clean-room recreations of public editing styles (mechanics
only — no proprietary template files/assets/music). Music is caller-supplied
or added from the platform library at upload time.

```bash
cd megha-editor
# 1. Find a template by vibe/character/mode
python3 agent_cli.py presets list --query jjk --limit 10
python3 agent_cli.py presets list --mode pure-edit --limit 20
python3 agent_cli.py presets show --name trend-jjk-flash-reveal

# 2. Project from clips + song, beats detected
python3 agent_cli.py project create --name jjk-flash \
  --clips "/clips/gojo1.mp4,/clips/gojo2.mp4,/clips/gojo3.mp4,/clips/gojo4.mp4" \
  --audio /path/song.mp3 --detect-beats --out projects/jjk-flash.json

# 3. ONE CLICK: preset styling + beats-per-clip timing + ending caption
python3 agent_cli.py presets apply --project projects/jjk-flash.json \
  --name trend-jjk-flash-reveal --template

# (Without --template, apply only restyles transitions/grade/filter/bass
#  and keeps your clip timing — then snap yourself:)
python3 agent_cli.py project snap-beats --project projects/jjk-flash.json

# 4. Validate, view contact sheet, export small
python3 agent_cli.py project validate --project projects/jjk-flash.json
python3 agent_cli.py project sheet --project projects/jjk-flash.json \
  --out exports/jjk-flash-sheet.jpg
python3 agent_cli.py project export --project projects/jjk-flash.json \
  --out exports/jjk-flash.mp4
```

Import a NEW style: supply the template as a video file (screen-record/export).
Breakdown → written notes → recreated preset → appears in `presets list`.
Proprietary template links/files are refused by design.
