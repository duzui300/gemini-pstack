"""Unit tests for tools/validate.py and the packaged skills/pstack skill."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.validate import EXPECTED_PRINCIPLES, check_markdown_hygiene, parse_frontmatter, validate_skill_dir

SKILL_DIR = REPO_ROOT / "skills" / "pstack"


class ValidateSkillTests(unittest.TestCase):
    def test_packaged_pstack_skill_passes_zero_errors(self) -> None:
        errors = validate_skill_dir(SKILL_DIR)
        self.assertEqual(errors, [])

    def test_expected_file_inventory(self) -> None:
        files = sorted(p.relative_to(SKILL_DIR).as_posix() for p in SKILL_DIR.rglob("*") if p.is_file())
        self.assertEqual(len(files), 20)
        self.assertIn("SKILL.md", files)
        self.assertIn("references/principles.md", files)
        self.assertIn("references/NOTICE.md", files)
        playbooks = [f for f in files if f.startswith("references/playbooks/")]
        workflows = [f for f in files if f.startswith("references/workflows/")]
        self.assertEqual(len(playbooks), 9)
        self.assertEqual(len(workflows), 8)
        self.assertEqual(len(EXPECTED_PRINCIPLES), 24)

    def test_detects_em_dash_hr_unclosed_fence_and_bad_python(self) -> None:
        lines = [
            "# Heading",
            "",
            "Paragraph with forbidden — dash.",
            "- item without blank line before list",
            "",
            "- - -",
            "",
            "```python",
            "def broken(:",
            "```",
            "",
            "```sh",
            "echo unclosed",
        ]
        errs = check_markdown_hygiene("sample.md", lines)
        self.assertTrue(any("em-dash" in e for e in errs), errs)
        self.assertTrue(any("missing blank line before list" in e for e in errs), errs)
        self.assertTrue(any("horizontal rule" in e for e in errs), errs)
        self.assertTrue(any("invalid Python snippet" in e for e in errs), errs)
        self.assertTrue(any("unclosed fenced code block" in e for e in errs), errs)

    def test_ignores_lists_and_hr_inside_code_fences(self) -> None:
        lines = [
            "# Heading",
            "",
            "```markdown",
            "Paragraph inside fence",
            "- list inside fence needs no blank line",
            "---",
            "```",
            "",
            "- valid list after fence with blank line",
        ]
        self.assertEqual(check_markdown_hygiene("fenced.md", lines), [])

    def test_rejects_multiline_or_emdash_frontmatter(self) -> None:
        raw = "---\nname: pstack\ndescription: |\n  bad — block\n---\n# pstack\n"
        _, _, _, errs = parse_frontmatter(raw)
        self.assertTrue(any("block scalar" in e for e in errs), errs)
        self.assertTrue(any("em-dash" in e for e in errs), errs)

    def test_detects_broken_reference_orphan_and_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            copy_dir = Path(tmp) / "pstack"
            shutil.copytree(SKILL_DIR, copy_dir)

            orphan_a = copy_dir / "references" / "workflows" / "orphan-a.md"
            orphan_b = copy_dir / "references" / "workflows" / "orphan-b.md"
            orphan_a.write_text("# Orphan A\n\nSee `references/workflows/orphan-b.md`.\n", encoding="utf-8")
            orphan_b.write_text("# Orphan B\n\nSee `references/workflows/orphan-a.md`.\n", encoding="utf-8")
            link_path = copy_dir / "references" / "escape.md"
            link_path.symlink_to(orphan_a)

            skill_md = copy_dir / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8")
                + "\nSee `references/workflows/missing.md`, `references/./principles.md`, and `references/playbooks/../workflows/architect.md`.\n",
                encoding="utf-8",
            )

            errs = validate_skill_dir(copy_dir)
            self.assertTrue(any("missing.md" in e for e in errs), errs)
            self.assertTrue(any("non-normalized" in e for e in errs), errs)
            self.assertTrue(any("orphan-a.md" in e for e in errs), errs)
            self.assertTrue(any("orphan-b.md" in e for e in errs), errs)
            self.assertTrue(any("symlinks are not allowed" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
