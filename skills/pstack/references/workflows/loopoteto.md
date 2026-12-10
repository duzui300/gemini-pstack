# Loopoteto Autonomous Implement-Verify-Review Loop

Single-command autonomous execution and adversarial review loop for `pstack loopoteto` (`/loopoteto`). Designed to prevent premature completion and skipped subagent reviews under lower single-turn thinking effort.

## Non-Negotiable Rules (No Escape Hatches)

- **No small-diff exemption**: Never skip cold-start subagent review because a change touches only 1 to 2 files, looks simple, or seems low risk. Even a single-file edit or standalone deliverable must go through Phase 3.
- **Principles-first todolist**: Create or update `artifacts/planner/task.md` with `- [ ] Read references/principles.md in full` as item 1 and check it off before framing or editing code.
- **Autonomous progression**: Run Phases 1 through 4 continuously without pausing between phases. Pause only for genuine external blockers or irreversible external writes requiring approval.
- **Green before review**: Never dispatch reviewers on untested or failing work. Pass deterministic checks first in Phase 2.
- **Strict Output Gate**: Never declare the task complete without the mandatory `Automated Review Receipt` (`自動審查憑證`) block at the end of the final response.

## Local Bridge Relay (`@Desktop Commander` + Cloud Subagents)

`<Automated subagent execution update>` callbacks carry no `@Desktop Commander` token, so custom MCP connectors unmount on subagent convergence turns. When `@Desktop Commander` is mounted and you use cloud `invoke_subagent` reviewers (saving local agent quota), prevent broken handoffs as follows:

1. **Create the relay schedule BEFORE dispatching subagents**: Never call `schedules:create_time_based` in parallel with or after `invoke_subagent` (confirmation cards drop active subagent wakeups). Before Phase 3 dispatch, create one short-interval periodic schedule via `schedules:create_time_based` (concise title `<= 5` words, no punctuation, e.g. `Loopoteto local relay`), record its exact `title` under `## Session Cleanup Gates` in `artifacts/planner/task.md`, and begin **line 1** of `query` verbatim with:

```text
@Desktop Commander @pstack

Check active subagents via conversations:list(only_return_subagents=true). If any subagent is still active, stop cleanly and wait for the next tick. Once all subagents complete, read artifacts/planner/task.md and subagent verdicts via conversations:read, apply any queued local fixes via Desktop Commander, re-run L1 verification, and either dispatch the next review round or call schedules:mark_completed on PASS or max_rounds.
```

2. **On unmounted subagent convergence (`<Automated subagent execution update>`)**:
   - Call `conversations:list(only_return_subagents=true)` first; if any sibling subagent is active, return the runtime wait token.
   - Once all reviewers finish, inspect every result via `conversations:read` and update `artifacts/planner/task.md` with the verdict and findings.
   - **If all reviewers returned `PASS` and no local edits or commits remain**: retire the relay schedule via `schedules:mark_completed` immediately and output the final response with the `Automated Review Receipt`.
   - **If any reviewer returned `ISSUES` (or local post-PASS actions remain)**: do **not** ask the user to type `@Desktop Commander continue`. Record `QUEUED_FOR_LOCAL_RELAY` and the exact findings in `artifacts/planner/task.md`, then let the mounted `@Desktop Commander @pstack` scheduled turn apply the fixes, re-run L1 tests, and either dispatch the next `invoke_subagent` round (reusing the same active periodic schedule) or retire it via `schedules:mark_completed` upon `PASS` or `round >= max_rounds`.

## State Machine (Phases 1 to 4)

### Phase 1: Lock Goal, Acceptance Criteria, and Budget

Update `artifacts/planner/task.md` before editing or drafting:

- **Goal**: One-sentence target outcome and scope.
- **Acceptance Criteria**: Concrete, executable checks (test command, reproduction script, schema/validator check, or verifiable rubric).
- **Loop Budget**: `max_rounds = 2` by default (unless the user specifies another limit) and `round = 0`.

### Phase 2: Implement and Pass Checks

1. Implement the requested change or produce the target deliverable (locally via `@Desktop Commander` when mounted, otherwise in the cloud sandbox).
2. Run deterministic checks (L1 local test/build via Desktop Commander `start_process`, or L2 sandbox tests/linters/validators).
3. Diagnose and fix any failure inside Phase 2 until all checks pass.
4. Record exact commands and observed pass/fail output.

