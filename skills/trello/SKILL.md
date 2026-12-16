---
name: trello
description: "Manage Trello boards, lists, and cards via the Trello REST API. — adapted for this machine/user (task management)."
---

# trello — adapted for this machine

Source: openclaw/openclaw `skills/trello/SKILL.md` (raw SKILL.md text only, downloaded 2026-12-15; original preserved as `SKILL.original.md`). Category: Task management. No code from the source was cloned or executed during integration.

## What it does
Manage Trello boards, lists, and cards directly from OpenClaw.

## Adaptation for this user
- Trello boards/lists/cards via API; token secure, confirm before moving/deleting cards.
- User context: anime reels/manga creator + first hackathon (Hack with Hyderabad 4); simple short English, confirm scope/format in one line before big work, give concrete progress (counts/%), deliver finished pieces early.
- Prefer this machine's connected connectors/tools (Gmail, Calendar, Drive, Sheets, GitHub, Instagram) over installing new CLIs; install/download only in Muse's environment, never ask user to download.

## Workflow (from original structure — full detail in SKILL.original.md)
- Trello Skill
- Setup
- Usage
- List boards
- List lists in a board
- List cards in a list
- Create a card
- Move a card to another list
- Add a comment to a card
- Archive a card
- Notes
- Examples
- Read `SKILL.original.md` in full before first real use; follow its steps, replacing tool names with this machine's equivalents where needed.
- Verify the actual output (file, render, test run, or read-back) before reporting done; never call a preview/plan the real result.

## Safety
- Text-only integration: do not run scripts/commands copied from the original without reviewing them first; no `curl | sh`, no unknown binaries.
- Paid/API parts need explicit user approval first; credentials only via Secure Vault/connectors, never keys/passwords in chat or code.
- External sends/posts/uploads/edits to shared accounts only on the user's explicit yes; respect ToS, robots.txt and rate limits; authorized downloads only, never copyrighted media.
- Destructive or irreversible actions (delete, force-push, migration, bulk edit): confirm first, prefer recoverable options.
