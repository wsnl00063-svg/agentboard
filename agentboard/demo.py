"""Deterministic synthetic demo data (no real data involved)."""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone

PLAN = {
    "planner": ["read_brief", "split_tasks", "assign_workers"],
    "researcher": ["search_web", "fetch_pages", "extract_facts", "cross_check"],
    "coder": ["scaffold_repo", "write_module", "write_tests", "run_tests", "fix_failures"],
    "reviewer": ["lint", "security_scan", "write_review"],
}
ERRORS = {
    "fetch_pages": "HTTP 429 from upstream, retry later",
    "run_tests": "2 tests failed in test_parser.py",
    "security_scan": "3 findings above severity threshold",
}


def generate(path: str, runs: int = 4, seed: int = 7) -> int:
    rng = random.Random(seed)
    t = datetime(2026, 1, 15, 9, 0, 0, tzinfo=timezone.utc)
    count = 0
    with open(path, "w", encoding="utf-8") as fh:
        for run in range(runs):
            task = ["weekly-digest", "release-notes", "docs-refresh", "bug-triage"][run % 4]
            for agent, steps in PLAN.items():
                for step in steps:
                    dur = int(rng.lognormvariate(7.2, 0.7))
                    failed = step in ERRORS and rng.random() < 0.28
                    skipped = (not failed) and rng.random() < 0.04
                    ev = {
                        "ts": t.isoformat(timespec="seconds"),
                        "agent": agent, "task": task, "step": step,
                        "status": "error" if failed else "skipped" if skipped else "ok",
                        "duration_ms": 0 if skipped else dur,
                        "tokens": 0 if skipped else int(rng.uniform(300, 6500)),
                        "note": ERRORS[step] if failed else "",
                    }
                    fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
                    count += 1
                    t += timedelta(milliseconds=ev["duration_ms"] + rng.randint(200, 2500))
            t += timedelta(minutes=rng.randint(20, 90))
    return count
