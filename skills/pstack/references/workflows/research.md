# Deep Research Workflow (`pstack research` / `/research`)

Structured multi-track scientific and technical literature research workflow. Combines serial terminology alignment, dynamic multi-track orthogonal subagent fan-out, optional gap-fill verification, and a 4-file evidence-graded research suite (`00_README.md`, `01_<topic>_report.md`, `02_literature_evidence_matrix.md`, `03_experiment_protocol_and_probes.md`).

## Non-Negotiable Rules (No Escape Hatches)

- **Align terms before fanning out**: Never dispatch parallel subagents on vague or colloquial keywords. Complete Phase 0 serial framing first so every track searches with precise domain terminology and mutually exclusive boundaries.
- **No solo-search shortcut**: Never collapse Phase 1 into a single-thread search when `invoke_subagent` is available. Dispatch all planned `A1..An` tracks plus `B` (Red Team) and `C` (Engineering/Open-Source) in parallel.
- **Evidence cards only from subagents**: Subagents return structured, citation-backed evidence cards, never full prose reports. The main session resolves conflicts and writes the final research suite in one consistent voice.
- **Strict evidence grading**: Tag every substantive claim as `[Verified]` (backed by an actual retrieved paper, official postmortem, repo, benchmark, or primary source URL) or `[Inferred]` (synthesis, cross-track integration, or experimental hypothesis). Never fabricate authors, metrics, or URLs; mark unverified specifics as `needs primary verification` (`待核对原文`).
- **Premise audit before deep dives**: Always open the report with `Attack the Premise` reframing and include a Red-Team 3-way confounder disentanglement test before proposing mechanistic claims.
- **Mandatory Output Gate**: Every completed research report must end with a tabular `Research Coverage Receipt` (`调研覆盖凭证`) listing benchmark date, dispatched tracks and status, primary works verified, cross-track conflicts resolved, verification gaps, and output file paths.

## Workflow Phases

### Phase 0: Serial Framing and Mutually Exclusive Track Split

1. Initialize `artifacts/planner/task.md` with `- [ ] Read references/principles.md in full` as item 1 and check it off (`- [x]`).
2. Run 1 fast serial scoping pass to:
   - Lock the **Research Goal**, **Out-of-Scope Boundaries**, and **Hard Constraints** (compute, VRAM, data, latency, or timeline).
   - Map colloquial user terms to formal academic and engineering terminology (`references/workflows/reframe.md` vocabulary lens).
   - Partition the solution space into **2 to 4 mutually exclusive sub-tracks (`A1..An`, default 3)** with distinct keyword sets so parallel tracks do not retrieve the same top-cited papers:
     - Example split: `A1` internal mechanisms or core theory, `A2` post-training, behavioral, or adjacent drivers, `A3` formal frameworks, benchmarks, or alternative paradigms.

### Phase 1: Parallel Orthogonal Fan-Out (Default 5 Subagents, Up to 6)

Dispatch **N + 2 independent, read-only subagents** in parallel via `invoke_subagent` (default: `A1..A3` + `B` + `C` = 5; up to 6 for broad topics):

- **Subagents `A1..An` (Multi-Track Deep Dives)**: Each receives one exclusive track, its formal keywords, and its scope boundary. Collect representative papers/works, authors/affiliations, dates, tested models/methods, core mechanisms, and measured metrics.
- **Subagent `B` (Independent Red Team / Falsification)**: Isolated from optimistic framing. Search across all tracks for deflationary null hypotheses, negative results, failure modes, broken ablations, confounder leakage, and strongest counterarguments.
- **Subagent `C` (Engineering and Open-Source Grounding)**: Search across all tracks for GitHub implementations, open-weight models, SAE/probing suites, real compute/VRAM requirements, hidden API judge dependencies, and reproduction traps.

