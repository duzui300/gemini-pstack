# AGENTS.md

## Invariants

- Keep `skills/pstack/` self-contained as a single Gemini App multi-file skill (`SKILL.md` + `references/`). Do not split principles or playbooks into separate top-level skills.
- Write all bundled file references relative to `skills/pstack/` (for example, `references/playbooks/feature.md`) because Gemini App `get_skill_resources` resolves paths from the skill root, never relative to nested subdirectories.
- Keep `skills/pstack/references/principles.md` structurally aligned with upstream `cursor/plugins/pstack` (`EXPECTED_PRINCIPLES` order) so upstream diffs stay easy to audit; concentrate Gemini App runtime adaptations in `skills/pstack/SKILL.md` and the playbooks/workflows.
- Enforce formatting and cross-reference rules in `tools/validate.py` rather than adding repetitive prose reminders.

## Verification

Run both commands before committing:

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```
