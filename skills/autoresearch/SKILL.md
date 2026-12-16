---
name: autoresearch
description: "Autonomous iterative experimentation loop for any programming task. Guides the user through defining goals, measurable metrics, and scope constraints, then runs an autonomous loop of code changes, testing, measuring, and keeping/discarding results. Inspired by Karpathy''s autoresearch. USE FOR: auto — adapted for this machine/user (research)."
---

# autoresearch — adapted for this machine

Source: github/awesome-copilot `skills/autoresearch/SKILL.md` (raw SKILL.md text only, downloaded 2026-12-15; original preserved as `SKILL.original.md`). Category: Research. No code from the source was cloned or executed during integration.

## What it does
An autonomous experimentation loop for any programming task. You define the goal and how to measure it; the agent iterates autonomously -- modifying code, running experiments, measuring results, and keeping or discarding changes -- until interrupted.

## Adaptation for this user
- Iterative autonomous research loops with verification; cap rounds/time and report progress %.
- User context: anime reels/manga creator + first hackathon (Hack with Hyderabad 4); simple short English, confirm scope/format in one line before big work, give concrete progress (counts/%), deliver finished pieces early.
- Prefer this machine's connected connectors/tools (Gmail, Calendar, Drive, Sheets, GitHub, Instagram) over installing new CLIs; install/download only in Muse's environment, never ask user to download.

## Workflow (from original structure — full detail in SKILL.original.md)
- Autoresearch: Autonomous Iterative Experimentation
- Agent Behavior Rules
- Phase 1: Setup (Interactive)
- 1.1 Define the Goal
- 1.2 Define the Metric
- 1.3 Define the Scope
- 1.4 Define Constraints
- 1.5 Define the Experiment Budget (Optional)
- 1.6 Simplicity Criterion
- 1.7 Confirm Setup
- Phase 2: Branch & Baseline
- Phase 3: Experiment Loop
- Read `SKILL.original.md` in full before first real use; follow its steps, replacing tool names with this machine's equivalents where needed.
- Verify the actual output (file, render, test run, or read-back) before reporting done; never call a preview/plan the real result.

## Safety
- Text-only integration: do not run scripts/commands copied from the original without reviewing them first; no `curl | sh`, no unknown binaries.
- Paid/API parts need explicit user approval first; credentials only via Secure Vault/connectors, never keys/passwords in chat or code.
- External sends/posts/uploads/edits to shared accounts only on the user's explicit yes; respect ToS, robots.txt and rate limits; authorized downloads only, never copyrighted media.
- Destructive or irreversible actions (delete, force-push, migration, bulk edit): confirm first, prefer recoverable options.
