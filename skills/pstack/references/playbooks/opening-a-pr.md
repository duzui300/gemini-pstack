# Opening a PR Playbook

Invoked at the end of implementation playbooks when delivering changes to GitHub via GitHub MCP. See `references/gemini-tools.md` for GitHub MCP and schedule runtime limits.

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
2. **Idempotent per-session check & board registration (`Make Operations Idempotent`)**: resolve the current session ID internally from the sandbox workspace basename (`/working_dir/<conversation_id>`, never exposed to the user) or from `conversations:list` (without `only_return_subagents=true`, filtering `channels=["GEMINI_APP"]` and `statuses=["CONVERSATION_STATUS_ACTIVE"]`, only when a single entry is returned). Call `schedules:list` and inspect only schedules where `channel_identifier.channel_conversation_id` equals that current session ID; **if the current session ID cannot be confirmed, do not call `schedules:update_email_based` or `schedules:mark_completed`**. Whenever attaching or extending a watcher, record every tracked `<owner>/<repo>#<number>` in `artifacts/planner/task.md` (`## Active PRs & Async Units`) and write the exact schedule `title` plus the explicit non-empty target list under `## Session Cleanup Gates` per `references/workflows/show-me-your-work.md`. Check `on_trigger_prompt` (which stores `query`) and `trigger_description` (which reflects `email_query_filter`): if this session's watcher already covers `<owner>/<repo>` `PR #<number>`, do nothing. Outside automated scheduled wakeup turns (where `schedules:create_*` and `schedules:update_*` are blocked), if this session already owns an active GitHub PR email watcher (for a stacked PR or user-specified PR set), extend that single schedule via `schedules:update_email_based`, updating both `email_query_filter` (adding the new `OR`-grouped `subject:(...)` clause unless a repo-wide `subject:"<owner>/<repo>"` filter already covers it) and `query` (listing every tracked `<owner>/<repo>` `PR #<number>` alongside the `artifacts/planner/task.md` board reconciliation instruction) rather than creating duplicate watchers. Never shrink filters on partial merges; `[x]` items on `artifacts/planner/task.md` skip cleanly.
3. **Recall-first, collision-free `email_query_filter`**: GitHub PR notification subjects use the format `Re: [<owner>/<repo>] <title> (PR #<number>)` (distinct from Issue emails `(#<number>)`). Match the literal `"PR #<number>"` token pair rather than `"(#<number>)"` (Gmail strips `(` `)` `#` punctuation, so `"(#2)"` collapses to bare `"2"` and collides with unrelated titles), and **prefer broader recall over fragile negative filters** (avoid negative body-exclusion clauses that risk dropping real review or collaborator notifications; extra wakeups are harmlessly deduplicated via `artifacts/planner/task.md` and live `head.sha`):
   - Single PR: `from:notifications@github.com -cc:push@noreply.github.com subject:("<owner>/<repo>" "PR #<number>")`
   - Single PR with CI failures: `from:notifications@github.com -cc:push@noreply.github.com subject:("<owner>/<repo>" ("PR #<number>" OR "Run failed"))` (native GitHub Actions failure emails omit `"PR #<number>"`, so include `"Run failed"` or use repo-wide `subject:"<owner>/<repo>"` when driving CI fixes)
   - Multi-PR in one session: `from:notifications@github.com -cc:push@noreply.github.com (subject:("<owner1>/<repo1>" "PR #<N1>") OR subject:("<owner2>/<repo2>" "PR #<N2>"))` (or `from:notifications@github.com -cc:push@noreply.github.com subject:"<owner>/<repo>"` when driving a sequential PR queue in one repository)
   - **Operator rules**: never match slash-delimited URL strings (`"github.com/<owner>/<repo>/pull/<number>"` fails Gmail `/` tokenization), and never place `label:`, `category:`, `deliveredto:`, or date operators (`after:`, `before:`, `newer:`, `older:`, `newer_than:`, `older_than:`) inside `email_query_filter` (use `condition` if semantic gating is needed).
4. **Wakeup `query` contract**: write `query` in first-person user voice without raw internal tool names or trigger-event phrasing ("When the email arrives..."). Start `query` with `@GitHub MCP Server` (and `@pstack` when installed), list every tracked `<owner>/<repo>` `PR #<number>` (plus the `artifacts/planner/task.md` board), and direct the awakened turn to reconcile `artifacts/planner/task.md` via `references/playbooks/babysit.md` and `references/workflows/show-me-your-work.md`, never send or reply via email, and retire this session's watcher via `schedules:mark_completed` only once all tracked targets pass the four fail-closed retirement preconditions.
