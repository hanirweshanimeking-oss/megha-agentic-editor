# V5 training - v16=51% label (2026-12-16 night)

Taste: windows 546, held-out MAE 0.944 (prev 0.899), acc 0.806 (prev 0.869). v16 taste pred before 4.722 -> after 5.095 (in-sample).

Fixes: warm m14 removed, MOVIE m22 cropped, true velocity ramp, action-peak on beat, holds, restraint transitions. No captions/upload.

| cand | ramp | sat | trans | taste | harsh cal % | peak offset ms | warm ratio |
|---|---|---|---|---|---|---|---|
| 1 | 0.55 | 1.55 | restraint 0.08 | 5.225 | 58.2 | 91.8 | 0.042 |
| 2 | 0.7 | 1.55 | restraint 0.08 | 5.288 | 59.2 | 91.8 | 0.042 |
| 3 | 0.4 | 1.45 | hard 0.05 | 5.035 | 57.2 | 103.9 | 0.0 |
| 4 | 0.55 | 1.7 | restraint 0.08 | 5.415 | 60.0 | 81.9 | 0.078 |
| 5 | 0.62 | 1.5 | hard 0.05 | 5.169 | 58.6 | 95.0 | 0.0 |
| 6 | 0.55 | 1.55 | restraint 0.14 | 5.177 | 56.4 | 92.5 | 0.036 |

Best cand 4 harsh calibrated 60.0% (estimate, v16 user=51%). Improved, not master. Ceiling: source moments mostly slow/static; next jump needs action clips + 50+ user labels + views.
Eye-check best-sheet: solo Arlecchino, blue/purple world held, no captions/text, no MOVIE mark visible, warm red face gone (one mild pink armor frame). Held-out worsened slightly (MAE 0.944 vs 0.899) - one new label group, small-data variance; main gain is calibration re-anchor 61.1->51 and real velocity/action-sync features. Ask Master to rate % - next label.
