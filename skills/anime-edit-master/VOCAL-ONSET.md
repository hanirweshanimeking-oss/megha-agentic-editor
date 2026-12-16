# Vocal-onset timed lyrics — `vocal_onset.py`

Real lyric captions timed to when the singer actually starts each phrase/word,
instead of guessing on beats. Pure stdlib in the main process; faster-whisper
runs in a subprocess under its venv python (auto-found). **User-supplied audio
only — never downloads music.**

## Outputs

- **Timed lyrics** (`--out`): one phrase per line, `start|end|text` (seconds).
  This is exactly the format `godmotion.py --lyrics` already parses
  (and what fast_reel's `--lyrics` should accept).
- **Word JSON** (`--words`): `[{"word": ..., "start": ..., "end": ...}, ...]`
  for word-by-word pop captions.

## 1. Transcribe user-supplied audio

```bash
python3 ~/workspace/custom-skills/anime-edit-master/vocal_onset.py transcribe \
  ~/workspace/user/files/KALYANI__with_Shreya_Ghoshal__ARJN___KDS___FIFTY4___RONN___Kya_Fitoor_Door_Raha_Kyun_JaayeNa_Lyrical_128k__1_2gez.mp3 \
  --start 98 --end 150 --language hi --offset -98 \
  --out lyrics.txt --words words.json --asr-out asr.json
```

- `--start/--end` — window in song seconds (ffmpeg slices it to 16k mono first).
- `--offset` — added to every time. Use `-<audio_start>` so times are
  reel-relative: reel uses song from 98s ⇒ `--offset -98`, first phrase ≈ `0.000|…`.
  Anything ending at/before reel t=0 is dropped, starts clamp to 0.
- `--language hi` — pass it for Hindi songs; auto-detect misreads sung Hindi
  (the auto run on Kalyani produced romanised gibberish). `te`, `en`, … as needed.
- `--model small` (default), `--python <venv>/bin/python` (default: auto-find
  `~/workspace/your_files/like-this-reel/ddot-v3-work/.venv`, else
  `$VOCAL_ONSET_PYTHON`), `--model-dir` (default: that folder's cached `models/`).
- `--asr-out asr.json` — save raw segments so you never re-transcribe (see §2).
- VAD is **off** by default (it eats sung vocals over music); `--vad` to enable.
- `--initial-prompt "<real lyric line>"` can bias spelling toward the true lyrics.
- Flat shorthand works too: `vocal_onset.py song.mp3 --start 98 …`

## 2. Convert existing ASR JSON (no whisper run)

Accepts the ddot-v3-work format `[{s,e,text,words:[{w,s,e,p}]}]`
(`asr.py` / `asr-hi.py`), this module's `--asr-out`, and
`[{start,end,text,words:[{word,start,end}]}]` shapes.

```bash
python3 ~/workspace/custom-skills/anime-edit-master/vocal_onset.py convert \
  ~/workspace/your_files/like-this-reel/ddot-v3-work/asr-hi.json \
  --offset -98 --out lyrics.txt --words words.json
# -> 0.000|3.640|दे मेरी लगल भान लिखर नद लिगन्ड़वो   (10 phrases, 83 words)
```

`--start/--end` here filter in source (song) time, before `--offset`.

## 3. Caption shaping (both modes)

- `--max-words 4` — chunk long phrases to ≤4 words, timed from word onsets
  (good for pop captions). `--max-phrase-sec 2.5` does the same by duration.
- `--min-prob 0.3` — drop low-confidence words.
- Phrase start = first word's onset (not the looser segment start); a phrase
  never runs past the next phrase's onset; `|` in text is sanitised to `/`
  (godmotion splits lines on `|`).

## 4. Wire into the edit

```bash
python3 ~/workspace/custom-skills/godmotion/godmotion.py \
  --character-dir <clips> --audio <user-supplied.mp3> --audio-start 98 \
  --lyrics lyrics.txt --duration 30 --out reel.mp4
```

Times in `lyrics.txt` must already be reel-relative (that's what `--offset`
is for) — godmotion keeps timed onsets as-is and drops phrases starting
after `--duration`.

In-process (fast_reel / godmotion import):

```python
import vocal_onset as vo
segments = vo.load_asr_json("asr-hi.json")            # or vo.transcribe(mp3, start=98, end=150, language="hi")
phrases, words = vo.build(segments, offset=-98, max_words=4)
vo.write_lyrics(phrases, "lyrics.txt"); vo.write_words(words, "words.json")
```

## Honest limits

- Whisper `small` on sung Hindi over a full mix gets **timing right, words
  approximate** (e.g. कल्याणी heard as कल आनी), and short windows decode worse
  than long ones: a fresh 20s Kalyani test (98–118s, `--language hi`) produced
  noticeably worse text than the existing 52s `asr-hi.json` run over the same
  passage. Prefer transcribing a **wider window than the reel** (or reusing a
  saved `--asr-out`), keep the onsets, and hand-correct the text to the real
  lyrics — or re-run with `--initial-prompt`. Never present raw ASR text as
  the real lyrics without checking.
- Transcription is CPU-heavy: that 20s window took 6m32s wall (1m36s CPU)
  while other renders were competing for the shared CPU. Budget minutes, run
  it once, and reuse via `--asr-out` + `convert`.
