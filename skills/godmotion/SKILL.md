---
name: godmotion
description: Original one-command premium reel engine (Godmotion-like, built from scratch, not the paid product). 8 edit types, 12 caption styles, reference study, storyboard, measured beat-sync, velocity ramps, verified render. Use when user wants premium/SSS reel fast, template-style edit, or reference-style reel.
---

# Godmotion — premium reels, one command (original, this machine)

Built 2026-12-16 at user's request for a real version like the paid
template product they linked. **Original implementation** — no copied code,
assets, templates, or text from any paid product. Engine:
`~/workspace/custom-skills/godmotion/godmotion.py` (ffmpeg + numpy + Pillow,
reuses anime-edit-master's measured beat grid + clip scoring).

## One command
```bash
python3 ~/workspace/custom-skills/godmotion/godmotion.py \
  --character-dir ~/workspace/your_files/reels-separated/Jujutsu-Kaisen/Satoru-Gojo \
  --clips-file ~/workspace/custom-skills/anime-edit-master/verified/gojo.json \
  --audio <user-supplied.mp3> --edit velocity-phonk --captions lilita-pop \
  --lyrics lyrics.txt --hook "THE STRONGEST" --duration 15 \
  --out ~/workspace/your_files/<folder>/reel.mp4
```
Outputs: reel + `-cover.jpg` + `-sheet.jpg` + `.json` verify report +
`<name>-godmotion/storyboard.md|png` (+ reference study if `--reference`).

## 8 edit types (`--edit`)
velocity-phonk · lyrics-elegant · outfit-change · quote-portrait ·
voice-motivational · fast-beat · slow-smooth · transformation-loop
Each sets beats/clip, transition speed/set, velocity warp, zoom punch,
shake, motion blur, grade, default caption style. `--list` prints all.

## 12 caption styles (`--captions`)
lilita-pop · anton-slam · fraunces-elegant · word-pop-gold · neon-glow ·
handwritten-mix · quote-serif · bold-inter · fredoka-bounce · cabin-sketch ·
minimal-dm · pink-hit. Preview sheet:
`godmotion.py --caption-sheet styles.png`

## Lyrics (the hard lesson)
- Timed file `start|end|text` per line = captions on exact vocal onsets
  (get onsets from ASR on the user-supplied MP3, cross-check official lyrics).
- Plain lines auto-schedule on beats — only for hook words, never claim
  they are synced lyrics.
- Reference lyric style = few big hits, not captions everywhere, unless
  user asks full lyrics. Ask/confirm which.

## Reference study + storyboard
- `--reference file.mp4` alone: measures duration, scene cuts, avg shot,
  BPM -> `reference-study.md/json`. Match pacing/energy/placement only;
  never copy footage, music, watermark, exact text. Do not scrape-download
  copyrighted reels; Instagram lookup for style/metadata first.
- Every render writes a storyboard (shot table + thumbnail grid).
  `--storyboard-only` = plan first, render after user yes.

## Non-negotiables
- Beat measured, never guessed; transition centres on the beat.
- Verified clips file preferred (auto-scoring can't see rotated/wrong
  character). Frame-check the sheet before sending.
- One character, hook frame 1, one colour world, loop/cliffhanger ending.
- Copyrighted audio only user-supplied or Instagram library; never download.
- Loudnorm -14 LUFS; verify ffprobe + volumedetect + sheet; report BPM,
  shots, duration. Never call a preview real.
- Upload to Instagram only on user's yes for that reel.
