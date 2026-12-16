---
name: automate-this
description: "Analyze a screen recording of a manual process and produce targeted, working automation scripts. Extracts frames and audio narration from video files, reconstructs the step-by-step workflow, and proposes automation at multiple complexity levels using tools already installed on the user machine. — adapted for this machine/user (automation/workflow)."
---

# automate-this — adapted for this machine

Source: github/awesome-copilot `skills/automate-this/SKILL.md` (raw SKILL.md text only, downloaded 2026-12-15; original preserved as `SKILL.original.md`). Category: Automation/workflow. No code from the source was cloned or executed during integration.

## What it does
Analyze a screen recording of a manual process and build working automation for it.

## Adaptation for this user
- Turn a repeated manual task into a safe automation; start with one item, verify, then batch.
- User context: anime reels/manga creator + first hackathon (Hack with Hyderabad 4); simple short English, confirm scope/format in one line before big work, give concrete progress (counts/%), deliver finished pieces early.
- Prefer this machine's connected connectors/tools (Gmail, Calendar, Drive, Sheets, GitHub, Instagram) over installing new CLIs; install/download only in Muse's environment, never ask user to download.

## Workflow (from original structure — full detail in SKILL.original.md)
- Automate This
- Prerequisites Check
- Phase 1: Extract Content from the Recording
- Frame Extraction
- Audio Extraction and Transcription
- Use whichever whisper binary is available
- Phase 2: Reconstruct the Process
- Phase 3: Environment Fingerprint
- Phase 4: Propose Automation
- Tier Structure
- Proposal Format
- Tier [N]: [Name]
- Read `SKILL.original.md` in full before first real use; follow its steps, replacing tool names with this machine's equivalents where needed.
- Verify the actual output (file, render, test run, or read-back) before reporting done; never call a preview/plan the real result.

## Safety
- Text-only integration: do not run scripts/commands copied from the original without reviewing them first; no `curl | sh`, no unknown binaries.
- Paid/API parts need explicit user approval first; credentials only via Secure Vault/connectors, never keys/passwords in chat or code.
- External sends/posts/uploads/edits to shared accounts only on the user's explicit yes; respect ToS, robots.txt and rate limits; authorized downloads only, never copyrighted media.
- Destructive or irreversible actions (delete, force-push, migration, bulk edit): confirm first, prefer recoverable options.
