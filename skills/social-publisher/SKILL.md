---
name: social-publisher
description: Social publishing/scheduling workflow for posts/reels across platforms (adapted: upload only on user yes). Adapted for this machine (anime reels/manga/social).
---

# social-publisher

Source: affaan-m/ecc `skills/social-publisher/SKILL.md` via claudeskills.info catalog search / source GitHub (claudeskills API Cloudflare-blocked from this VM, downloaded from source repo). Original preserved as SKILL.original.md (145 lines). Category: automation / scheduling. Safety scan flags: api[_-]?key, secret (text only, no binaries/secrets downloaded; any API-key mentions are env-var names in original).

## What it teaches
Social publishing/scheduling workflow for posts/reels across platforms (adapted: upload only on user yes).

## Workflow (adapted)
1. Read SKILL.original.md for full method before first use.
2. Apply to user's anime reels/manga/social/games with local rules below; confirm scope/format in one short line before generating.
3. Deliver finished piece early, verify, report concrete progress (counts/percentage).

## Local integration (this machine, anime reels)
- Defaults: 1080x1920, 30fps, hook frame 1, one character/focus, one colour world, cliffhanger/loop ending. Manga: Lookism vertical webtoon, dialogue inside bubbles, 32-40 pages/chapter when requested.
- Character locks verbatim (Ike/Aryan/Veer/Adi); frame-check every clip/panel; no flash/shake spam; smooth transitions.
- Beat: measure grid (rea-video / beat-sync), transition centres on beat, verify offset <50ms; never guess BPM. Montagem phonk = heavy distorted 808, chopped loop, cuts on beat; never ship light/generic phonk.
- Story mode: emotional Hindi/English voice clear above music, natural pauses; pure-edit mode: no voice. Never mix modes.
- Audio loudnorm -14 LUFS, true peak <= -1 dBTP; verify ffprobe + volumedetect.
- 3D/game: real render only, never call preview real; Blender/Unreal/Godot/Roblox work in Muse environment, user does not download. Verify actual engine output.
- Automation/scheduling/analytics: schedule/upload/post only on explicit user yes for exact content/account/time; never bulk-message, never fake engagement. Report metrics only from verified tool results.
- Safety: text skill only; paid/API parts (OpenAI/Gemini/Scenario/fal/Replicate/etc.) NOT authorized — need explicit user approval + secure credentials, never keys in chat. Free local routes first (ffmpeg, Piper, image tools here, Blender).
- Never copy reference footage/music/watermark/text/characters; style recreation with original story/characters only.
- Verify before sending: specs, frame sheet, beat offset, voice audible (story mode).
