# Performance Issue Playbook

**Measure first, explain the limiter, verify the delta.**

Never guess a bottleneck from reading source alone. Read `references/principles.md` (`Explain the Number`, `Sequence Work into Verifiable Units`, `Prove It Works`) and load `references/workflows/benchmark-checklist.md`.

## Steps

1. **Capture and vet a baseline.** Measure the pre-change baseline (via L1 local bridge or L2 isolated sandbox benchmark in `/tmp/pstack-verify/`) and audit the harness against `references/workflows/benchmark-checklist.md` before trusting it.
2. **Trace hotspots and evaluate the 7 performance mantras in order (cheapest first):**
   1. **Don't do it.** Stop work whose output nothing consumes (for example, idle polling or off-screen redraws).
   2. **Do it, but don't do it again.** Memoize, cache, or hoist invariant work out of loops.
   3. **Do it less.** Coalesce, debounce, batch, or throttle frequency.
   4. **Do it later.** Defer initialization or lazy-load cold paths.
   5. **Do it when they're not looking.** Precompute or move off the critical interactive path.
   6. **Do it concurrently.** Parallelize independent I/O or CPU slices.
   7. **Do it cheaper.** Optimize algorithms, allocations, or data layout last.
   Stop at the earliest mantra that meets the target threshold.
3. **Implement and verify one change at a time.** If the change crosses module boundaries, run `references/workflows/architect.md` first. Re-run the exact benchmark harness (`>= 5` interleaved A/B runs where feasible), recording median, range, error count, and new limiter. Revert any attempt whose delta sits inside run-to-run noise.
4. **Package evidence.** Cite baseline, post-fix median, spread, and limiter in the reply and PR (`references/playbooks/opening-a-pr.md`). For multi-round metric optimization campaigns, track iterations with `references/workflows/figure-it-out.md` and `references/workflows/show-me-your-work.md`.
