#!/usr/bin/env python3
"""Claude Code Stop hook — enforce the memory-doc red line via the harness.

The skill says "每次任务结束写 docs/memory/ 记忆文档", but a prose rule is only
a request. This hook makes it a gate: when Claude tries to stop, it blocks if no
`docs/memory/` file was written recently this session, and feeds the reminder
back so the agent writes one before finishing.

Wire it up in .claude/settings.json (see settings.snippet.json), pointing at the
absolute path of this file. Tune the freshness window with HARNESS_MEMORY_WINDOW
(seconds, default 1800). Set HARNESS_MEMORY_ENFORCE=0 to downgrade to advisory.

Stop-hook contract: exit 0 allows the stop; printing {"decision":"block",
"reason": ...} keeps the turn going. `stop_hook_active` guards against loops.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        data = {}

    # Avoid infinite loops: if we already blocked once this stop, let it through.
    if data.get("stop_hook_active"):
        return 0

    cwd = Path(data.get("cwd") or os.getcwd())
    window = int(os.environ.get("HARNESS_MEMORY_WINDOW", "1800"))
    enforce = os.environ.get("HARNESS_MEMORY_ENFORCE", "1") != "0"

    mem_dir = cwd / "docs" / "memory"
    now = time.time()
    fresh = mem_dir.is_dir() and any(
        f.is_file() and (now - f.stat().st_mtime) <= window
        for f in mem_dir.glob("*.md")
    )
    if fresh:
        return 0

    reason = (
        "Harness 红线未满足：本次任务结束前还没有写 docs/memory/ 记忆文档。"
        "请用系统命令取当前时间（date / Get-Date）创建 "
        "docs/memory/YYYY-MM-DD-HHmm-<topic>.md，记录用户需求、完成情况、"
        "验证证据、未完成事项和下一步，然后再结束。"
    )
    if enforce:
        print(json.dumps({"decision": "block", "reason": reason}))
        return 0
    print(reason, file=sys.stderr)  # advisory only
    return 0


if __name__ == "__main__":
    sys.exit(main())
