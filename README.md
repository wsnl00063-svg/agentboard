<div align="center">

# agentboard

**See what your AI agents actually did — in one self-contained HTML file.**
**一个文件，看清你的 AI 代理到底干了什么。**

[English](#english) · [中文](#中文)

[![ci](https://github.com/wsnl00063-svg/agentboard/actions/workflows/ci.yml/badge.svg)](https://github.com/wsnl00063-svg/agentboard/actions/workflows/ci.yml)
[Live demo](https://wsnl00063-svg.github.io/agentboard/) · [在线演示](https://wsnl00063-svg.github.io/agentboard/)

![dark theme](docs/screenshot-dark-en.png)

</div>

---

## English

`agentboard` turns an AI-agent run log (plain JSONL) into a single-file dashboard: KPIs, per-agent lanes on a timeline, success rate, p50/p95 latency, token usage, slowest steps and an error list. Zero dependencies (Python standard library + one HTML file), no server, no network calls, works offline.

- **Modular**: every panel has its own switch; dark / light theme; English / 中文 UI.
- **Agent-friendly**: a 2-line `Recorder` so any script or agent can emit events.
- **Safe to share**: the report is one static file; event text is escaped; nothing leaves your machine.

Live demo: https://wsnl00063-svg.github.io/agentboard/

### Quick start

```bash
git clone https://github.com/wsnl00063-svg/agentboard.git && cd agentboard

python -m agentboard demo -o demo.jsonl            # synthetic data
python -m agentboard summary demo.jsonl            # terminal table
python -m agentboard html demo.jsonl -o report.html && open report.html
```

Or install it: `pip install .` → `agentboard --help`.

Deep links: `report.html#zh`, `report.html#light`, `report.html#zh,light`.

### Log your own agents

```python
from agentboard import Recorder

rec = Recorder("run.jsonl", agent="researcher", task="weekly-digest")

with rec.step("fetch_sources", tokens=1200):   # timed; logs "error" and re-raises on exception
    fetch()

rec.log("summarize", duration_ms=830, tokens=2400, note="3 sources")
```

Or write JSONL yourself, one object per line:

```json
{"ts":"2026-01-15T09:00:00+00:00","agent":"coder","task":"docs-refresh","step":"run_tests","status":"ok","duration_ms":3200,"tokens":1800,"note":""}
```

| field | required | meaning |
|---|---|---|
| `ts` | yes | ISO-8601 start time |
| `agent`, `task`, `step` | yes | who / which run / what |
| `status` | no (`ok`) | `ok` · `error` · `skipped` |
| `duration_ms`, `tokens` | no (`0`) | non-negative numbers |
| `note` | no | free text, e.g. the error message |

Extra keys are kept. `agentboard validate file.jsonl` checks a file strictly; `summary --json` gives machine-readable stats.

### Layout

```
agentboard/   core.py (schema + stats) · recorder.py · report.py · template.html · cli.py · demo.py
examples/     sample.jsonl (synthetic) · report.html (generated)
tests/        unittest suite (python -m unittest discover -s tests)
docs/         screenshots
```

### About this project

Built as a small, fully open example of working *with* an AI coding agent: the design, code, tests and screenshots were produced in an agent loop (write → run → look at the screenshot → fix). All demo data is synthetic.

### License

MIT — see [LICENSE](LICENSE).

---

## 中文

`agentboard` 把 AI 代理的运行日志（普通 JSONL）变成一个单文件看板：关键指标、按代理分行的时间线、成功率、p50/p95 耗时、Token 用量、最慢步骤和错误列表。**零依赖**（只用 Python 标准库 + 一个 HTML 文件），不需要服务器，不联网，离线可用。

- **模块化**：每个面板都有独立开关；深色 / 浅色主题；中文 / English 界面。
- **对代理友好**：两行代码的 `Recorder`，任何脚本或代理都能写日志。
- **方便分享**：报告就是一个静态文件，事件文本已做转义，数据不会离开你的电脑。

在线演示：https://wsnl00063-svg.github.io/agentboard/

### 快速开始

```bash
git clone https://github.com/wsnl00063-svg/agentboard.git && cd agentboard

python -m agentboard demo -o demo.jsonl            # 生成演示数据
python -m agentboard summary demo.jsonl            # 终端里看汇总
python -m agentboard html demo.jsonl -o report.html   # 生成网页，用浏览器打开
```

也可以 `pip install .` 后直接用 `agentboard` 命令。网址后加 `#zh`、`#light` 可直接切换中文 / 浅色。

![light theme, 中文](docs/screenshot-light-zh.png)

### 给自己的代理记日志

```python
from agentboard import Recorder

rec = Recorder("run.jsonl", agent="researcher", task="weekly-digest")

with rec.step("fetch_sources", tokens=1200):   # 自动计时；出错会记 error 并继续抛出异常
    fetch()

rec.log("summarize", duration_ms=830, tokens=2400, note="3 sources")
```

字段说明见上方英文表格：`ts`、`agent`、`task`、`step` 必填，`status`（`ok` / `error` / `skipped`）、`duration_ms`、`tokens`、`note` 选填，多余字段会保留。`agentboard validate 文件` 可严格校验格式。

### 目录结构

```
agentboard/   核心（格式与统计）· 记录器 · 报告生成 · HTML 模板 · 命令行 · 演示数据
examples/     sample.jsonl（合成数据）· report.html（生成的报告）
tests/        单元测试（python -m unittest discover -s tests）
docs/         截图
```

### 关于本项目

这是一个小而完整的开源示例，展示如何和 AI 编程代理协作：设计、代码、测试和截图都是在「写 → 运行 → 看截图 → 修改」的代理循环里完成的。演示数据全部是合成的。

### 许可证

MIT，见 [LICENSE](LICENSE)。
