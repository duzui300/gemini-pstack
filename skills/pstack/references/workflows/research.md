# Deep Research Workflow (`pstack research` / `/research`)

Structured multi-track scientific and technical literature research workflow. Combines serial terminology alignment, dynamic multi-track orthogonal subagent fan-out, optional gap-fill verification, and a 9-section evidence-graded Markdown report.

## Non-Negotiable Rules (No Escape Hatches)

- **Align terms before fanning out**: Never dispatch parallel subagents on vague or colloquial keywords. Complete Phase 0 serial framing first so every track searches with precise domain terminology and mutually exclusive boundaries.
- **No solo-search shortcut**: Never collapse Phase 1 into a single-thread search when `invoke_subagent` is available. Dispatch all planned `A1..An` tracks plus `B` (Red Team) and `C` (Engineering/Open-Source) in parallel.
- **Evidence cards only from subagents**: Subagents return structured, citation-backed evidence cards, never full prose reports. The main session resolves conflicts and writes the final report in one consistent voice.
- **Strict evidence grading**: Tag every substantive claim as `[Verified]` (`[實證]`, backed by an actual retrieved paper, repo, benchmark, or primary source URL) or `[Inferred]` (`[推論]`, synthesis or extrapolation). Never fabricate authors, metrics, or URLs; mark unverified specifics as `needs primary verification` (`待核對原文`).
- **Mandatory Output Gate**: Every completed report must end with a `Research Coverage Receipt` (`調研覆蓋憑證`) listing every dispatched subagent track, its scope, status, and gap-fill actions.

## Workflow Phases

### Phase 0: Serial Framing and Mutually Exclusive Track Split

1. Initialize `artifacts/planner/task.md` with `- [ ] Read references/principles.md in full` as item 1 and check it off (`- [x]`).
2. Run 1 fast serial scoping pass to:
   - Lock the **Research Goal**, **Out-of-Scope Boundaries**, and **Hard Constraints** (compute, data, latency, or timeline).
   - Map colloquial user terms to formal academic and engineering terminology (`references/workflows/reframe.md` vocabulary lens).
   - Partition the solution space into **2 to 4 mutually exclusive sub-tracks (`A1..An`, default 3)** with distinct keyword sets so parallel tracks do not retrieve the same top-cited papers:
     - Example split: `A1` mainstream direct approaches, `A2` alternative or emerging paradigms, `A3` adjacent-domain or cross-disciplinary methods (plus `A4` benchmarks/datasets when needed).

### Phase 1: Parallel Orthogonal Fan-Out (Default 5 Subagents, Up to 6)

Dispatch **N + 2 independent, read-only subagents** in parallel via `invoke_subagent` (default: `A1..A3` + `B` + `C` = 5; up to 6 for broad topics):

- **Subagents `A1..An` (Multi-Track Deep Dives)**: Each receives one exclusive track, its formal keywords, and its scope boundary. Collect representative papers/works, historical evolution, core mechanisms/equations, and measured results.
- **Subagent `B` (Independent Red Team / Falsification)**: Isolated from optimistic framing. Search across all tracks for negative results, failure modes, broken ablations, benchmark leakage, and strongest counterarguments.
- **Subagent `C` (Engineering and Open-Source Grounding)**: Search across all tracks for GitHub implementations, real compute/data requirements, reproduction traps, and usable baseline toolkits.

Paste this contract verbatim into every subagent prompt (along with today's date):

```text
[pstack Research Evidence Card Contract]
1. Read-only: do not push commits, save skills, or mutate external state.
2. Stay strictly inside your assigned track and keyword boundary.
3. Evidence discipline: attach exact primary source titles, years, and retrieved URLs to every `[Verified]` claim; mark synthesis as `[Inferred]`. Never invent citations or numbers.
4. Structured output only (no long essay): open with `TRACK: <id> | STATUS: COMPLETE | PARTIAL | BLOCKED`, followed by:
   - Key Works & Primary Sources (title, year, URL, 1-line finding)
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

### Phase 3: Unified 9-Section Report and Output Gate

Synthesize all evidence cards in the main session following `references/workflows/writing.md` into a single consistent 9-section Markdown report (match the user's language; deliver as a downloadable `.md` file by default with a concise chat TL;DR, unless the user requests inline chat only):

1. **One-Page TL;DR Card**: Problem, current SOTA/baseline, core research gap, biggest risk, and initial verdict (`Go` / `Pivot` / `No-Go`) with one-sentence rationale.
2. **Problem Framing and Scope Boundaries**: Core goal, explicit out-of-scope items, and hard constraints.
3. **Method Comparison Matrix**: One compact Markdown comparison table across tracks (never a paper-by-paper laundry list).
4. **Technical Lineage and Core Bottlenecks**: Grouped by `problem -> bottleneck -> evolution`, with `[Verified]` / `[Inferred]` tags.
5. **Intuitive Explanations and Concrete Examples**: For each non-trivial mechanism, give 1-sentence intuition, a concrete input -> process -> output example, and the formal definition/formula.
6. **Adversarial Stress Test (Why This Could Fail)**: Assumption failure risks, engineering/data traps, and documented negative results from Subagent `B`.
7. **Top 3 to 5 Must-Read Core Works**: Highest-leverage papers or repos with links, why each matters, and exact sections/tables/files to verify first-hand.
8. **Falsifiable Hypotheses and First MVP Experiment**: 3 falsifiable hypotheses (`H1`..`H3`) plus a minimal baseline, single-variable change, evaluation metric, and stop/pivot criterion.
9. **Reference Index**: Numbered list of all cited primary sources with clickable links.

Append the mandatory **Research Coverage Receipt** (`調研覆蓋憑證`) at the end of the report and chat summary:

1. **Dispatched Tracks**: Every `A1..An`, `B`, `C`, and any Phase 2 gap-fill subagent with its scope and completion status (`COMPLETE` / `PARTIAL` / `SKIPPED` if `invoke_subagent` was unavailable).
2. **Cross-Track Conflicts Resolved**: Key disagreements between mainstream (`A`) and Red Team (`B`) / Engineering (`C`) and how they were reconciled.
3. **Verification Gaps**: Any claims still marked `needs primary verification` (`待核對原文`).
