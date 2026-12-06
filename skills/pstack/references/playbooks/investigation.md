# Investigation Playbook

**You own the answer. Trace, verify, write.**

Investigation requests are read-only. They produce a grounded architectural explanation, root-cause diagnosis, or decision recommendation with citations, not an unrequested code change.

## Steps

1. **Trace the target code and history.** Inspect the live implementation via GitHub MCP or sandbox files. When the question asks *why* something is shaped a certain way (design rationale, regressions, historical thresholds), also inspect the introducing commits and PR discussions (via the expanded GitHub MCP `list_commits`, `get_commit`, and `pull_request_read` operations per `references/gemini-tools.md` Section 1): cite what authors explicitly wrote, label your own inferences as `[inferred]`, and state what the historical record leaves unanswered.
2. **Record throughput checkpoint.** In `artifacts/planner/task.md` (if multi-step), note: `throughput checkpoint: n/a, read-only investigation`.
3. **Synthesize the output.**
   - For system walkthroughs ("how does X work", ownership, layering): structure as `Overview`, `Key Concepts`, `How It Works`, `Where Things Live` (with exact `file:line` links), and `Gotchas` so an engineer new to the module can work in it confidently.
   - For decisions between alternatives: present a compact trade-off table (`<= 5` columns), run a quick sandbox check if an empirical fact is disputed, and state a clear recommendation.
4. **Apply `references/workflows/writing.md`.** Cut filler and vague claims; attach evidence labels (`measured`, `verified at file:line`, or `inferred`).

## Guardrails

- Do not open PRs or mutate files during an investigation.
- Push back directly if the user's premise contradicts the actual codebase (`Attack the Premise` in `references/principles.md`).
- If the findings call for a code change next, summarize the recommended minimal change and transition to `references/playbooks/bug-fix.md` or `references/playbooks/feature.md` on confirmation.
