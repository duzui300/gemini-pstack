# Benchmark Checklist Workflow

Vet every performance, memory, bundle-size, or evaluation number before reporting or acting on it. Answer from actual run evidence, never code-reading intuition.

For a quick one-run ballpark explicitly requested by the user, still check Questions 4 and 7 and label it `single-run ballpark`. Never pick between architectural options from an unvetted single run.

## Pre-Run Setup

- Write the exact claim under test up front (for example, `JSON parser cuts p50 parse time by 25% on 50k records`).
- Read the benchmark script to verify what lies inside vs outside the timer.
- Check sandbox/host contention (`nproc`, `uptime`). In shared cloud VMs, always interleave runs (`A, B, A, B, ...`) so noisy-neighbor drift hits both sides equally, and note the environment.

## Seven Mandatory Questions

1. **Why not double? (Name the limiter.)** Profile in a separate un-reported run (`cProfile`, `py-spy`, `node --cpu-prof`, `strace -c`, memory counters) so profiler overhead does not skew timings. Identify the actual bottleneck (CPU hot loop, I/O wait, allocations, or the load generator itself).
2. **Was both sides' configuration tuned fairly?** Match production flags, warmup state, batching, indexes, and dataset sizes on both sides. Comparing tuned new code against untuned debug defaults measures settings, not architecture.
3. **Does the math obey Amdahl's Law and hardware limits?** Removing a step that took 10% of runtime yields at most ~11% total speedup. Speedups exceeding physical or share-of-time bounds usually indicate skipped work, caching, or a bug.
4. **Did it error or silently truncate?** Count non-zero exits, exceptions, dropped items, and assert output equivalence. Fast failures look like infinite speedups if unchecked.
5. **Does it reproduce across interleaved trials?** Run at least 5 interleaved A/B pairs. Report median and min-max range. If `|median(B) - median(A)|` sits inside the run-to-run spread, report `no measurable difference`.
6. **Does it matter end-to-end?** Express micro-benchmark wins as a percentage of the real user-facing operation.
7. **Did the work actually execute inside the timer?** Guard against un-awaited promises, un-consumed lazy generators, dead-code elimination, and warm memoization caches returning instant constants.

## Reporting Format

Lead with the verdict (`faster`, `slower`, `no measurable difference`, or `inconclusive`), followed by unit, trial count, median, range, and named limiter (for example: `p50 41 ms -> 33 ms, median of 7 interleaved runs, after range 32-35 ms, bound by single-core UTF-8 decoding`). Mark `inconclusive` whenever Questions 4 or 7 were not verified or the limiter is unknown.
