---
name: secret-scanning
description: "Guide for configuring and managing GitHub secret scanning, push protection, custom patterns, and secret alert remediation. For pre-commit secret scanning in AI coding agents via the GitHub MCP Server, this skill references the Advanced Security plugin (`advanced-security@copilot-plugins`). Use this  — adapted for this machine/user (security)."
---

# secret-scanning — adapted for this machine

Source: github/awesome-copilot `skills/secret-scanning/SKILL.md` (raw SKILL.md text only, downloaded 2026-12-15; original preserved as `SKILL.original.md`). Category: Security. No code from the source was cloned or executed during integration.

## What it does
This skill provides procedural guidance for configuring GitHub secret scanning — detecting leaked credentials, preventing secret pushes, defining custom patterns, and managing alerts.

## Adaptation for this user
- Find leaked secrets in repos; never print secret values, rotate exposed keys, use secure vault.
- User context: anime reels/manga creator + first hackathon (Hack with Hyderabad 4); simple short English, confirm scope/format in one line before big work, give concrete progress (counts/%), deliver finished pieces early.
- Prefer this machine's connected connectors/tools (Gmail, Calendar, Drive, Sheets, GitHub, Instagram) over installing new CLIs; install/download only in Muse's environment, never ask user to download.

## Workflow (from original structure — full detail in SKILL.original.md)
- Secret Scanning
- When to Use This Skill
- How Secret Scanning Works
- Availability
- Core Workflow — Enable Secret Scanning
- Step 1: Enable Secret Protection
- Step 2: Enable Push Protection
- Step 3: Configure Exclusions (Optional)
- Step 4: Enable Additional Features (Optional)
- Core Workflow — Resolve Blocked Pushes
- Option A: Remove the Secret
- Remove the secret from the file
- Read `SKILL.original.md` in full before first real use; follow its steps, replacing tool names with this machine's equivalents where needed.
- Verify the actual output (file, render, test run, or read-back) before reporting done; never call a preview/plan the real result.

## Safety
- Text-only integration: do not run scripts/commands copied from the original without reviewing them first; no `curl | sh`, no unknown binaries.
- Paid/API parts need explicit user approval first; credentials only via Secure Vault/connectors, never keys/passwords in chat or code.
- External sends/posts/uploads/edits to shared accounts only on the user's explicit yes; respect ToS, robots.txt and rate limits; authorized downloads only, never copyrighted media.
- Destructive or irreversible actions (delete, force-push, migration, bulk edit): confirm first, prefer recoverable options.