Paste this contract verbatim into every subagent prompt (along with today's date):

```text
[pstack Research Evidence Card Contract]
1. Read-only: do not push commits, save skills, or mutate external state.
2. Stay strictly inside your assigned track and keyword boundary.
3. Evidence discipline: attach exact primary source titles, authors/affiliations, dates, and retrieved URLs to every `[Verified]` claim; mark synthesis as `[Inferred]`. Never invent citations or numbers.
4. Structured output only (no long essay): open with `TRACK: <id> | STATUS: COMPLETE | PARTIAL | BLOCKED`, followed by:
   - Key Works & Primary Sources (title, authors, year/month, URL, models/methods, 1-line finding)
   - Core Mechanisms & Measured Metrics
   - Limitations, Failure Modes, or Practical Costs
   - Unresolved Gaps or Unexpected Adjacent Leads
```

**Wakeup safety**: Never call `ask_question` or trigger write-confirmation cards while subagents are active. On `<Automated subagent execution update>`, call `conversations:list(only_return_subagents=true)` first and wait until all dispatched tracks complete before reconciling.

### Phase 2: Conflict Audit and Optional Gap-Fill Round (Max 1 Round)

1. Read all completed subagent transcripts via `conversations:read` and update `artifacts/planner/task.md`.
2. Audit coverage and cross-track contradictions:
   - Compare `A1..An` claims against `B` (Red Team) counterexamples and `C` (Engineering) real-world costs.
   - Check whether any track uncovered a critical paradigm or foundational paper missed in Phase 0.
3. If a material contradiction or blind spot remains, dispatch **at most 1 targeted gap-fill round** (1 to 2 read-only subagents with narrow verification questions) and wait for convergence.

### Phase 3: 4-File Research Suite and Output Gate

Synthesize all evidence cards in the main session following `references/workflows/writing.md` into a **4-file Markdown research suite** in the user's language (save all 4 files to the requested local directory via `@Desktop Commander` or workspace output, preview `01_<topic>_report.md` in Canvas, and give a concise chat TL;DR plus the `Research Coverage Receipt`; collapse into `01_<topic>_report.md` only when the user explicitly asks for a single file or inline chat only):

#### File 1: `00_README.md` (Directory Index)

- Benchmark date, trigger observation, core research question, and a compact file-index table (`Filename | Role | Recommended Reading Order`).

#### File 2: `01_<topic>_report.md` (Main 9-Section Research Report)

Open with 3 metadata bullets (`Benchmark Date`, `Core Question`, `Evidence Convention`: `[Verified]` vs `[Inferred]`), then write these 9 sections in cohesive academic-engineering prose:

1. **Executive Summary and Problem Reframing (`执行摘要与问题重构`)**: Apply `Attack the Premise` to reframe naive/colloquial assumptions, synthesize the orthogonal mechanistic pillars across `A1..An`, and close with a precise operational definition (`[Inferred]`).
2. **Concept Spectrum and Research Aspects Map (`核心概念光谱与研究切入点地图`)**: One compact Markdown table mapping 4 to 5 non-overlapping research aspects (`Aspect | Core Mechanism Question | Target Representation | Methods | Key Anchor Works`).
3. **Track A1 Deep Dive (`Track A1`)**: Structured subsections (`3.1`, `3.2`, ...) covering core mechanisms, quantitative metrics, and primary links.
4. **Track A2 Deep Dive (`Track A2`)**: Structured subsections (`4.1`, `4.2`, ...) covering behavioral/post-training/secondary drivers and interactions.
5. **Track A3 Deep Dive (`Track A3`)**: Structured narrative covering formal frameworks, benchmarks, dynamics, or adjacent-domain mechanisms (if `An` has 2 or 4 tracks, merge or expand Sections 3..5 cleanly while keeping the 9-section structure).
6. **Red-Team Premise Audit and Confounders (`红队前提审查与三大混淆因子`, `Track B`)**:
   - Conceptual warnings (`6.1`).
   - Methodological traps for probes, SAEs, steering, or benchmarks (`6.2`).
   - **3-Way Confounder Disentanglement** (`6.3`): State 3 competing hypotheses (`Hypothesis A vs B vs C`) that produce identical surface outputs, plus concrete factorial or causal intervention tests to separate them.
7. **Experimental Blueprint Summary (`可解释性/实证实验蓝图摘要`, `Track C`)**: Concise summary of the solo-reproducible open-source stack, control conditions, probes, and 3 to 4 progressive falsifiable experiments, pointing to `03_experiment_protocol_and_probes.md`.
8. **Open Research Gaps and High-Value Directions (`开放研究缺口与高价值选题建议`)**: 3 to 4 blue-ocean directions ranked by ROI and novelty (`[Inferred]`).
9. **Research Coverage Receipt (`调研覆盖凭证`) & Key Reference Index**:
   - Structured Markdown table covering: `Benchmark Date`, `Parallel Tracks` (every `A1..An`, `B`, `C`, and Phase 2 gap-fill status), `Primary Works Verified`, `Cross-Track Conflicts Resolved`, `Verification Gaps` (`needs primary verification` / `待核对原文`), and `Output Artifacts`.
   - Followed by `### Key Reference Index` linking to `02_literature_evidence_matrix.md`.

#### File 3: `02_literature_evidence_matrix.md` (Full Literature Evidence Matrix)

Track-by-track structured Markdown tables covering every verified primary source:

- **Tracks `A1..An`**: `| # | Title | Authors & Affiliation | Date | Models & Methods | Core Findings | Status |`
- **Track `B` (Red Team)**: `| # | Title | Authors & Affiliation | Date | Critique Target | Core Evidence & Warning | Status |`
- **Track `C` (Open-Source Tooling & Suites)**: `| Tool / Suite | Source Link | Key Specs & Use Case | Status |`

#### File 4: `03_experiment_protocol_and_probes.md` (Experimental Protocol & Probes)

Actionable handbook ready for immediate execution:

1. **Solo-Hardware Stack and Engineering Pitfalls**: Concrete models, VRAM budget, libraries, and known traps (OOM, anisotropy, hidden API judges).
2. **Controlled Conditions and Leakage-Proof Prompt Design**: Control/treatment table (`C1`, `C2`, `C3a`, `C3b`) with matched token distance or matched suffixes to prevent lexical leakage.
3. **Quantitative Probes and Factorial Disentanglement Matrix**: Objective behavioral/internal metrics and a decision table mapping empirical outcomes to Hypothesis A/B/C.
4. **Progressive Falsifiable Experiments (Starting with a 1 to 2 Hour MVP)**: 3 to 4 ordered experiments with single-variable manipulations, random/null baselines, and explicit Pass/Fail/Pivot gates.
