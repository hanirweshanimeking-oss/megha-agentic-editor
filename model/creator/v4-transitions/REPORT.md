# V4 — transitions changed
Same A1 Arlecchino clips/order [24,14,26,20,28,34,30,22,36,38] cycled 15 segments,
same ADRENALINE music start 54.3, saturation 1.7, speed 1.3, 10.47s, NO captions.
Only change vs v3: old shake removed, 14 varied transitions, each CENTRED exactly
on its cut (1.5 beats @129.2 BPM, seg 0.697s; xfade offset = boundary - dur/2):
zoom-whip(smoothleft+zoom punch) .24, slideleft .18, fadewhite flash .12, slideup .18,
pixelize glitch .18, slideright .18, circleopen .20, hblur whip .18, slidedown .18,
radial .20, squeezeh .18, zoom-whip(smoothright+zoom punch) .24, diagtr .18,
fadewhite flash .12 (loop). Head punches: zoom decay / brightness flash / hue glitch.
Eye-check transition-sheet (boundary-0.07/0/+0.07 per cut): all transitions visible
mid-blend at centre frame, solo Arlecchino, no text. First render zoomin xfade gave
1 black frame at 0.70s — replaced with smooth+zoom punch, re-rendered.
Blackdetect: remaining brief black frames (2.2/3.07/4.1/5.67/9.17s) are in the source
clips themselves (same in v3), not added by transitions.
