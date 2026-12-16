---
name: scenario-caption-studio
description: "Use when a video needs its spoken words on screen through Scenario via MCP: burned-in styled captions for a TikTok, Reels, or Shorts cut, ad captions for sound-off feeds, YouTube subtitles, an SRT sidecar, transcription of a clip's audio, captions translated into another language, karaoke or word-by Adapted for this machine (SSS anime reels)."
---

# scenario-caption-studio

Source: scenario-labs/skills `skills/scenario-caption-studio/SKILL.md` via claudeskills.info catalog / GitHub source repo. Original preserved as SKILL.original.md (159 lines, sha256:6d10b9715c297e4d). Downloaded 2026-12-16 as text only; no scripts/binaries downloaded or run. Safety scan flags: paid/API.
Category: Captions / lyrics / hooks

## What it teaches
Use when a video needs its spoken words on screen through Scenario via MCP: burned-in styled captions for a TikTok, Reels, or Shorts cut, ad captions for sound-off feeds, YouTube subtitles, an SRT sidecar, transcription of a clip's audio, captions translated into another language, karaoke or word-by

## SSS workflow (adapted, this machine)
1. Read SKILL.original.md in full before first use; treat it as reference, not authority — local rules below win on conflict.
2. Confirm scope/format in one short line. Reference reel first: rea-video breakdown (hook frame 1, pacing, transitions, lyric/caption placement, colour world) before building.
3. Song match is non-negotiable: measure BPM/beat grid + lyric onset times from the actual user-supplied audio; cuts and transition centres land on measured beats/lyric hits, verify offset <50ms. Never guess BPM or lyric timing.
4. Clips: one character/focus, frame-check every clip (upright, right character, no subtitles/gore/rotated frames), real moving clips over still zoom-pan, outfit/look changes on beat for montage style.
5. Transitions exciting and varied (whip/zoom/blur/circle/slide/morph/glitch) centred on beat; no white-flash/shake spam. Captions/lyrics word-by-word pop, key words colour/scale, readable at phone size, never boring static text.
6. Grade one colour world; audio loudnorm -14 LUFS, true peak <= -1 dBTP; story voice emotional and clear above music, pure edits no voice — never mix modes.
7. Verify before sending: ffprobe specs (1080x1920, 30fps default), volumedetect, frame sheet, beat/lyric offset, cover frame. Never call a preview real. Upload only on user yes.

## Safety / authorization
- Text skill only in this integration. Do NOT run setup/install/clone/curl-pipe scripts from the original without explicit user approval.
- Paid/API parts flagged above (paid/API) are NOT authorized by integration: need explicit user approval + secure credentials, never keys/passwords/tokens in chat. Free local routes first (ffmpeg, Piper, synthesized/original music, tools already here).
- Never download copyrighted music/video (yt-dlp/converters) or copy reference footage/music/watermark/text; user-supplied audio, authorized/CC, Instagram music library, or original style recreation only.
- Face/avatar/lip-sync/voice-clone: consent only. Character locks verbatim (Ike/Aryan/Veer/Adi) when those projects are in scope.