### Phase 3: Mandatory Cold-Start Subagent Adversarial Review

1. If `@Desktop Commander` is mounted and no relay schedule is active yet, create the `@Desktop Commander @pstack` `schedules:create_time_based` relay first and wait for it to be active before dispatching subagents.
2. Increment `round` (`1` up to `max_rounds`).
3. Assemble a self-contained review packet containing:
   - Exact user goal and constraints.
   - Complete diff or full artifact content inline (required because subagents run in isolated sandboxes and cannot read parent `/working_dir` files or local Desktop Commander paths).
   - Locked acceptance criteria and Phase 2 verification output.
4. Dispatch **2 independent, read-only cold-start subagents** in parallel via `invoke_subagent` (use at least 1 only if the task is strictly single-facet):
   - **Reviewer A (Correctness and Edge Cases)**: Audit for logic errors, edge-case failures, regressions, unverified claims, and reproducible bugs.
   - **Reviewer B (Architecture, Bloat, and Integrity)**: Audit for unnecessary complexity, redundant implementation, leaky abstractions, missed requirements, or weak evidence.
5. Paste this contract verbatim into every reviewer prompt:

```text
[loopoteto Cold-Start Reviewer Contract]
1. Read-only: do not mutate external state, push commits, or save persistent files.
2. Adversarial and evidence-gated: report only substantive issues backed by concrete evidence (exact line/section reference, counterexample, or runnable check). Ignore minor style nits.
3. Required format: begin your reply with `VERDICT: PASS` or `VERDICT: ISSUES`.
4. If ISSUES, list numbered findings with: Severity, Location, Evidence, and Concrete Fix.
5. If PASS, briefly state which invariants and edge cases you verified.
```

6. **Wakeup safety**: Never call `ask_question` or trigger write-confirmation cards while subagents are active, or completion wakeups will drop.

### Phase 4: Auto-Wakeup Conditional Loop

1. On subagent wakeup, call `conversations:list(only_return_subagents=true)` first.
2. If any dispatched subagent for the current round is still active, emit no further tool calls and reply with only the runtime wait token until all reviewers complete.
3. Once all reviewers finish, inspect every result via `conversations:read` and update `artifacts/planner/task.md` with their verdicts.
4. Apply convergence:
   - **All reviewers returned `PASS`**: If no local writes/commits remain, call `schedules:mark_completed` on any active relay schedule, exit the loop, and proceed to the Output Gate. Otherwise flush the final local action on the mounted `@Desktop Commander @pstack` turn, then retire the schedule and exit.
   - **Any reviewer returned `ISSUES`**:
     1. If `@Desktop Commander` is currently mounted (cloud-only run or mounted scheduled relay turn), fix every valid finding directly (recording concise counter-evidence for false findings) and re-run Phase 2 checks until green. If `@Desktop Commander` unmounted on the subagent callback, queue the findings in `artifacts/planner/task.md` for the mounted `@Desktop Commander @pstack` relay schedule.
     2. Once Phase 2 checks are green after fixes:
        - If `round < max_rounds`: return to Phase 3 and dispatch fresh cold-start subagent(s) to re-verify the updated diff or artifact (keeping the existing relay schedule active if in Local Bridge Relay mode).
        - If `round >= max_rounds`: retire any active relay schedule via `schedules:mark_completed`, exit the loop, and proceed to the Output Gate, explicitly listing any unresolved items or trade-offs.

## Subagent Unavailable Fallback

Use this fallback **only** if `invoke_subagent` is genuinely unavailable in the current runtime:

- Run a structured inline audit covering both Reviewer A and Reviewer B lenses.
- Mark the subagent review status in the Output Gate receipt as `SKIPPED (<exact environment reason>)`.

## Mandatory Output Gate (Completion Receipt)

Every final response MUST include a concise receipt section (`Automated Review Receipt` or `自動審查憑證`, matching the user's language) with all three items:

1. **Sandbox / Local Verification**: Exact command(s) run and observed pass/fail results.
2. **Cold-Start Subagent Reviews**: Per-round reviewer role(s), `PASS` / `ISSUES` (or `SKIPPED` with reason), and concrete findings.
3. **Fixes and Re-verification**: Changes applied after each `ISSUES` round and post-fix verification results.
