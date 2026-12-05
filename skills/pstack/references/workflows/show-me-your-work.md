# Session Board & Decision Trail Workflow

Keep two complementary artifacts under `artifacts/planner/` inside the session workspace (never expose raw `/working_dir/...` container paths in user-facing replies):

- **Session Board (`artifacts/planner/task.md`)**: mutable checklist of active steps, in-flight PRs/subagents, and cleanup gates across turns, wakeups, and context compactions.
- **Decision Trail (`artifacts/planner/decisions.tsv`)**: append-only TSV audit log of key design forks, reverts, and verification evidence on multi-phase or high-blast-radius runs.

## Part 1: Persistent Session Board (`artifacts/planner/task.md`)

`/working_dir/<conversation_id>/artifacts/planner/task.md` persists across user turns, `invoke_subagent` completion wakeups, `schedules:*` automated wakeups, and context compactions. Because `view_file`, `write_to_file`, and `schedules:mark_completed` remain available in every turn (whereas `schedules:create_*` and `schedules:update_*` are blocked by the runtime inside `<Automated scheduled action execution>` turns), keep mutable work state on the board and treat `schedules:*` strictly as stateless wake bells.

### Board Layout

Use `- [ ]` (pending), `- [/]` (in progress), `- [x]` (completed), and `- [x] <item> - n/a: <reason>` (explicitly inapplicable, never silently deleted):

```markdown
# Session Task & PR Board

## Active Steps
- [x] Blocking first steps - n/a: single-module change
- [/] Step 2: verify slice in /tmp/pstack-verify/

## Active PRs & Async Units
- [/] owner/repo#12 (`feat/x` -> `main`, head `a1b2c3d`): awaiting review / CI

## Session Cleanup Gates
- [ ] Retire session schedule `Track owner/repo board` via `schedules:mark_completed` once all Active PRs above are `[x]`
```

### Universal Turn & Wakeup Loop (`Make Operations Idempotent`)

Run this loop regardless of what started the turn (a user prompt, `<Automated subagent execution update>`, `<Automated scheduled action execution>`, or post-compaction resume):

1. **Read board first**: on any resumed, woken, or multi-step turn, call `view_file` on `artifacts/planner/task.md` (if it exists; treat a missing file on a brand-new turn as an empty board) before acting so truncated context or out-of-order wakeups never repeat `[x]` work or drop `[/]` items.
2. **Reconcile against live primary sources**: verify every `[/]` item against live external state (GitHub PR status/reviews via GitHub MCP, subagent status via `conversations:list(only_return_subagents=true)`, or sandbox test output per `SKILL.md` verification tiers). Advance each `[/]` item independently so one blocked or conflicting item never aborts sibling ready items.
3. **Write updated board before ending the turn**: create or refresh `artifacts/planner/task.md` via `write_to_file(Overwrite=true)` whenever 3+ steps, active subagents, open session PRs, or active session schedules exist, recording the exact `title` of any session schedule under `## Session Cleanup Gates`.
4. **Stateless wakeup retirement (scheduled-turn safe)**: never call `schedules:create_*` or `schedules:update_*` inside `<Automated scheduled action execution>` turns (register or widen schedules only in user turns, keeping scheduled `query` prompts generic: "read `artifacts/planner/task.md` and reconcile unfinished items"). Once every item tracked for a session schedule is `[x]`:
   - Confirm the current session ID internally from `/working_dir/<conversation_id>` (falling back to `conversations:list` without `only_return_subagents=true` **only** when a single `CONVERSATION_STATUS_ACTIVE` conversation is returned; if unconfirmable or `2+` active conversations exist, **fail closed and do not mutate any schedule**).
   - Call `schedules:list` and match **both** `channel_identifier.channel_conversation_id == <current_session_id>` **and** the exact schedule `title` / target scope recorded under `## Session Cleanup Gates` (so unrelated schedules in the same conversation are never retired; fail closed if zero or multiple schedules match), then call `schedules:mark_completed`.

## Part 2: Decision Trail (`artifacts/planner/decisions.tsv`)

Commit `.audit/<slug>.tsv` to a repository only when the user or PR explicitly wants the audit trail versioned. Columns (`tab`-separated, single-line cells, header written once):

```text
ts	phase	decision	why	evidence	result
```

- **ts**: ISO-8601 UTC timestamp (`2026-12-05T06:30:00Z`).
- **phase**: current playbook phase or slice (`start` reserved strictly for the first row of a resumed session).
- **decision**: concrete choice or action taken in plain words.
- **why**: plain-spoken engineering reason (apply `references/workflows/writing.md`, no jargon tags).
- **evidence**: verifiable pointer (`commit <sha>`, `PR #<n>`, `path/to/file.py:42`, or test command), never a prose paragraph.
- **result**: concrete outcome (`tests 14/14 green`, `reverted: broke edge case`, `INCONCLUSIVE`, `open`).

### Safe Append Helper (Formula-Injection, Tab & Concurrency Safe)

Append rows via Python in `execute_bash` under an exclusive file lock so concurrent writers never duplicate the header, stray tabs/newlines are stripped, and spreadsheet-formula prefixes (`=`, `+`, `-`, `@`, even when wrapped in leading double quotes or whitespace) are neutralized:

```python
import fcntl
import os
from datetime import datetime, timezone
from pathlib import Path

def log_decision(path: str, phase: str, decision: str, why: str, evidence: str, result: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    def clean(val: str) -> str:
        s = " ".join(val.replace("\t", " ").replace("\r", " ").replace("\n", " ").split())
        unquoted = s.lstrip('"').lstrip()
        if unquoted and unquoted[0] in ("=", "+", "-", "@"):
            return f"'{s}"
        return s
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = "\t".join([ts, clean(phase), clean(decision), clean(why), clean(evidence), clean(result)]) + "\n"
    header = "ts\tphase\tdecision\twhy\tevidence\tresult\n"
    with p.open("a+", encoding="utf-8") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            f.seek(0, os.SEEK_END)
            payload = (header + row) if f.tell() == 0 else row
            f.write(payload)
            f.flush()
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
```

## Pre-Handoff Self-Audit

- **Append-only TSV, reconciled board**: never rewrite or delete earlier `decisions.tsv` rows (append a superseding row if a later check disproves an earlier decision), and ensure `artifacts/planner/task.md` reflects the exact end-of-turn state.
- **End-of-run check**: before replying, verify every row's `evidence` pointer actually exists and matches tool outputs from this session, and append an **Attention** bullet list in your reply calling out any residual risks, L4 unverified paths, or close trade-off calls (`No flags` if every gate passed at L1-L3).
