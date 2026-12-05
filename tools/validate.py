#!/usr/bin/env python3
"""Deterministic validator for the gemini-pstack multi-file skill."""

from __future__ import annotations

import argparse
import ast
from collections import deque
import os
import re
import sys
from pathlib import Path

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOOL_PREFIX_RE = re.compile(r"^[a-z0-9_]+$")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
THEMATIC_BREAK_RE = re.compile(
    r"^ {0,3}(?:-[ \t]*){3,}$|^ {0,3}(?:\*[ \t]*){3,}$|^ {0,3}(?:_[ \t]*){3,}$"
)
LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+\.)\s+")
IND_LIST_ITEM_RE = re.compile(r"^\s+(?:[-*+]|\d+\.)\s+")
REF_PATH_RE = re.compile(r"(?<![A-Za-z0-9_./-])(references/[A-Za-z0-9_./-]+)")
HEADING_H3_RE = re.compile(r"^###\s+(.+?)\s*$")

ALLOWED_FRONTMATTER_KEYS = {"name", "description", "allowed-tools"}

FORBIDDEN_DANGLING_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("~/.cursor path", re.compile(r"~/\.cursor")),
    ("/deslop command", re.compile(r"(?<![A-Za-z0-9_-])/deslop\b")),
    ("control-ui/cli skill", re.compile(r"\bcontrol-(?:ui|cli)\b")),
    ("watch-pr script", re.compile(r"\bwatch-pr\b")),
    ("bugbot-triage.md path", re.compile(r"\bbugbot-triage\.md\b")),
    ("scripts/log.sh path", re.compile(r"\bscripts/log\.sh\b")),
    ("agent-transcripts path", re.compile(r"\bagent-transcripts\b")),
    ("poteto-agent type", re.compile(r"\bpoteto-agent\b")),
    ("comment-sicko type", re.compile(r"\bcomment-sicko\b")),
    ("origin pr CLI", re.compile(r"\borigin pr\b")),
    ("Claude model slug", re.compile(r"\bclaude-(?:opus|fable)-")),
    ("pstack-models sheet", re.compile(r"\bpstack-models\b")),
    ("hillclimb.md link", re.compile(r"\bhillclimb\.md\b")),
    ("parent-escape ../ path", re.compile(r"\.\./(?:playbooks|workflows|references|benchmark-checklist)/")),
)

EXPECTED_PRINCIPLES: tuple[str, ...] = (
    "Laziness Protocol",
    "Foundational Thinking",
    "Redesign from First Principles",
    "Attack the Premise",
    "Subtract Before You Add",
    "Minimize Reader Load",
    "Outcome-Oriented Execution",
    "Experience First",
    "Exhaust the Design Space",
    "Build the Lever",
    "Model the Domain",
    "Boundary Discipline",
    "Type System Discipline",
    "Make Operations Idempotent",
    "Migrate Callers Then Delete Legacy APIs",
    "Separate Before Serializing Shared State",
    "Prove It Works",
    "Fix Root Causes",
    "Sequence Work into Verifiable Units",
    "Test Behavior, Not Implementation",
    "Explain the Number",
    "Guard the Context Window",
    "Never Block on the Human",
    "Encode Lessons in Structure",
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str], int, list[str]]:
    """Parse single-line YAML frontmatter and return (fields, body_lines, body_start_line, errors)."""
    errors: list[str] = []
    if text.startswith("\ufeff"):
        errors.append("SKILL.md:1: UTF-8 BOM is not allowed before YAML frontmatter")
        text = text.lstrip("\ufeff")

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, lines, 1, errors + ["SKILL.md:1: must begin with YAML frontmatter delimiter '---'"]

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, lines, 1, errors + ["SKILL.md: YAML frontmatter is missing closing '---'"]

    fields: dict[str, str] = {}
    for line_no, raw in enumerate(lines[1:end_idx], start=2):
        if "\u2014" in raw or "\u2013" in raw:
            errors.append(f"SKILL.md:{line_no}: forbidden em-dash or en-dash character in frontmatter")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw[0].isspace():
            errors.append(f"SKILL.md:{line_no}: nested or multiline YAML frontmatter is not supported")
            continue
        if ":" not in raw:
            errors.append(f"SKILL.md:{line_no}: invalid frontmatter line: {raw!r}")
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in ("|", ">", "|-", ">-"):
            errors.append(f"SKILL.md:{line_no}: YAML block scalar {val!r} is not supported in frontmatter")
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        if key in fields:
            errors.append(f"SKILL.md:{line_no}: duplicate frontmatter key {key!r}")
        fields[key] = val

    return fields, lines[end_idx + 1 :], end_idx + 2, errors


