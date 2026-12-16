# Megha Editing Taste Model — trained 2026-12-16

Real trained model (not demo): `edit_taste_model.pkl` (331 KB, sklearn HistGradientBoostingRegressor)
Training code: `train_edit_model.py` · Dataset: `dataset.npz` + `dataset_meta.json` · Benchmark: `benchmark.json`

## Data (no IG/YT footage or music downloaded)
- 10 of our own reels with known verdicts: Raiden V2 (user approved/uploaded), Raiden trend, pro demo,
  glowing-eyes, Ayanokoji Day1/Day3 (published), Gojo v1 (USER: 1% of expectations),
  bench-20s (contaminated), Tiffin Chor + Master Animated (user: not good)
- Frame-domain degradations of good edits labelled low: freeze, black frames, desaturate+darken,
  blur, slow-repeat, weak/no-bass music
- 510 two-second windows, 17 features: motion mean/max/std, hook motion, cut rate/strength,
  static ratio, black/white ratio, saturation, brightness, sharpness, caption-edge proxy,
  colour variance, audio RMS, bass ratio, energy rise
- Context: 316 template presets on disk, reel breakdowns in workspace/your_files/reel-breakdowns/,
  transitions/transactions judged via cut strength + beat features in see_video reports

## Benchmark (held-out, group split by source+degradation, n=118)
- MAE 1.01 / 10 · R2 0.477 · good-vs-bad accuracy 83.1%
- Baseline see_video heuristic: Raiden 8.9 vs Gojo 9.2 (WRONG ranking)
- Trained model: Raiden V2 7.31 vs Gojo v1 1.24 (CORRECT), trend 6.46, bench 2.80
- Best seconds in raw Raiden clip (relative ranking; raw scores low absolute because
  no music/captions yet): 19s, 37s, 5s, 9s, 58s

## Honest current level
World-number-one is the goal, not current state. This is v1: small data (10 reels),
labels partly from degradations, no character/action understanding, CPU only.
Eye-check still wins over model score.

## Roadmap to editing master
1. Feedback loop: every reel user rating (%) + IG/YT views, skip, shares -> new label -> retrain weekly
2. More data: score all scheduled/posted reels (42 scheduled Dec 17-22) with see_video, add views as labels
3. Bigger model on free Colab T4: notebook `colab_train_edit_model.ipynb` (video embeddings / CNN-LSTM)
   Colab session from earlier may have idled out; notebook is ready to run when user opens Colab.
   Local CPU model above is trained and usable now regardless.
4. Action understanding: pose/hand-lift detection, transition-on-action feature
5. Caption model: OCR size/position/animation quality; music drop alignment feature
6. A/B: model picks best 3 cuts, user picks winner, that becomes training label

## Use in editor
see-video skill updated with model path + retrain command. Score every edit before showing user;
if model < 4, redo music/energy/captions/clips before presenting.
