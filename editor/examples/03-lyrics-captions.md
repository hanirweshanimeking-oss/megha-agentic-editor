# Recipe 3 — Lyrics captions (real lyrics, synced)

Rule: captions must be the **real sung lyrics**, timed to the audio, in the
reference style, not covering the face. `captions-lyrics` even-splits timing
(draft only); word-accurate sync needs ASR word onsets supplied by the agent
via `captions-add` / edit ops, or an SRT/VTT import.

```bash
cd megha-editor
# Project first (see recipe 1/2), then:

# A) Draft: lyric lines even-split over the sung span
python3 agent_cli.py project captions-lyrics --project projects/reel.json \
  --text "line one|line two|line three" --start 4.0 --end 10.0 \
  --per line --style lyrics-glow --replace

# B) Word-by-word karaoke draft over a span
python3 agent_cli.py project captions-lyrics --project projects/reel.json \
  --text "kya fitoor door raha kyun jaaye na" --start 4.0 --end 7.5 \
  --per word --style karaoke

# C) Accurate: ASR onsets, one caption per word/phrase (agent supplies times)
python3 agent_cli.py project edit --project projects/reel.json --ops '[
  {"op":"clear_captions"},
  {"op":"add_caption","text":"KYA FITOOR","start":4.02,"end":4.61,"style":"lyrics-glow","anim":"pop"},
  {"op":"add_caption","text":"DOOR RAHA","start":4.61,"end":5.20,"style":"lyrics-glow","anim":"pop"}]'

# D) Import subtitles (SRT/VTT) instead
python3 agent_cli.py project captions-srt --project projects/reel.json \
  --input /path/lyrics.srt --replace

# Check + export
python3 agent_cli.py project validate --project projects/reel.json
python3 agent_cli.py project sheet --project projects/reel.json --out exports/reel-sheet.jpg
python3 agent_cli.py project export --project projects/reel.json --out exports/reel.mp4
```

Full-song lyrics reel = same flow with captions spanning the whole song and
enough clips to cover it; verify sync at start/middle/end before delivery.
