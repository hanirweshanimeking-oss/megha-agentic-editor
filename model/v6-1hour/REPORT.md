# V6 1-hour training loop

Iterations: 157 in ~55 min. Taste MAE 0.944, acc 0.806.

Best iter 124: combined 65.11, harsh calibrated 62.0% (user anchor v16=51%, v5 best est 59.2%), taste 5.722, peak offset 84.1ms, warm 0.039.

Best params: `{"ramp": 0.85, "sat": 1.547, "trans_dur": 0.041, "bass": 6.0, "avg_speed": 0.985, "hold_scale": 0.957, "trans": "hard"}`

| iter | combined | harsh% | taste | peak ms | warm |
|---|---|---|---|---|---|
| 124 | 65.11 | 62.0 | 5.722 | 84.1 | 0.039 |
| 128 | 65.11 | 62.0 | 5.722 | 84.2 | 0.039 |
| 136 | 65.11 | 62.0 | 5.722 | 84.2 | 0.039 |
| 117 | 65.1 | 62.0 | 5.72 | 84.2 | 0.03 |
| 119 | 65.1 | 62.0 | 5.72 | 84.4 | 0.036 |
| 153 | 65.1 | 62.0 | 5.72 | 84.4 | 0.039 |
| 139 | 65.09 | 62.0 | 5.718 | 84.1 | 0.039 |
| 152 | 65.09 | 62.0 | 5.718 | 84.4 | 0.039 |
| 87 | 65.08 | 62.0 | 5.717 | 84.2 | 0.03 |
| 116 | 65.07 | 62.0 | 5.714 | 84.4 | 0.024 |

Harsh calibrated to user v16=51%, v5 best est 59.2%. Same A1 clips/song ceiling; estimate only, user rating is truth. Not master yet. No captions, no upload.