# Blast Radius Workflow

Find what a change could break beyond the visible diff before it ships, and prove the primary safety fact by running code rather than writing persuasive prose.

Listing `grep` callers is not the job; finding breakage that symbol search misses is the job.

## Five-Level Certainty Scale (Distinct from Skill Tiers L1-L4)

Push the core safety claim as far down this scale as practical in the current environment, and report it as **`Certainty Level <1-5>`** (never write `L1`-`L4` for this scale, because `Certainty Level 4` is executable proof whereas `SKILL.md` tier `L4` means static-only unverified):

1. **Certainty Level 1 (Unverified assertion)**: "should be safe", worthless on its own.
2. **Certainty Level 2 (Source line citation)**: exact `file:line` in the repo or pinned dependency source.
3. **Certainty Level 3 (Static path disproof)**: step-by-step call/state trace showing the failure state cannot reach the consumer.
4. **Certainty Level 4 (Executable slice proof)**: a script or test in `/tmp/pstack-verify/` calling the real function/module that fails loudly if the safety assumption is false (maps to `SKILL.md` tier `L2`).
5. **Certainty Level 5 (Live end-to-end verification)**: reproduced against the running app or connected local environment (maps to `SKILL.md` tier `L1`).

## Steps

1. **Read the full change.** Inspect added, modified, and deleted symbols, plus implicit behavioral shifts (ordering, timing, defaults, error shapes).
2. **Identify the one load-bearing safety fact.** Most subtle changes are safe (or unsafe) because of one concrete invariant (for example, "this cleanup only evicts entries whose refcount is already zero"). Focus effort on proving or refuting that single fact.
3. **Look where symbol search stops.** Check dependency versions, async/lifecycle ordering (teardown, retries, wakeups), serialized formats (JSON payloads, DB columns, config files, TSV/CSV schemas), cross-language consumers, and feature flags two to three hops downstream.
4. **Prove the safety fact (aim for Certainty Level 4 or 5).** Run a minimal verification script via `execute_bash` (or L1 local bridge) and capture exact output.
5. **Report cleanly** (applying `references/workflows/writing.md`):
   - **What changed** (including non-obvious behavior)
   - **The load-bearing safety fact**, `Certainty Level <1-5>`, and runnable proof; when runtime proof is blocked below Certainty Level 4, include the exact `SKILL.md` L4 disclosure `UNPROVEN AT RUNTIME (Static Trace Only: <blocker>)` and the local command to run
   - **Confirmed risks** (`file:line`, failure mechanism, likelihood, impact, and cheapest check)
   - **Cleared risks** (checked and ruled out with citation)
   - **Pre-merge gate** (exact test or script to run before merging)
