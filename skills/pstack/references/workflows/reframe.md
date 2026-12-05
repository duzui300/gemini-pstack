# Reframe & Sharpen Workflow

Use **Reframe** when a problem description uses ad hoc terms and needs established domain concepts; use **Sharpen** when a prompt or plan is too shallow and needs expert rigor without scope bloat.

## Mode A: Reframe (Domain Vocabulary & Prior Art)

Ground strictly in the user's actual files, code, and description. If the description could refer to 2 to 3 distinct underlying problems, distinguish them first (naming each problem and its diagnostic tell), then pick the primary match and explain why.

1. **Rank 8 to 12 precise domain terms** by how strongly each changes what gets built. For each term provide:
   - Plain-language 1-sentence definition
   - Which part of the user's current system/description it names
   - One verified real-world system, specification, or paper using the pattern (confirm any cited URL via search/browse before linking; cut unverified links)
   - What concrete mechanism it lets the user ask an agent to build
2. **Compare 2 to 3 neighboring engineering fields** that solved the same structural problem under different names: state what transfers cleanly and **where the analogy breaks**.
3. **Surface blind spots**: name the invariant or failure mode the user did not mention yet will hit in production.
4. **Rewrite the problem statement** concisely using the exact domain vocabulary.

## Mode B: Sharpen (Deeper Rigor, Not Wider Scope)

Make the task deeper rather than adding extra features. Answer four questions concisely before rewriting the brief:

1. What would a domain specialist inspect or enforce here that the current prompt omits?
2. What raw primary artifact (source AST, wire payload, git commit history, kernel/runtime counter, schema) should we inspect instead of summaries?
3. What deterministic methods or verification scripts apply?
4. What objective external check (beyond model or author opinion) proves the result is right?

Then produce a **rewritten execution prompt** instructing the agent to settle empirical forks via `references/playbooks/prototype.md` and reserve only true product/preference calls for the user.
