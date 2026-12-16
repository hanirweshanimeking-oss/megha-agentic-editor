# Megha Editor project JSON — schema guide

Machine schema: `project.schema.json` (also `agent_cli.py schema`).
A project is one JSON object; agents create it with `project create`, edit it
with `project edit` ops or directly, then `project validate` → `project sheet`
→ `project export`. All times are **seconds**. Paths are local files.

```json
{
  "name": "gojo-reel",
  "width": 540, "height": 960, "fps": 30,
  "preset": "trend-jjk-flash-reveal",
  "grade": {"contrast": 1.2, "saturation": 1.3, "brightness": -0.03},
  "audio": {"path": "song.mp3", "offset": 12.5, "volume": 1.0,
            "bass_boost_db": 6, "bpm": 140.0, "beats": [0.21, 0.64, 1.07]},
  "hook": {"text": "WAIT FOR IT", "duration": 1.0, "anim": "pop"},
  "clips": [
    {"path": "gojo1.mp4", "in": 0.0, "out": 0.86, "speed": 1.0,
     "effect": "punch-zoom", "filter": "neon-night",
     "transition": {"type": "fadewhite", "duration": 0.1}},
    {"path": "gojo2.mp4", "in": 0.3, "out": 1.16, "velocity": "bullet",
     "transition": {"type": "slideleft", "duration": 0.18}}
  ],
  "captions": [
    {"text": "DOMAIN EXPANSION", "start": 0.9, "end": 1.7,
     "style": "hook-big", "anim": "pop"}
  ]
}
```

## Fields

- `width/height/fps` — even dimensions. 540×960 review, 1080×1920 master.
  Ratios: `9:16` 540×960 · `1:1` 720×720 · `4:5` 720×900 · `16:9` 960×540 · `3:4` 720×960.
- `audio` — music: `path` (caller-supplied/authorized only), `offset` = drop
  point in song, `volume`, `bass_boost_db`, `bpm`/`beats` (filled by beat
  detection), `fade_in/fade_out`, `eq{bass,mid,treble}`, `ducking{enabled,amount}`.
  Empty `path` = silent export (add music from platform library at upload).
- `voice` — optional voice track, same shape; music ducks under it.
- `hook` — big text from t=0 for `duration` s. Hook belongs in frame 1.
- `clips[]` — timeline in order:
  - `path, in, out` (required; `out > in`, source seconds), `speed` (>0).
  - `effect`: none · push-in · punch-zoom · shake · flash-in · slow-mo ·
    speed-ramp · vignette · bw · warm · cool.
  - `filter`: named filter (vivid, dark-mood, cel-pop, neon-night, …);
    `lut`: `.cube` name/path.
  - `transition{type,duration}` — into the *next* clip; 31 xfade types
    (`agent_cli.py transitions catalog` lists them). After `snap-beats` the
    transition centre lands exactly on the beat.
  - `velocity`: preset (`bullet`, `hero`, `flash-in`, `ramp-up/down`,
    `montage-pulse`) or `[[fraction,speed],...]` points.
  - `keyframes[]`: `{t, scale, x, y, opacity, rotation}` (t from clip start).
  - `mask{type,x,y,w,h,feather,invert}`, `chroma{color,similarity,blend,bg}`,
    `reverse`, `freeze{at,duration}`, `crop{x,y,w,h}`, `rotate_deg`, `opacity`.
- `captions[]` — `{text,start,end,style,anim}`; styles: pop-bold ·
  lyrics-glow · minimal · karaoke · hook-big; anims: pop · fade · slide-up ·
  bounce · shake · typewriter · karaoke · none. Keep captions off the face.
- `overlays[]` — PIP `{path,start,duration,in,x,y,w,opacity,fade,chroma}`.
- `stickers[]` — `{type:text|image, text/path, x,y,size,color,start,end,anim}`.
- `adjustments[]` — time-ranged `{start,end,grade,filter}` layers.
- `grade/filter/lut` — project-wide colour. `preset/template_applied` — info.

Validation (`project validate`): missing files, `out<=in`, empty clips and
bad dimensions are **errors** (block export); unknown effect/filter/transition
names and silent audio are **warnings**.
