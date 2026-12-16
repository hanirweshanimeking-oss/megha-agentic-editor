---
name: ghost-editor
description: "Talking-head raw take to finished vertical reel: best take per sentence, pause trim, face-safe word captions, motion scenes on spoken word, checked B-roll. Adapted from kurbaitaev/ghost-editor (MIT) for this machine."
---

# ghost-editor (adapted)

Source: kurbaitaev/ghost-editor, MIT, 1,398 stars verified 2026-12-16. Original text in SKILL.original.md (532 lines). No repo scripts run; workflow adapted to local tools (ffmpeg, whisper/Piper, anime-edit-master taste gate).

## Pipeline
1. Probe + look: ffprobe, frame sheet, face position. Confirm style/scope in one line.
2. Transcribe word-timed (local whisper); never invent dialogue.
3. Take selection: best take of each sentence, trim pauses/fillers, keep natural breaths. Single clean take: tighten only.
4. Style + beats: pick one named style (21 upstream: Clean OS, Seoul list, RESULT, Kinetic doc, Step Deck, Caption News, Swiss Grid, Data Story, Hologram HUD, etc.) or local CapCut preset; motion scene lands on the spoken keyword.
5. Captions: word-timed, 2-4 word chunks, never cover face, safe from platform UI (bottom/right).
6. B-roll/SFX checked frame-by-frame; no copyrighted music/footage — user-supplied or original only.
7. Approval gate before slow render: show plan/preview frame sheet.
8. Render 1080x1920, loudnorm -14 LUFS, taste gate + eye check, max 3 fix rounds. Upload only on user yes (Uplika/IG route already authorized per task).
9. Every user correction is taste: log it in anime-edit-master/TASTE.md.

## Local rules win
Beat-sync measured grid for pure edits; story voice clear above music; never mix modes; character locks verbatim; no paid/API (Zernio posting upstream is NOT used — local Uplika/Instagram connectors instead).
