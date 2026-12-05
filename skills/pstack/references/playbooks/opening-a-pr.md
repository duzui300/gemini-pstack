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

## Session-Scoped PR Follow-Up Watcher

Each conversation tracks **only the PR(s) it submitted itself**, unless the user explicitly assigns additional PRs to that conversation. Never create a global catch-all `from:notifications@github.com` email schedule.

1. **When to attach**: attach a session-bound email watcher right after creating a non-draft PR (`draft: false`) or right after converting this session's Draft PR to ready-for-review. Do not attach while `draft: true`. If `schedules:create_email_based` is unavailable in the session or the user opts out of background follow-up, skip cleanly without failing PR delivery and note that automatic wakeup was not registered.
2. **Idempotent per-session check (`Make Operations Idempotent`)**: call `schedules:list` first and inspect only schedules owned by the current conversation (`channel_identifier.channel_conversation_id` matching the current session ID; never edit or retire another conversation's schedule). If this session already watches `<owner>/<repo>` `PR #<number>`, do nothing. If this session already owns an active GitHub PR email watcher (for a stacked PR or user-specified PR set), extend that single schedule via `schedules:update_email_based`, updating both `email_query_filter` (with `OR`-grouped `subject:(...)` clauses) and `query` (listing the updated set of tracked PRs) rather than creating duplicate watchers.
3. **Collision-free, anti-burst `email_query_filter`**:
   - Single PR: `from:notifications@github.com -cc:push@noreply.github.com subject:("<owner>/<repo>" "PR #<number>")`
   - Multi-PR in one session: `from:notifications@github.com -cc:push@noreply.github.com (subject:("<owner1>/<repo1>" "PR #<N1>") OR subject:("<owner2>/<repo2>" "PR #<N2>"))`
   - **Review-bot burst suppression**: when an automated review bot posts `COMMENTED` reviews sending one summary email (inlining all new review comments) plus separate per-thread resolution emails, append `(-"<bot-login> commented on this pull request" OR "<summary-marker>")` (for example, `(-"margorita114514 commented on this pull request" OR "Reviewer: Margo")`). Anchoring on `"<bot-login> commented on this pull request"` suppresses only the bot's own secondary thread replies without dropping collaborator comments that `@`-mention `<bot-login>`.
   - **Operator rules**: never match slash-delimited URL strings (`"github.com/<owner>/<repo>/pull/<number>"` fails Gmail `/` tokenization), and never place `label:`, `category:`, `deliveredto:`, or date operators (`after:`, `before:`, `newer:`, `older:`, `newer_than:`, `older_than:`) inside `email_query_filter` (use `condition` if semantic gating is needed).
4. **Wakeup `query` contract**: write `query` in first-person user voice without raw internal tool names or trigger-event phrasing ("When the email arrives..."). Start `query` with `@GitHub MCP Server` (and `@pstack` when installed) so the awakened turn loads GitHub MCP tools, verifies live PR state via `references/playbooks/babysit.md`, never sends or replies via email, and retires this session's watcher once all tracked PRs merge or close.
