# Prototype Playbook

**You own the design decision, not production code. A prototype is a fast, disposable instrument.**

This is the one playbook where code polish is intentionally skipped: optimize for fast empirical truth across competing options (`Exhaust the Design Space` in `references/principles.md`). Production implementation follows `references/playbooks/feature.md` afterward.

## Steps

1. **Name the exact question the prototype settles.** State the layout, interaction feel, data representation, timing bottleneck, or API behavior fork being tested. If there is no open decision fork, skip prototyping and go straight to `references/playbooks/feature.md`.
2. **Build in an isolated scratch directory.** Work strictly under `/tmp/pstack-prototype/` (or build a self-contained HTML preview for visual UX comparison) completely separate from repository commits:
   - **Behavioral, algorithmic, or API forks**: write the smallest Python, Node, or shell script that exercises all candidate approaches against realistic inputs.
   - **Visual or interaction forks**: build 2 to 3 labeled variants behind a simple switcher in a single self-contained HTML artifact so the user can compare them side by side.
3. **Observe real outputs.** Run the script and record exact timings, edge-case outputs, or visual differences. Observation is the evidence here.
4. **Recommend and hand off.** Present the variants explored, measured observations, trade-off table, and a concrete recommendation. State clearly that prototype code is throwaway, then route the winning shape into `references/workflows/architect.md` and `references/playbooks/feature.md` when ready to build.
