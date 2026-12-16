# Recipe 1 — Beat-sync reel from clips + song (agent, CLI only)

Goal: pure-edit reel, cuts/transitions centred on measured beats, hook frame 1.
Media: caller-supplied clips + song (never download copyrighted audio).

```bash
cd megha-editor
# 1. Measure the song first (check BPM is sane, not half/double-time)
python3 agent_cli.py beats --input /path/song.mp3

# 2. Create project (detects beats into the project)
python3 agent_cli.py project create --name gojo-beat \
  --clips "/clips/gojo1.mp4,/clips/gojo2.mp4,/clips/gojo3.mp4,/clips/gojo4.mp4,/clips/gojo5.mp4,/clips/gojo6.mp4" \
  --audio /path/song.mp3 --audio-offset 12.5 --detect-beats \
  --hook "WAIT FOR IT" --out projects/gojo-beat.json

# 3. Style it: alternating slides + punch zooms, bass up
python3 agent_cli.py project edit --project projects/gojo-beat.json --ops '[
  {"op":"set_all_clips","fields":{"effect":"punch-zoom"}},
  {"op":"set","path":"audio.bass_boost_db","value":6},
  {"op":"set_grade","fields":{"contrast":1.2,"saturation":1.3}}]'

# 4. Snap transition centres onto beats
python3 agent_cli.py project snap-beats --project projects/gojo-beat.json

# 5. Validate + VISUAL CHECK (view the sheet image before exporting)
python3 agent_cli.py project validate --project projects/gojo-beat.json
python3 agent_cli.py project sheet --project projects/gojo-beat.json \
  --out exports/gojo-beat-sheet.jpg

# 6. Small export for review; master only after approval
python3 agent_cli.py project export --project projects/gojo-beat.json \
  --out exports/gojo-beat.mp4
# master: add --width 1080 --height 1920
```

Machine-input equivalent of step 2 (for agents that prefer JSON):
```bash
echo '{"name":"gojo-beat","clips":["/clips/gojo1.mp4","/clips/gojo2.mp4"],
       "audio":"/path/song.mp3","detect_beats":true,"hook":"WAIT FOR IT",
       "out":"projects/gojo-beat.json"}' \
  | python3 agent_cli.py project create --stdin
```
