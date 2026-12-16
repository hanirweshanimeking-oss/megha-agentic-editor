# Megha Creator Model — creates edits, not just rates (2026-12-16)
Code: ~/workspace/tools/megha-editor/creator_model.py · Model: creator_model.json (JSON trees, no pickle)
Heads: template_family, transition, beats_per_clip, caption_style, hook_type, energy_curve
Context: clip motion/sat/brightness/sharp/portrait + song BPM/bass/RMS/drop/dark-ratio (measured)
Training: 6000 contexts, expert-rule labels distilled from reel breakdowns, TASTE lessons, user verdicts
(Raiden V2 approved vs Gojo v1 1%). Held-out mean accuracy 94.7% vs those labels — honest: this
distils known taste into a model, it is not yet learned from thousands of real labelled edits.
Pipeline: clips+song -> recipe -> best-moment picks -> render 3 candidates (~12s each) ->
taste model scores -> winner + small faststart + sheet. Demo: demo/ (Arlecchino, montagem-velocity,
flash-shake predicted; winner variant 2 zoomin/2-beat, taste 5.75 vs 4.66 predicted-recipe).
Benchmark vs previous: taste v1 MAE1.01/83.1%, v2-100x mean MAE1.42/80.6% (rating only, story fail);
creator adds recipe selection + generation loop. Roadmap: user rating% + views per generated edit as
labels, story/voice head, action/pose features, caption animation quality, Colab bigger model.
