# Interrogate (Adversarial Review) Workflow

Adversarial stress test of a code diff, PR, or architectural design. **Report verified findings only; do not apply fixes during an interrogation.**

Because Gemini App subagents share the platform's model pool rather than cross-vendor model families, replace multi-vendor diversity with **three orthogonal attack-surface lenses** (either fanned out across 3 read-only `invoke_subagent` workers using the `SKILL.md` Worker Contract, or executed as 3 isolated passes when `invoke_subagent` is unavailable).

## Step 1: Frame the Intent Contract

Restate the intended behavior contract in plain words from the user's request, commit messages, and PR description. Define the exact target scope (branch diff against base, or specified files/design doc). Ask via `ask_question` only if the intended behavior itself is genuinely contradictory.

## Step 2: Attack Across Three Orthogonal Lenses

Probe the target independently through each lens:

1. **Lens A - State, Lifecycle & Concurrency**: re-entrancy, out-of-order async completion, dropped notifications, partial-crash leftovers, non-idempotent retries, and shared mutable state contention.
2. **Lens B - Boundary, Input & Type Contracts**: malformed/empty/extreme inputs, Unicode/whitespace/injection edge cases, lying type casts, silent error swallowing, and violated preconditions.
3. **Lens C - Call-Graph, Compatibility & Resource Drift**: unmigrated callers, serialization/config drift, broken CLI/API flags, path resolution traps, O(N^2) or idle-loop regressions, and documentation-vs-code mismatches.

Every candidate finding must attempt an executable disproof in `/tmp/pstack-verify/` (a failing test, minimal repro script, or command output demonstrating wrong behavior against the real code or spec).

## Step 3: Verification Gate (Ruthless Filtering)

Rerun and audit every candidate finding before reporting:

- **Keep** a finding only when runnable output (or an undeniable step-by-step static trace when runtime execution is physically blocked at L4) proves the behavior breaks the Step 1 intent contract.
- **Drop** pure style preferences, naming nitpicks, hypothetical future hazards requiring unscheduled changes, and unverified hunches. Merge duplicate findings that share one root cause.

## Output Format

- **Intent Contract**: concise restatement of expected behavior (noting single-platform 3-lens review rather than multi-vendor models).
- **Verified Findings**: for each surviving finding, state severity, `file:line`, exact reproduction command, observed output vs expected output, and how it breaks the intent. Output `No verified findings` when zero survive.
- **Dropped Count**: brief count of discarded candidates and why they were filtered out.
