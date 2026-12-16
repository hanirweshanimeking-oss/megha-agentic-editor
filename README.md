<div align="center">

# 🎬 Megha — Agentic Video Editor

### The video editor built for AI agents, not just humans.

**Beat-sync reels in ~1 minute · 57.9M transition combos · A trained editing-taste model that scores its own edits · 397 agent skills · 316 one-click templates**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![ffmpeg](https://img.shields.io/badge/powered%20by-ffmpeg-green.svg)](https://ffmpeg.org/)
[![Agent Ready](https://img.shields.io/badge/AI%20Agent-Ready-purple.svg)](editor/AGENTS.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#contributing)

![Demo edit](docs/assets/demo.gif)

*An edit the creator model made by itself: clips + song in → recipe predicted → candidates rendered → taste model scored → best kept. No captions, transitions centred on the beat.*

</div>

---

## Why Megha?

Most editors wait for a human to drag clips. Megha is designed so an **AI agent can edit like a human editor would**:

1. **See** — `see_video.py` measures cuts, beat offset (ms), motion, colour, captions, action timeline.
2. **Decide** — the **creator model** predicts template, transition, beats-per-clip, hook and energy curve from your clips + song.
3. **Create** — parametric engine renders with **57,933,824 transition combinations** and **20,995,200 filter combinations**, generated on demand with ffmpeg.
4. **Judge** — the **taste model**, trained on real user ratings (approved / 50% / 1%), scores every candidate. The loop keeps the best and retrains on your rating.

> Technical correctness is not taste. Megha learns taste.

## ✨ Highlights

| | |
|---|---|
| 🎵 **Beat-sync engine** | Real beat tracking (librosa), cuts & transition centres locked to the measured beat, velocity ramps through action peaks |
| 🧠 **Editing AI model** | Taste + creator models, training code v1→v7, benchmarks, harsh self-rating loop (157 iterations in one night run) |
| 🎞️ **316 templates** | One-click presets, clean-room recreated styles — no proprietary template files |
| 📚 **397 agent skills** | `SKILL.md` library: anime editing, captions, voice, manga, reels, and more |
| ✂️ **Pro tools** | Auto-captions (Whisper), background removal, chroma key, masks, keyframes, reframe, silence cut |
| 📱 **Android app** | Megha Editor mobile source (WebView APK project) |
| 🤖 **Agent API** | JSON in/out CLI + `AGENTS.md` + project schema — any AI agent can drive it |

![App preview](docs/assets/app-preview.png)
![Edit frame sheet](docs/assets/edit-sheet.jpg)

## 🚀 Quick start

```bash
git clone https://github.com/hanirweshanimeking-oss/megha-agentic-editor.git
cd megha-agentic-editor/editor
python3 megha_editor.py            # visual timeline UI
python3 agent_cli.py --help        # agent CLI (JSON in/out)
python3 creator_model.py --help    # AI creator: clips+song -> recipe -> edit
python3 see_video.py VIDEO.mp4     # video understanding report
```

## 📦 What's inside

- **`editor/`** — Megha Editor: timeline UI, agent CLI, beat-sync, velocity ramps, masks, keyframes, chroma key, captions, one-click background removal, pro tools, video understanding, transitions/filters engine.
- **`model/`** — editing AI: taste + creator training code, benchmarks and reports. Binary weights are not in git — retrain with the included scripts.
- **`skills/`** — 397 agent skills, including `anime-edit-master` in full: 316 presets, taste rules, edit scripts.
- **`android-app/`** — mobile app source.

## 🎯 Rules baked in

- Pure edits: **no captions by default**, A1 action clips only, one character / one colour world.
- Transitions centred **exactly on the measured beat**.
- No copyrighted clips or music in this repo — bring your own media.
- No secrets in code — keys live in secure storage / environment.

## 🤝 Contributing

Good first issues are labelled [`good first issue`](../../issues?q=label%3A%22good+first+issue%22). Ideas that help most:

- New template presets (clean-room styles only)
- Taste-model features: action/pose sync, caption quality, story/voice head
- Editor UI polish and export speed

## ⭐ Star it if…

…you want AI agents that don't just generate video, but **edit with taste**. A star helps other agent builders find Megha.

## License

MIT — see [LICENSE](LICENSE). Built by Megha for Dragon Studios India (@dragon.studios.india).
