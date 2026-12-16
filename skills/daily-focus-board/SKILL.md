---
name: daily-focus-board
description: "Spin up a personal, motivating daily focus board that renders in a browser canvas and that the user drives by talking to their AI partner. Tasks track status (to-do → in progress → done) with timestamped progress notes and roll up into a today''s momentum feed; numeric-goal tasks (pages, pomodoros,  — adapted for this machine/user (productivity)."
---

# daily-focus-board — adapted for this machine

Source: github/awesome-copilot `skills/daily-focus-board/SKILL.md` (raw SKILL.md text only, downloaded 2026-12-15; original preserved as `SKILL.original.md`). Category: Productivity. No code from the source was cloned or executed during integration.

## What it does
A warm, visual "let's go" board for a person's day — rendered from a self-contained HTML template, opened in a browser (ideally a side-panel **canvas** in the GitHub Copilot app), and kept current *by conversation*: the human tells you what they finished, you update the board.

## Adaptation for this user
- Daily focus/priorities board; simple, few items, tie to reels + hackathon prep.
- User context: anime reels/manga creator + first hackathon (Hack with Hyderabad 4); simple short English, confirm scope/format in one line before big work, give concrete progress (counts/%), deliver finished pieces early.
- Prefer this machine's connected connectors/tools (Gmail, Calendar, Drive, Sheets, GitHub, Instagram) over installing new CLIs; install/download only in Muse's environment, never ask user to download.

## Workflow (from original structure — full detail in SKILL.original.md)
- Daily Focus Board
- When to use it
- How to build it (3 steps)
- How to drive it (the partnership part)
- Executive-function-friendly behavior (how to show up)
- Honest limits (say these if relevant)
- References
- Read `SKILL.original.md` in full before first real use; follow its steps, replacing tool names with this machine's equivalents where needed.
- Verify the actual output (file, render, test run, or read-back) before reporting done; never call a preview/plan the real result.

## Safety
- Text-only integration: do not run scripts/commands copied from the original without reviewing them first; no `curl | sh`, no unknown binaries.
- Paid/API parts need explicit user approval first; credentials only via Secure Vault/connectors, never keys/passwords in chat or code.
- External sends/posts/uploads/edits to shared accounts only on the user's explicit yes; respect ToS, robots.txt and rate limits; authorized downloads only, never copyrighted media.
- Destructive or irreversible actions (delete, force-push, migration, bulk edit): confirm first, prefer recoverable options.
