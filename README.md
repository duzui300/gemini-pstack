# gemini-pstack

Cloud-native adaptation of Lauren Tan's [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (`v0.15.51`) packaged as a single multi-file user skill (`skills/pstack`) for **Gemini App**: 24 engineering design principles, 4-tier runtime verification (`Prove It Works`), persistent session boards, and `diff3 -m` three-way skill updates.

## Quick Install (Copy & Paste One Line to Gemini App)

Open a new chat in **Gemini App** and send either one-liner below. Gemini App will read [`INSTALL.md`](INSTALL.md), package and save the 33-file `pstack` skill, run a 4-point environment self-check, and walk you through setting up any missing optional integration:

**English:**

```text
Read https://raw.githubusercontent.com/klarkxy/gemini-pstack/main/INSTALL.md and follow it to install or update the pstack skill for me, run the environment self-check, and walk me through setting up anything missing.
```

**中文：**

```text
请读取 https://raw.githubusercontent.com/klarkxy/gemini-pstack/main/INSTALL.md 并按步骤帮我安装或更新 pstack 技能，完成后运行环境自检，如果有未配置或缺失的项请一步步教我怎么补齐。
```

To check or sync future upstream updates without losing local skill edits, send `@pstack update check` or `@pstack update`.

## Prerequisites & Optional Integrations

`pstack` works out of the box once installed in Gemini App; external connectors unlock repository mutations and unattended PR follow-up:

| Capability | Status | What It Unlocks |
| :--- | :--- | :--- |
| **Gemini App Cloud Sandbox (`execute_bash`)** | **Required** | Unpacks the multi-file skill, runs L2 sandbox repros/tests, and runs `diff3 -m` merges during `pstack update` |
| **GitHub MCP Server (`@GitHub MCP Server`)** | **Recommended** | Reads/writes GitHub repos, creates branches, opens PRs, and drives `pstack init`, `pstack babysit`, and `pstack queue` |
| **Google Workspace Gmail + GitHub Notifications** | **Optional** | Triggers event-driven background wakeups on PR reviews and CI failures (`pstack babysit`, `pstack queue`) |

Run `@pstack doctor` at any time to re-check your GitHub MCP and Gmail notification seams.

## Command Quick Reference (`pstack help`)

Prefix complex engineering prompts with `@pstack` (and `@GitHub MCP Server` when touching GitHub repositories), or invoke a subcommand directly:

| Category | Command | Purpose |
| :--- | :--- | :--- |
| **Session & Setup** | `pstack help` | Print the categorized command table in chat with zero tool calls |
| **Session & Setup** | `pstack status` (`pstack board`) | Read-only check of `task.md`, tracked PR status/CI, and active session schedules |
| **Session & Setup** | `pstack update` (`pstack update check`) | Check or sync `pstack` from GitHub default branch while preserving local edits via `diff3 -m` |
| **Session & Setup** | `pstack init [<owner>/<repo>]` / `pstack doctor` | Onboard repo `AGENTS.md` + memory card, bootstrap a `0 -> 1` scaffold, or verify GitHub/Gmail seams |
| **Session & Setup** | `pstack pause` / `pstack resume` | Checkpoint mid-task work cleanly at an atomic boundary, or resume from durable trails without redoing steps |
| **Design & Review** | `pstack plan` / `pstack arch` | Author an auditable multi-PR roadmap, or sketch competing data shapes and module boundaries before coding |
| **Design & Review** | `pstack review` (`pstack interrogate`) | Run a 3-lens adversarial code, PR, or design review gated on runnable reproductions |
| **Design & Review** | `pstack reframe` | Surface expert domain vocabulary (`Reframe`), deepen rigor (`Sharpen`), or run an opt-in playback check |
| **Delivery & Queue** | `pstack pr` / `pstack babysit` | Run pre-PR deslop audit + open a PR + attach a session watcher, or triage review threads and CI |
| **Delivery & Queue** | `pstack queue` | Drive an unattended one-PR-per-slice issue/PR queue across turns via persistent board + schedules |
| **Optimization & Meta** | `pstack correct` | Mine recurring agent mistakes (`>= 2` occurrences) from PR history into validators, types, or tests |
| **Optimization & Meta** | `pstack hillclimb` | Run sustained iterative metric optimization against a frozen measurement harness and stop predicate |
| **Optimization & Meta** | `pstack eval` / `pstack no-prose` / `pstack reflect` | Run blinded A/B skill evals, audit and ablate agent prose, or capture durable session learnings into skills |

Natural-language requests with `@pstack` (root-cause bug fixes, behavior-preserving refactors, performance bottlenecks, blast-radius proofs, throwaway prototypes, and read-only architecture investigations) automatically route to their matching playbooks.

## Why a Dedicated Adaptation

Upstream `pstack` ships 60 separate skill directories tailored to a local IDE checkout (`~/.cursor/plugins/`, local `git worktree` fan-out, multi-vendor model slugs, and local Bun watchers). Installing 60 top-level user skills into Gemini App bloats every turn's skill catalog and leaves broken references to local-only tools.

