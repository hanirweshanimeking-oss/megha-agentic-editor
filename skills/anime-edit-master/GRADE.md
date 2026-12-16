# GRADE.md — Colour grade / LUT system for anime reels

One colour world per reel, mechanically enforced. This file turns
TASTE.md §7 ("Colour is emotion") + B4.1 character colour worlds into
named, reusable ffmpeg grade chains and own-authored LUTs.
Sources: TASTE.md §3/§7/B4, GITHUB-HF-TOOLS.md #7 (`lut3d`/`haldclut`,
own LUTs), #14 (lut-match, Later), B3-2 (palette extraction), B4-8
(Reinhard colour transfer, implement-don't-import). Preset grades in
`templates/presets/*.json` are the seed values where they exist.

**Hard rules**

- ONE grade copied to every clip (TASTE §3). Per-clip tweaks belong in
  *normalisation* (below), never in the look. If two clips need
  different looks, the clip choice is wrong, not the grade.
- Grade shift IS a transition (TASTE §7): mono/dark build → full-colour
  payoff at the drop, or one deliberate blue↔orange phrase swap. One
  shift per reel unless the reference does more.
- Accent colour is rationed (B4.1): purple only at Gojo payoff, red
  only as Makima hair / villain hit, amber only as Tanjiro memory.
  If the accent is everywhere, it is wallpaper.
- No downloaded LUT packs, ever (GITHUB-HF #7: license/provenance
  unclear). Every LUT here is baked from our own chains (§6).
- No grade that hides the face (SKILL.md §6). Skin/face protection
  (§3) outranks saturation.
- Captions are drawn AFTER the grade, so text colour is chosen against
  the graded frame and never gets tinted by the look. Cutout overlays
  get the SAME grade/LUT as the background (GITHUB-HF #6/#7), or they
  read as stickers.

All chains below were syntax-tested 2026-12-16 on ffmpeg 8.1.2
against synthetic `testsrc2` 540×960 frames (all 9 worlds + haldclut
bake/apply + `.cube` bake/`lut3d` + mono→colour shift + 85% strength
blend + normalise curves): no errors. They are *starting* parameters —
tune in the stated ranges against a frame sheet, not by feel alone.
**B12-A fix (2026-12-16):** the §4/§10 chains were then *stat*-tested
and `colorbalance …:pl=1` was found greying saturated colour (§1, §4
table); `pl=1` is now removed from every chain in this file (§11
already omitted it) and the fixed chains re-tested — see §4.

---

## 1. Order of operations (never reorder)

```
decode → scale/crop to 1080×1920 → NORMALISE per clip (§2)
       → LOOK: one named world chain (§4) or its baked LUT (§6)
       → vignette → grain (film/lofi only) → mild sharpen
       → captions / overlays → encode bt709, limited range, yuv420p
```

Why: normalising after the look fights the look; sharpening before
grade amplifies source noise into the grade; grain before vignette
gets darkened unevenly. Vignette/grain/sharpen are spatial/temporal —
they can never be baked into a LUT (§6).

Filter-reading notes (measured, not assumed):

- `hue=s=` *multiplies* `eq` saturation. `eq saturation=1.08` +
  `hue s=1.02` ≈ 1.10 total. Keep `hue s` near 1.00 except mono.
- `colorbalance` ranges −1…1 per channel per zone (s=shadows,
  m=midtones, h=highlights). **Never `pl=1`** (preserve lightness) —
  measured 2026-12-16 (B12-A) on ffmpeg 8.1.2, `pl=1` greys
  extreme-saturation colour even with all-zero balance: pure red
  SATAVG 118→0 (YAVG 81→124, i.e. flat grey), cyan `0x00E5FF`
  111→0, purple `0x7C00FF` 100→0, while moderate colours (red hair
  `0xc81e28` SATAVG 76, skin `0xf2c9a4` 30) pass through untouched.
  Anime flat identity colour sits near channel extremes, so `pl=1`
  silently desaturates exactly the accent/identity colours §3 says
  to protect, and no `eq saturation` value downstream recovers it.
  Omit `pl` (default `pl=0`). Cost: colour pushes can move exposure
  slightly — re-check `YAVG` after the look (§8) instead of assuming
  it held; measured palette-frame shift was −5.0…+5.8 YAVG (§4).
- `vignette angle`: LARGER angle = STRONGER vignette (measured on
  50% grey, YAVG: none 126, PI/9 116, PI/7 110, PI/5 98, PI/4 86,
  PI/3 66). Scale used below: PI/8 barely-there, PI/6.5 soft,
  PI/5 medium (ffmpeg default), PI/4.2 strong. Never go past PI/4
  on a face-led reel — corners eat the subject.
- In batch loops always pass `ffmpeg -nostdin`, or ffmpeg eats the
  loop's stdin and silently mangles later iterations (hit in testing).

## 2. Normalise before the look (per clip, small moves only)

Goal: every clip enters the look at the same exposure, black/white
point and white balance, so ONE look lands identically. Normalisation
is correction, not style — if a "normalise" move is visible as a
style, it belongs in the world chain instead.

1. **Audit the source.** `ffprobe` colour metadata
   (`color_space/transfer/primaries/range`); mixed bt601/bt709/full-
   range sources are the usual reason clips don't match. Convert
   everything to bt709 limited on decode; never grade full-range and
   limited clips with the same chain and hope.
2. **Measure, don't eyeball.** Per clip hero frame:
   `ffmpeg -nostdin -i clip.mp4 -vf signalstats,metadata=print -frames:v 1 -f null -`
   Read `YMIN/YAVG/YMAX` (black/white/exposure) and `SATAVG`.
   Pick the reel's hero clip as the exposure reference.
3. **Black/white point.** Lift crushed blacks / pull clipped whites
   with a gentle curve, e.g.
   `curves=all='0/0.02 0.5/0.5 1/0.98'` (tested). Anime line art
   should sit near-black, not grey — lift only if the source is
   crushed to a blob; white hair/sky should not clip to featureless
   255 across large areas.
4. **Exposure match.** Nudge `eq brightness` in ±0.03 steps (rarely
   ±0.05) until clip `YAVG` is within ~±8 of the hero clip's.
   Bigger gaps = wrong clip or wrong scene, swap it (B4.3).
5. **White balance.** Neutralise with tiny `colorbalance` midtone
   moves (never `pl=1`, §1) opposite the cast (yellow source → `bm=+0.02…0.04`), judged
   on something that should be neutral (white shirt, grey wall,
   eye white). Skin is NOT a neutral reference.
6. **Saturation pre-match.** If one source is visibly hotter, pull
   its `eq saturation` toward the hero's `SATAVG` *before* the look.
   Match first, saturate after (TASTE §7) — saturating unmatched
   clips widens the gap.
7. **Rescue before grade.** Denoise/upscale hero clips only, before
   normalising (GITHUB-HF lessons 2–3); re-check line consistency
   against neighbours after. A sharper clip breaks the world as
   surely as a differently-coloured one.

## 3. Saturation hierarchy + skin/face protection

**Hierarchy — saturate in this order, stop when the top reads:**

1. **Accent** (eye flare, hair red, flame, kite gold) — highest
   saturation in frame, reserved for payoff (§4 per world).
2. **Identity colours** (hair, signature outfit) — recognisable at
   120px thumbnail; this is the B4 muted-archetype test.
3. **Skin** — warm and alive, never the most saturated thing.
4. **Background** — lowest; muted backgrounds are what make 1–3 pop.
   Global filters can't desaturate background alone, so this is
   mostly *clip choice*: pick clips whose backgrounds already sit
   under the character.

Crushed/oversaturated everything = no hierarchy = amateur (TASTE §7).
If raising global saturation is the only way the accent reads, the
backgrounds are too loud — swap clips, don't push saturation.

**Skin/face protection (anime skin is flat colour — it shifts fast):**

- Keep `colorbalance` **midtone** moves small (|rm|,|bm| ≤ 0.05 in
  every world below): midtones are where skin lives. Put the world's
  colour in shadows/highlights instead (ice-blue shadows, warm
  highlights) and skin survives.
- Never `pl=1` (§1 — it greys saturated identity colour, not skin);
  `hue h` within ±4° — bigger hue rotation turns skin
  green/magenta before it fixes anything.
- Saturation ceiling: `eq saturation` ≤1.15 for face-led worlds
  (Makima, pastel, sad, cinematic, lofi). Mass festival is the one
  exception (1.32 start, 1.38 preset ceiling) and even there, check
  faces first.
- **Strength blend** when a look is right but 15% too much — blend
  graded over original instead of re-tuning every number (tested):
  ```
  [0:v]split[a][b];[a]<WORLD-CHAIN-WITHOUT-VIGNETTE>[g];
  [g][b]blend=all_mode=normal:all_opacity=0.85
  ```
  then vignette after the blend. 0.80–0.90 is the useful range.
- **Face-crop A/B before render:** crop the hero face from graded and
  ungraded frames side by side. Fail signs: skin gone orange/grey/
  green, eye whites tinted world-colour, hair identity colour moved
  (Makima red → orange, Gojo white → blue-grey blob). Fix order:
  midtone balance → hue → saturation → strength blend. Never fix skin
  by adding a second look.

## 4. The nine grade worlds (starting chains)

Summary — pick by archetype/song (B4.1/B4.2), state the choice in the
pre-render checkpoint (TASTE §9):

| World | For | Saturation | Temp | Vignette |
|---|---|---|---|---|
| ice-blue-gojo | Gojo, cold playful strongest | 1.08 | cold shadows | PI/5 |
| cream-red-makima | Makima, elegant control | 1.06 | warm cream | PI/6.5 |
| dark-villain | Sasuke/villain aura, phonk menace | 0.92 | cold dark | PI/4.2 |
| warm-mass-festival | mass entry, folk/dance, Naruto/Luffy joy | 1.32 | hot warm | PI/7 |
| pastel-cute | Marin, cute fashion, bright romance | 1.12 | pink-cream | PI/8 |
| sad-muted | Tanjiro grief, Ayanokoji-adjacent cold | 0.68 | teal-grey | PI/5.5 |
| manga-mono | manga panel, flashback, build-before-drop | 0.08 | neutral | PI/4.8 |
| cinematic-film | story reels, epic/trailer feel | 0.94 | teal/orange split | PI/4.6 + grain |
| lofi-warm | aesthetic lofi lyrics, nostalgia | 1.08 | soft warm | PI/5.5 + grain |

**B12-A stat test (2026-12-16, ffmpeg 8.1.2).** Full chains
(vignette/grain included), single frame, `format=yuv420p,signalstats`,
before = as previously written with `:pl=1`, after = `pl` omitted,
nothing else changed. Inputs: `testsrc2` 540×960 (baseline YAVG 126.1 /
SATAVG 114.0 — saturated bars, worst case) and a synthetic 16-block
flat palette (baseline 117.7 / 66.6; 8 extreme colours — pure red/blue/
cyan/magenta, yellow, green, orange, purple — plus red-hair, skin,
white, black, teal, pink, navy, grey; closer to anime flats). SATAVG:

| World | testsrc2 before → after | palette before → after |
|---|---|---|
| ice-blue-gojo | 14.8 → 88.2 | 23.3 → 52.9 |
| cream-red-makima | 16.3 → 93.0 | 29.9 → 56.5 |
| dark-villain | 35.0 → 62.6 | 15.7 → 36.0 |
| warm-mass-festival | 17.9 → 101.5 | 28.6 → 64.7 |
| pastel-cute | 1.4 → 98.4 | 15.2 → 59.8 |
| sad-muted | 57.6 → 57.5 | 33.6 → 33.6 |
| manga-mono | 1.6 → 2.3 | 1.4 → 1.5 |
| cinematic-film | 36.4 → 75.1 | 30.1 → 45.2 |
| lofi-warm | 18.8 → 86.4 | 30.5 → 53.2 |
| retro-faded (§10.1) | 73.2 → 73.3 | 43.9 → 43.9 |

Seven worlds were being greyed hard (pastel-cute was effectively
mono on testsrc2; mass-festival was *less* saturated than sad-muted,
inverting the §8 SATAVG order, which the fixed chains restore:
mono ≪ sad < villain < film < gojo/lofi/makima < pastel < mass).
Sad-muted, manga-mono and retro-faded measured unaffected — their
`eq saturation` (0.68 / 0.08) or curves+0.88 pull colour off the
extremes before `colorbalance` sees it — but `pl=1` is removed there
too: one rule for every chain, and raising saturation in tuning
(sad amber variant, mono 0.32 upper bound) must not silently re-arm
the bug. Measured cost on those three: ≤+1.9 YAVG. On greyed worlds
YAVG also moves (palette −5.0…+5.8; testsrc2 −11.4…+13.7, bars
overstate it) because grey conversion itself had moved exposure —
the after values are the authored look. No other parameter was
re-tuned: moderate/skin colours were never affected (probe §1), so
face-led safety is unchanged, but saturated identity colour now
actually arrives — frame-sheet + face A/B (§8) and the §3 strength
blend if a world now reads hot. Synthetic inputs prove direction and
order, not that faces survive on real clips.

### 4.1 ice-blue-gojo — ice blue/cyan + black, white hair pop
Purple is payoff-only (domain/eye reveal): do not bake purple into
the world; let the clip's own purple arrive, or shift saturation
+0.1 for the payoff shot only (§5). White hair must stay white —
highlight blue (`bh`) is capped at 0.06 for exactly this.
```
eq=contrast=1.12:brightness=0.01:saturation=1.08:gamma=1.02,colorbalance=rs=-0.08:gs=0.02:bs=0.14:rm=-0.04:gm=0.01:bm=0.07:rh=-0.02:gh=0.02:bh=0.06,hue=h=-4:s=1.02,vignette=angle=PI/5
```
Tune: `bs` 0.10–0.18 (colder shadows), contrast ≤1.18 before blacks
crush the blindfold/line art. Failure: everything cyan incl. skin →
cut `bm` first, then `bs`.

### 4.2 cream-red-makima — warm cream, red hair accent, muted office
Elegance = restraint: lowest contrast of the warm worlds, soft
vignette, red comes from her hair against muted backgrounds, not
from saturation. Pairs with small serif captions (B4.1), never caps.
```
eq=contrast=1.04:brightness=0.02:saturation=1.06:gamma=1.03,colorbalance=rs=0.06:gs=0.01:bs=-0.06:rm=0.04:gm=0.00:bm=-0.03:rh=0.05:gh=0.02:bh=-0.04,hue=h=2:s=0.98,vignette=angle=PI/6.5
```
Tune: gamma 1.02–1.05 for cream lift. Failure: skin orange / red
hair → orange means `hue h` or `rm` too far; pull both back before
touching saturation.

### 4.3 dark-villain — cold desaturated menace (preset-seeded)
Seeded from `capcut-dark-villain-aura.json` (1.22/0.92/−0.09, cool,
vignette). Red/violet accent (eye, aura, caption) is the only hot
colour; the grade itself stays cold so the accent detonates.
```
eq=contrast=1.22:brightness=-0.09:saturation=0.92:gamma=0.96,colorbalance=rs=-0.03:gs=-0.01:bs=0.08:rm=-0.02:gm=0.00:bm=0.05:rh=0.02:gh=-0.01:bh=0.03,hue=h=-3:s=0.95,vignette=angle=PI/4.2
```
Tune: brightness −0.06…−0.12. Failure: face lost in black (SKILL §6
fail) → raise gamma to 1.00 before raising brightness; if the face
still isn't readable at thumbnail, the clip is too dark, swap it.

### 4.4 warm-mass-festival — hot warm saturated (preset-seeded)
Seeded from `mass-dance-festival.json` (1.10/1.38/+0.03, warm).
Starts at 1.32 for skin; 1.38 is the ceiling, not the default.
Bright world → light vignette only; dark corners kill festival.
```
eq=contrast=1.10:brightness=0.03:saturation=1.32:gamma=1.01,colorbalance=rs=0.08:gs=0.02:bs=-0.08:rm=0.05:gm=0.01:bm=-0.04:rh=0.06:gh=0.02:bh=-0.05,hue=h=3:s=1.05,vignette=angle=PI/7
```
Failure: neon skin / clipped yellows → saturation down in 0.05
steps; this world fails by excess, never by restraint.

### 4.5 pastel-cute — pastel pink/cream, bright daylight (Marin)
Lifted blacks (gamma 1.06, contrast <1), pink-cream highlights,
almost no vignette. Glossy, not washed: identity colours (hair,
outfit) must still separate from background at thumbnail.
```
eq=contrast=0.96:brightness=0.05:saturation=1.12:gamma=1.06,colorbalance=rs=0.05:gs=0.00:bs=0.03:rm=0.03:gm=0.00:bm=0.02:rh=0.04:gh=0.01:bh=0.03,hue=h=2:s=1.00,vignette=angle=PI/8
```
Failure: oversaturated skin (B4.2 Marin failure) or milky grey
blacks → contrast back to 1.00, gamma down to 1.03.

### 4.6 sad-muted — desaturated teal-grey grief
Saturation 0.68 is the point: colour withheld so its return (§5)
means something. Amber-memory variant for flashback beats only:
flip `bs/bm` to −0.04/−0.02 and `rs` to +0.05 — one memory beat,
then back to teal; the contrast between the two is the emotion.
```
eq=contrast=0.98:brightness=-0.01:saturation=0.68:gamma=1.02,colorbalance=rs=-0.02:gs=0.02:bs=0.05:rm=-0.01:gm=0.01:bm=0.03:rh=0.01:gh=0.01:bh=0.02,hue=h=-2:s=0.92,vignette=angle=PI/5.5
```
Failure: merely grey/boring (no teal, no hierarchy) → deepen `bs`,
don't raise saturation; sadness still needs one colour to hold onto.

### 4.7 manga-mono — near-monochrome high contrast (preset-seeded)
Seeded from `capcut-manga-panel.json` (1.28/0.32/+0.02). Two modes:
**near-mono** below (saturation 0.08 — a whisper of accent survives:
one red eye, gold kite) and **pure mono** (`saturation=0.00`,
`hue s=0.00`) for flashback/build. Preset 0.32 is the upper bound
when the accent must read clearly through the mono.
```
eq=contrast=1.28:brightness=0.02:saturation=0.08:gamma=0.98,colorbalance=rs=0.00:gs=0.00:bs=0.02:rm=0.00:gm=0.00:bm=0.01:rh=0.00:gh=0.00:bh=0.01,hue=h=0:s=0.35,vignette=angle=PI/4.8
```
Failure: muddy mid-grey faces → contrast is doing the work, so
protect skin with gamma 1.00–1.03 rather than lowering contrast.

### 4.8 cinematic-film — teal shadows / warm highlights split-tone
The split is the look: shadows pushed teal-blue, highlights warm,
midtones left near-neutral so skin stays honest. Grain subtle
(`noise alls=6`); more reads as damage on anime flat colour.
No fake letterbox bars on a vertical reel — that's not cinema.
```
eq=contrast=1.08:brightness=-0.01:saturation=0.94:gamma=1.00,colorbalance=rs=-0.04:gs=0.01:bs=0.07:rm=0.01:gm=0.00:bm=-0.01:rh=0.05:gh=0.02:bh=-0.04,hue=h=0:s=0.97,vignette=angle=PI/4.6,noise=alls=6:allf=t+u
```
Failure: orange-and-teal parody → halve `bs` and `rh` together;
the split should be felt, not named by the viewer.

### 4.9 lofi-warm — soft warm nostalgia (preset-seeded)
Seeded from `capcut-aesthetic-lofi.json` (1.00/1.08/+0.04, warm,
vignette). Lifted, gentle, grain a touch stronger than film.
Pairs with small elegant lyric lines, slow push-ins.
```
eq=contrast=1.00:brightness=0.04:saturation=1.08:gamma=1.05,colorbalance=rs=0.07:gs=0.02:bs=-0.05:rm=0.04:gm=0.01:bm=-0.02:rh=0.05:gh=0.02:bh=-0.03,hue=h=2:s=0.98,vignette=angle=PI/5.5,noise=alls=8:allf=t
```
Failure: yellow fog over everything → cut `rh`/`rs`, keep gamma;
warmth lives in highlights, fog lives in shadows.

## 5. Grade shift at the drop (mono → colour and friends)

The shift lands ON the drop frame (beat grid, BEAT-SYNC.md) — one
frame late reads as a mistake, not a transition. Three shapes:

- **Hard shift (default, strongest):** build in manga-mono or
  sad-muted, payoff in the full world, cut exactly on the drop.
  No ramp. The eye reads it as the world turning on.
- **Fast ramp (3–6 frames):** when the drop has a riser/swell,
  ramp saturation over ~0.15s into the hit (tested):
  ```
  eq=saturation='0.08+1.07*clip((t-DROP)/0.15,0,1)':eval=frame
  ```
  (`DROP` = drop time in seconds; 0.08→1.15 here — set endpoints
  to the two worlds' saturations.) Contrast can ramp the same way.
- **Phrase swap:** blue world verse ↔ orange/warm chorus
  (Ayanokoji blue↔orange, SKILL §6). Swap whole chains at phrase
  boundaries only, max one swap direction per reel, winner's world
  owns the final frame (B4.4 versus rule).

Implementation: either one `eq …:eval=frame` expression chain
(simplest, tested), or split/trim the two graded segments and concat
at the drop frame (needed when the two worlds differ in
colorbalance, not just saturation). Verify on the frame sheet:
frame before drop = old world, frame at drop = new world, no
in-between frame unless a ramp was intended.

## 6. Bake your own LUT (.cube via haldclut / lut3d workflow)

Why bake: a frozen `.cube` applied identically to every clip +
cutout mechanically enforces one world (GITHUB-HF #7) and stops
per-clip chain drift. Bake only the *pointwise* part
(eq/colorbalance/hue) — vignette, grain, sharpen stay as filters
after the LUT, every time.

**Route A — Hald CLUT (exact, preferred).** Grade an identity Hald
image with the world chain, then apply it as a LUT (both tested;
level 8 = 512×512):
```
ffmpeg -nostdin -y -f lavfi -i "haldclutsrc=8" \
  -vf "<WORLD eq,colorbalance,hue — NO vignette/noise>,format=rgb24" \
  -frames:v 1 ice-blue-gojo-hald.png
ffmpeg -nostdin -y -i in.mp4 -loop 1 -i ice-blue-gojo-hald.png \
  -filter_complex "[0:v][1:v]haldclut=interp=tetrahedral,vignette=angle=PI/5,format=yuv420p[v]" \
  -map "[v]" out.mp4
```
Keep the PNG beside this file's presets as the named world asset;
regenerate it whenever the chain is re-tuned (chain is source of
truth, PNG is a build artifact). Any Hald PNG / `.cube` baked from a
pre-B12-A chain has the `pl=1` greying baked in — rebake it from the
current chain before use, do not try to un-grey it downstream.

**Route B — `.cube` (portable: other tools, lut-match fitting).**
Author the cube from a transform function in plain Python
(33³ grid; red varies fastest, then green, then blue — tested with
`lut3d=file=…:interp=tetrahedral`):
```python
N = 33
clamp = lambda x: max(0.0, min(1.0, x))
with open('ice-blue-gojo.cube', 'w') as f:
    f.write('TITLE "ice-blue-gojo"\nLUT_3D_SIZE %d\n'
            'DOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n' % N)
    for b in range(N):
        for g in range(N):
            for r in range(N):
                R, G, B = r/(N-1), g/(N-1), b/(N-1)
                # contrast 1.12 + brightness, saturation 1.08, blue gains
                R, G, B = [clamp((x-0.5)*1.12+0.5+0.01) for x in (R, G, B)]
                lum = 0.299*R + 0.587*G + 0.114*B
                R, G, B = [clamp(lum+(x-lum)*1.08) for x in (R, G, B)]
                R, G, B = clamp(R*0.96), clamp(G*1.01), clamp(B*1.07+0.02*(1-B))
                f.write(f"{R:.6f} {G:.6f} {B:.6f}\n")
```
Route B *approximates* the chain (colorbalance zone maths is not
identical) — A/B it against Route A on a frame sheet (§7 palette
distance); if they differ visibly, Route A wins and the cube is
regenerated or dropped. Reference-matching a still's palette into a
cube (lut-match, GITHUB-HF #14) is Later/optional and follows the
same rule: fit → apply via `lut3d` → contact-sheet A/B vs reference,
skin protection checked, never a downloaded pack.

## 7. Matching clips from different sources

Episodes/seasons/fan-edits arrive with different palettes; the
world must absorb them or the reel reads as a compilation (B4.4).

1. Normalise every clip to the hero (§2) — this fixes most mismatch.
2. **Palette distance as the score** (B3-2): extract a 5–8 colour
   palette (median-cut/k-means on downscaled hero frames, PIL+numpy,
   method not dependency) from the reference/hero and from each
   candidate *after* normalise+look. Mean nearest-colour distance
   is the number: outlier clip = re-normalise harder or swap.
   No number, no claim of "matched" (GITHUB-HF lesson 5).
3. **Colour transfer for stubborn clips** (B4-8): Reinhard Lab
   mean/std match toward the hero still, implemented ourselves
   (ready packages are AGPL/FSL — skip), strength capped
   (alpha < 1, start 0.5) so skin/line-art don't go neon, then the
   same world LUT on top. Validate palette distance before/after;
   if it doesn't improve, revert — transfer is a tool, not a ritual.
4. Check identity colours specifically, not just the mean: hair,
   eyes, signature outfit must match across cuts even if backgrounds
   differ. A matched mean with shifted hair is still a fail.
5. One look era per reel (B4.4): outfit/blindfold/injury state
   changes only once, at the payoff, as transformation. Grade
   cannot fix a continuity jump — don't ask it to.

## 8. Verification (before any reel is sent)

- [ ] **Frame sheet:** `fps=2,scale=180:320,tile=4x1` (tested) or
      denser; every frame same world, face readable, accent only
      where planned, muted thumbnail still names the archetype
      (B4.1 test). Hook frame + payoff frame face-readable at 120px.
- [ ] **Brightest/darkest:** `signalstats` on hook, drop and outro
      frames — `YMIN` not a crushed blob (line art survives),
      `YMAX` not large-area 255 clipping, `YAVG` consistent across
      clips (±~10 after grade; a jump = a normalise miss),
      `SATAVG` in world character (mono ≪ sad < film < gojo/makima
      < pastel/lofi < mass). Report the numbers, not "looks fine".
- [ ] **No `pl=1`:** grep the render chain — `colorbalance` must not
      carry `pl=1` (§1/B12-A); a saturated identity colour reading
      grey while skin looks fine is this bug, not a saturation miss.
- [ ] **Palette distance:** mean distance of chosen clips to hero
      palette (§7) recorded; outliers swapped or justified.
- [ ] **Skin/face A/B:** hero face graded vs ungraded (§3) — no
      orange/grey/green skin, eye whites clean, hair identity held.
- [ ] **Shift frame check:** drop frame is new world, frame before
      is old world (§5), aligned to beat grid within 1 frame.
- [ ] **LUT parity (if baked):** LUT render vs chain render frame
      sheet — identical world, vignette/grain applied after LUT,
      cutouts graded with the same LUT, no halo/spill mismatch.
- [ ] **Encode sanity:** bt709 limited yuv420p out; a grade checked
      in full-range preview will lie about blacks on Instagram.

## 9. Quick failure → fix

| Symptom | First fix |
|---|---|
| Skin orange/green | midtone balance (`rm`/`bm`) → hue → saturation |
| White hair tinted world-colour | highlight balance (`bh`/`rh`) down |
| Face lost in dark world | gamma up, then brightness; else swap clip |
| Everything saturated, nothing pops | backgrounds too loud — swap clips (§3) |
| Clips don't match each other | normalise (§2) + palette distance (§7), not new looks |
| Saturated hair/accent gone grey, skin fine | `pl=1` in colorbalance — remove it (§1), rebake LUT (§6) |
| Mono build looks muddy | gamma up, keep contrast; check accent survives |
| Vignette eating subject | angle down (PI/5 → PI/6.5); larger = stronger |
| Grade shift feels late/early | move to exact drop frame; hard shift over ramp |
| LUT render ≠ chain render | vignette/grain baked or missing; Route A over B |

## 10. CapCut filters + adjustment lessons (2026-12-16, Batch 4C)

Style only — no CapCut assets/LUTs downloaded, no installs. Paraphrased
from public guides (URLs verbatim at end); every chain below is our own
ffmpeg approximation, tuned by frame sheet per §8, not a copy of any
CapCut preset. Two new chains (§10.1 retro-faded, vibrant-anime) were
syntax-tested 2026-12-16 on ffmpeg 8.1.2, synthetic `testsrc2`
540×960, 15 frames each, then deleted. B12-A: retro-faded's `pl=1`
removed and stat-tested (§4 table — it measured unaffected, removed
for the one-rule reason there); vibrant-anime has no `colorbalance`.

### 10.1 Filter category → our world (use existing 9 first)

CapCut groups one-tap colour/light presets into categories (Featured/
Hits, Life, Movies, Mono, Portrait, Retro, Night, Landscape/Scenery,
Alternative, Food, Photo Booth) with an intensity slider; guides
repeatedly advise running a filter at partial strength (roughly
30–65%) so it reads as a grade, not an overlay. Our equivalent of
partial intensity is the §3 strength blend (0.80–0.90) — never stack
two category looks; pick ONE world, blend it down if it shouts.

| CapCut category (paraphrased intent) | Our world / starting chain |
|---|---|
| Retro / vintage / VHS-life: faded tones, grain, warm nostalgia | `lofi-warm` (§4.9); stronger fade → new **retro-faded** below |
| Movies / cinematic / Pro: film tones, rich colour, dramatic light, teal-orange family | `cinematic-film` (§4.8); story reels only, not phonk edits |
| Anime / cartoon (Photo Booth/AI): face/style transform of real footage, not a colour grade | Do NOT imitate on anime clips — already anime. The useful lesson is clean vibrant colour + crisp line: **vibrant-anime** below |
| Vibrant / Hits / Featured / modern: punchy saturated social look | `warm-mass-festival` (§4.4) for mass/folk; vibrant-anime for clean shonen pop |
| Dark / Night / moody: lifted night detail or crushed menace | Menace = `dark-villain` (§4.3); grief = `sad-muted` (§4.6). Night-lift (reveal shadows) = normalise §2 + gamma, not a look |
| Mono: B&W / subtle monochrome, mood over colour | `manga-mono` (§4.7), near-mono accent mode preferred |
| Aesthetic / Life / Portrait: warm natural, skin-first, light enhancement | `cream-red-makima` (§4.2) elegant, `pastel-cute` (§4.5) bright, `lofi-warm` (§4.9) lyric nostalgia |
| Landscape/Scenery: brighter vivid sky/greenery | No dedicated world — vibrant-anime + selective greens/cyans (§10.2), only if scenery-led |
| Alternative / experimental: radical colour schemes | One deliberate phrase-swap (§5) max; never whole-reel weird colour on a face-led edit. Preset `capcut-alt-double-exposure-dissolve` ships Batch 48 (`approx`, JSON checked 2026-12-16): mono→colour slot ratio + long dissolves, no true superposition layer or per-phrase grade swap in preset fields |
| Food: warm saturated appetising pop | No food grade world; warmth intent = `warm-mass-festival`. Preset `capcut-food-warm-pop` ships Batch 48 (`approx`, explicit food/comedy ask only, JSON checked 2026-12-16): global warm saturation, no selective red/green — frame-sheet reaction faces |

**retro-faded** (new starting chain, tested) — lifted black, pulled
white, warm yellows/reds, cool blues, grain. For flashback/memory/
old-photo beats; if it becomes the whole reel, it replaces lofi-warm,
never layers on it:
```
eq=contrast=0.94:brightness=0.03:saturation=0.88:gamma=1.04,curves=master='0/0.06 0.25/0.28 0.5/0.52 0.75/0.74 1/0.94':interp=pchip,selectivecolor=correction_method=relative:yellows='-0.05 0 0.08 0':reds='0 0.06 0.04 0':blues='0.04 0 -0.06 0',colorbalance=rs=0.05:gs=0.01:bs=-0.04:rh=0.04:gh=0.01:bh=-0.03,vignette=angle=PI/5.5,noise=alls=7:allf=t+u,unsharp=5:5:0.35:5:5:0
```

**vibrant-anime** (new starting chain, tested) — clean pop without
neon skin: `vibrance` lifts dull colours more than already-hot ones
(the smarter-saturation lesson from CapCut guides), selective reds/
blues deepen identity colours, mild S-curve, CAS sharpen:
```
eq=contrast=1.10:brightness=0.01:saturation=1.12,vibrance=intensity=0.35,curves=master='0/0 0.25/0.20 0.5/0.5 0.75/0.80 1/1':interp=pchip,selectivecolor=correction_method=relative:reds='-0.08 0.10 0.05 -0.03':blues='0.08 0.04 -0.08 -0.02':cyans='0.06 -0.02 -0.04 0',cas=strength=0.35,vignette=angle=PI/6
```
Tune: vibrance 0.20–0.50, saturation ≤1.18 face-led. Failure: skin
neon / hair colour shifted → vibrance down first, then reds magenta.

### 10.2 HSL selective colour — ffmpeg approximations (verified filters)

CapCut HSL = hue/saturation/luminance per colour channel (8 channels:
red, orange, yellow, green, cyan, blue, purple, magenta in guides);
classic use: calm orange saturation + lift its luminance for skin,
push blue/cyan for sky/ice, deepen red for accent hair. ffmpeg has
**no true per-hue HSL filter** (verified `ffmpeg -h` 8.1.2) — use, in
order of preference:

1. **Bake it into our own LUT (§6 Route B)** when the HSL move is part
   of the world: do the per-hue H/S/L shift in Python on the cube
   grid, apply via `lut3d`. Only route with real orange/purple
   channels and luminance control. Preferred for repeatable worlds.
2. **`selectivecolor`** — CMYK adjustments to colour ranges
   (`reds/yellows/greens/cyans/blues/magentas/whites/neutrals/blacks`,
   each `'c m y k'`, `correction_method=relative` gentler than
   absolute). No orange/purple range (orange ≈ reds+yellows, purple ≈
   blues+magentas) and it shifts ink, not HSL saturation — small
   values only (|v| ≤0.10 starting, ≤0.15 max), A/B skin after.
   Recipes: Makima red deeper `reds='-0.05 0.08 0.03 -0.02'`;
   Gojo ice `blues='0.06 0.02 -0.06 -0.02':cyans='0.05 -0.02 -0.03 0'`;
   calm skin-orange `reds='0 -0.04 -0.03 0.02':yellows='0 0 -0.04 0.02'`
   (adds black = luminance down; check face crop §3).
3. **`vibrance=intensity=0.2…0.5`** for CapCut vibrance (dull colours
   up, hot/skin colours spared) instead of more `eq saturation`.
4. **`hue=h/s`** is global only (±4° rule §3) — it is NOT HSL.
5. **`chromahold`/`colorhold`** grey-out one colour range — inverse
   tool, useful only for mono-with-one-accent experiments (hold the
   accent colour family by greying others is not directly possible;
   expect hard edges on flat anime colour, test before trusting).
   **`chromakey` is alpha keying, not grading — never for HSL.**

### 10.3 Curves presets (`curves` filter, points are in/out 0–1)

CapCut Graphs = master + R/G/B curves: white curve for contrast,
channel curves to tint shadows/highlights. Use `interp=pchip`
(monotonic, no spline overshoot ringing on flat colour). One curve
move per world; curves + eq contrast both pushed = double contrast.

```
mild S (default punch)   curves=master='0/0 0.25/0.21 0.5/0.5 0.75/0.79 1/1':interp=pchip
strong S (villain/mono)  curves=master='0/0 0.25/0.17 0.5/0.5 0.75/0.83 1/1':interp=pchip
faded matte (retro)      curves=master='0/0.07 0.25/0.29 0.5/0.52 0.75/0.75 1/0.93':interp=pchip
lift shadows (night)     curves=master='0/0.03 0.25/0.33 0.5/0.54 0.75/0.77 1/1':interp=pchip
protect highlights       curves=master='0/0 0.25/0.24 0.5/0.5 0.75/0.73 1/0.96':interp=pchip
teal shadows             curves=blue='0/0.06 0.25/0.30 0.5/0.52 0.75/0.76 1/1':red='0/0 0.25/0.21 0.5/0.5 0.75/0.79 1/1':interp=pchip
warm highlights          curves=red='0/0 0.25/0.25 0.5/0.52 0.75/0.79 1/1':blue='0/0.02 0.25/0.24 0.5/0.49 0.75/0.74 1/0.96':interp=pchip
```
Built-in `curves=preset=` exists (vintage, cross_process,
increase_contrast…) — avoid: opaque values we can't tune or explain;
own points only, same rule as LUTs. Channel-curve tints and
`colorbalance` do the same job — pick one per world, not both.

### 10.4 Temperature/tint, clarity/sharpen, grain, vignette

- **Temperature** (warm↔cool) → `colorbalance` red/blue axis (never `pl=1`, §1)
  (`rs/rm/rh` up + `bs/bm/bh` down = warmer), midtones capped §3.
  **Tint** (green↔magenta) → green axis inverse (`gm` up = greener,
  down = magenta); guides say leave tint near zero unless skin is
  wrong — same here, fix cast in normalise §2, not in the look.
- **Sharpen** (CapCut ~15–30 on its slider) → `cas=strength=0.25…0.45`
  (contrast-adaptive, kinder to flat colour) OR
  `unsharp=5:5:0.3…0.6:5:5:0` (luma only, chroma amount 0; ffmpeg
  default la=1.0 is already too much — white fringes on line art).
  Never both. Last step before captions (§1).
- **Clarity** (midtone contrast) has no direct filter; approximate
  with mild S-curve (§10.3) + CAS 0.3. Large-radius unsharp
  (`unsharp=13:13:0.2…0.35`) is the classic clarity approximation —
  untested here, halo risk on hair/sky edges, frame-sheet it first.
- **Grain** (CapCut ~10–15) → `noise=alls=4…8:allf=t+u` film/lofi/
  retro only (§4.8/4.9 use 6/8); `alls≥12` reads as damage/compression
  on anime flat colour and eats bitrate. Luma-only grain
  (`noise=c0s=6:c0f=t+u`) avoids colour speckle if needed.
- **Vignette** — existing scale §1 (PI/8 barely-there … PI/4.2
  strong, larger angle = stronger). CapCut's subtle-focus advice
  maps to PI/6.5–PI/5.5 for most worlds.

### 10.5 Taste limits (the actual lesson)

- Correct first, style second: exposure/white-balance/highlights/
  shadows fixed in normalise (§2) before any category look — a
  filter over uncorrected clips just makes mismatched clips louder.
- Partial intensity always: if the look is nameable ("that's the
  retro filter"), blend it down (§3) until only the mood is nameable.
- One accent, one world, skin protected (§3/§4) outranks every
  category trend; Hits/Featured churn is not a reason to re-grade.
- Saturation/vibrance/sharpen/grain each have a "cheap" cliff
  (neon skin, fringed lines, dirty flats) — stay one step below it;
  SSS taste is restraint at the right moment, not max sliders.
- Verify per §8 (frame sheet, signalstats, face A/B) — a category
  name is never evidence the grade works on this character.

Sources (paraphrased, style only):
- https://www.capcut.com/resource/capcut-filter
- https://www.capcut.com/resource/capcut-ai-filter
- https://photography.tutsplus.com/tutorials/how-to-quickly-add-filters-to-videos-in-capcut--cms-108764
- https://aifordigitalmarketing.com/blog/capcut-color-grading-guide
- https://mkceditingworld.blogspot.com/2026/03/master-capcut-color-grading-step-by.html
- https://zadilog.com/blog/how-to-color-grade-in-capcut
- https://filmora.wondershare.com/advanced-video-editing/how-to-color-grade-video-in-capcut.html
- https://www.ffmpeg-cookbook.com/en/articles/unsharp-filter/

---

## 11. Gap worlds from CAPCUT-STYLES (2026-12-16, Batch B11-A)

Style only — own ffmpeg approximations, no CapCut assets/LUTs/fonts/
overlays, no installs, nothing paid. These five close the grade side
of CAPCUT-STYLES rows 10 (VHS, gap), 11 (neon, approx), 14 (grunge,
gap), 16 (horror, gap) and 32 (Y2K, gap). They do **not** close the
preset/overlay/text side of those rows — see honest limits per world.
Same rules as §1–§3/§8: one world per reel, normalise first (§2),
captions after grade, face readable at 120px, strength-blend (§3)
instead of stacking looks. Horror/grunge/VHS only on explicit
request (CAPCUT-STYLES §6); neon is the only one of the five suited
to regular phonk/attitude reels.

**Two measured corrections to §10.2 / §1** (correction 2 was applied
to §1–§10 by B12-A on 2026-12-16; correction 1 still stands as the
§10.2 update):

1. ffmpeg 8.1.2 **does** have per-colour HSL-ish and channel-shift
   filters, verified with `ffmpeg -filters`/`-h`: `huesaturation`
   (`colors=r+y+g+c+b+m`, `saturation`/`intensity` shift, `strength`),
   `rgbashift` (per-channel h/v shift) and `chromashift` (Cb/Cr h/v
   shift). §10.2's "no true per-hue HSL filter" is superseded for
   these chains; `huesaturation` still lacks a separate orange/purple
   channel and true HSL luminance, so LUT-baking (§6) remains the
   precise route.
2. `colorbalance …:pl=1` **greys extreme-saturation colour**,
   measured 2026-12-16: solid pure red SATAVG 118 → 0 with
   `colorbalance=pl=1` (even all-zero balance), while moderate
   colours (red-hair `0xc81e28`, skin `0xf2c9a4`) were unaffected.
   The five chains below therefore **omit `pl=1`**. B12-A then
   stat-tested the §4/§10 chains, confirmed seven of ten were being
   greyed, and removed `pl=1` from all of them (§1 rule, §4
   before/after table) — every chain in this file now omits it.
   Cost: colour pushes can move exposure slightly, so re-check
   `YAVG` after the look (§8) instead of assuming it held.

All five chains + the neon RGB variant were tested 2026-12-16 on
ffmpeg 8.1.2: 15 frames each, synthetic `testsrc2` 540×960, exit 0,
no errors; single-frame `signalstats` after `format=yuv420p` below.
`testsrc2` is saturated colour bars, not anime — stats prove the
chain runs and moves exposure/saturation in the intended direction
and order, **not** that faces/skin survive. Frame-sheet + face A/B
(§8) on real clips is still required before any reel ships.
Vignette darkens a uniform test frame more than a centred face, so
`YAVG` drops here overstate the face exposure change.

| World | YMIN | YAVG | YMAX | SATAVG | vs baseline (YAVG 126.1 / SATAVG 114.0) |
|---|---|---|---|---|---|
| neon-cyber | 5 | 93.5 | 216 | 82.7 | much darker, saturation held high for that darkness |
| neon-cyber + rgbashift variant | 6 | 93.9 | 232 | 81.9 | same world, channel fringe only |
| vhs-tape | 21 | 101.2 | 202 | 63.0 | lifted black, pulled white, muted |
| grunge-dark | 0 | 77.5 | 242 | 44.5 | darkest-but-one, strongly desaturated, harsh highlights |
| horror-red | 3 | 70.5 | 206 | 38.4 | darkest, most desaturated overall (red kept by selective push) |
| y2k-chrome | 22 | 115.8 | 219 | 102.4 | brightest of the five, near-baseline saturation |

### 11.1 neon-cyber — deep black, blue/magenta neon (CAPCUT-STYLES #11)

For Gojo-blue / cyber-villain / night-city phonk (energy 4–5).
Neon comes from selective blue/magenta/cyan push over crushed
blacks, not from global saturation — accent rationing (§3) is the
first thing this world breaks, so ONE neon hue owns the reel
(blue for Gojo, magenta only as villain payoff), never both at
full strength on a face-led edit.
```
eq=contrast=1.18:brightness=-0.04:saturation=1.15:gamma=0.97,vibrance=intensity=0.40,huesaturation=colors=b+m+c:saturation=0.25:strength=1.5,colorbalance=rs=-0.04:gs=-0.02:bs=0.12:rm=-0.02:gm=-0.01:bm=0.05:rh=0.04:gh=-0.03:bh=0.06,hue=h=-2:s=1.00,cas=strength=0.30,vignette=angle=PI/4.6
```
Payoff-beat variant only (drop/reveal frames, tested): insert
`rgbashift=rh=2:bh=-2` before the vignette — a real 2px RGB fringe
at 540 wide, ≈4px at 1080. Whole-reel rgbashift shreds line art
and faces; if it is visible on a paused face frame, it is too much.
Tune: `huesaturation saturation` 0.15–0.35, `bs` 0.08–0.16.
Failure: skin gone blue/magenta → cut `bm`/`rh` first (§3), then
strength-blend 0.85; white hair tinted → `bh` down. Limit: no glow/
bloom/halo — neon *signage* look needs a glow overlay layer
(CAPCUT-EFFECTS), grade alone only makes existing blue/magenta
clips read neon; a warm daylight clip will not become cyberpunk.

### 11.2 vhs-tape — analog softness, chroma bleed, tape noise (#10)

Flashback / 90s-hero / slowed-retro beats. Signature moves are
spatial, not colour: `chromashift` bleeds colour 3px off the line
art (the tape misregistration look), slight `gblur` softens, noise
above the film-grain ceiling is deliberate here.
```
eq=contrast=0.92:brightness=0.02:saturation=0.85:gamma=1.03,curves=master='0/0.05 0.25/0.27 0.5/0.51 0.75/0.73 1/0.93':interp=pchip,colorbalance=rs=0.03:gs=0.03:bs=0.02:rm=0.01:gm=0.02:bm=-0.01:rh=0.02:gh=0.01:bh=-0.02,hue=h=2:s=0.95,chromashift=cbh=3:crh=-3:edge=smear,gblur=sigma=0.6,noise=alls=10:allf=t+u,vignette=angle=PI/5
```
Tune: chromashift ±2–4px at 540 wide (scale with width), noise
8–12, blur sigma ≤0.8 before eyes go mushy. Failure: face unreadable
at thumbnail → blur/noise down before touching colour; colour fringe
on skin edges → chromashift down. Honest limits: **no tracking
lines, head-switching band, date stamp, rewind distortion or
interlace** in this chain — those are overlay/transform layers, not
grade, and are not built here; do not claim "VHS" from colour+noise
alone if the reference's signature is the tracking band. Chroma
bleed + noise also cannot be baked into a LUT (§6) — pointwise part
only, spatial part stays as filters after.

### 11.3 grunge-dark — dirty desaturated harsh contrast (#14)

Villain backstory / anti-hero, rock/dark-phonk (energy 4–5),
explicit request only. Sickly green-grey shadows, crushed-but-not-
clean blacks, harsh sharpen + heavy grain = texture on flat colour.
```
eq=contrast=1.25:brightness=-0.06:saturation=0.62:gamma=0.95,curves=master='0/0.02 0.25/0.18 0.5/0.47 0.75/0.78 1/0.97':interp=pchip,colorbalance=rs=-0.02:gs=0.05:bs=-0.01:rm=-0.01:gm=0.03:bm=-0.02:rh=0.01:gh=0.02:bh=-0.02,selectivecolor=correction_method=relative:neutrals='0.02 0 -0.03 0.04':blacks='0 0.02 0 0.05',hue=h=3:s=0.90,unsharp=5:5:0.50:5:5:0,noise=alls=11:allf=t+u,vignette=angle=PI/4.2
```
Tune: saturation 0.55–0.70, noise 9–12 (above §10.4's damage line
on purpose — budget bitrate, grain this heavy eats encode quality).
Failure: dirty flats read as compression artefacts, face lost →
gamma up to 1.00, noise down; green skin → `gm`/`gs` down first.
Honest limits: no torn edges, scratches, paper/grunge texture or
distressed text — overlay/text layers, own-drawn shapes only, not
built here. This world deliberately fights the clean-identity rule;
if the character is not recognisable muted (§3 test), it is wrong
for that reel however good it looks on a still.

### 11.4 horror-red — near-black, colour withheld except red (#16)

Cursed-villain / horror-arc moment, explicit request only, sting/
ambient audio. Overall saturation 0.55 with reds selectively pushed
back up, red-tinted shadows, strongest vignette allowed on a face
(PI/4, §1 ceiling).
```
eq=contrast=1.28:brightness=-0.10:saturation=0.55:gamma=0.94,huesaturation=colors=r:saturation=0.35:strength=2,colorbalance=rs=0.10:gs=-0.03:bs=-0.06:rm=0.03:gm=-0.01:bm=-0.02:rh=0.03:gh=-0.02:bh=-0.02,selectivecolor=correction_method=relative:reds='-0.06 0.10 0.06 -0.02':blacks='0.03 0 0 0.05',hue=h=0:s=0.95,noise=alls=8:allf=t+u,vignette=angle=PI/4
```
Red must already exist in the clip (eye, aura, hair, caption) —
this grade preserves/pushes red, it cannot invent it on a blue
clip; clip choice is the effect. Tune: brightness −0.07…−0.13,
red push 0.25–0.45. Failure: face gone (darkest world here,
YAVG 70.5 on test bars) → gamma before brightness (§4.3 rule),
else swap clip; everything pink → `rs` down, reds are accent, not
wash. Honest limits: no strobe, negative/invert hits, flicker or
jump-scare timing — those are edit/effects decisions with a flash
budget, never a grade, and not authorised by choosing this world.
Menace ≠ horror: if there is no withheld reveal, use dark-villain.

### 11.5 y2k-chrome — digicam flash, pink/cyan chrome pop (#32)

Marin-fashion / playful hyperpop (energy 4). Bright flash-photo
exposure, pink highlights + cyan shadows, crisp CAS instead of
softness — the opposite pole from vhs/grunge.
```
eq=contrast=1.05:brightness=0.06:saturation=1.18:gamma=1.04,vibrance=intensity=0.30,huesaturation=colors=m+c:saturation=0.20:strength=1.5,colorbalance=rs=0.02:gs=0.02:bs=0.06:rm=0.02:gm=0.00:bm=0.03:rh=0.05:gh=0.01:bh=0.05,selectivecolor=correction_method=relative:magentas='-0.04 0.06 -0.02 0':cyans='0.05 -0.02 -0.04 0',hue=h=2:s=1.00,cas=strength=0.45,vignette=angle=PI/8
```
Tune: brightness 0.04–0.08, saturation ≤1.22 face-led (above the
§3 ceiling — check skin first, this world fails by neon skin and
clipped flash whites). Failure: white hair/sky blown to featureless
255 → brightness/gamma down; pink skin → `rm`/`rh` down.
Honest limits: **no chrome/metallic gradient, pixel/retro-web text,
digicam HUD or sticker shapes** — grade gives the colour/flash feel
only; the Y2K signature is mostly text/overlay layers (own shapes,
CAPCUT-TEXT), not built here, and trend-churn makes this the lowest
priority of the five to build further. Without those layers it can
read as merely bright pastel — say so rather than overselling it.

### 11.6 Choosing among the five (and vs existing worlds)

| Need | World | Not |
|---|---|---|
| Night phonk, blue/magenta energy | neon-cyber | dark-villain (menace, desaturated) |
| Memory/flashback, tape feel | vhs-tape (beat) / retro-faded, lofi-warm (whole reel) | grunge (too harsh for nostalgia) |
| Dirty anti-hero backstory | grunge-dark | sad-muted (grief, clean) |
| Red-accent dread, withheld reveal | horror-red | dark-villain (aura menace) |
| Bright fashion/pop flash | y2k-chrome | pastel-cute (soft daylight, no flash) |

Verification add-ons for these worlds, on top of §8: neon — paused
face frame shows no RGB fringe outside payoff beats; vhs — eyes
readable through blur+noise at 120px; grunge/horror — identity
colours still name the character muted; y2k — no large-area 255
clipping on hair/sky; all five — `YAVG` re-checked after the look
(no `pl=1` anywhere now, §1/correction 2) and SATAVG order on real clips
roughly horror < grunge < vhs < neon ≈ y2k.

---

## 12. CapCut Adjust / HSL / Curves — per-hue `huesaturation` method (2026-12-16, Batch B17-B)

Style only, paraphrased from public guides (URLs verbatim at end);
no CapCut assets, LUTs, presets or installs. This section deepens
§10.2/§10.3 and supersedes §10.2's preference order: since §11
verified `huesaturation` exists on ffmpeg 8.1.2, it is now the
**first** per-hue tool, `selectivecolor` second, own-LUT baking (§6)
only when orange/purple need true independent channels. All numbers
below were measured 2026-12-16 on ffmpeg 8.1.2; synthetic inputs
prove direction/selectivity, not that faces survive — §8 frame sheet
+ face A/B on real clips still gates every reel.

### 12.1 Adjust order (CapCut workflow → our pipeline)

Guides converge on one order, which maps 1:1 onto §1–§2: correct
before styling, one slider at a time, copy the finished adjustment
to every clip (our one-world rule), check in motion before export.

1. **Exposure/brightness first** — detail visible in shadows, whites
   not blown (§2 steps 3–4, `eq brightness/gamma`, curves §10.3).
2. **White balance** — temperature (warm↔cool), then tint
   (green↔magenta) only if a cast remains; tint near zero otherwise
   (§10.4). Neutral reference, never skin (§2 step 5).
3. **Contrast, then highlights/shadows recovery** — punch without
   crushing line art or clipping white hair/sky. Highlights-down /
   shadows-up in CapCut = protect-highlights / lift-shadows curves
   (§10.3); pick curves OR `eq contrast`, not both pushed.
4. **Saturation vs vibrance** — saturation moves every colour
   equally; vibrance lifts dull colours and spares hot ones/skin,
   so vibrance first (`vibrance=intensity=0.2…0.5`, §10.2), global
   `eq saturation` last and least (§3 ceiling).
5. **Look at partial strength** — filter/LUT/world chain blended
   down (§3 strength blend) until mood, not preset name, reads.
6. **HSL refinement last** (§12.2) — one colour range at a time,
   saturation → luminance → hue, re-checking the whole frame after
   each move because ranges overlap (§12.3 spill).
7. **Sharpen/vignette/grain** — finishing only (§10.4), captions
   after grade (§1). Sharpening before HSL/curves amplifies fringes
   the colour tools then bake in.

### 12.2 Per-hue map: CapCut 8 channels → `huesaturation` flags

CapCut HSL = hue / saturation / luminance per channel (red, orange,
yellow, green, cyan, blue, purple, magenta; exact set varies by
version). ffmpeg `huesaturation` (verified `-h`, 8.1.2):
`colors=r+y+g+c+b+m` (combinable, e.g. `c+b`), `hue` −180…180°,
`saturation`/`intensity` shift −1…1, `strength` 0…100 (default 1),
`lightness` boolean. **No orange/purple flag and no true luminance
slider** — `intensity` is the luminance approximation (measured:
`colors=b:intensity=-0.15:strength=1.5` on blue `0x2456c8` moved
YAVG 88→79 and SATAVG 64→57 — it darkens *and* desaturates, so
re-check saturation after an intensity move). Stack one
`huesaturation` instance per hue needing a different move; instances
compose in order (tested, §12.4).

| CapCut channel | ffmpeg route | Anime use / starting move |
|---|---|---|
| Red | `colors=r` | Makima/villain accent deepen: `saturation=0.15…0.25:intensity=-0.03…-0.06:strength=1.5` |
| Orange (skin) | **no flag** — spill from `r`+`y` (measured §12.3); calm via small `colors=r:saturation=-0.1…-0.2` or `selectivecolor` reds/yellows (§10.2); true orange-only = bake LUT (§6) | Skin too orange: pull `r` saturation down gently, face-crop A/B — red hair in same frame will move too |
| Yellow | `colors=y` | Kite gold / festival yellows: `saturation=0.10…0.20`; neon yellow-green backgrounds: `saturation=-0.10…-0.20` |
| Green | `colors=g` | Foliage/energy auras usually too loud vs character: `saturation=-0.15…-0.30:strength=1.2` |
| Cyan | `colors=c` (often `c+b`) | Gojo ice / sky: `saturation=0.10…0.20:intensity=-0.03` |
| Blue | `colors=b` (often `c+b`) | Night/ice depth: saturation up + intensity slightly down deepens without brightening |
| Purple | **no flag** — `b`+`m` both hit it (measured §12.3); payoff-only per §3/§4.1 | Gojo domain purple: `colors=b+m:saturation=0.15…0.25` on payoff shot only, never baked into world |
| Magenta | `colors=m` | Neon/Y2K pink (§11.1/§11.5): `saturation=0.10…0.25:strength=1.2…1.5` |

Hue slider discipline: `hue` shifts the shade itself (measured:
`colors=r:hue=20:strength=1.5` moved red-hair YAVG 86→97, SATAVG
76→75 — a shade move, not a saturation move). Keep per-hue
`|hue| ≤15°` starting, ≤25° max; identity colour (hair/eyes) must
still name the character after (§3). Wrong-shade fixes only —
saturation/luminance problems are not hue problems.
`lightness=1` measured benign on red-hair/skin/blue probes (SATAVG
identical to `lightness=0`, YAVG within 1) — unlike `colorbalance
pl=1` (§1) it did not grey these colours, but it was **not** probed
on channel-extreme colours, so default stays omit/`0` until probed;
do not assume it is safe where `pl=1` was not.

### 12.3 Measured selectivity + spill (2026-12-16)

Solid-colour probes, `huesaturation=colors=<flag>:saturation=0.3:
strength=1.5`, SATAVG before → after (320×320, `format=yuv420p,
signalstats`). Distant hues are untouched (Δ≈0); neighbours spill:

| Probe colour (base SATAVG) | r | y | g | c | b | m |
|---|---|---|---|---|---|---|
| red hair `0xc81e28` (76) | **98** | 76 | 76 | 76 | 76 | 78 |
| orange `0xe67e22` (76) | 90 | 87 | 76 | 76 | 76 | 76 |
| skin `0xf2c9a4` (30) | 33 | 31 | 30 | 30 | 30 | 30 |
| yellow `0xf1c40f` (92) | 99 | **104** | 92 | 92 | 92 | 92 |
| green `0x27ae60` (55) | 55 | 55 | **62** | 61 | 55 | 55 |
| cyan `0x00bcd4` (92) | 92 | 92 | 92 | **101** | 93 | 92 |
| blue `0x2456c8` (64) | 64 | 64 | 64 | 69 | **76** | 64 |
| purple `0x7c3aed` (70) | 70 | 70 | 70 | 70 | 86 | 79 |
| magenta `0xd63384` (66) | 77 | 66 | 66 | 66 | 66 | **76** |

Lessons: (1) orange lives in `r`+`y` spill (+14/+11) and purple in
`b`+`m` (+16/+9) — there is no clean orange/purple move, plan for
the companion colour moving or bake a LUT. (2) Skin is comparatively
safe: strongest hit is `r` +3 SATAVG at an aggressive 0.3/1.5 push,
so red-accent work at §12.2 values will not neon skin by itself —
but red *hair* moves +22, check identity, not just skin. (3) A
negative move is equally selective (`colors=r:saturation=-0.4:
strength=2`: red 76→45, skin 30→26, blue unchanged) — desaturating
one loud background hue is viable without greying the character.
(4) `strength` scales the move; 1.2–1.5 is the working band, 2.0
for deliberate single-hue kills (horror §11.4 uses 2).

### 12.4 Tested per-hue chain (starting point, not a world)

Clean-pop refinement layer to sit **inside** a §4 world (replace its
global saturation push, don't stack on top of full world + this):
mild S-curve for contrast, reds deepened, yellows/greens calmed so
backgrounds sit under the character (§3 hierarchy), cyan/blue ice
lifted, magenta nudged, vibrance for dull colours, CAS last.
```
eq=contrast=1.08:brightness=0.01:saturation=1.05,curves=master='0/0 0.25/0.21 0.5/0.5 0.75/0.79 1/1':interp=pchip,huesaturation=colors=r:saturation=0.18:intensity=-0.04:strength=1.5,huesaturation=colors=y:saturation=-0.10:strength=1.2,huesaturation=colors=g:saturation=-0.15:strength=1.2,huesaturation=colors=c+b:saturation=0.15:intensity=-0.03:strength=1.5,huesaturation=colors=m:saturation=0.10:strength=1.2,vibrance=intensity=0.25,cas=strength=0.30,vignette=angle=PI/6
```
Tested 2026-12-16, ffmpeg 8.1.2, `testsrc2` 540×960, 15 frames,
exit 0; single-frame `signalstats`: baseline YAVG 126.1 / SATAVG
113.8 → chain YMIN 11 / YAVG 105.3 / YMAX 215 / SATAVG 95.9.
Direction check: darker + less saturated overall on saturated bars
is the *intended* result here (y/g calming + intensity-down on
r/b outweigh the accent pushes; vignette darkens a uniform frame
more than a centred face) — on real clips judge by §8: accent SATAVG
up on hero frame, background hues down, skin A/B clean. Tune one hue
instance at a time in ±0.05 saturation steps; if two instances fight
(e.g. `r` up vs `y` down on orange hair), the clip's identity colour
wins and the background move is dropped.

### 12.5 Curves × HSL interaction rules

- Curves set the tonal skeleton (contrast, black/white point,
  shadow/highlight tint §10.3); HSL then assigns colour emphasis
  inside it. HSL before curves gets re-contrasted unpredictably.
- Channel curves (R/G/B) tint by *brightness zone*; `huesaturation`
  selects by *hue*. Teal shadows = blue curve up at low end;
  teal aura stronger = `colors=c` saturation up. Same word, different
  tool — name which one in the checkpoint.
- One tint system per world (§10.3): channel curves OR
  `colorbalance` OR heavy per-hue pushes — stacking all three is how
  skin goes green/magenta with no single culprit to revert.
- Faded/matte curve (§10.3) + saturation-up HSL cancel out; retro
  worlds (§10.1/§11.2) keep HSL moves negative/small.
- Verify order on the frame sheet: hook + payoff frames, face crop,
  muted-thumbnail identity (§3/§8), `signalstats` YAVG/SATAVG
  recorded — a per-hue move that only shows on bars is not a lesson,
  it is a guess.

Sources (paraphrased, style only):
- https://www.capcut.com/resource/capcut-color-grading
- https://editfixer.com/2026/11/27/how-to-use-hsl-in-capcut/
- https://filmora.wondershare.com/video-editor-review/hsl-capcut.html
- https://zadilog.com/blog/how-to-color-grade-in-capcut
- https://aifordigitalmarketing.com/blog/capcut-color-grading-guide
- https://mkceditingworld.blogspot.com/2026/03/master-capcut-color-grading-step-by.html

---

## 13. CapCut filter categories → grade worlds, full map (2026-12-16, Batch B23-C)

Style only, paraphrased from public guides (URLs verbatim at end);
no CapCut assets, LUTs, presets or installs, and no chain in this
section is a copy of a CapCut preset. This supersedes the §10.1
table as the category map: §10.1 predates the five §11 gap worlds
and §12 per-hue method, so several categories now land on a better
world than §10.1 gave them. §10.2–§10.5 (HSL, curves, finishing,
taste limits) and §12 still stand unchanged.

**Taxonomy warning first.** Category labels vary by CapCut version,
platform and region — guides variously list Featured, Hits, Pro,
Life, Scenery/Landscape/Nature, Movies/Cinematic, Mono/Black &
White, Portrait, Retro, Night, Alternative, Food, Photo Booth, plus
mood groupings (warm, cool, vintage, beauty). Treat a category name
as an *intent hint*, never a specification: two filters in one
category can differ more than two in different categories. What
transfers to our pipeline is the intent (warm/cold, faded/punchy,
skin-first/scenery-first, colour withheld/accent pushed) — that is
what the table maps. Featured/Hits are curation shelves (new/popular),
not looks at all: a trending filter is not evidence it fits this
character (§10.5), so decode its intent into a row below before use.

### 13.1 Category → world (primary / alternate / starting strength)

Strength = §3 blend opacity of the world chain over the normalised
clip — our analogue of CapCut's 0–100 intensity slider, which guides
advise running partial so the look reads as grade, not overlay.
Ranges are starting points to frame-sheet (§8), not measured optima;
100% (no blend) is correct when the world was authored for the reel,
partial is for borrowing a category's mood onto a different world.

| CapCut category (paraphrased intent) | Primary world | Alternate / when | Start strength | Anime-reel note |
|---|---|---|---|---|
| Featured / Hits (curated new/popular, any look) | — decode intent first | whichever row the look matches | 0.80–0.90 | Never pick by shelf; trend ≠ fit for this character |
| Pro / Cinematic / Movies (film tones, rich colour, dramatic light) | `cinematic-film` §4.8 | `dark-villain` §4.3 if menace, not story | 0.85–1.00 | Story/trailer reels; on phonk edits it softens the hit — use villain/neon |
| Life (warm, natural, light enhancement, everyday) | `lofi-warm` §4.9 | `cream-red-makima` §4.2 elegant; `pastel-cute` §4.5 bright | 0.80–0.90 | Lyric/nostalgia default; too gentle for mass/villain energy |
| Portrait / Beauty / Delicacy (skin-first, soft light, face featured) | `cream-red-makima` §4.2 | `pastel-cute` §4.5 | 0.80–0.90 | Take only the skin-protection lesson (§3); NO skin smoothing/blur on anime — it melts line art and eyes |
| Retro / Vintage (faded tones, grain, warm nostalgia, old-camera) | `retro-faded` §10.1 | `lofi-warm` §4.9 whole-reel; `vhs-tape` §11.2 tape beat | 0.85–1.00 | Flashback/memory; sepia-leaning variants kill identity colour — check hair (§3) |
| Mono / Black & White (colour withheld, mood/contrast/emotion) | `manga-mono` §4.7 near-mono | pure-mono mode §4.7 build/flashback | 1.00 | Keep one accent alive (red eye, gold kite); full B&W whole reel only if reference does |
| Night (low-light lift: brightness + shadow detail) | normalise §2 + gamma — not a look | `neon-cyber` §11.1 night-city energy; `dark-villain` §4.3 menace | — | Night-*lift* is correction; night-*mood* is villain/neon. Don't confuse revealing shadows with styling them |
| Landscape / Scenery / Nature (vivid sky/greenery, brighter outdoors) | `vibrant-anime` §10.1 + §12 hue calming | `warm-mass-festival` §4.4 festival outdoors | 0.80–0.90 | Scenery-led beats only; greens usually need calming (§12.2 `colors=g` down) so character stays on top (§3) |
| Vibrant / Modern / punchy-social (saturated, clean, feed-ready) | `vibrant-anime` §10.1 | `warm-mass-festival` §4.4 mass/folk; `y2k-chrome` §11.5 flash-pop | 0.85–1.00 | Clean shonen pop; vibrance before saturation (§12.1), skin ceiling §3 |
| Dark / Moody (crushed, desaturated, dramatic) | `dark-villain` §4.3 | `grunge-dark` §11.3 dirty backstory; `horror-red` §11.4 red dread; `sad-muted` §4.6 grief | 0.90–1.00 | Four different darks — menace ≠ grief ≠ grunge ≠ horror (§11.6); face readable at 120px or swap clip |
| Cool (blue-leaning, premium/cold) | `ice-blue-gojo` §4.1 | `sad-muted` §4.6 teal-grey; `neon-cyber` §11.1 blue neon | 0.85–1.00 | White hair must stay white — highlight blue capped (§4.1) |
| Warm (golden, inviting) | `warm-mass-festival` §4.4 | `lofi-warm` §4.9 soft; `cream-red-makima` §4.2 cream | 0.85–1.00 | Warmth in highlights, not shadow fog (§4.9 failure) |
| Alternative / experimental (radical colour schemes) | one phrase-swap §5 max | `neon-cyber` §11.1 / `y2k-chrome` §11.5 as bounded weird; preset `capcut-alt-double-exposure-dissolve` (Batch 48, `approx`) | 0.80–0.90 | Never whole-reel radical colour on a face-led edit; identity colour must survive; preset blend is dissolve-window only, no true double exposure |
| Seasonal (holiday/season palettes) | decode palette → nearest world | warm rows for summer/festival, cool rows for winter | 0.80–0.90 | Palette hint only; no seasonal world of our own, and none needed |
| Food (warm saturated appetising pop) | no dedicated world | warmth intent = `warm-mass-festival` §4.4; preset `capcut-food-warm-pop` (Batch 48, `approx`, explicit ask only) | — | Beyond warmth nothing transfers to anime; global saturation can orange skin/reds neon — frame-sheet faces, may need saturation ~1.15 |
| Photo Booth / AI / cartoon-anime (real-time face/style transform) | do NOT imitate | clean colour lesson = `vibrant-anime` §10.1 | — | Transform of real footage, not a grade; our clips are already anime (§10.1) |
| VHS / film-grain effect shelves (tape/film texture, not just colour) | `vhs-tape` §11.2 beat | `retro-faded` §10.1 / `cinematic-film` §4.8 grain | 0.90–1.00 | Texture is spatial — cannot bake into LUT (§6/§11.2); tracking lines/date stamp are overlay layers, not built here |

### 13.2 World → category intent (reverse index)

For naming a checkpoint choice in CapCut terms a reference used:
`ice-blue-gojo` = Cool; `cream-red-makima` = Portrait/Life-elegant;
`dark-villain` = Dark/Moody + Movies-menace; `warm-mass-festival`
= Warm/Vibrant; `pastel-cute` = Life-bright/Portrait; `sad-muted`
= Cool-desaturated (no exact shelf — between Mono and Cool);
`manga-mono` = Mono; `cinematic-film` = Movies/Pro; `lofi-warm` =
Life/Retro-soft; `retro-faded` = Retro/Vintage; `vibrant-anime` =
Vibrant/Landscape-clean; `neon-cyber` = Night-energy/Alternative;
`vhs-tape` = VHS/Retro-tape; `grunge-dark` = Dark-grunge (no exact
shelf); `horror-red` = Dark-red (no exact shelf); `y2k-chrome` =
Vibrant-flash/Alternative-pop. Worlds with no shelf are ours by
design — a missing CapCut category is not a missing look.

### 13.3 Applying a category lesson without breaking the system

1. **One category = one world = every clip.** Guides converge on
   applying the same filter/adjustment across all clips (copy-style
   / adjustment layer) with only minor per-clip tweaks — exactly
   §1's one-grade rule; per-clip difference belongs in normalise
   (§2), never in a second category look. Overlay/cutout layers get
   the same grade as the base or they read as stickers (§1) — the
   same per-layer trap guides warn about in CapCut.
2. **Partial strength before re-tuning.** If a borrowed mood shouts,
   blend down (§3) before touching chain numbers; if it still reads
   as a named preset at 0.80, the world is wrong for the character,
   not the strength.
3. **Split, don't stack, for a look change.** A category change
   mid-reel is a grade shift (§5): split at the drop/phrase
   boundary, old world before, new world after, one shift per reel
   unless the reference does more. Stacking two category looks on
   one clip is how skin dies with no single culprit (§12.5).
4. **Correct → world → per-hue → finish.** Category first as intent,
   then §12.1 order: normalise, world at partial strength, HSL
   refinement (§12.2), sharpen/vignette/grain last (§10.4), captions
   after grade (§1).
5. **Verify, don't trust the shelf.** §8 frame sheet + face A/B +
   `signalstats` on hook/drop/outro; muted thumbnail still names
   the archetype (§3). A category label is never evidence.

Sources (paraphrased, style only):
- https://www.capcut.com/resource/capcut-filter
- https://www.capcut.com/resource/photo-filters
- https://www.capcut.com/resource/video-filters-for-iphone
- https://photography.tutsplus.com/tutorials/how-to-quickly-add-filters-to-videos-in-capcut--cms-108764
- https://aifordigitalmarketing.com/blog/capcut-color-grading-guide
- https://facelessasset.com/best-capcut-filters-2026-25-viral-filters-to-make-every-video-look-professional/
