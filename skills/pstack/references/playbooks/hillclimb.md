# Hillclimb Playbook

**You own the metric and the experiment's integrity. Supervise and review. Delegate the attempts.** Use this playbook for sustained, iterative improvement of one measurable metric against a checkable target. One-off slowness belongs in `references/playbooks/perf-issue.md`; this is the multi-iteration optimization loop.

Core discipline: one hypothesis, one measurement, keep or revert. Never stack untested changes, and never claim a win from static code inspection (`Prove It Works`).

Read `references/principles.md` (`Prove It Works`, `Build the Lever`, `Explain the Number`, `Guard the Context Window`, `Separate Before Serializing Shared State`, `Sequence Work into Verifiable Units`, `Laziness Protocol`), `references/gemini-tools.md` Sections 1, 2, and 3, `references/workflows/benchmark-checklist.md`, and `references/workflows/show-me-your-work.md` before starting.

## Step 1: Ground Workload, Metric, and Stop Predicate

1. Trace the target architecture, name the realistic workload dimensions that move the result (data size, history, state, concurrency), and select a reproducible case that exhibits the user's complaint. If no case reproduces it, fix the repro instead of hillclimbing.
2. Freeze one primary metric, the direction that counts as better, and a checkable **stop predicate** pairing a quantitative target with an iteration floor so a lucky early win cannot end the run prematurely (for example, `>= 50% faster than baseline and >= 10 iterations`). Use the user's numbers when given; otherwise state a concrete assumption or confirm them first.

## Step 2: Build, Vet, and Freeze the Measurement Harness

1. Build a repeatable measurement harness (`Build the Lever`) and store it under `artifacts/planner/` (or a dedicated repo benchmark path, never only under `/tmp/pstack-verify/` where a `pause-safely.md` `/tmp/pstack-*` cleanup could wipe it).
2. Prove sensitivity: run contrasting realistic workloads and confirm the target case reproduces the symptom while easier cases separate cleanly. If the harness cannot distinguish them, revise the workload or metric before freezing.
3. Audit the harness against `references/workflows/benchmark-checklist.md` before freezing it. Make the harness print error count, work-done count, and enough samples to clear run-to-run noise (median and spread across `>= 5` interleaved runs where feasible, never a single run).
4. Record the frozen baseline metric, harness command/hash, and a green run of the regression gate (all tests that must stay green) before any optimization attempt. Never alter the frozen harness mid-campaign without logging a superseding baseline row and re-measuring the baseline.

## Step 3: Initialize the Session Board and Decision Log

1. Track campaign steps on `artifacts/planner/task.md` and log every baseline and attempt in `artifacts/planner/decisions.tsv` via the safe append helper in `references/workflows/show-me-your-work.md`:
   - Record `phase="hillclimb-baseline"` once for the frozen workload, harness command/hash, baseline metric, regression gate, and stop predicate.
   - Record `phase="hillclimb"` for every iteration (one row per attempt, kept or reverted) with `id`, `hypothesis`, `change`, `before`, `after`, `delta`, `tests`, `verdict` (`kept` or `reverted`), and `note`.
2. Read `artifacts/planner/decisions.tsv` before proposing each new hypothesis so already-reverted ideas are not repeated. Keep `artifacts/planner/` outside the committed git tree.

## Step 4: Form Grounded Hypotheses

Ground every hypothesis in the Step 1 architecture model so it names a concrete mechanism (for example, "defer X off the boot path because it blocks first paint"), never a vague guess ("try memoizing something"). For performance metrics, order hypotheses using the 7 performance mantras in Step 2 of `references/playbooks/perf-issue.md` (cheapest first), borrowing only their ordering and not `perf-issue.md`'s stop-on-first-win rule.

## Step 5: Run the One-Hypothesis Loop

Repeat one hypothesis per iteration:

1. **Delegate independent attempts (`invoke_subagent`)**: when several independent hypotheses span non-overlapping slices, fan them out to parallel read-only `invoke_subagent` workers using the verbatim `SKILL.md` Worker Contract (`Guard the Context Window`, `Separate Before Serializing Shared State`). Because parent and child sessions do not share `/working_dir` or `/tmp` (and Gemini App has no local `git worktree`), instruct each worker to return its complete unified diff or exact patched code blocks directly in its reply without pushing or mutating external state. Enforce the `conversations:list(only_return_subagents=true)` convergence barrier (`references/gemini-tools.md` Section 3) before reading outputs or updating `decisions.tsv` / `task.md`. When `invoke_subagent` is unavailable or testing a single hypothesis, execute sequentially in the main session.
2. **Measure serially and enforce the accept bar**: apply **one** candidate hypothesis at a time inside an isolated `/tmp/pstack-verify/<attempt-id>/` staging tree (or L1 local bridge), run the frozen harness (`before` vs. `after`) and the full regression gate at the highest feasible `SKILL.md` tier (L1/L2). Accept **only** when the metric improves past run-to-run noise AND the regression gate stays 100% green; otherwise revert/discard the change in full (never keep a tweak that "might help" or sits inside noise).
3. **One commit per accepted win**: push each accepted win as a single focused commit on the feature branch (staging or pushing only the exact changed files via expanded GitHub MCP `push_files` or L1 git commit, never `git add -A` and never bundling multiple unmeasured changes). Log every attempt (`kept` or `reverted`) in `artifacts/planner/decisions.tsv` before starting the next iteration (`Sequence Work into Verifiable Units`).
4. **Unattended runs**: when running unattended across scheduled wakeups, borrow only the stateless wake/board-reconciliation mechanism from `references/playbooks/autonomous-run.md`, never its stop rule (keep this playbook's Step 1 stop predicate).

## Step 6: Push Past Plateaus Without Sacrificing Correctness

After several consecutive reverts or a plateau, pivot hypothesis category, combine complementary near-misses, re-read the real hot-path source, or test a deeper structural redesign before concluding the hill is climbed. Correctness and simplicity outrank the number: revert any win that breaks behavior, and keep a simplification that holds the metric within noise (`Laziness Protocol`).

## Step 7: Stop Cleanly and Open the PR

1. Stop when the frozen Step 1 stop predicate is met, or when remaining hypotheses are marginal relative to their cost and complexity. Never relax the stop predicate to declare victory, and surface genuine blockers instead of spinning.
2. Hand off to `references/playbooks/opening-a-pr.md` with the accepted commits stacked cleanly in the order they landed (`draft: true` by default unless the user asked for ready-for-review).

## Delivery & Reply Contract

Report: the metric and stop predicate, baseline-to-final numbers with percent delta and spread, total iterations (`kept` vs. `reverted`), a one-line summary (with commit SHA) for each accepted win, the verification tier reached, and the best untried idea to test next if pushed further. Apply `references/workflows/writing.md` and never expose raw `/working_dir/...` container paths.
