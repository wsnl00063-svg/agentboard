"""Command line interface: demo / summary / html / validate."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import load_events, summarize
from .demo import generate
from .report import render_html


def _fmt_ms(ms: float) -> str:
    return f"{ms / 1000:.1f}s" if ms >= 1000 else f"{int(ms)}ms"


def cmd_summary(args) -> int:
    events = load_events(args.file)
    s = summarize(events)
    if args.json:
        print(json.dumps(s, ensure_ascii=False, indent=2))
        return 0
    print(f"steps {s['total_steps']}  success {s['success_rate']:.1%}  "
          f"tokens {s['total_tokens']:,}  p50 {_fmt_ms(s['p50_ms'])}  p95 {_fmt_ms(s['p95_ms'])}")
    print(f"{'agent':<14}{'steps':>6}{'errors':>8}{'ok%':>8}{'p95':>9}{'tokens':>10}")
    for name, a in s["agents"].items():
        print(f"{name:<14}{a['steps']:>6}{a['errors']:>8}{a['success_rate']:>8.0%}"
              f"{_fmt_ms(a['p95_ms']):>9}{a['tokens']:>10,}")
    return 0


def cmd_html(args) -> int:
    events = load_events(args.file)
    if not events:
        print("no valid events found", file=sys.stderr)
        return 1
    html = render_html(events, title=args.title)
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"wrote {args.output} ({len(events)} events)")
    return 0


def cmd_demo(args) -> int:
    n = generate(args.output, runs=args.runs, seed=args.seed)
    print(f"wrote {n} synthetic events to {args.output}")
    return 0


def cmd_validate(args) -> int:
    try:
        events = load_events(args.file, strict=True)
    except ValueError as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    print(f"OK: {len(events)} events")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="agentboard", description="Dashboard for AI agent run logs (JSONL).")
    p.add_argument("--version", action="version", version=f"agentboard {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("summary", help="print stats in the terminal")
    s.add_argument("file")
    s.add_argument("--json", action="store_true", help="machine readable output")
    s.set_defaults(func=cmd_summary)

    h = sub.add_parser("html", help="build a single-file HTML report")
    h.add_argument("file")
    h.add_argument("-o", "--output", default="agentboard.html")
    h.add_argument("--title", default="agentboard")
    h.set_defaults(func=cmd_html)

    d = sub.add_parser("demo", help="generate synthetic demo data")
    d.add_argument("-o", "--output", default="demo.jsonl")
    d.add_argument("--runs", type=int, default=4)
    d.add_argument("--seed", type=int, default=7)
    d.set_defaults(func=cmd_demo)

    v = sub.add_parser("validate", help="strictly validate a JSONL file")
    v.add_argument("file")
    v.set_defaults(func=cmd_validate)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
