# Feature Playbook

**You own the design. Plan, shape, verify, ship.**

## Steps

1. **Trace the affected subsystem.** Read the existing entry points, types, callers, and tests before proposing changes. Read `references/principles.md` (`Foundational Thinking`, `Model the Domain`, `Sequence Work into Verifiable Units`).
2. **Shape boundaries first.** Run `references/workflows/architect.md` whenever the feature crosses a function/module boundary or introduces new state. Choose explicit domain structures (state machine over scattered booleans, discriminated union/registry over cross-file branching) before writing implementation logic.
3. **Write the throughput checkpoint in `artifacts/planner/task.md`.** Keep all four items (mark inapplicable ones `- [x] <item> - n/a: <reason>` rather than deleting them):
   - **Blocking first steps**: shared types, schema parsing, or scaffolding that must land before parallel work.
   - **Independent workstreams**: disjoint files or tests that can be built or audited without contention.
   - **Shared mutable state**: split write targets first (`Separate Before Serializing Shared State`); serialize only true invariants.
   - **Smallest safe decomposition**: justify single-session vs subagent split.
4. **Implement in small verifiable slices.** When multiple valid designs compete on subtle trade-offs, evaluate 2 candidate shapes against explicit criteria per `references/workflows/architect.md` rather than locking in the first draft. Port shared-helper improvements to all internal callers in the same wave.
5. **Prove it works on the matching tier.** Verify per the 4-tier ladder in `SKILL.md` (L1 local bridge if connected, L2 sandbox slice minimum, L3 CI check). `INCONCLUSIVE` or wrong-layer checks do not count as a pass.
6. **Stress-test contested designs.** If the change has non-obvious concurrency, boundary, or blast-radius risk, run `references/workflows/interrogate.md` or `references/workflows/blast-radius.md` before opening the PR.
7. **Package and open the PR.** Order commits into self-proving units and run `references/playbooks/opening-a-pr.md`.

## Reply Contract

State what changed, the data shape chosen and why, the verification tier and actual command output, any rejected alternatives in a compact table, and open product decisions.
