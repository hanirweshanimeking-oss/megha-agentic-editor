---
name: meeting-minutes
description: "Generate concise, actionable meeting minutes for internal meetings. Includes metadata, attendees, agenda, decisions, action items (owner + due date), and follow-up steps. — adapted for this machine/user (productivity)."
---

# meeting-minutes — adapted for this machine

Source: github/awesome-copilot `skills/meeting-minutes/SKILL.md` (raw SKILL.md text only, downloaded 2026-12-15; original preserved as `SKILL.original.md`). Category: Productivity. No code from the source was cloned or executed during integration.

## What it does
This Skill produces high-quality, consistent meeting minutes for internal meetings that are 60 minutes or shorter. Output is designed to be clear, actionable, and easy to convert into task trackers (e.g., GitHub Issues, Jira). The generated minutes prioritize decisions and action items so teams can move quickly from discussion to execution.

## Adaptation for this user
- Meeting notes to decisions/action items with owners/dates; don't invent attendees or decisions.
- User context: anime reels/manga creator + first hackathon (Hack with Hyderabad 4); simple short English, confirm scope/format in one line before big work, give concrete progress (counts/%), deliver finished pieces early.
- Prefer this machine's connected connectors/tools (Gmail, Calendar, Drive, Sheets, GitHub, Instagram) over installing new CLIs; install/download only in Muse's environment, never ask user to download.

## Workflow (from original structure — full detail in SKILL.original.md)
- Meeting Minutes Skill — Short Internal Meetings
- Purpose / Overview
- When to Use
- Operational Workflow
- Phase 1: Intake (before drafting)
- Phase 2: Capture (during / immediately after meeting)
- Phase 3: Drafting
- Phase 4: Review & Publish
- Discovery (required clarifying questions)
- Strict Minutes Schema (Output Structure)
- 1. Metadata
- 2. Attendance
- Read `SKILL.original.md` in full before first real use; follow its steps, replacing tool names with this machine's equivalents where needed.
- Verify the actual output (file, render, test run, or read-back) before reporting done; never call a preview/plan the real result.

## Safety
- Text-only integration: do not run scripts/commands copied from the original without reviewing them first; no `curl | sh`, no unknown binaries.
- Paid/API parts need explicit user approval first; credentials only via Secure Vault/connectors, never keys/passwords in chat or code.
- External sends/posts/uploads/edits to shared accounts only on the user's explicit yes; respect ToS, robots.txt and rate limits; authorized downloads only, never copyrighted media.
- Destructive or irreversible actions (delete, force-push, migration, bulk edit): confirm first, prefer recoverable options.
