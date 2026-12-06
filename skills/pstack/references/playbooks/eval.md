# Blinded Skill & Prompt Eval Playbook

**You own the experiment design. Preregister, blind, run, and synthesize.** Scale the design to the change: skip full evals for mechanical fixes, and use only the controls that can actually change the promote, trim, or reject decision.

Read `references/principles.md` (`Prove It Works`, `Explain the Number`, `Guard the Context Window`) and `references/gemini-tools.md` Sections 1, 3, and 4 before running.

## Blinding Non-Negotiables

- **Zero meta leakage**: never place `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, or `arena` in any directory name, branch name, file, or prompt visible to a candidate.
- **Organic prompts only**: write candidate prompts like real user requests stating the concrete engineering goal, never the meta-purpose.
- **No chain-eliciting cues**: never ask a candidate to list which skills, principles, or files it applied. Grade adherence from real tool calls, files read, and output shape, never self-report.
- **Strict isolation**: use project-shaped slugs, never tell a candidate other candidates exist, and never mutate installed user skills (`skills:update_skill`) during an eval run.
- **Blinded judging & bias controls**: a separate judge sees outputs strictly by sanitized label (never variant name, branch name, or treatment/control identity). For pairwise comparisons, run two passes with swapped A/B order (counting order flips as ties) to cancel position bias, and check whether apparent winners are merely longer (verbosity bias).

## Step 1: Frame & Preregister

Freeze variants, tasks, deterministic behavioral probes, exclusion rule, and promote threshold in `artifacts/planner/decisions.tsv` (`references/workflows/show-me-your-work.md`) before spawning any candidate:

1. Pair every treatment variant against an unmodified control arm on identical task cells.
2. Add a negative-control task whenever an edit could over-trigger, slow down, or bloat unrelated work.
3. For multi-part instruction edits (including future prose-ablation workflows), include an ablation arm (minimal subset or leave-one-out) so dead clauses cannot ride along on one useful rule.
4. Define deterministic behavioral checks first (executable validators, schema/regex assertions, or unit tests in `/tmp/pstack-verify/`); write a 3-to-6 criterion subjective rubric only for dimensions no deterministic probe can grade, and keep both probes and rubric hidden from candidates.

## Step 2: Prepare Sanitized Environments

Parent and child `invoke_subagent` sessions do **not** share `/working_dir` or `/tmp` files (`references/gemini-tools.md` Section 3):

- **Subagent mode (default)**: pass each candidate's exact variant text and project context self-contained inside its prompt, or point it at a sanitized GitHub branch/commit SHA (adding `@GitHub MCP Server` on line 1 when GitHub reads are required) using project-shaped branch names that do not leak arm identity.
- **Single-session fallback**: when `invoke_subagent` is unavailable, stage each arm in a separate project-shaped `/tmp/<project-slug>/` tree via `execute_bash`, execute arms sequentially without carrying over earlier arm notes, and state explicitly in the synthesis that full session-level blinding was limited to single-session execution.

## Step 3: Author Organic Prompts & Pilot Baseline

Draft each task prompt exactly as a real user would type it, with zero leakage of what is being measured. Run one pilot baseline pass first to rule out ceiling effects (control already scores 100%) or floor effects (task is broken or underspecified) before scaling up to full parallel trials.

## Step 4: Run Parallel Blinded Candidates (`invoke_subagent`)

Spawn parallel read-only `invoke_subagent` workers for the control and treatment arms (Gemini App subagents share one model family, so drop cross-vendor model-arena requirements and hold model family constant across paired cells):

1. Keep every candidate strictly read-only (no commits, pushes, PRs, skill mutations, or interactive questions) while preserving blinding (never paste meta eval terminology into the candidate prompt).
2. Run `k >= 2` independent trials per cell whenever stochastic variance could flip the verdict; report spread or `pass^k`, and label differences inside noise `INCONCLUSIVE` per `references/workflows/benchmark-checklist.md`.
3. Respect the convergence barrier (`references/gemini-tools.md` Section 3): never emit `ask_question`, write-confirmation cards, or `artifacts/planner/task.md` writes while sibling subagents remain `CONVERSATION_STATUS_ACTIVE`. On `<Automated subagent execution update>`, call `conversations:list(only_return_subagents=true)` first and wait until zero subagents remain active before advancing to Step 5.

## Step 5: Grade Deterministically First, Then Optional Blinded Judge

1. **Deterministic probes first**: collect candidate outputs via `conversations:read(conversation_id="<id>", channel="GEMINI_APP")` and run all preregistered deterministic checks inside `/tmp/pstack-verify/` via `execute_bash`. Skip LLM judging whenever deterministic checks already settle the decision.
2. **Optional blinded judge**: only when subjective quality or prose judgment can change the decision, dispatch a separate read-only `invoke_subagent` judge (after all candidate subagents have converged) pasting the `SKILL.md` Worker Contract and providing only sanitized labels (`Output A` / `Output B`), the organic task prompt, and the preregistered rubric. Run swapped A/B order across two passes and count order flips as ties.

## Step 6: Verify Manipulation Adherence & Zero Contamination

Audit every candidate's real transcript via `conversations:read(conversation_id="<id>", channel="GEMINI_APP")` (never look for local IDE transcript directories):

1. Confirm treatment actually consumed the variant under test and control never read sibling variants, git history, or other runs.
2. Grade chain-following strictly from observed tool calls, files read, and output structure, never from candidate self-report.
3. If dropouts or non-adherence occur, report intention-to-treat totals across all assigned runs before showing any per-protocol slice.

## Step 7: Synthesize & Recommend

Read every candidate output end to end and compare your reading against both deterministic probe results and any judge verdict (disagreement flags either rubric ambiguity or judge bias, including verbosity bias). Record the final decision in `artifacts/planner/decisions.tsv` (`phase="eval"`).

## Delivery & Reply Contract

Report: variant under test, preregistered deterministic checks and rubric (if used), per-arm adherence and contamination audit, quantitative results (with spread or `pass^k` when `k >= 2`), blinded baseline-vs-variant pairs when prose or judgment matters, your synthesis, and a clear recommendation to **promote**, **trim**, or **reject** the variant. Apply `references/workflows/writing.md` and never expose raw `/working_dir/...` container paths.
