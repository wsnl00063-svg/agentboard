"""Render a self-contained HTML report (no network, no external assets)."""

from __future__ import annotations

import json
from importlib import resources

from .core import Event, summarize


def render_html(events: list[Event], title: str = "agentboard") -> str:
    template = resources.files("agentboard").joinpath("template.html").read_text(encoding="utf-8")
    payload = {
        "title": title,
        "summary": summarize(events),
        "events": [e.to_dict() for e in events],
    }
    # "</" would let event text close the <script> tag early -> escape it.
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return template.replace("/*__DATA__*/null", data)
