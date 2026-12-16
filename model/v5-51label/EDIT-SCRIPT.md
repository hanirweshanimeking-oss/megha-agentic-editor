# EDIT SCRIPT — V5 Arlecchino Reel (Candidate 4)

> Ye script is reel ko dobara banane ke liye hai.  
> Reel: `best-edit.mp4` / `best-small.mp4`  
> Character: Arlecchino only · Captions: **none** · Upload: not done

## 1. Reel identity

| Item | Value |
|---|---|
| Format | 9:16 vertical, 540×960 master in this render, 30 fps |
| Duration | **11.15 s** = 24 beats |
| Music tempo | **129.2 BPM** |
| One beat | **0.464 s** |
| Music section | ADRENALINE Brazil phonk/funk, song time **54.3 s** se start |
| Audio finish | Loudnorm **-13 LUFS**, true peak **-1.2 dB**, bass **+4 dB** |
| Colour world | Blue / purple only |
| Text / captions | **No captions, no text** |
| Hook | Shot 1, 3 beats hold |
| Payoff | Shot 8, 3 beats hold |
| Ending | Shot 11 = Shot 1 repeat, loop ending |
| Model estimate | Harsh calibrated **60%** estimate only; user rating is truth |

**Main rule:** Ek hi character, ek hi colour world, action peak beat ke paas, transition short aur restraint ke saath. Zyada flash/effect nahi.

---

## 2. Source clips

Moment clips yahan hain:

```text
workspace/your_files/ai-model-training/creator/v2-100/moments/
  m16.mp4  m20.mp4  m22.mp4  m24.mp4  m26.mp4
  m28.mp4  m30.mp4  m34.mp4  m36.mp4  m38.mp4
```

Use nahi kiye:

- **m14** — warm/red frame tha, blue-purple world tod raha tha. Remove.
- **m32** — final plan se remove.
- **m22** use kiya, lekin **1.22× zoom crop** ke saath taaki chhota “MOVIE” mark frame se bahar ho jaye.

Har moment me pehle motion peak measure kiya gaya. Internal cut ko action peak nahi mana gaya. Phir clip window is tarah rakhi gayi ki action peak segment ke beech me aaye:

- **Hit shot:** action peak segment ke **55%** par
- **Hold shot:** action peak segment ke **50%** par
- Measured mean peak-to-beat offset: **81.9 ms**

---

## 3. Shot list — exact clip order

Time output reel ki hai. `Source start` moment clip ke andar ka start hai. `Source window` velocity ramp me consume hone wala source time hai.

| Shot | Output time | Beats | Clip | Type | Source start | Source window | Action peak in reel | Zoom / crop |
|---:|---:|---:|---|---|---:|---:|---:|---:|
| 1 | 0.000–1.393 s | 3 | m24 | **Hook / Hit** | 0.522 s | 1.648 s | 0.788 s | 1.10×, y-bias 0.50 |
| 2 | 1.393–2.322 s | 2 | m20 | Hold | 0.030 s | 1.160 s | 1.857 s | 1.12×, y-bias 0.40 |
| 3 | 2.322–3.251 s | 2 | m26 | Hit | 0.892 s | 1.166 s | 2.840 s | 1.10×, y-bias 0.50 |
| 4 | 3.251–4.180 s | 2 | m28 | Hold | 0.350 s | 1.166 s | 3.713 s | 1.10×, y-bias 0.40 |
| 5 | 4.180–4.877 s | 1.5 | m22 | Hit | 0.950 s | 0.893 s | 4.567 s | **1.22×**, y-bias 0.85 |
| 6 | 4.877–5.574 s | 1.5 | m30 | Hold | 0.053 s | 0.893 s | 5.225 s | 1.10×, y-bias 0.50 |
| 7 | 5.574–6.503 s | 2 | m34 | Hit | 0.030 s | 1.160 s | 6.089 s | 1.12×, y-bias 0.40 |
| 8 | 6.503–7.896 s | 3 | m36 | **Payoff / Hold** | 0.030 s | 1.700 s | 7.202 s | 1.08×, y-bias 0.50 |
| 9 | 7.896–8.825 s | 2 | m38 | Hit | 0.030 s | 1.166 s | 8.409 s | 1.12×, y-bias 0.45 |
| 10 | 8.825–9.754 s | 2 | m16 | Hold | 0.853 s | 1.160 s | 9.289 s | 1.12×, y-bias 0.45 |
| 11 | 9.754–11.147 s | 3 | m24 | **Loop / Hit** | 0.522 s | 1.648 s | 10.502 s | 1.10×, y-bias 0.50 |

### Shot order in one line

