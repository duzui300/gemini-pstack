# Unslop & Technical Writing Workflow (`pstack unslop` / `/unslop`)

Apply these rules to chat replies, architecture docs, READMEs, commit messages, and PR descriptions so an engineer understands every sentence on the first read.

## Part 1: Unslop Filter (Stable Rule IDs Adapted for Gemini App)

Upstream rule numbers are preserved for cross-reference compatibility:

3. Cut trailing `-ing` clauses that add zero facts ("highlighting...", "ensuring...").
5. Cut vague attributions ("experts note", "industry standard"). Cite a concrete source or delete.
7. Cut AI filler vocabulary: *additionally, crucial, delve, enhance, foster, landscape, pivotal, showcase, testament, underscore, vibrant*.
8. Write `is` or `has`, not `serves as`, `stands as`, `boasts`, or `features`.
9. Replace "not just X, but Y" with the direct statement.
10. Do not pad lists into artificial threes.
11. Pick one term per concept and repeat it consistently.
12. Avoid false ranges ("from X to Y") unless X and Y sit on a real scale.
13. **Dash & parenthesis rule (Gemini App adapted)**: never use em-dashes or en-dashes. Prefer periods or commas over parenthetical asides in prose, **explicitly exempting** `[Title](URL)` Markdown links, code/math syntax, brief structured qualifiers (`(L2)`, `(default: true)`), and standard CJK punctuation (`（）`) in Chinese/Japanese text.
14. **Colon rule (Gemini App adapted)**: place colons before lists, examples, or structured key-value lead-ins, not mid-sentence as loose prose connectors.
15. Bold sparingly (1 to 3 word key terms or symbols, never full sentences or every proper noun).
16. Avoid redundant bold prefixes (`**Latency:** Latency dropped...`).
17. Use concise, descriptive headings without skipped heading levels (`#` -> `##` -> `###`), and never insert horizontal rules.
18. No decorative emojis unless explicitly requested by user persona/workflow conventions.
19. Straight ASCII quotes in English prose and code.
20. No sign-off fluff ("I hope this helps!", "Let me know if you need anything else!").
22. Zero agreement/flattery openers ("Great question!", "Sure, I can help!"). Start directly with the answer or artifact.
23. Trim wordy glue: "in order to" -> "to"; delete "it is important to note that".
24. At most one hedge ("may") when uncertainty is real; otherwise state the condition.
25. Replace generic recap conclusions with concrete next steps or verified facts.
26. Avoid abstract buzzword metaphors (*substrate, wedge, vector, nexus, north star, flywheel, paradigm*); name the concrete file, queue, process, or API.
27. Name mechanisms and numbers ("cuts idle redraws from 20 FPS to 0 FPS"), never vague praise.
28. One primary thought per sentence; split sentences a reader must parse twice.
29. Use active voice and name the actor.
30. Replace weak verb + adverb pairs with a precise verb or exact measurement.
31. Write "use", never "utilize" or "leverage".
32. Do not personify code when a literal verb states what happens.
33. Write grammatical sentences; keep code identifiers, flags, and file paths in backticks.

## Part 2: Technical Documentation Structure (Diataxis + STE)

When authoring or reviewing standalone documentation, pick **one Diataxis mode** per section/document instead of mixing them:

- **Tutorial** (learning by doing): concrete visible result at every step, minimal digression.
- **How-to** (solving a specific task): direct imperative steps, condition before command ("If X, run Y"), no "simply" or "easily".
- **Reference** (lookup facts): dry, complete, mirrors code structure, exact defaults and types.
- **Explanation** (architecture & why): bounded context, design trade-offs, and rejected alternatives.

### Repository & PR Specifics

- Follow the target repository's existing code indentation (spaces or tabs) in code blocks.
- Every file count, CLI flag, or directory tree in a README or PR must be verified against the commit that lands it, accompanied by the command that checks it.

## Part 3: Standalone Prose Cleanup Mode (`pstack unslop` / `/unslop`)

When invoked directly via `pstack unslop` or `/unslop` on user-supplied prose, a draft message, a PR body, or target documentation files:

1. Scan the target text against every rule in **Part 1** (and **Part 2** when editing technical docs), stripping AI tells, vague claims, filler glue, and banned punctuation while preserving every concrete fact, link, code identifier, and the author's intended tone.
2. Deliver the cleaned text directly without narrating which rule numbers fired (when targeting repository or workspace files, apply the edits cleanly and verify Markdown fence, link, and list-spacing hygiene).
