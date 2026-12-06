# No-Prose Workflow

Audit unstructured agent-facing prose in scope, replace mechanically enforceable rules with executable code, types, lints, or tests, and keep only surviving prose that proves its value under blinded ablation.

Scope defaults to the repository root, or to the directories and files the caller names. Read `references/principles.md` (`Encode Lessons in Structure`, `Subtract Before You Add`, `Prove It Works`) and `references/gemini-tools.md` Sections 1 and 3 before starting.

## Step 1: Inventory and Classify

Enumerate every unstructured agent-facing file in scope via GitHub MCP (`get_file_contents`, `search_code`) or the local sandbox workspace, including `AGENTS.md`, `CLAUDE.md`, `skills/**`, and repository rule, architecture, or spec docs:

1. For multi-file audits, record each file's exact UTF-8 byte size and total bytes before and after edits.
2. Classify each individual claim (not just whole files) into exactly one bucket:
   - `restates-code`: restates code, types, package scripts, or rules an existing linter, validator, or test already enforces.
   - `mechanically-enforceable`: can be enforced by types, typed APIs, validators/lints whose error messages name the replacement, or automated tests.
   - `irreducible-judgment`: unencodable judgment call, operational/risk/security guardrail, or domain trade-off.

## Step 2: Enforce First and Delete Dead Prose

Apply `Encode Lessons in Structure` before ablating any prose:

1. Delete `restates-code` claims immediately.
2. Convert remaining `mechanically-enforceable` claims in scope into types, typed APIs, lints or validators whose error messages name the replacement, or unit tests. Verify each new check fails on a real violation at the highest feasible `SKILL.md` tier (L1/L2), then delete the replaced prose completely (never leave duplicate prose beside the check).
3. **Safety gate**: never delete an operational, runtime, or security rule based on a speculative sketch for code you did not inspect or edit. Keep operational, risk, and policy guardrails until real enforcing code exists and passes verification.
4. Shrink always-on root files (`AGENTS.md`, `CLAUDE.md`) to concise survivors that checks cannot catch. Keep task-specific judgment calls in on-demand skills or path-scoped references instead of moving them into always-on root files.

**Early exit**: if zero prose survives Step 2, or if reviewing a single short file whose only survivors are concise unencodable operational or policy guardrails, stop here and reply concisely without adding an ablation section or byte-count ceremony. When the caller only asked for an audit and pruned files across multiple docs, close with a brief next-step pointer to Step 3 for the surviving prose instead of padding the reply with an unrun plan.

## Step 3: Run a Blinded Ablation Eval on Surviving Prose

Whenever surviving prose remains to justify, execute `references/playbooks/eval.md` end to end (inheriting all its blinding, `run_id`, `eval-prereg`, `eval-pilot`, convergence-barrier, grading, and transcript-audit rules):

1. Pick 1 or 2 representative real tasks from the repository, each with deterministic behavioral probes first and an optional 3-to-6 criterion rubric only for dimensions no deterministic probe can grade.
2. Pre-register the prune rule in `artifacts/planner/decisions.tsv` (`phase="eval-prereg"`) before running any arm (for example, drop the larger text set unless its score beats the smaller set by the preregistered margin with zero deterministic probe regressions).
3. Run `k >= 2` (or `k = 3` when variance matters) fresh isolated `invoke_subagent` replicates per condition (same model family, or `eval.md`'s single-session fallback when `invoke_subagent` is unavailable) on sanitized snapshots or sanitized project-shaped branches that differ only in the text under test (stripping `no-prose.md`, `eval.md`, and their `SKILL.md` routing/description clauses when self-auditing `pstack`):
   - **Condition A**: full current instructions and skills (after Step 2 enforcement).
   - **Condition B**: domain-only instructions.
   - **Condition C**: minimal root instructions only, with zero extra skills and zero extra docs.
4. Audit every run's real transcript via `conversations:read` (or persisted single-session raw logs per `eval.md` Step 6): distinguish files the candidate actually opened or read from files merely sitting in context, and flag any contamination (reading git history, sibling branches, installed copies of the skill under test, or live sessions).
5. Grade deterministically first (staging and testing candidate patches in `/tmp/pstack-verify/<task-cell>-<sanitized-arm>-t<trial>/`), and dispatch two independent order-swapped read-only `invoke_subagent` judges only when preregistered subjective quality can change the decision (never overriding a deterministic tie or `no measurable difference`).

## Step 4: Report, Prune by the Rule, and Encode Failures

Only after passing `eval.md` Step 7's fail-closed `eval-prereg` / `eval-judge-map` gates and unblinding:

1. Report the scorecard across Conditions A, B, and C with medians or `pass^k`, replicate spreads, deterministic probe pass rates, and exact UTF-8 byte sizes before and after.
2. List every doc and skill that was never opened, every leak or blinding defect found in transcripts or logs, and every case where extra text helped or hurt.
3. Delete every doc, rule, or skill that fails the pre-registered prune rule. Never rationalize keeping prose that missed the bar. Never call `skills:update_skill` inside the eval run itself; apply approved skill updates or repository PR deletions (`references/playbooks/opening-a-pr.md`) only as a separate post-eval step.
4. Convert every recurring failure mode observed across replicates into a test, type, validator, or lint instead of adding new prose.

## Delivery & Reply Contract

Apply `references/workflows/writing.md` and never expose raw `/working_dir/...` container paths.
