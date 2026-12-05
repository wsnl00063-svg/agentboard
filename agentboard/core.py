"""Event schema, loading and statistics. Standard library only."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from typing import Iterable, Iterator

STATUSES = ("ok", "error", "skipped")


@dataclass
class Event:
    """One step an agent took.

    ts           ISO-8601 timestamp of the step start (UTC recommended)
    agent        agent name, e.g. "researcher"
    task         task / run label, e.g. "weekly-digest"
    step         what the agent did, e.g. "fetch_sources"
    status       "ok" | "error" | "skipped"
    duration_ms  how long it took
    tokens       optional token usage
    note         optional free text (error message, summary...)
    """

    ts: str
    agent: str
    task: str
    step: str
    status: str = "ok"
    duration_ms: int = 0
    tokens: int = 0
    note: str = ""
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def validate_event(raw: dict) -> list[str]:
    """Return a list of human readable problems (empty list = valid)."""
    problems = []
    if not isinstance(raw, dict):
        return ["event must be a JSON object"]
    for key in ("ts", "agent", "task", "step"):
        if not isinstance(raw.get(key), str) or not raw.get(key):
            problems.append(f"missing or empty string field: {key}")
    if raw.get("status", "ok") not in STATUSES:
        problems.append(f"status must be one of {STATUSES}")
    for key in ("duration_ms", "tokens"):
        v = raw.get(key, 0)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
            problems.append(f"{key} must be a non-negative number")
    return problems


def load_events(path: str, strict: bool = False) -> list[Event]:
    """Load a JSONL file. Bad lines are skipped unless strict=True."""
    events: list[Event] = []
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as exc:
                if strict:
                    raise ValueError(f"{path}:{lineno}: invalid JSON ({exc})") from exc
                continue
            problems = validate_event(raw)
            if problems:
                if strict:
                    raise ValueError(f"{path}:{lineno}: " + "; ".join(problems))
                continue
            known = {k: raw[k] for k in Event.__dataclass_fields__ if k in raw and k != "extra"}
            extra = {k: v for k, v in raw.items() if k not in Event.__dataclass_fields__}
            events.append(Event(**known, extra=extra))
    events.sort(key=lambda e: e.ts)
    return events


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, math.ceil(pct / 100 * len(ordered)) - 1))
    return float(ordered[k])


def summarize(events: Iterable[Event]) -> dict:
    """Aggregate statistics used by both the CLI and the HTML report."""
    events = list(events)
    total = len(events)
    by_status = {s: 0 for s in STATUSES}
    agents: dict[str, dict] = {}
    for e in events:
        by_status[e.status] = by_status.get(e.status, 0) + 1
        a = agents.setdefault(
            e.agent, {"steps": 0, "errors": 0, "tokens": 0, "duration_ms": 0, "durations": []}
        )
        a["steps"] += 1
        a["errors"] += e.status == "error"
        a["tokens"] += e.tokens
        a["duration_ms"] += e.duration_ms
        a["durations"].append(e.duration_ms)
    per_agent = {
        name: {
            "steps": a["steps"],
            "errors": a["errors"],
            "tokens": a["tokens"],
            "total_ms": a["duration_ms"],
            "p50_ms": _percentile(a["durations"], 50),
            "p95_ms": _percentile(a["durations"], 95),
            "success_rate": round(1 - a["errors"] / a["steps"], 4) if a["steps"] else 1.0,
        }
        for name, a in sorted(agents.items())
    }
    durations = [e.duration_ms for e in events]
    return {
        "total_steps": total,
        "by_status": by_status,
        "success_rate": round(1 - by_status["error"] / total, 4) if total else 1.0,
        "total_tokens": sum(e.tokens for e in events),
        "total_ms": sum(durations),
        "p50_ms": _percentile(durations, 50),
        "p95_ms": _percentile(durations, 95),
        "agents": per_agent,
        "tasks": sorted({e.task for e in events}),
        "first_ts": events[0].ts if events else None,
        "last_ts": events[-1].ts if events else None,
    }
