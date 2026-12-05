# Architect Workflow

Sketch types, signatures, and module boundaries before writing implementation code whenever a task crosses module boundaries, introduces stateful flows, or admits multiple valid shapes.

## Steps

1. **Trace every touched boundary.** Read the current callers, data flow, error contracts, and ownership invariants first (`Foundational Thinking`, `Boundary Discipline`, `Model the Domain` in `references/principles.md`).
2. **Sketch 2 to 3 distinct candidate shapes.** Do not pad with strawmen. Define concrete types, function signatures, state ownership, and module boundaries for each candidate.
3. **Score against a task-specific rubric (3 to 5 criteria).** Evaluate each candidate on:
   - Single owner per piece of mutable state
   - Illegal states made unrepresentable at the type/structure level
   - Minimal caller surface (callers know the least possible internal detail)
   - Failure/retry idempotency and boundary clarity
   - Diff size and reader load (`Laziness Protocol`, `Minimize Reader Load`)
4. **Pick a base and graft cleanly.** Select the base a future maintainer can extend without breaking invariants. Check losing candidates for any single insight worth folding in, and integrate grafts from first principles (`Redesign from First Principles`) so the final design holds one coherent mental model rather than stitched-together compromises.
5. **Verify before full rollout.** If an empirical unknown separates two shapes, run a quick throwaway check per `references/playbooks/prototype.md` before locking in the signature.