`gemini-pstack` consolidates the workflow into **one multi-file skill (`skills/pstack/`)** built around Gemini App's runtime boundaries:

- **Zero catalog bloat**: 1 top-level `SKILL.md` router plus on-demand `references/` loaded via `get_skill_resources`.
- **Single-read principles**: All 24 engineering principles (plus the TypeScript type-discipline table) live in one `references/principles.md` file instead of 24 fragmented micro-files.
- **Self-contained subagent contract**: Parent and child sandboxes do not share a filesystem, so `SKILL.md` inlines a 5-rule worker contract pasted directly into `invoke_subagent` prompts alongside a single-session fallback when `invoke_subagent` is unavailable.
- **Zero dangling references**: All 14 retained playbooks and 15 workflows resolve cleanly with `arena`, `deslop`, `no-comments`, `bugbot-triage`, `why`, `how`, `tdd`, `swarm`, `sharpen`, and `in-your-own-words` folded inline where needed.
- **4-tier cloud verification (`Prove It Works`)**: Prioritizes (L1) connected local bridge execution, (L2) cloud sandbox minimal repro slices, (L3) remote branch + GitHub Actions CI checks, and (L4) explicit `UNPROVEN AT RUNTIME` disclosure.
- **Safe PR defaults & lossless updates**: Defaults automated cloud PRs to `draft: true` unless explicitly requested otherwise, and stamps an `Installed baseline:` footer in `references/NOTICE.md` so `pstack update` can three-way merge upstream commits without wiping local customizations.

## Repository Layout

```text
.gitignore                                # Python bytecode and cache ignores
AGENTS.md                                 # Repo invariants for coding agents
INSTALL.md                                # Self-guided installer & doctor runbook for Gemini App
LICENSE                                   # MIT license
README.md                                 # Human-facing overview, one-liner install, and command guide
skills/pstack/
├── SKILL.md                              # Router, primitive map, worker contract, command table
└── references/
    ├── NOTICE.md                         # MIT notices, policy forks, and upstream commit baseline
    ├── gemini-tools.md                   # Gemini App harness tool contracts, fallbacks, and quirks
    ├── principles.md                     # All 24 principles + TypeScript type-discipline rules
    ├── playbooks/
    │   ├── autonomous-run.md             # Unattended multi-PR queue relay (bot & zero-bot repos)
    │   ├── babysit.md                    # Stateless GitHub MCP PR status + review-thread triage
    │   ├── bug-fix.md                    # Repro, binary-search root cause, minimal verified fix
    │   ├── eval.md                       # Preregistered, blinded skill/prompt evaluation and ablation
    │   ├── feature.md                    # Subsystem trace, architect, throughput checkpoint, delivery
    │   ├── hillclimb.md                  # Sustained iterative metric optimization loop with frozen harness
    │   ├── investigation.md              # Read-only code audit and trade-off analysis
    │   ├── multi-phase-plan.md           # Box-by-box multi-PR plan with dependency graph
    │   ├── opening-a-pr.md               # Deslop audit, 40-line structured body, draft-safe PR flow
    │   ├── pause-safely.md               # Explicit clean suspension at atomic boundaries + resume handoff
    │   ├── perf-issue.md                 # Baseline trace, 7 performance mantras, verified delta
    │   ├── prototype.md                  # Throwaway sandbox experiments to settle design forks
    │   ├── refactoring.md                # Pinned behavior contract, subtraction first, equivalence proof
    │   └── session-pickup.md             # Resume mid-task work from durable trails without redoing steps
    └── workflows/
        ├── architect.md                  # Data shapes, boundaries, rubric scoring, and grafting
        ├── benchmark-checklist.md        # 7-question measurement audit before reporting numbers
        ├── blast-radius.md               # 5-level certainty ladder and executable safety proof
        ├── correct.md                    # Mine recurring agent mistakes and encode structural checks
        ├── create-verification-skill.md  # Interview a repo and author a project-local verification skill
        ├── figure-it-out.md              # Custom auditable workflow when no narrow playbook fits
        ├── init.md                       # Repo onboarding, 0 -> 1 bootstrap, and doctor
        ├── interrogate.md                # 3-lens adversarial review gated on runnable repros
        ├── maintain-verification-skill.md # Source wave + live pass to fix verification-skill drift
        ├── no-prose.md                   # Agent prose audit, enforce-first cleanup, blinded ablation
        ├── reflect.md                    # Mine session trail for durable learnings into eval-gated skill edits
        ├── reframe.md                    # Domain vocabulary reframing, sharpening, and playback gate
        ├── show-me-your-work.md          # Persistent task.md board + append-only TSV decision log
        ├── update.md                     # Upstream commit check + diff3 3-way skill sync
        └── writing.md                    # Unslop prose filter + Diataxis/STE technical writing
tools/
└── validate.py                           # Structural, frontmatter, link, and style validator
tests/
└── test_validate.py                      # Unit tests for the validator, root docs, and packaged skill
```

## Local Development & Validation

Run the zero-dependency validator and unit test suite with Python 3.10+:

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

## License

MIT. Derived from [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) (`v0.15.51`, commit `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`). See [`LICENSE`](LICENSE) and [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md).
