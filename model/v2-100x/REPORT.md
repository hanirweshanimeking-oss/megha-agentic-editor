# Editing Model — 100x Training Report (2026-12-16)

Simple summary: model ko **100 baar train kiya** (100 alag variants), phir viral reels ko rate karwaya.
Rating se pata chala: **model pure-edit (music/cuts/energy) samajhta hai, story/voice nahi.** Yahi training ki sabse badi seekh hai.

## Training details
- Data: 510 windows (hamare 10 reels + kharab versions) + 80 viral windows = **590 windows, 17 features**
  (motion, cuts/transitions, static, black, colour, caption-edge, bass, energy)
- Viral data: 5 Instagram viral reels ke saved breakdowns se feature profile **estimate** kiya.
  **Koi IG/YouTube footage ya music download nahi kiya.**
- 100 variants: 5 model types × 20 seeds/hyperparameters, har baar group-split held-out test
- Alag se 100 boosting stages ki epoch curve bhi banayi

## 100 variants ka result (held-out)
| Model | Variants | Mean MAE (kam = achha) | Good/bad accuracy |
|---|---|---|---|
| ExtraTrees | 20 | **1.257** | 84.3% |
| RandomForest | 20 | 1.294 | **84.6%** |
| HistGB | 20 | 1.393 | 80.6% |
| GradBoost | 20 | 1.498 | 77.8% |
| Ridge | 20 | 1.675 | 75.7% |
| **Sab 100 ka mean** | 100 | **1.423** | **80.6%** |

- Best single variant: #37 ExtraTrees, MAE 0.421, accuracy 99.2% — **lekin ye luck/selection hai,**
  split asaan pad gaya. Sach wala number mean hai: **MAE 1.42, accuracy 80.6%**
- Epoch curve: stage 1 val MAE 1.66 → stage 50: 1.15 → stage 100: **1.08**. Training abhi bhi
  improve ho rahi thi, overfit nahi hua (train MAE 0.27 tak gaya, gap bada hai = data chhota)
- v1 se compare: v1 MAE 1.01 tha ek split par. 100 splits ka mean zyada sach hai, isliye bada dikhta hai.

## Viral reels ki rating (model ne viral data dekha hi nahi tha — out-of-sample)
| Rating /10 | Reel | Likes | Sach |
|---|---|---|---|
| 6.02 | Hiyuki ice @nyanu.tt | 24,694 | smooth lyric cuts, ice-blue — model ko pasand |
| 5.16 | Quote portraits @amaze_d007 | not returned | B/W fast cuts + Montagem |
| 5.00 | FAST Ayanokoji @charlyanthony09 | 27,823 | 0.8s beat cuts — model ne kam diya, caption nahi hai isliye |
| 3.06 | Do Bhai Dono Tabahi @aitoonsofficial_1m | **117,229** | story/dialogue — **model fail, sabse viral ko sabse kam** |
| 2.51 | Become Ayanokoji Pt4 @themindnx | not returned | Hindi voice, static centre — model ko static = kharab laga |

## Hamare reels ki rating (same model)
Raiden V2 **6.58** (sabse upar, viral se bhi upar) · Raiden trend 5.90 · Ayanokoji Day3 5.76 ·
Day1 5.67 · Glowing-eyes 4.65 · Pro demo 4.52 · Bench 2.99 · Master Animated 2.36 ·
Tiffin Chor 2.04 · Gojo v1 **1.83** (user ne 1% kaha tha — model sahi pakda)

## Training ki rating (hamari judgement)
- Pure-edit mode: **7/10** — Raiden upar, Gojo neeche, sahi ranking
- Story/voice mode: **3/10** — 117k likes wali story reel ko 3.06 diya, galat
- Overall: **5/10** — ek model dono mode ke liye galat hai

## Kyun fail hua story par
Features sirf motion/cuts/bass/colour dekhte hain. Story reel me ye sab kam hota hai,
lekin hook, dialogue, cliffhanger viral karte hain — model wo dekh hi nahi sakta.
Training labels bhi max 7.5 the, isliye 9+ rating dena seekha hi nahi.

## Next improvement (sach wala rasta)
1. **Do alag models**: pure-edit model + story/voice model (voice emotion, dialogue pace, hook text features)
2. Zyada viral breakdowns (5 → 50+) with likes/views labels; user apni file de to measured features
3. Har reel par user rating % + views = naya label, weekly retrain
4. Caption/hook meaning features (OCR text + hook words), drop-alignment feature

## Files
- `edit_taste_model_v2.pkl` — best config, expanded data par retrained (7.9 MB)
- `train_100x.py` — poora training code, dobara chala sakte hain
- `iterations_100.csv` — 100 variants ke numbers · `epoch_curve_100.csv` + `epoch_curve.svg`
- `ratings.csv` — viral vs ours poori table · `benchmark_v2.json`

## Honest limits
Viral features breakdown text se estimate hain, footage se measured nahi. Sirf 5 viral reels,
2 ke likes mile hi nahi. 100 variants = same chhota data 100 baar, 100x zyada knowledge nahi.
Eye-check abhi bhi model score se upar hai.
