# Opening a PR Playbook

Invoked at the end of implementation playbooks when delivering changes to GitHub via GitHub MCP.

## Pre-PR Diff Audit (Deslop & Comment Hygiene)

Inspect every changed line against the base branch before pushing:

1. **Cut AI code slop**: remove narrating comments that restate what code does, unrequested `any` casts, defensive `try/catch` or nil checks inside trusted internal paths, and deep nesting where early returns read cleaner. Match surrounding file conventions.
2. **Keep only load-bearing comments**: retain comments only when they document an external protocol quirk, non-obvious algorithmic invariant, benchmark justification, or genuine external constraint (`Why`, never `What`). Replace "do not remove" folklore comments with a type constraint or test whenever possible (`Encode Lessons in Structure`).
3. **Verify clean commit slicing**: create an isolated feature branch (`create_branch` off the target base) and push cohesive, verifiable commits (`create_or_update_file` or `push_files`) free of scratch files or unrelated edits.

## Title, Body, and Draft Policy

- **Title**: `type(scope): subject` naming the concrete module or symbol when applicable.
- **Body**: concise 1-minute briefing (**40 lines maximum**), applying `references/workflows/writing.md`, with these `##` sections in order (omit empty sections):
  - `## Why` (problem or goal)
  - `## What changed` (key structural/behavioral changes)
  - `## Scope` (boundaries and intentional non-goals)
  - `## Tradeoffs` (only rejected alternatives a reviewer would reasonably ask about)
  - `## Blast Radius` (downstream impact and the proven safety fact)
  - `## Verification` (exact verification tier L1-L4, commands run, and key results; put long logs in a comment or artifact, not the PR body)
- **Draft safety rule**:
  - **Default (`draft: true`)**: open cloud-authored PRs as Draft (`draft: true`) when runtime verification is L2-L4 partial or when automated PR review bots watch open non-draft PRs, converting to ready only after checks pass or the user confirms.
  - **Explicit ready override (`draft: false`)**: set `draft: false` immediately when the user explicitly requests a ready-for-review PR or asks to trigger an automated PR reviewer (such as Margo) on creation.
