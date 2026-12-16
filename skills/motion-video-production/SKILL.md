---
name: motion-video-production
description: Adapted for this machine from unclejobs-ai/motion-video-skill (MIT, commit e26b9d4). Gated 7-stage motion/promo/character video production 15-90s, reference analysis to measured targets, beat-grid cuts, carry transitions, verify final mp4 numerically + eye review. Use for tech reels, motion graphics, reference matching.
---

# Motion Video Production — adapted

Source: https://github.com/unclejobs-ai/motion-video-skill (MIT, © 2026 unclejobs-ai). Adapted, not copied wholesale: upstream scripts/engines were NOT installed (execution-risk check on cloned content; install only after explicit user go-ahead naming that risk). Workflow below is integrated with our stack: anime-edit-master taste gate, PySceneDetect, ffmpeg, user music pack.

## Rules
- Never log in/pay/download large/paid without user approval. Voice: free Piper/Kokoro first; ElevenLabs/Fish only approved. No celebrity/copyrighted voice clones, no copyrighted music download.
- Answer in user's language (simple English default). Confirm scope/format in one line before generating.
- Render finished ≠ pass. Verify frame count, duration, LUFS/true-peak, contact sheet eye-check before sending. Never claim eye/audio review not done.

## 7 gated stages (gate must pass before next)
0. Reference analysis: PySceneDetect scene cuts + rea-video rhythm; record measured targets (cut times, avg shot length, hook frame) in ANALYSIS.md. Style only, never copy footage/story/characters.
1. Story/scenes: one action + one emotion per scene, music sync points (drop/final hit) fixed in seconds upfront, scene list with times.
2. Character sheet: locked description verbatim in character.txt (hair, glasses, outfit, hex colours); reuse exact text every prompt.
3. Keyframes: same sheet as reference every time; md5-dedupe duplicates; eye-compare face/hair/outfit vs sheet.
4. Clips: keyframe = start frame, 3-6s clips; check frames at 0/1.0/1.5/2.0/3.0s in a strip (drift starts after 1-2s); trim defective tails. SSIM only for start-frame match, eyes for deformation.
5. Audio: BPM first; cut lengths in beats (multiples), start frame rounded once from cumulative time; measure dialogue length before fixing cut length; one voice ID for all lines; ASR-check transcript vs script.
6. Assembly: carry transition default (an element survives each beat boundary and moves/grows); hard cut/dissolve only inside montage or into end card. Captions word-pop, key words coloured, not covering face. Mix voice clear above ducked music, mux only if frame counts match.
7. Final gate: ffprobe frames/res/fps/duration, loudness ~-14.5 LUFS, no black/static spans (taste_check.py), contact sheet + last frame eye review recorded, small faststart playable preview.

## Gotchas
- Same start frame still drifts (clothes/glasses/hair) after 1-2s.
- Cut length in beats, not seconds; dialogue longer than cut = clipped mouth.
- Piping checker output (`| tail`) loses exit code — judge by exit code + report file.
- ffprobe frame count: use `-of default=nw=1:nk=1`, not csv (trailing comma breaks parsers).
- Neighbouring scenes must differ in angle+zoom+depth combo; first frame is a mid-shot hook, not a title page.

## Engines (not installed)
Upstream: Remotion (carry probe, wordcut; company license if 4+ staff) / HyperFrames (HTML+GSAP, Apache-2.0), Node 24+. Here: ffmpeg + anime-edit-master templates until user approves installing an engine.
