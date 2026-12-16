---
name: videoagents
description: VideoAgents open-source AI filmmaking studio (119 agents, 17 departments) - novel/script to episodic video with human sign-off gates. Use when user asks about VideoAgents, multi-agent film crew, novel-to-episode pipeline.
---

# VideoAgents (integrated 2026-12-16)
- Source: https://github.com/AgenticsWorld/VideoAgents (from Instagram reel Dgpj47MgMaP, @tech_unfiltered0)
- Clone: ~/workspace/tools/VideoAgents (181MB, v1.0.49, commit e0536c1)
- Licence: GPL-3.0-only. Study/use locally; do not copy code into Megha Editor or other non-GPL projects. Derivatives distributed must be GPL.
- What: file-based multi-agent studio. Story/world/characters/screenplay/storyboard/directing/video/audio/edit/QA/publishing agents, up to 12 human approval gates. Project types: film&series, audio-to-video, digital human, mashup (local footage), motion graphics (code-rendered, 59 styles, no video model).
- Cost warning: README claims ~$3/minute finished video. Image/video/voice generation needs external providers (OpenRouter, Fal, ElevenLabs, Volcano, ComfyUI local, etc) + agent engine (Claude Code/Codex/Kimi/Pi/OpenCode/Antigravity/Agentics account). NEVER run generation or enter API keys without user approval + secure vault. Keys never in chat.
- Safety: run.sh defaults VIDEOAGENTS_PERMISSION_MODE=bypassPermissions (agents run commands without approval). Do NOT run ./run.sh / make run-auto blindly. Review first, prefer supervised mode.
- Run (only with user go-ahead): needs Python>=3.10 deps (fastapi, uvicorn, faster-whisper, playwright, scenedetect...) + Node>=22.12 for desktop. `make install` then server apps/web/server.py. Desktop app macOS/Windows only.
- Useful for Master: Ike Dragon / novel-to-episode structure, department roles, sign-off gates, motion-graphics code styles, mashup workflow ideas. Adapt workflow ideas into Megha Editor/agentic pipeline clean-room; GPL code stays separate.