```text
m24 → m20 → m26 → m28 → m22 → m30 → m34 → m36 → m38 → m16 → m24
HOOK                                      PAYOFF              LOOP
```

### Why this order works

1. **0–1.393 s Hook:** m24 ko 3 beats diya. Pehle frame se character aur blue-purple world clear hai. Jaldi cut nahi, viewer ko shot padhne ka time milta hai.
2. **1.393–4.180 s Build:** m20, m26, m28 — hold aur hit alternate. Energy badhti hai, lekin har shot action peak ke saath beat par land karta hai.
3. **4.180–5.574 s Fast middle:** m22 aur m30 sirf 1.5 beats each. Yahi sabse fast section hai.
4. **5.574–6.503 s Hit:** m34 energy wapas uthata hai.
5. **6.503–7.896 s Payoff:** m36 ko 3 beats hold. Ye reel ka breathing/payoff shot hai; isko chhota mat karo.
6. **7.896–9.754 s Final push:** m38 hit, phir m16 hold.
7. **9.754–11.147 s Loop:** m24 dobara. Last shot first shot jaisa hai, isliye reel loop me smooth lagti hai.

---

## 4. Beat map

129.2 BPM par beat times:

```text
Beat:   0     1     2     3     4     5     6     7     8
Time: 0.000 0.464 0.929 1.393 1.857 2.322 2.786 3.251 3.715

Beat:   9    10    11    12    13    14    15    16
Time: 4.180 4.644 5.108 5.574 6.038 6.503 6.967 7.431

Beat:  17    18    19    20    21    22    23    24
Time: 7.896 8.360 8.825 9.289 9.754 10.218 10.682 11.147
```

Cut boundaries:

```text
0.000 | 1.393 | 2.322 | 3.251 | 4.180 | 4.877 | 5.574 |
6.503 | 7.896 | 8.825 | 9.754 | 11.147
```

Har cut beat boundary par hai. Transition ka **centre** bhi usi boundary par rakho — transition boundary se pehle start hoga aur boundary ke baad end hoga.

---

## 5. Transitions — exact list

Transition duration normal shots ke beech **0.08 s**. White flash **0.09 s**, sirf 2 hits par.

| Cut | Boundary time | From → To | Transition | Duration | Centre rule |
|---:|---:|---|---|---:|---|
| 1 | 1.393 s | m24 → m20 | smoothleft | 0.08 s | Centre = 1.393 s |
| 2 | 2.322 s | m20 → m26 | slideleft | 0.08 s | Centre = 2.322 s |
| 3 | 3.251 s | m26 → m28 | **fadewhite / white flash** | 0.09 s | Centre = 3.251 s |
| 4 | 4.180 s | m28 → m22 | slideright | 0.08 s | Centre = 4.180 s |
| 5 | 4.877 s | m22 → m30 | smoothleft | 0.08 s | Centre = 4.877 s |
| 6 | 5.574 s | m30 → m34 | slideleft | 0.08 s | Centre = 5.574 s |
| 7 | 6.503 s | m34 → m36 | smoothright | 0.08 s | Centre = 6.503 s |
| 8 | 7.896 s | m36 → m38 | **fadewhite / white flash** | 0.09 s | Centre = 7.896 s |
| 9 | 8.825 s | m38 → m16 | smoothleft | 0.08 s | Centre = 8.825 s |
| 10 | 9.754 s | m16 → m24 | slideleft | 0.08 s | Centre = 9.754 s |

### Transition rules

- Transition lamba mat karo. **0.14 s** wala version mushy laga tha.
- Har cut par flash mat lagao. Flash sirf cut 3 aur cut 8 par hai.
- Slide/smooth direction alternate rakho taaki movement ek hi side bore na kare.
- CapCut/manual editor me transition ko cut par centre karo: aadha transition pehle clip me, aadha dusre clip me.
- Agar transition action ko kha raha hai, pehle duration **0.05 s** karo; clip order mat badlo.

FFmpeg xfade offset formula:

```text
offset = boundary_time - transition_duration / 2
```

Example, cut 1:

```text
offset = 1.393 - 0.08 / 2 = 1.353 s
```

---

## 6. Velocity ramp — exact recipe

Ye sirf zoom punch nahi hai. Ye **true frame-remap velocity ramp** hai.

Parameters:

```text
ramp strength = 0.55
average speed = 1.15×
hold scale    = 1.0
```

### Hit shots

Shots: **1, 3, 5, 7, 9, 11**

Speed curve:

```text
slow start → fast through action peak → slow end
```

Frame-remap formula, jahan `u` segment progress hai 0 se 1:

```text
prog = u - 0.55 × sin(2πu) / (2π)
```

