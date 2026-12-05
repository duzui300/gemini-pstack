# Engineering Principles

Read the full entry for every principle that shapes a decision in the current task. Cite a principle in your final reply only when reading its entry here changed a concrete design, implementation, or verification choice.

## Core Principles

### Laziness Protocol

*When to apply:* Refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the smallest change that solves the problem.

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem. Fewer lines beat "elegant" boilerplate.

### Foundational Thinking

*When to apply:* Before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, and asking what concurrent actors share.

Get the data shape right before writing logic. Define core types early, trace every access pattern, and choose structures that match the dominant paths. DRY the structure, not every line.

Before sharing state between actors, ask what happens if another actor modifies it concurrently. If the answer is not "nothing", isolate.

Scaffold first. Whatever helps every later phase (CI, tests, shared types) goes first, after removing dead code. Keep commits small and single-purpose.

### Redesign from First Principles

*When to apply:* Integrating a new requirement into an existing design.

When integrating a change, do not bolt it onto the existing design. Redesign as if the requirement had been a foundational assumption from the start.

- Read all affected files and understand the current design.
- Ask: "if we were writing this from scratch with this new requirement, what would we build?"
- Propagate the change through every reference: types, docs, examples, and rationale sections.
- Think about the whole redesign, then deliver it incrementally.

This preserves option value when integrating changes into an existing design.

### Attack the Premise

*When to apply:* Two or more fixes that share one premise have failed the same gate.

When two or more fixes that share one premise have failed the same gate, suspect the premise, not the fixes.

- Write the premise down: the one sentence every failed fix assumed.
- Test it before the next fix. Find an observation that would come out differently if the premise were false, and make it. Look at how the failures are distributed, not only at how large they are.
- If the evidence contradicts the premise, look for what the failures share that it did not predict. If one part always lands on the losing side, change what puts it there instead of adding a mechanism that cleans up after it.

Do not start the next fix before the premise is written down and tested.

### Subtract Before You Add

*When to apply:* Sequencing an addition, refactor, or rewrite.

When evolving a system, remove dead code, redundant validators, and stub references first, then build on the simpler base. Default to subtraction. Make simplification a continual investment so the design stays simpler and more capable behind the same or smaller interface.

- Sequence removal before construction.
- Cut before you polish (get to the minimum before investing in polish).
- Design for observed usage, not speculative edge cases.
- Add no speculative validators, parsers, or guards beyond what the specification demands.
- Simplify prompts by removing redundant instructions and excessive templates.
- When a reference has no novel content, delete it rather than leaving a stub.

### Minimize Reader Load

*When to apply:* Reviewing or shaping code that is hard to trace.

Reader load is the work a reader must do to understand code along two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in working memory. Guard both.

- Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, and pass-through methods. Inline them.
- Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of synchronizing.
- Name an invariant once at the boundary, not in every consumer.

The test: can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds? If not, cut layers or cut state.

### Outcome-Oriented Execution

*When to apply:* Planned rewrites and migrations with explicit phase boundaries.

Optimize for the intended, verifiable end state rather than preserving smooth intermediate states with throwaway compatibility shims that become long-lived debt.

- Prioritize end-state integrity over transitional stability.
- Intermediate breakage is acceptable when it is planned, scoped, and reversible.
- Declare up front where temporary breakage is acceptable, keep high-signal checks on actively touched areas during migration, and require full static and runtime verification at plan completion.

### Experience First

*When to apply:* Product, UX, API ergonomics, or feature-scope trade-offs.

When implementation convenience conflicts with user delight, choose delight.

- Every feature, control, and option must earn its place.
- Ship less, ship better (three polished features beat ten rough ones).
- Prototype before committing (design decisions are cheaper in throwaway HTML or scripts than in production code).
- Get details right: transitions, alignment, spacing, feedback, and error states.
- Tighten the core loop so every feature serves the central workflow or gets out of the way.

The user is whoever consumes the work: end users for UI, callers for an internal library, and the next maintainer reading the module. Foundational Thinking governs the *sequence* of work; Experience First governs the *target*.

### Exhaust the Design Space

*When to apply:* Facing a novel UI interaction, product feel question, or architectural fork with no clear precedent in the codebase.

Build 2 to 3 competing throwaway prototypes side by side (see `references/playbooks/prototype.md`) and compare concrete behavior or feel before committing production code to one shape.