def analyze_fences(
    lines: list[str], start_line_no: int = 1
) -> tuple[list[tuple[int, str, bool]], list[tuple[int, str, list[str]]], int | None]:
    """Parse CommonMark code fences.

    Returns (unfenced_rows, code_blocks, unclosed_fence_line_no).
    code_blocks entries are (open_line_no, info_lang, block_lines).
    """
    out: list[tuple[int, str, bool]] = []
    blocks: list[tuple[int, str, list[str]]] = []
    fence_char: str | None = None
    fence_len = 0
    fence_open_line: int | None = None
    fence_lang = ""
    cur_block: list[str] = []

    for offset, line in enumerate(lines):
        line_no = start_line_no + offset
        if fence_char is None:
            m = FENCE_OPEN_RE.match(line)
            if m:
                marker, info = m.group(1), m.group(2)
                if marker[0] == "`" and "`" in info:
                    out.append((line_no, line, False))
                    continue
                fence_char = marker[0]
                fence_len = len(marker)
                fence_open_line = line_no
                fence_lang = info.strip().split()[0].lower() if info.strip() else ""
                cur_block = []
                out.append((line_no, "", True))
                continue
            out.append((line_no, line, False))
        else:
            stripped = line.lstrip(" ")
            if (len(line) - len(stripped)) <= 3 and stripped.startswith(fence_char * fence_len):
                rest = stripped.lstrip(fence_char)
                if rest.strip() == "":
                    assert fence_open_line is not None
                    blocks.append((fence_open_line, fence_lang, cur_block))
                    fence_char = None
                    fence_len = 0
                    fence_open_line = None
                    fence_lang = ""
                    cur_block = []
                    out.append((line_no, "", True))
                    continue
            cur_block.append(line)
            out.append((line_no, "", True))

    return out, blocks, fence_open_line


def iter_unfenced_lines(lines: list[str], start_line_no: int = 1) -> list[tuple[int, str, bool]]:
    """Return (line_no, text, is_fence_line) for lines outside CommonMark code fences."""
    out, _, _ = analyze_fences(lines, start_line_no=start_line_no)
    return out


def check_markdown_hygiene(rel_path: str, lines: list[str], start_line_no: int = 1) -> list[str]:
    """Validate dash bans, horizontal-rule bans, code fences, Python snippets, and list spacing."""
    errors: list[str] = []

    for offset, raw in enumerate(lines):
        line_no = start_line_no + offset
        if "\u2014" in raw or "\u2013" in raw:
            errors.append(f"{rel_path}:{line_no}: forbidden em-dash or en-dash character found")

    unfenced, blocks, unclosed_line = analyze_fences(lines, start_line_no=start_line_no)
    if unclosed_line is not None:
        errors.append(f"{rel_path}:{unclosed_line}: unclosed fenced code block")

    for block_line, lang, block_lines in blocks:
        if lang in ("python", "py", "python3"):
            try:
                ast.parse("\n".join(block_lines), filename=f"{rel_path}:{block_line}")
            except SyntaxError as exc:
                errors.append(f"{rel_path}:{block_line}: invalid Python snippet: {exc.msg} (line {exc.lineno})")

    in_list = False
    for idx, (line_no, line, is_fence) in enumerate(unfenced):
        if is_fence:
            in_list = False
            continue

        stripped = line.strip()
        if stripped == "":
            in_list = False
            continue

        if THEMATIC_BREAK_RE.match(line):
            errors.append(f"{rel_path}:{line_no}: forbidden horizontal rule {stripped!r}")
            in_list = False
            continue

        is_top_item = bool(LIST_ITEM_RE.match(line))
        is_indented_item = bool(IND_LIST_ITEM_RE.match(line))

        if is_top_item:
            if idx > 0 and not in_list:
                prev_line = unfenced[idx - 1][1]
                prev_is_fence = unfenced[idx - 1][2]
                if prev_is_fence or prev_line.strip() != "":
                    errors.append(f"{rel_path}:{line_no}: missing blank line before list item")
            in_list = True
        elif is_indented_item:
            if not in_list:
                prev_line = unfenced[idx - 1][1] if idx > 0 else ""
                prev_is_fence = unfenced[idx - 1][2] if idx > 0 else False
                if idx > 0 and (prev_is_fence or prev_line.strip() != ""):
                    errors.append(f"{rel_path}:{line_no}: missing blank line before indented list")
            in_list = True
        elif in_list and line.startswith(("  ", "\t")):
            in_list = True
        else:
            in_list = False

    return errors