Saath me chhota zoom punch:

```text
zoom = base_zoom + 0.05 × exp(-segment_time / 0.07)
```

Matlab shot start par halka punch, phir turant settle. Poora shot zoom-in mat karo.

### Hold shots

Shots: **2, 4, 6, 8, 10**

Speed curve:

```text
fast settle → slow hold
```

Frame-remap formula:

```text
prog = u + 0.55 × 0.6 × sin(πu) / π
     = u + 0.33 × sin(πu) / π
```

Saath me slow push:

```text
zoom = base_zoom + 0.025 × u
```

Matlab hold shot me bahut halka push-in, taaki static feel na aaye.

### Manual editor me velocity kaise lagaye

1. Hit clip par speed curve banao: start slow, action peak par fast, end slow.
2. Hold clip par speed curve banao: start thoda fast, phir slow hold.
3. Action peak ko segment ke 50–55% par rakho.
4. Speed curve ke baad clip duration dobara beat boundary par trim karo.
5. Agar face/action blur ho raha hai, ramp strength 0.55 se 0.40 karo. 0.70 se upar is reel me fayda nahi mila.

---

## 7. Colour grade

Exact grade jo render me use hua:

```text
Saturation = 1.70
Contrast   = 1.10
Red gain   = 0.96
Blue gain  = 1.06
```

Grade ka kaam:

- Blue/purple world strong karna
- Warm/red frame ko dabana
- Arlecchino ko background se alag dikhana

Rules:

- Saturation **1.80 ya usse upar** mat le jao; skin/armor hot ho jata hai.
- Warm clip aaye to pehle clip remove karo, grade se zabardasti theek mat karo. Isi liye m14 hataya gaya.
- Ek halka pink armor frame bacha hai; ye known flaw hai.
- Warm-frame ratio final reel me **0.078** measured tha.

Manual editor approximation:

```text
Saturation +35 to +45
Contrast   +10
Temperature -8 to -12
Tint       purple side halka
Highlights control me rakho, white blow-out mat karo
```

Exact numbers editor par depend karenge; upar wale render numbers hi source of truth hain.

---

## 8. Music and drop

Music:

```text
ADRENALINE Brazil phonk/funk
Start point in song = 54.3 s
Reel duration       = 11.147 s
BPM                 = 129.2
```

Audio finish:

```text
loudnorm I=-13 LUFS, TP=-1.2 dB
bass +4 dB
AAC audio
faststart MP4
```

Music rules:

- Reel drop section se start hoti hai; intro/build is version me nahi hai.
- Pehla hook shot music ke saath turant energy deta hai.
- White flash cuts 3.251 s aur 7.896 s par hain — ye music hits ko visual hit banate hain.
- Bass +4 dB rakho. +5 dB wala candidate isse better nahi hua.
- Music ko clip ke hisaab se stretch mat karo; clips ko beat par rakho.

Copyright note: ye user ke music pack ka track hai. Public upload ke liye Instagram music library ya user-supplied/authorized audio route hi use karo.

---

## 9. Hook, payoff and loop

### Hook — 0.000–1.393 s

- m24, 3 beats
- Hit velocity ramp
- Action peak 0.788 s par
- No caption, no text, no black frame
- Viewer ko pehle second me character + colour world samajh aana chahiye

### Payoff — 6.503–7.896 s

- m36, 3 beats
- Hold velocity ramp
- Action peak 7.202 s par
- Is shot ko hold karna hi payoff hai; yahan extra transition/effect mat ghusao
- Payoff ke baad 7.896 s par white flash se final push start hota hai

### Loop — 9.754–11.147 s

- m24 dobara, hook wala hi clip
- Last frame first shot ki duniya me wapas le jata hai
- End par fade-out mat lagao; loop toot jayega

---

## 10. How to recreate — code route

Source script:

```text
workspace/your_files/ai-model-training/v5-51label/train_v5.py
```

Run command jo script me documented hai:

```bash
~/workspace/tools/megha-editor/.venv-beats/bin/python \
  ~/workspace/your_files/ai-model-training/v5-51label/train_v5.py
```

Ye script:

1. Moment clips ka motion peak aur warmth measure karta hai.
2. Taste model ko v16 = 51% user label ke saath retrain karta hai.
3. 6 candidates render karta hai.
4. Candidate 4 ko best chunta hai.
5. `best-edit.mp4`, `best-small.mp4` aur `best-sheet.jpg` banata hai.
6. `REPORT.md` aur `REPORT.json` update karta hai.

Candidate 4 parameters:

