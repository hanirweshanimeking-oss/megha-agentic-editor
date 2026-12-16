---
name: megha-master-system
description: Master routing index consolidating all Megha learnings 2026-12-16 — which skill/tool for which task, integrated plan-approve-make workflow, style bible numbers, word/beat sync, taste scoring 8->10. Read FIRST for any video/edit/design task, then read the routed specialist SKILL.md.
---
# Megha Master System (integrated 2026-12-16)
User rating then: 20% of expectations, improving. Goal 100%: taste + quality + speed (~1min edits, 1-2min animation). Never claim done; prove with small faststart mp4 + frame sheet.

## Routing — task -> skill (read that SKILL.md before use)
| Task | Primary | Support |
|---|---|---|
| Pure anime edit / trend / phonk beat-sync | anime-edit-master (TASTE.md first) | megha-editor (app UI + agent_cli), rea breakdown |
| Edit in app UI / templates / transitions / filters / BG remove / video-bg | megha-editor ~/workspace/tools/megha-editor/ | transitions_lakhs.py, bg_remove.py (fast default) |
| Lyric video (song+lyrics) | muse-lyric-documentary | vibe-editing-course SITE-LEARNINGS (meaning-motion, hierarchy), faster-whisper word times |
| Documentary / Ramayan / true story / tech explainer | muse-lyric-documentary + techxplain-antigravity-playbook (Recipes A/B) | diagram-design (proof/diagram cards) |
| Code-drawn film style (Madhubani/Warli/watercolor/comic/neon/paper-cut/cel anime...) | lemo-opuscar (99 styles) + vibe-editing-course DEEP-RESEARCH.md recipes | hyperframes (HTML->MP4) / remotion-* (React) |
| Podcast explainer / cartoon host / kids story / meme | vibe-editing-course | lemo-opuscar, captions word-pop |
| Launch film / 3D explainer / stop-motion / Blender photoreal | techxplain Recipes C/A/D/E | blender skills, hyperframes GSAP |
| Diagrams / charts / carousel / pitch | diagram-design (54 types) | ui-ux-pro-max (palette/fonts), anthropic-skills (pptx/pdf/docx/xlsx) |
| Website / app UI / editor UI / title-card design | ui-ux-pro-max | hyperframes, frontend-design (anthropic) |
| Big project planning / debugging discipline | using-superpowers + superpowers repo | techxplain swarm roles (one owner/file) |
| Auto captions / beats / reframe / silence cut | megha-editor edit_tools.py: agent_cli.py pro status\|captions\|beats\|reframe\|silence | faster-whisper, librosa, OpenCV venvs |
| Documents/slides/sheets | anthropic-skills index | documents skill |
| Film-studio department structure (story->publish gates) | VideoAgents (GPL-3.0, study only, paid gen) | clean-room adapt ideas only |
NOT integrated as usable: heretic (downloaded only, never run on Megha model/safeguards), paid course content (Rs1999 locked, not bypassed), CapCut proprietary templates/assets/music (recreate style clean-room), colour-science (cloned, not wired, py>=3.13), auto-editor (cloned, silence via ffmpeg).

## Integrated workflow (every video)
1. PLAN-APPROVE-MAKE: never start empty (2-4 references, rea breakdown), never random clips. Plan on paper first: mood/meaning, character lock (verbatim), style block + NEVER list, scene/shot map (time, lyric/VO words, visual, camera, transition, sound). User approves plan/sheets before scenes; scenes 4 at a time; fix early.
2. STYLE BIBLE WITH NUMBERS: pace beat 1.8-2.2s / cuts-per-min, HEX palette + % (60-30-10), font pairing, camera named moves+easing, safe area x130-950/y300-1240 (1080x1920), voice lead, music bed -18dB under voice, final -14 LUFS / TP<=-1, silence 0.3s before reveal, Never-do list. One character, one colour world, hook frame 1.
3. SYNC IS MEASURED, NEVER GUESSED: beats librosa (pro beats), words faster-whisper timestamps, frame=round(sec*fps), every cut/caption/visual move on a beat or spoken word, transition CENTRE on beat, lyric one-word-centre hard 0.05s swap, check sync frame (e.g. 0:05) before render. Story voice clear above music; pure edits no narration — never mix modes.
4. BUILD: video-as-code pure function of time t (HyperFrames/Remotion/Canvas/PIL) OR Megha Editor app UI when user asks "use the app" (real clicks, not only CLI). Fast path: preview/fast 540 for review (~15-31s render for 15-30s reel), master 1080 only after approval. BG remove fast preset default + mask cache.
5. TASTE SCORING 8->10 (never stop at Draft 1): score 1-10 hook / readability / motion / continuity / sync / light-colour / sound / ending; fix 3 lowest with exact timestamps; best shot 0:00, move every 2s, nothing still >1s, shared element across cut, money shot at payoff, loop/cliffhanger ending, hold last 1.5s. Run taste_check.py + qc_probe.py, frame-sheet eye-check (wrong/rotated/logo/subtitle clips rejected).
6. DELIVER: small faststart mp4 (540w crf28 +faststart) + frame sheet jpg in workspace/your_files/ FIRST (phone load), master after. Upload only on user yes for that reel (Uplika daily-volume authorization excepted). Save learnings back (/learn): update style skill, test on new topic.

## Hard lines
Copyrighted music/footage/CapCut assets: user-supplied file or Instagram library only, short plain refusal + route. Paid/API: approval first, keys secure only. GPL code (VideoAgents): study, no copy into Megha Editor. Real means real: no preview/storyboard passed as real render. Character locks verbatim. Photo edits never change face.
## Known gaps (verified 2026-12-16)
- pro beats/captions need audio file (wav/mp3), not mp4 directly — extract audio first (ffmpeg -vn). Verified: pro status all true; pro beats on extracted trend wav ok (19 beats).
- Free lesson videos 01-02 not watched (JS player, no public transcript); paid course/templates locked.
- HyperFrames/Remotion packages not npm-installed (skills+repos present, first render downloads); diagram/ui-ux scripts not run (approval); faster-whisper tiny weak Hindi (base optional); reframe jittery needs smoothing; colour-science/auto-editor not wired.
- User rating 2026-12-16 21:15: Gojo master video = 1% of expectations (down from 20%). Do not ship similar; ask what failed: music/clips/captions/character/energy.
- User rating 2026-12-16 22:30: Arlecchino v4 transitions, no captions = nice, 50% reached (was 20%, then 1% Gojo). Lesson: A1 clips + varied transitions centre beat + no captions default.
- User rating 2026-12-16 23:27: v16 master-loop reel = 51% (model harsh 61%, overestimates). Calibration: model -10.