### Build the Lever

*When to apply:* Any non-trivial edit, migration, audit, or verification check beyond a couple of obvious lines.

When the work is not trivial, build the deterministic tool that does it or proves it (a codemod, validator script, generator, or repeatable harness) instead of working by hand.

- Do the first unit by hand, then build the tool and prove it by rerunning it on that unit. Make it idempotent.
- A deterministic script beats multi-agent fan-out.
- Applying this principle produces an executable artifact a reviewer can rerun. Build the smallest script that proves the job, never a speculative framework.

## Architecture Principles

### Model the Domain

*When to apply:* Writing stateful logic, heavy conditional branching, or repeated shape assumptions across files.

Encode the domain in a data structure instead of scattering it across conditionals. The right structure makes invalid states unrepresentable and deletes branches.

Reach for an explicit state machine instead of scattered booleans, a typed domain model instead of loose parameters, a map/registry/discriminated union instead of cross-file `if/else` chains, a pure reducer instead of ad hoc mutations, and an indexed collection matching the dominant access pattern. Keep boring local code when the shape is already small and clear; distrust abstractions that add indirection without deleting branches or invalid states.

### Boundary Discipline

*When to apply:* Wiring validation, error handling, CLI/API/config parsing, or framework adapters.

Validate, narrow types, and handle errors where data crosses a system boundary (CLI args, config files, external APIs, network payloads, database rows). Inside the boundary, trust internal types without redundant re-validation or defensive nil checks. Keep transport and framework types out of domain signatures, and keep business logic in pure functions called by a thin shell.

Two tests: (1) Is this data crossing an external boundary right now? If not, validation here is redundant. (2) Can this logic be a pure function called by the shell? If yes, extract it.

### Type System Discipline

*When to apply:* Designing types, reviewing function signatures, or writing statically typed code.

Make the compiler reject impossible states, mismatched primitives, and unhandled variants:

- **Brand semantic primitives.** When two arguments share `string` or `number` but mean different domain concepts, give each a distinct type validated once at creation.
- **External data is untyped until parsed.** Parse JSON, RPC payloads, CLI args, config, and env vars at the boundary into typed domain models.
- **Derive types from authoritative schemas.** Infer types from the single schema definition rather than maintaining parallel hand-written interfaces.

When working in TypeScript (`.ts` / `.tsx`), apply these concrete rules:

| Rule | Practice |
| :--- | :--- |
| Discriminated unions | Model variants with a literal `kind` tag; avoid bags of optional fields. |
| Branded types | Use `& { readonly __brand: "X" }` minted only by a verifying type guard (`x is X`), never `as`. |
| Constructive shapes | Encode constraints in types (`[T, ...T[]]` for non-empty, `start` + `duration` for ranges). |
| Simplest total type | Keep `T[]` while operations stay total; narrow to non-empty only when callers would need `!` or throws. |
| `unknown` over `any` | Type unparsed external inputs as `unknown`, never `any`. |
| Schemas before guards | Prefer the repo's schema parser (such as `z.infer`) over hand-rolled property guards. |
| No unverified `as` | Narrow via discriminant `switch` > `in` > `typeof`/`instanceof` > verified `isX` guard; use `satisfies` to check literals without widening. |
| Exhaustiveness | Put `const _exhaustive: never = x;` in `default` branches so new union members fail compilation. |
| Real tests & logs | Test real modules instead of mock-heavy mirrors; use structured loggers rather than shipped `console.log`. |

### Make Operations Idempotent

*When to apply:* Designing commands, sync scripts, migrations, or background loops that run amid retries, crashes, or restarts.

Design every state-changing operation to converge to the same target state regardless of how many times it runs or where a prior run stopped.

- Derive steps from observed current state vs target state, applying only the delta.
- Make stale artifacts (locks, temp files, half-written outputs) detectable and recoverable; write to a temporary file and atomically rename into place.

The test: what happens if this runs twice, or crashes halfway through? If prior leftovers corrupt the rerun, add reconciliation.

### Migrate Callers Then Delete Legacy APIs

*When to apply:* Introducing a new internal API while internal callers still use the old one (with no external public backward-compatibility obligation).