def collect_skill_files(resolved_root: Path) -> tuple[list[Path], list[str]]:
    """Walk the skill tree without following symlinks and reject symlinks or non-markdown files."""
    files: list[Path] = []
    errors: list[str] = []

    if resolved_root.is_symlink():
        return [], [f"Skill root must not be a symlink: {resolved_root}"]

    for cur_root, dirnames, filenames in os.walk(resolved_root, followlinks=False):
        cur_path = Path(cur_root)
        dirnames.sort()
        filenames.sort()

        kept_dirs: list[str] = []
        for dname in dirnames:
            dpath = cur_path / dname
            rel = dpath.relative_to(resolved_root).as_posix()
            if dpath.is_symlink():
                errors.append(f"{rel}: symlinks are not allowed inside skill directory")
            elif dname.startswith(".") or dname == "__pycache__":
                errors.append(f"{rel}: hidden or cache directory not allowed inside skill directory")
            else:
                kept_dirs.append(dname)
        dirnames[:] = kept_dirs

        for fname in filenames:
            fpath = cur_path / fname
            rel = fpath.relative_to(resolved_root).as_posix()
            if fpath.is_symlink():
                errors.append(f"{rel}: symlinks are not allowed inside skill directory")
                continue
            if fname.startswith("."):
                errors.append(f"{rel}: hidden file not allowed inside skill directory")
                continue
            if fpath.suffix != ".md":
                errors.append(f"{rel}: unexpected non-markdown file inside skill directory")
                continue
            files.append(fpath)

    return sorted(files), errors


