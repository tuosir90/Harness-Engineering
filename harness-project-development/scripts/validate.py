#!/usr/bin/env python3
"""Structure / eval / secret checks for the harness-project-development skill.

Run from anywhere:  python scripts/validate.py
Exit code 0 = all checks pass, 1 = at least one failure.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []
checks = 0


def check(cond: bool, msg: str) -> None:
    global checks
    checks += 1
    if not cond:
        errors.append(msg)


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    fm: dict[str, str] = {}
    for line in text[3:end].splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
    return fm


def check_skill_md() -> dict[str, str]:
    path = SKILL_ROOT / "SKILL.md"
    check(path.exists(), "SKILL.md is missing")
    if not path.exists():
        return {}
    fm = frontmatter(path.read_text(encoding="utf-8"))
    check(bool(fm.get("name")), "SKILL.md frontmatter missing `name`")
    check(bool(fm.get("description")), "SKILL.md frontmatter missing `description`")
    return fm


def check_reference_links() -> None:
    """Every `references/...md` path mentioned in SKILL.md must exist."""
    text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    for rel in sorted(set(re.findall(r"references/[\w./-]+\.md", text))):
        check((SKILL_ROOT / rel).exists(), f"SKILL.md references missing file: {rel}")


def check_evals(skill_name: str) -> None:
    path = SKILL_ROOT / "evals" / "evals.json"
    check(path.exists(), "evals/evals.json is missing")
    if not path.exists():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        check(False, f"evals.json does not parse: {exc}")
        return
    check(data.get("skill_name") == skill_name,
          f"evals.json skill_name '{data.get('skill_name')}' != SKILL.md name '{skill_name}'")
    evals = data.get("evals", [])
    check(isinstance(evals, list) and len(evals) > 0, "evals.json has no eval cases")
    seen_ids: set = set()
    for i, ev in enumerate(evals):
        for field in ("id", "prompt", "expected_output", "files"):
            check(field in ev, f"eval[{i}] missing field: {field}")
        eid = ev.get("id")
        check(eid not in seen_ids, f"eval id {eid} is duplicated")
        seen_ids.add(eid)


# Heuristic secret patterns. Placeholders like `KEY=...` must NOT trip these.
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}"), "JWT-like token"),
    (re.compile(r"mongodb(\+srv)?://[^\s:]+:[^\s@]+@"), "MongoDB URI with credentials"),
    (re.compile(r"sk-[A-Za-z0-9]{32,}"), "OpenAI-style secret key"),
    (re.compile(r"(?i)(secret|token|password|api[_-]?key)\s*[:=]\s*['\"][A-Za-z0-9/+]{24,}['\"]"),
     "hardcoded secret literal"),
]


def check_secrets() -> None:
    for path in SKILL_ROOT.rglob("*"):
        if path.is_dir() or path.suffix not in {".md", ".json", ".py"}:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue  # skip this script's own pattern strings
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat, label in SECRET_PATTERNS:
            if pat.search(text):
                rel = path.relative_to(SKILL_ROOT)
                check(False, f"possible {label} in {rel}")


def main() -> int:
    fm = check_skill_md()
    check_reference_links()
    check_evals(fm.get("name", ""))
    check_secrets()

    if errors:
        print(f"FAIL: {len(errors)} problem(s) across {checks} checks\n")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: all {checks} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
