"""Tiny helper so any agent / script can emit events with two lines of code."""

from __future__ import annotations

import json
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone


class Recorder:
    """Append events to a JSONL file.

    >>> rec = Recorder("run.jsonl", agent="researcher", task="digest")
    >>> with rec.step("fetch_sources", tokens=0):
    ...     do_work()
    """

    def __init__(self, path: str, agent: str, task: str):
        self.path, self.agent, self.task = path, agent, task
        self._lock = threading.Lock()

    def log(self, step: str, status: str = "ok", duration_ms: int = 0,
            tokens: int = 0, note: str = "", **extra) -> dict:
        event = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "agent": self.agent, "task": self.task, "step": step,
            "status": status, "duration_ms": int(duration_ms),
            "tokens": int(tokens), "note": note, **extra,
        }
        with self._lock, open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    @contextmanager
    def step(self, step: str, tokens: int = 0, **extra):
        """Time a block; logs "error" (and re-raises) if it throws."""
        start = time.perf_counter()
        try:
            yield
        except Exception as exc:
            self.log(step, "error", (time.perf_counter() - start) * 1000,
                     tokens, note=f"{type(exc).__name__}: {exc}"[:300], **extra)
            raise
        else:
            self.log(step, "ok", (time.perf_counter() - start) * 1000, tokens, **extra)