def validate_skill_dir(skill_dir: Path) -> list[str]:
    """Validate the complete multi-file skill directory and return any errors."""
    if skill_dir.is_symlink():
        return [f"Skill directory must not be a symlink: {skill_dir}"]

    resolved_root = skill_dir.resolve()
    if not resolved_root.is_dir():
        return [f"Skill directory does not exist: {skill_dir}"]

    md_files, walk_errors = collect_skill_files(resolved_root)
    errors: list[str] = list(walk_errors)

    skill_md = resolved_root / "SKILL.md"
    if not skill_md.is_file() or skill_md.is_symlink():
        return errors + [f"Missing required SKILL.md in {skill_dir}"]

    raw_skill = skill_md.read_text(encoding="utf-8")
    all_lines = raw_skill.splitlines()
    if len(all_lines) >= 500:
        errors.append(f"SKILL.md has {len(all_lines)} lines (must be < 500)")

    fields, body_lines, body_start_line, fm_errors = parse_frontmatter(raw_skill)
    errors.extend(fm_errors)

    name = fields.get("name", "")
    if not name:
        errors.append("SKILL.md frontmatter missing required 'name'")
    else:
        if not SKILL_NAME_RE.match(name) or len(name) > 64 or len(name.split("-")) > 5:
            errors.append(f"Invalid skill name {name!r}")
        if name != resolved_root.name:
            errors.append(f"Skill name {name!r} must match directory name {resolved_root.name!r}")

    desc = fields.get("description", "")
    if not desc:
        errors.append("SKILL.md frontmatter missing required 'description'")
    elif len(desc) >= 1024:
        errors.append(f"SKILL.md description length {len(desc)} must be < 1024 chars")

    unknown_keys = sorted(set(fields) - ALLOWED_FRONTMATTER_KEYS)
    for bad_key in unknown_keys:
        errors.append(f"SKILL.md frontmatter contains unsupported key {bad_key!r}")

    if "allowed-tools" in fields:
        tokens = fields["allowed-tools"].split()
        if not tokens:
            errors.append("SKILL.md 'allowed-tools' must be omitted when empty")
        for tok in tokens:
            if not TOOL_PREFIX_RE.match(tok):
                errors.append(
                    f"SKILL.md 'allowed-tools' entry {tok!r} must be a tool prefix without colons"
                )

    if not "".join(body_lines).strip():
        errors.append("SKILL.md body is empty")

    errors.extend(check_markdown_hygiene("SKILL.md", body_lines, start_line_no=body_start_line))

    edges: dict[Path, set[Path]] = {p.resolve(): set() for p in md_files}

    for md_file in md_files:
        rel = md_file.relative_to(resolved_root).as_posix()
        text = md_file.read_text(encoding="utf-8")
        lines = text.splitlines()

        if rel != "SKILL.md":
            if text.startswith("\ufeff"):
                errors.append(f"{rel}:1: UTF-8 BOM is not allowed")
            errors.extend(check_markdown_hygiene(rel, lines, start_line_no=1))

        if rel != "references/NOTICE.md":
            for label, pattern in FORBIDDEN_DANGLING_PATTERNS:
                for line_no, line in enumerate(lines, start=1):
                    if pattern.search(line):
                        errors.append(f"{rel}:{line_no}: forbidden {label} reference")

        scan_lines = body_lines if rel == "SKILL.md" else lines
        scan_start = body_start_line if rel == "SKILL.md" else 1
        for line_no, unfenced_line, is_fence in iter_unfenced_lines(scan_lines, start_line_no=scan_start):
            if is_fence:
                continue
            # Mask template placeholders such as references/playbooks/<name>.md before scanning concrete paths
            cleaned_line = re.sub(r"references/[A-Za-z0-9_./-]*<[^>]+>[A-Za-z0-9_./-]*", "", unfenced_line)
            for match in REF_PATH_RE.finditer(cleaned_line):
                ref_str = match.group(1).rstrip(".")
                raw_parts = ref_str.rstrip("/").split("/")
                if any(seg in ("", ".", "..") for seg in raw_parts):
                    errors.append(f"{rel}:{line_no}: non-normalized reference path {ref_str!r}")
                    continue
                candidate = resolved_root.joinpath(*raw_parts)
                if candidate.is_symlink():
                    errors.append(f"{rel}:{line_no}: symlink target not allowed {ref_str!r}")
                    continue
                target = candidate.resolve()
                if not target.is_relative_to(resolved_root):
                    errors.append(f"{rel}:{line_no}: reference escapes skill root: {ref_str}")
                    continue
                if ref_str.endswith("/"):
                    if not target.is_dir():
                        errors.append(f"{rel}:{line_no}: broken directory reference {ref_str!r}")
                else:
                    if not target.is_file():
                        errors.append(f"{rel}:{line_no}: broken file reference {ref_str!r}")
                    else:
                        edges[md_file.resolve()].add(target)

    reachable: set[Path] = {skill_md.resolve()}
    queue: deque[Path] = deque([skill_md.resolve()])
    while queue:
        cur = queue.popleft()
        for nxt in edges.get(cur, ()):
            if nxt not in reachable:
                reachable.add(nxt)
                queue.append(nxt)

    all_skill_md = {p.resolve() for p in md_files}
    for orphan in sorted(p.relative_to(resolved_root).as_posix() for p in (all_skill_md - reachable)):
        errors.append(f"Unreachable file from SKILL.md: {orphan}")

    principles_path = resolved_root / "references" / "principles.md"
    if not principles_path.is_file():
        errors.append("Missing required references/principles.md")
    else:
        p_text = principles_path.read_text(encoding="utf-8")
        found_headings = [
            m.group(1)
            for _, line, is_fence in iter_unfenced_lines(p_text.splitlines())
            if not is_fence and (m := HEADING_H3_RE.match(line))
        ]
        if tuple(found_headings) != EXPECTED_PRINCIPLES:
            missing = [p for p in EXPECTED_PRINCIPLES if p not in found_headings]
            extra = [p for p in found_headings if p not in EXPECTED_PRINCIPLES]
            if missing:
                errors.append(f"references/principles.md missing principles: {missing}")
            if extra:
                errors.append(f"references/principles.md unexpected H3 headings: {extra}")
            if not missing and not extra:
                errors.append("references/principles.md principle order differs from SKILL.md index")

        for principle in EXPECTED_PRINCIPLES:
            if f"`{principle}`" not in raw_skill:
                errors.append(f"SKILL.md index missing backticked principle {principle!r}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the packaged pstack skill directory.")
    default_dir = Path(__file__).resolve().parent.parent / "skills" / "pstack"
    parser.add_argument(
        "skill_dir",
        nargs="?",
        type=Path,
        default=default_dir,
        help="Path to skills/pstack directory (defaults to repo skills/pstack)",
    )
    args = parser.parse_args(argv)

    errors = validate_skill_dir(args.skill_dir)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    md_count = sum(1 for p in args.skill_dir.resolve().rglob("*.md") if p.is_file())
    print(f"OK: {args.skill_dir} passed all checks ({md_count} markdown files verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
