# Gemini App Harness Tool Map

Concrete runtime contracts, fallbacks, and verified platform quirks for executing `pstack` inside Gemini App. Playbooks and workflows link here instead of repeating host constraints.

## 1. Progressive Discovery & MCP Activation

- **Deferred tools**: call `retriever:expand_tools` with exact function names copied verbatim from `<available_deferred_tools>` before invoking deferred tools (such as `gmail:search_threads`, `schedules:list`, `memory_view`, `memory_save`). For GitHub MCP deferred tools, locate the entry tagged `[GitHub MCP Server]` in the current turn's deferred list, copy its full runtime-scoped function name (`custom_mcp__<server_id>:<tool_name>`) verbatim without inventing `<server_id>` or using wildcard globs, pass that exact name to `retriever:expand_tools`, and invoke the tool with that same exact full name.
- **GitHub MCP turn scoping**: in plain chat turns where `@GitHub MCP Server` was not mentioned, GitHub MCP tools may be absent from the turn's tool list. Delegate read-only GitHub inspection to `invoke_subagent` with `@GitHub MCP Server` on line 1, and always start scheduled or delegated GitHub prompts with `@GitHub MCP Server`.
- **Single-session fallback**: when `invoke_subagent` is unavailable, execute read-only phases sequentially in the main session and run an independent L2 verification script before writing.

## 2. GitHub MCP Boundaries

- **Stateless reads and pushes**: shorthand names below (`get_file_contents`, `list_commits`, `get_commit`, `pull_request_read`, `create_branch`, `push_files`) refer to the `<tool_name>` suffix of the expanded `[GitHub MCP Server]` functions from Section 1 (always invoke them by their exact expanded full function name). Inspect code via `get_file_contents`, `list_commits`, `get_commit`, and `pull_request_read`; create branches with `create_branch` and push cohesive commits with `push_files`. Never force-push or auto-rebase from cloud.
- **Pagination**: paginate `pull_request_read(method="get_review_comments", perPage=100, after=...)` via `pageInfo.endCursor` and `get_reviews` via `perPage=100, page=...` until the final page.
- **Workflow OAuth limit**: `push_files` returns `403` on `.github/workflows/*` when the OAuth token lacks `workflow` scope. Push the remaining files cleanly and hand off the verified workflow YAML for local commit instead of retrying failed pushes.
- **Large generated diffs**: never call `get_commit(detail="full_patch")` on commits containing bundled outputs or lockfiles; inspect `detail="stats"` first and read source files with `get_file_contents`.

## 3. Subagents & Convergence Safety

- **Isolated sandboxes**: parent and child sessions do not share `/working_dir` files, and subagents cannot spawn nested subagents or choose custom model families.
- **Single-writer boundary**: keep `invoke_subagent` workers strictly read-only (pasting the `SKILL.md` Worker Contract). Perform all GitHub mutations, `artifacts/planner/task.md` writes, `schedules:*` calls, and `skills:update_skill` calls in the main session.
- **Convergence barrier**: never emit `ask_question` or write-confirmation cards while background subagents are active, or completion wakeups drop. On `<Automated subagent execution update>`, call `conversations:list(only_return_subagents=true)` first; if any sibling subagent remains `CONVERSATION_STATUS_ACTIVE`, stop immediately with no further tool calls and return the runtime wait token (deferring `view_file`/`write_to_file` board reconciliation until zero subagents remain active, since completed subagent transcripts remain readable via `conversations:read`).

## 4. Sandbox VM, Paths & Network Taint

- **Absolute paths vs user privacy**: `view_file` (`AbsolutePath`) and `write_to_file` (`TargetFile`) require full paths such as `/working_dir/<conversation_id>/artifacts/planner/task.md`, while user-facing replies must never expose raw `/working_dir/...` container paths.
- **L2 verification scratch**: stage reproducible slices, unit tests, and equivalence checks under `/tmp/pstack-verify/` and run them via `execute_bash`. Clean up scratch directories after handoff.
- **Gmail-to-network taint**: reading Gmail messages in a session can block outbound HTTP in `execute_bash` (`curl`, Python HTTP clients) and `google:browse`. Run L2 sandbox checks offline in pure Python and perform GitHub operations via GitHub MCP.

## 5. Persistent Session Board & Email Schedules

- **Mutable state on disk, schedules as stateless bells**: keep mutable checklists, PR targets, and cleanup gates in `artifacts/planner/task.md` (`references/workflows/show-me-your-work.md`), because `schedules:create_*` and `schedules:update_*` are blocked inside `<Automated scheduled action execution>` turns while `view_file`, `write_to_file`, `schedules:list`, and `schedules:mark_completed` remain available.
- **Schedule metadata contract**: `schedules:create_*` titles must be concise (at most 5 words, no punctuation). Pass `channels=["GEMINI_APP"]` and `statuses=["CONVERSATION_STATUS_ACTIVE"]` if falling back to `conversations:list` to confirm the current session ID.
- **Recall-first email filters & fail-closed retirement**: prefer broad, reliable `subject:` matching (for example `from:notifications@github.com -cc:push@noreply.github.com subject:("<owner>/<repo>" ("PR #<N>" OR "Run failed"))` or repo-wide `subject:"<owner>/<repo>"` when driving CI fixes or a sequential PR queue) over fragile negative or burst-suppression clauses that risk dropping real notifications. Never shrink filters on partial merges; `[x]` rows on `task.md` skip cleanly. Only call `schedules:mark_completed` after all four fail-closed preconditions and the explicit `## Session Cleanup Gates` target check in `references/workflows/show-me-your-work.md` pass.

## 6. Durable Memory & Multi-File Skills

- **Memory hygiene**: use `memory_view` / `memory_search` before `memory_save` so prior verified repo facts are preserved. Store durable benign engineering invariants only (never secrets, tokens, or unconsumed workflow defaults).
- **Multi-file skill names & updates**: use the short skill name (`pstack`) in frontmatter, `skills:save_skill`, and `skills:update_skill`, and the catalog-prefixed name (`user:pstack`) in `lookup_skills` and `get_skill_resources` (never expose `user:`/`system:` prefixes in user-facing prose). Always update multi-file skills via `skills:update_skill(name="<skill>", skill_dir="<abs_dir>")` after running the repository validator; passing `content` instead of `skill_dir` wipes bundled `references/` files.
