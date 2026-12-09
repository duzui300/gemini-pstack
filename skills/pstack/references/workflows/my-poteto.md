# My Poteto Full-Lifecycle Workflow

Mandatory 7-phase engineering pipeline for `pstack my-poteto` (`/my-poteto`). Shares all principles, tool contracts, and verification tiers with `pstack`.

## Runtime Rules

- **First todolist item is mandatory**: Create or update `artifacts/planner/task.md` before framing or editing any file, with `- [ ] Read references/principles.md in full` as item 1. Read `references/principles.md` completely and check it off (`- [x]`) before entering Phase 1.
- **Keep `pstack` generic**: Do not depend on private local tools or personal machine paths.
- **Use the highest feasible verification tier (`L1`-`L4`)** from `SKILL.md` and log evidence after every unit.

## 7-Phase Pipeline

### Phase 1: Frame and Investigate

1. Confirm `- [x] Read references/principles.md in full` is complete in `artifacts/planner/task.md`.
2. Perform a read-only audit of the target codebase or problem space.
3. State three concrete items before designing:
   - **Goal**: Target outcome in one sentence.
   - **Smallest high-leverage scope**: Exact files, contracts, and behaviors in scope.
   - **Falsifiable done predicate**: Objective pass/fail condition verified at runtime.
4. Load `references/workflows/architect.md` when crossing module boundaries and `references/playbooks/prototype.md` to settle empirical technical forks in the sandbox.

### Phase 2: Define Test and Verification Contract

1. Lock the verification tier (`L1` local bridge, `L2` cloud sandbox slice in `/tmp/pstack-verify/`, `L3` remote branch CI, or `L4` explicit static-only disclosure).
2. Establish baseline build, typecheck, and test commands before editing production logic.

### Phase 3: Write the Multi-Unit Plan and Audit Trail

1. Decompose the work into ordered, self-proving `Unit 1..N`.
2. Load `references/workflows/show-me-your-work.md`, expand `artifacts/planner/task.md` with every unit and review phase, and initialize `artifacts/planner/decisions.tsv`.
3. When the work spans 3 or more units, write `artifacts/planner/implementation_plan.md`.

### Phase 4: Implement Unit by Unit

1. Execute each unit sequentially in the main session (or connected L1 bridge).
2. After every unit, run the locked build and test checks, verify green output, update `artifacts/planner/task.md`, and append the unit's decision and proof to `artifacts/planner/decisions.tsv`.

### Phase 5: Mandatory Parallel Review Fan-Out

1. After all implementation units are green, dispatch read-only subagents in parallel using the `[pstack Worker Contract]` from `SKILL.md` (inline the exact diff/files or verified SHA so isolated sandboxes can audit everything):
   - **Comment Audit**: `references/workflows/no-comments.md`.
   - **3-Lens Adversarial Review**: 3 orthogonal lenses from `references/workflows/interrogate.md`.
   - **Downstream Impact** (when shared contracts change): `references/workflows/blast-radius.md`.
2. Wait on the subagent convergence barrier (`conversations:list(only_return_subagents=true)`) until all reviewers finish before reconciling.

### Phase 6: Deduplicate, Reproduce, and Remediate

1. Inspect all reviewer reports via `conversations:read` and deduplicate findings.
2. Reproduce every surviving defect against real code in the main session.
3. Run a dedicated **Remediation Unit** that:
   - Fixes every confirmed defect at its root cause.
   - Adds a regression test for each confirmed defect.
   - Strips flagged slop comments or workarounds.
   - Re-runs the full verification suite until green and logs results to `artifacts/planner/decisions.tsv`.

### Phase 7: Docs Update and Handoff

1. Sync affected documentation following `references/workflows/writing.md`.
2. Re-verify against the Phase 1 falsifiable done predicate.
3. When shipping to GitHub, follow `references/playbooks/opening-a-pr.md`.
4. Deliver a concise handoff citing only the 1 to 3 principles that changed concrete decisions, the verification tier and output, and any remaining Attention flags.
