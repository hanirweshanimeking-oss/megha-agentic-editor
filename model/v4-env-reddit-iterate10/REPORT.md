# Intensive training + 10-iteration harsh reel (2026-12-16)

Env: 397 skills (192 editing-relevant), 316 presets, TASTE.md, breakdowns, user ratings. Reddit insights in env-corpus.json (direct reddit threads not returned by search; summary source labelled).

Creator recipe (Arlecchino ctx): {'template': 'montagem-velocity', 'transition': 'varied-mix', 'beats_per_clip': '1', 'caption': 'none', 'hook': 'action-hook', 'energy': 'build-drop'} mean acc 0.9537

| v | fix | taste cal | harsh % |
|---|---|---|---|
| 1 | baseline worst | 4.256 | 1.0 |
| 2 | cuts 1.5 beats | 4.309 | 1.0 |
| 3 | varied transitions | 4.995 | 9.8 |
| 4 | colour world sat1.7 | 5.585 | 16.2 |
| 5 | speed+bass energy | 5.482 | 26.7 |
| 6 | A1 order hook/payoff | 5.444 | 33.1 |
| 7 | drop aligned + loop (=v4-like) | 5.619 | 46.1 |
| 8 | curated transition family, short (TASTE/Reddit) | 5.206 | 54.0 |
| 9 | sharpen/contrast, sat hotter | 5.329 | 55.2 |
| 10 | final: sat balanced, transitions shortest | 5.228 | 57.2 |

Best: v10 harsh 57.2% taste 5.228. No captions, A1 Arlecchino clips, no upload. Harsh % calibrated so v4-like params ~= user 50%.