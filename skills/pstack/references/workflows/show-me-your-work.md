# Show Me Your Work (Decision Trail) Workflow

Maintain a single append-only TSV decision trail during multi-phase, autonomous, or high-blast-radius runs so a reviewer can audit every fork, revert, and proof at a glance.

## File Location & Format

Keep the working log at `artifacts/planner/decisions.tsv` inside the session sandbox (do not expose raw `/working_dir/...` paths in prose; commit `.audit/<slug>.tsv` to a repo only when the user or PR explicitly wants the audit trail versioned).

Columns (`tab`-separated, single-line cells, header written once):

```text
ts	phase	decision	why	evidence	result
```

- **ts**: ISO-8601 UTC timestamp (`2026-12-05T06:30:00Z`).
- **phase**: current playbook phase or slice (`start` reserved strictly for the first row of a resumed session).
- **decision**: concrete choice or action taken in plain words.
- **why**: plain-spoken engineering reason (apply `references/workflows/writing.md`, no jargon tags).
- **evidence**: verifiable pointer (`commit <sha>`, `PR #<n>`, `path/to/file.py:42`, or test command), never a prose paragraph.
- **result**: concrete outcome (`tests 14/14 green`, `reverted: broke edge case`, `INCONCLUSIVE`, `open`).

## Safe Append Helper (Formula-Injection & Tab Safe)

Append rows via Python in `execute_bash` so stray tabs/newlines are stripped and leading spreadsheet-formula characters (`=`, `+`, `-`, `@`, even after leading whitespace) are neutralized:

```python
from datetime import datetime, timezone
from pathlib import Path

def log_decision(path: str, phase: str, decision: str, why: str, evidence: str, result: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    def clean(val: str) -> str:
        s = " ".join(val.replace("\t", " ").replace("\r", " ").replace("\n", " ").split())
        return f"'{s}" if s and s[0] in ("=", "+", "-", "@") else s
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = "\t".join([ts, clean(phase), clean(decision), clean(why), clean(evidence), clean(result)]) + "\n"
    header = "ts\tphase\tdecision\twhy\tevidence\tresult\n"
    need_header = not p.exists() or p.stat().st_size == 0
    with p.open("a", encoding="utf-8") as f:
        if need_header:
            f.write(header)
        f.write(row)
```

## Pre-Handoff Self-Audit

- **Append-only**: never rewrite or delete earlier rows. If a later check disproves an earlier decision, append a superseding row recording the correction.
- **End-of-run check**: before replying, verify every row's `evidence` pointer actually exists and matches tool outputs from this session, and append an **Attention** bullet list in your reply calling out any residual risks, L4 unverified paths, or close trade-off calls (`No flags` if every gate passed at L1-L3).
