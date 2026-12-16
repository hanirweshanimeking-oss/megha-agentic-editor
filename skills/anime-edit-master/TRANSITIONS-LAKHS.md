# Lakhs of Transitions + Filters — parametric engine

Engine: `~/workspace/tools/megha-editor/transitions_lakhs.py`
Catalog: `~/workspace/tools/megha-editor/catalog-lakhs.json`
Samples: `~/workspace/your_files/lakhs-transitions-filters/`
(sample-transitions-gojo.mp4 12.8s, sample-filters-gojo-sheet.jpg)

## Honest count
Not lakhs of files. Parametric combinations generated on demand via ffmpeg;
many look similar or bad — taste gate picks good ones. Never claim every
combination is a unique good transition/filter.

### Transitions: 57,933,824 combinations (5.79 crore)
`(58 xfade bases + 12 custom patterns x 4 directions x 8 easings) x
8 durations x 4 motion-blur x 4 RGB-split x 4 flash x 4 shake x 4 pulse x
8 grades x 2 flip = 442 x 131,072`
- Custom patterns (xfade custom expr, real easing): wipe-eased, soft-wipe,
  bars, blinds, checker, circle-eased, diamond, diagonal, radial-sweep,
  fade-eased, iris-soft, venetian. Easings: linear, ease-in/out/inout,
  cubic in/out, back, expo. Built-in xfade bases have fixed easing.
- Transition centre lands exactly on the beat: offset = beat - duration/2.

### Filters: 20,995,200 combinations (2.1 crore)
`10 curves x 6 hue x 5 saturation x 4 contrast x 3 gamma x 3 glow x
3 grain x 3 vignette x 3 sharpen x 3 softblur x 3 chroma x 8 anime styles`
Anime styles: cel-pop, manga-bw, neon-night, pastel, golden, cold-villain,
retro-80s, none.

## Validation (2026-12-16)
30/30 random transition combos rendered correctly (270x480, beat-centred,
duration checked); 12/12 random filter combos rendered. Sample Gojo reel:
8 transitions at 0.18s, beat 0.8s per segment. Filter sheet eye-checked.

## CLI
```
python3 ~/workspace/tools/megha-editor/transitions_lakhs.py catalog
python3 ~/workspace/tools/megha-editor/transitions_lakhs.py random --seed 7
python3 ~/workspace/tools/megha-editor/transitions_lakhs.py random --kind filter --seed 7
python3 ~/workspace/tools/megha-editor/transitions_lakhs.py preview --clip-a A.mp4 --clip-b B.mp4 --out out.mp4 --beat 1.0 --seed 7
python3 ~/workspace/tools/megha-editor/transitions_lakhs.py filter-preview --clip A.mp4 --out out.mp4 --seed 7
# or exact params: --params '{"base":"slideleft","direction":"left","easing":"linear","duration":0.18,"blur":2,"rgb":4,"flash":"white","shake":4,"pulse":0.04,"grade":"vivid","flip":0}'
```
Python: `import transitions_lakhs as T; T.transition_graph(p, beat=...)`,
`T.filter_graph(p)`, `T.random_transition(rng)`, `T.random_filter(rng)`.

## How Muse picks per beat (taste, not random spam)
1. Mode first: pure-edit = slide/smooth/zoom family alternating L/R,
   duration 0.12-0.25s on fast beats, centre on measured beat.
2. Energy: drop beat = flash white/gold + pulse 0.09 + shake 9; normal
   beat = no flash, shake 0-4, rgb 0-4. Never every layer maxed.
3. One colour world per reel: pick ONE grade/filter combo, vary only
   transition base/direction. Random filter per clip = mess.
4. Lyrics/voice mode: soft-wipe/fade-eased 0.35s, no shake/rgb.
5. Generate 3 candidates for hero transition, frame-check, taste gate,
   keep best. Reject black/pink flash frames, wrong character, text clips.
6. Filters: start from anime style, then small hue/sat tweaks; extreme
   hue/grain/chroma only for glitch beats.
