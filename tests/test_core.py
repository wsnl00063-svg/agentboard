import json
import os
import tempfile
import unittest

from agentboard import Recorder, load_events, summarize, validate_event
from agentboard.demo import generate
from agentboard.report import render_html


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "e.jsonl")

    def tearDown(self):
        self.dir.cleanup()

    def test_validate(self):
        self.assertEqual(validate_event({"ts": "x", "agent": "a", "task": "t", "step": "s"}), [])
        self.assertTrue(validate_event({"ts": "x"}))
        self.assertTrue(validate_event({"ts": "x", "agent": "a", "task": "t", "step": "s", "status": "boom"}))
        self.assertTrue(validate_event({"ts": "x", "agent": "a", "task": "t", "step": "s", "duration_ms": -1}))

    def test_bad_lines_skipped_or_strict(self):
        with open(self.path, "w") as fh:
            fh.write('{"ts":"2026-01-01T00:00:00","agent":"a","task":"t","step":"s"}\nnot json\n# comment\n')
        self.assertEqual(len(load_events(self.path)), 1)
        with self.assertRaises(ValueError):
            load_events(self.path, strict=True)

    def test_summary_numbers(self):
        rec = Recorder(self.path, "a", "t")
        rec.log("s1", duration_ms=100, tokens=10)
        rec.log("s2", "error", duration_ms=300, tokens=5, note="x")
        s = summarize(load_events(self.path))
        self.assertEqual(s["total_steps"], 2)
        self.assertEqual(s["by_status"]["error"], 1)
        self.assertEqual(s["success_rate"], 0.5)
        self.assertEqual(s["total_tokens"], 15)
        self.assertEqual(s["agents"]["a"]["p95_ms"], 300.0)

    def test_recorder_step_logs_error_and_reraises(self):
        rec = Recorder(self.path, "a", "t")
        with self.assertRaises(RuntimeError):
            with rec.step("boom"):
                raise RuntimeError("bad")
        ev = load_events(self.path)[0]
        self.assertEqual(ev.status, "error")
        self.assertIn("RuntimeError", ev.note)

    def test_empty_summary(self):
        self.assertEqual(summarize([])["success_rate"], 1.0)

    def test_html_escapes_script_close(self):
        rec = Recorder(self.path, "a", "t")
        rec.log("s", "error", note="</script><b>x</b>")
        html = render_html(load_events(self.path))
        payload = html.split("const DATA = ", 1)[1].split(";\nconst I18N", 1)[0]
        self.assertNotIn("</script>", payload)
        json.loads(payload.replace("<\\/", "</"))

    def test_demo_is_deterministic_and_valid(self):
        other = os.path.join(self.dir.name, "o.jsonl")
        generate(self.path, seed=1)
        generate(other, seed=1)
        self.assertEqual(open(self.path).read(), open(other).read())
        self.assertEqual(len(load_events(self.path, strict=True)), 60)


if __name__ == "__main__":
    unittest.main()