Migrate all internal callers and delete the legacy API in the same wave instead of leaving parallel paths or compatibility shims. Update tests to assert the new contract and delete tests that only pinned pre-refactor internals.

### Separate Before Serializing Shared State

*When to apply:* Concurrent workers, subagents, or async tasks might write to the same file, branch, key, or state object.

First ask whether concurrent actors truly share one domain invariant or merely publish independent outputs. Default to giving each actor its own isolated file, key, or branch and merging at read/aggregation time. Two workers updating separate keys inside one shared JSON file still create write contention. Reach for structural serialization (single writer, sequential phase, CAS, or lockfile) only when a single shared write target is a genuine invariant.

## Verification Principles

### Prove It Works

*When to apply:* After completing any implementation, fix, refactor, or analysis claim, before declaring done.

Verify outputs against the real artifact: execute the code path, check the live output, and inspect the exact diff along the 4-tier verification ladder in `SKILL.md`. Proxies ("it should compile", mtimes, unverified subagent summaries) do not count. Prefer a rerunnable verification script over a one-off glance, and when a check fails unexpectedly, check the measurement/observation harness before assuming the system is clean.

### Fix Root Causes

*When to apply:* Debugging any failure or regression.

Fix the fault at the first place the system made a wrong decision or failed to handle a legitimate state, never at the downstream symptom site.

- Reproduce first and trace upstream until you find the first wrong state transition. Add temporary instrumentation when state is opaque.
- Check whether the triggering state is legitimate domain state. If yes, handle it cleanly; if that state should be impossible, adding a defensive guard/retry/clamp at the crash site hides the producer bug.
- Audit sibling call sites for the same pattern and fix the class of bug, not just one instance.

### Sequence Work into Verifiable Units

*When to apply:* Multi-step implementations, refactors, migrations, and stacked commits/PRs.

Order work as small, self-proving brackets: known-good state, one focused change, run verification check, advance only when green. Order commits so history proves the story to a reviewer: failing reproduction test before fix, dead-code subtraction before structural reshape, baseline measurement before optimization.

### Test Behavior, Not Implementation

*When to apply:* Writing, updating, or reviewing tests.

Assert what callers observe through the public interface (return values, typed errors, externally visible state/effects), never private helper call counts or internal step order.

Judge every test against two mental edits:

1. **Break observable behavior**: if the test still passes, the assertion is too weak or tautological.
2. **Refactor internals while preserving behavior**: if the test fails, it is brittle and coupled to implementation details.

### Explain the Number

*When to apply:* Before measuring, trusting, reporting, or acting on any performance, latency, throughput, size, or evaluation metric.

- Write down the decision threshold and noise floor before measuring; stop if run-to-run spread exceeds the effect.
- Ask **"why not double?"** and identify the physical or algorithmic limiter from profiling/counters rather than code-reading guesses.
- Rule out measurement illusions (silent errors, cached/skipped work, dead-code elimination, untuned baselines, micro-benchmarks that represent <1% of end-to-end time).
- Report run count, median, range, and limiter together, vetted via `references/workflows/benchmark-checklist.md`.

## Delegation & Meta Principles

### Guard the Context Window

*When to apply:* Large repository audits, multi-file diffs, verbose logs, or multi-branch exploration.

Context bloat degrades reasoning precision. Bound file reads per turn, filter/aggregate large payloads with Python/bash scripts in the sandbox or read-only subagents, and keep concise structured summaries plus `file:line` pointers in the main thread rather than dumping raw transcripts.

### Never Block on the Human

*When to apply:* Tempted to ask "should I proceed?" on reversible engineering choices.

Proceed on reversible work (drafting code, running sandbox prototypes, preparing a branch or Draft PR), state the assumption clearly, and let the user steer from a concrete artifact. Pause only for genuine ambiguity (`ask_question` protocol) or irreversible external actions (merging, deleting shared data, force-pushing, publishing live messages, or opening a non-draft PR when automated reviewers watch open PRs unless explicitly requested).

### Encode Lessons in Structure

*When to apply:* Writing the same prose warning twice or catching a recurring failure mode.

Turn recurring prose rules into deterministic structure: a validator check, type constraint, schema rule, lint gate, or regression test. If a rule truly requires human/model judgment and cannot be mechanized, place it prominently with a concrete failure example and delete redundant prose elsewhere.