```python
dict(
    ramp=0.55,
    sat=1.70,
    trans="restraint",
    trans_dur=0.08,
    bass=4,
    avg_speed=1.15,
    hold_scale=1.0,
)
```

Plan jo code me hai:

```python
PLAN = [
    (24, 3.0, "hit",  1.10, 0.50),
    (20, 2.0, "hold", 1.12, 0.40),
    (26, 2.0, "hit",  1.10, 0.50),
    (28, 2.0, "hold", 1.10, 0.40),
    (22, 1.5, "hit",  1.22, 0.85),
    (30, 1.5, "hold", 1.10, 0.50),
    (34, 2.0, "hit",  1.12, 0.40),
    (36, 3.0, "hold", 1.08, 0.50),
    (38, 2.0, "hit",  1.12, 0.45),
    (16, 2.0, "hold", 1.12, 0.45),
    (24, 3.0, "hit",  1.10, 0.50),
]
```

Tuple ka matlab:

```text
(moment, beats, ramp_type, crop_zoom, y_bias)
```

---

## 11. How to recreate — manual editor route

CapCut / Edits / Megha Editor me haath se banana ho to:

1. **Project:** 9:16, 30 fps.
2. **Music:** ADRENALINE track 54.3 s se lagao. Beat markers 129.2 BPM par rakho.
3. **Clips order me lagao:** m24, m20, m26, m28, m22, m30, m34, m36, m38, m16, m24.
4. **Har clip ko beat duration par trim karo:** 3, 2, 2, 2, 1.5, 1.5, 2, 3, 2, 2, 3 beats.
5. **Source start** shot list table se rakho. Action peak segment ke beech me rakho.
6. **Velocity:** Hit shots par slow-fast-slow, hold shots par fast-settle-slow-hold.
7. **Crop/zoom:** Table wala zoom rakho. m22 par 1.22× zoom zaroor rakho taaki MOVIE mark bahar rahe.
8. **Transitions:** Table wali list, 0.08 s normal, 0.09 s white flash sirf cut 3 aur 8 par. Centre cut boundary par.
9. **Grade:** Saturation strong, contrast +10%, blue/purple push, warmth down.
10. **Captions:** Mat lagao. Is reel ka rule hai — pure edit, no captions.
11. **Audio:** -13 LUFS ke aas-paas, bass halka +4 dB feel.
12. **Export:** Pehle small faststart preview + frame sheet dekho. Phir master export karo.
13. **Eye-check:** Solo Arlecchino hai? Wrong character to nahi? Black frame? Warm frame? MOVIE mark? Transition action kha to nahi raha? Loop smooth hai?

---

## 12. Quality checklist before showing/uploading

- [ ] Pehla frame hook hai, black/static nahi
- [ ] Sirf Arlecchino hai, wrong character nahi
- [ ] Blue/purple colour world poori reel me hai
- [ ] Warm/red frame nahi hai
- [ ] MOVIE mark / logo / subtitle nahi dikh raha
- [ ] Captions nahi hain
- [ ] Har cut beat boundary par hai
- [ ] Transition centre cut par hai
- [ ] White flash sirf 2 baar hai
- [ ] Velocity ramp action peak par fast hota hai
- [ ] Payoff shot 3 beats hold hai
- [ ] Last shot first shot se loop karta hai
- [ ] Music drop/energy pehle second se clear hai
- [ ] Small preview phone par fast load hota hai
- [ ] Frame sheet eye-check ho gaya hai

---

## 13. Known flaws and next improvement

Honest flaws:

- Source moments zyada tar slow/static twixtor hain. Yahi is reel ki ceiling hai.
- Ek halka pink armor frame bacha hai.
- Model estimate 60% hai, lekin user rating hi final truth hogi.
- Held-out taste model is round me thoda weak hua: MAE 0.944, accuracy 80.6%. Calibration gain asli hai, model abhi master nahi hai.

Next version me improve karna ho to:

1. Slow moments ki jagah real action clips lao — slash, turn, eye-open, weapon move.
2. Hook shot me sabse strong action pehle 0.5 s me rakho.
3. Payoff shot ko aur bada visual moment do, sirf hold nahi.
4. User rating % ko naya label bana kar model retrain karo.
5. Views/shares/saves mile to wahi asli viral label hoga.

---

## 14. Files

```text
workspace/your_files/ai-model-training/v5-51label/
  EDIT-SCRIPT.md     ← ye document
  best-edit.mp4      ← master render, candidate 4
  best-small.mp4     ← small preview
  best-sheet.jpg     ← frame sheet
  REPORT.md          ← training report
  REPORT.json        ← exact segments, transitions, measurements
  train_v5.py        ← recreate script
  versions/c1.mp4 … c6.mp4
```
