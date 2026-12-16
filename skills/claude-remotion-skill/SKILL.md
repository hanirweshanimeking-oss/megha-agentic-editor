---
name: claude-remotion-skill
description: "Fast Remotion motion-graphics for anime reels/shorts on this machine: springs not linear, staggered entrances, layered grade/grain, Ken Burns, word captions, render-inspect-fix loop. Adapted from haidrrrry/claude-remotion-skill (MIT). Use for Remotion reels, intros, kinetic type, caption overlays, making a code video look less generic. SPEED target: finished 30-45s reel in 60-120s wall time when assets/voice already exist."
---

# claude-remotion-skill — adapted for this machine

Source read 2026-12-16: `~/workspace/tools/claude-remotion-skill` (30M, 62 files incl. .git;
33 non-.git files: README, LICENSE MIT © 2025 haidrrrry, skill + 2 references + theme asset,
examples project with 4 compositions, demo media). Read as text only. No scripts, installs,
or example renders were run in this integration. Original code was NOT copied into this skill;
rules below are rewritten in our words. Keep MIT notice if any upstream code is ever reused.

Safety scan (text read): build script only re-zips the skill folder; the two example audio
scripts synthesize WAV SFX/music locally with Node stdlib (write into examples/public/sfx,
env-overridable output dir) — no network, no credentials, no shell-outs seen. Example
package.json depends on remotion/@remotion/cli/@remotion/google-fonts/react 19. Still:
do not run upstream scripts/installs without explicit user approval; write our own equivalents.

## User rules that override upstream (non-negotiable)
- Hook in frame 1. Something meaningful moves in the first 15 frames; a new visual beat
  every 5-10s (dopamine beat), twist mid-way, cliffhanger/loop ending for story reels.
- Modes never mix: story reel = clear emotional voice ABOVE music (voice ~10-15 dB over bed,
  bed ducked); pure edit = music fast cuts, no voice, cuts/transitions centred on measured beat.
- Character consistency locks verbatim (Ike / Aryan / Veer / Adi descriptions from memory);
  one character/focus per shot; frame-check every clip/still (right character, upright, no
  baked subtitles/watermark/gore).
- Real ≠ preview: a half-scale render, stills sheet, or storyboard is labelled preview.
  Never call it the real/final reel. Final = full 1080x1920 (unless user asked otherwise),
  verified frames + audio.
- No copyrighted downloads: no trending songs/clips fetched from YouTube etc. User-supplied
  audio, Instagram music library, authorized/CC, or original synthesized bed/SFX only.
  Named song = that actual user-supplied audio, never a style imitation passed off as it.
- Free voice first: Piper/Kokoro local, then free neural (edge-tts, network + terms check).
  Paid TTS/image/video APIs are gated: explicit user approval + secure credentials, never in chat.
- Upload/publish only on the user's yes for that reel. Nothing auto-posts.

## Motion craft learned (the useful core)
1. No linear easing. Springs for entrances, expo-style bezier for slides, clamp both ends
   of every interpolation so nothing leaks before/after its window.
2. Entrances move 2-3 properties together (fade + rise + slight scale). Lone fades look cheap.
3. Stagger groups by a few frames (words ~3, cards ~4-5, big blocks ~6). Nothing all-at-once.
4. Exits exist and are faster than entrances (~10 vs ~20 frames).
5. Layer stack per scene: drifting gradient/mesh background → assets → type/graphics →
   colour grade overlay → grain + vignette on top. One colour world, one hero colour,
   at most one glowing/hero element per frame.
6. Every still gets slow Ken Burns (scale ~1→1.08 + pan, alternate direction per shot);
   footage uses the offthread/media video component, never a plain HTML video tag in render.
7. Idle elements breathe with tiny sine micro-motion; holds of complete stillness between
   hits read expensive — constant motion reads amateur.
8. All timing derives from fps; one shared theme object (colours, easings, spring presets,
   fonts) — no inline hex/easing scattered in components.
9. Typography: heavy display face for heroes (80-140px at 1080 wide), one highlighted word
   per headline, pixel gaps (not em) around big type, critical text in middle ~75% of 9:16.
10. Sound: whoosh/click starting 2-3 frames BEFORE the visual lands, riser into cuts,
    bass hit on the cut, cuts on measured beat (frames-per-beat = fps*60/BPM).
    Synthesize a small original SFX kit locally instead of downloading samples.
    Deliver ~-14 LUFS integrated, true peak ≤ -1 dBTP, measured not assumed.
11. Captions: word-timestamp JSON → 2-4 words per page, active word highlighted, ~65% height,
    word-by-word pop. Lyrics must be the real lyrics synced to the actual audio.

## SPEED workflow (60-120s target)
Budget for a 30-45s reel when script/assets/voice exist: scope+theme reuse 10s, compose
from prebuilt scene components 20-30s, stills check (frame 0, each beat, end) 10s,
full render 20-50s, verify 10s. Speed comes from reuse, not skipping verification:
- Reuse one warm Remotion project + theme + component library; never scaffold per reel.
- Precompute everything frame-independent (layouts, particle seeds, caption pages) once,
  outside components / memoized. Deterministic seeded randomness only — parallel frames
  render out of order, so Math.random/Date.now/CSS animations flicker or break.
- Render stills first at hook/beat/end frames; fix layout before paying for a full render.
- Tune concurrency by benchmark on this machine/composition (see references/speed.md);
  more tabs ≠ faster past CPU/memory saturation, especially with video/blur.
- Avoid GPU-heavy CSS in headless render (big blurs, many shadows/gradients) or precompute
  those layers as images; enable a GL backend only on a real GPU and only if benchmark wins.
- Half-scale renders are previews for timing only, labelled as such; final at full size.

## Verify before sending (mandatory loop)
Render → extract frames at hook, each beat, payoff, end → LOOK at them → fix → re-render.
Check: spacing/overflow, safe zone, elements leaking outside their window, hero-colour
count, layer order, caption sync, voice audible above music, loudness measured,
ffprobe specs. Only then deliver. Report progress with counts/% while rendering.
