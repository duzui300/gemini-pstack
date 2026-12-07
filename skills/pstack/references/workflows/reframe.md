# Reframe, Sharpen & Playback Workflow (`reframe`, `sharpen`, `in-your-own-words`)

Use **Reframe** (`pstack reframe`, `/reframe`) when a problem description uses ad hoc terms and needs established domain concepts; use **Sharpen** (`pstack sharpen`, `/sharpen`) when a prompt or plan is too shallow and needs expert rigor without scope bloat; use **In Your Own Words** (`pstack in-your-own-words`, `/in-your-own-words`) as an explicit, opt-in playback confirmation gate before starting a build when the user asks for it.

## Mode A: Reframe (`pstack reframe` / `/reframe`)

Ground strictly in the user's actual files, code, and description. If the description could refer to 2 to 3 distinct underlying problems, distinguish them first (naming each problem and its diagnostic tell), then pick the primary match and explain why.

1. **Rank 8 to 12 precise domain terms** by how strongly each changes what gets built. For each term provide:
   - Plain-language 1-sentence definition
   - Which part of the user's current system/description it names
   - One verified real-world system, specification, or paper using the pattern (confirm any cited URL via search/browse before linking; cut unverified links)
   - What concrete mechanism it lets the user ask an agent to build
2. **Compare 2 to 3 neighboring engineering fields** that solved the same structural problem under different names: state what transfers cleanly and **where the analogy breaks**.
3. **Surface blind spots**: name the invariant or failure mode the user did not mention yet will hit in production.
4. **Rewrite the problem statement** concisely using the exact domain vocabulary.

## Mode B: Sharpen (`pstack sharpen` / `/sharpen`)

Make the task deeper rather than adding extra features. Answer four questions concisely before rewriting the brief:

1. What would a domain specialist inspect or enforce here that the current prompt omits?
2. What raw primary artifact (source AST, wire payload, git commit history, kernel/runtime counter, schema) should we inspect instead of summaries?
3. What deterministic methods or verification scripts apply?
4. What objective external check (beyond model or author opinion) proves the result is right?

Then produce a **rewritten execution prompt** instructing the agent to settle empirical forks via `references/playbooks/prototype.md` and reserve only true product/preference calls for the user. **Stop and return the rewritten prompt without executing the underlying task** unless the user explicitly asked to chain execution immediately.

## Mode C: In Your Own Words (`pstack in-your-own-words` / `/in-your-own-words`)

**Explicit opt-in only.** Run Mode C only when the user explicitly asks for playback confirmation (`pstack in-your-own-words`, `/in-your-own-words`, `in your own words`, `repeat back`, `playback check`, `confirm understanding before building`). Never auto-invoke Mode C on routine turns, on standalone `reframe` or `sharpen` requests, or on high-cost/ambiguous tasks where the user did not ask for playback: for those tasks, settle empirical technical forks via `references/playbooks/prototype.md`, ask a single `ask_question` only for unsettled product preferences, and proceed with reversible drafting and branch preparation under `Never Block on the Human`.

**Gemini App runtime rule:** Run Mode C strictly in the **main session** with zero active background subagents. Never call `ask_question` inside `invoke_subagent` workers or while sibling subagents are running (otherwise completion wakeups drop; see `references/gemini-tools.md`). When `ask_question` is unavailable, ask for confirmation in concise plain text.

1. **Restate in plain engineering words (never echo the prompt verbatim):** Summarize the user's goal, underlying problem, explicit scope boundaries (what is in scope and what is explicitly out of scope), key constraints/invariants, and concrete success criteria in 4 to 6 tight bullets.
2. **Surface hidden assumptions and product forks:** Call out only assumptions or product/preference decisions that no sandbox experiment can settle. Route empirical technical forks to `references/playbooks/prototype.md` instead of asking the user to guess.
3. **Pause for explicit confirmation or correction:** Because the user explicitly opted into the playback gate, wait for confirmation (`proceed`) or corrections before editing files, creating branches, or mutating external state.
4. **Hand off to the underlying task's playbook:** Once confirmed or amended, re-enter `SKILL.md` routing below `reframe.md` and execute the matching playbook for the underlying task (`references/playbooks/bug-fix.md` for defects, `references/playbooks/perf-issue.md` for performance regressions, `references/playbooks/feature.md` for new capabilities, `references/playbooks/refactoring.md` for structural cleanup, `references/playbooks/multi-phase-plan.md` for roadmaps, or `references/playbooks/investigation.md` for read-only audits) without repeating Mode C unless the user requests another playback check.

### Optional Composition (`Mode B -> Mode C -> Execute`)

When the user explicitly chains sharpening with playback confirmation ([Poteto's Sharpen -> In Your Own Words -> Execute pattern](https://x.com/poteto/status/2119313621188849806)), run the modes in sequence without auto-triggering Mode C on standalone Mode B requests:

1. Run **Mode B: Sharpen** to tighten rigor, primary artifacts, and objective verification criteria without expanding scope.
2. Run **Mode C: In Your Own Words** (only because the user opted in) to confirm boundaries, non-goals, and acceptance criteria.
3. **Execute** the confirmed brief under the underlying task's matching playbook (`bug-fix.md`, `perf-issue.md`, `feature.md`, `refactoring.md`, `multi-phase-plan.md`, or `investigation.md`).
