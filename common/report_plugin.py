"""零依赖的 HTML 测试报告插件。

用法：
    pytest --html-report=reports/report.html

不额外依赖 allure / pytest-html，直接由 pytest hook 生成单文件报告，
同时输出 report.json 方便 CI 归档。
"""

import html
import json
import re
import time
from pathlib import Path

import pytest

from common.config import settings

_REPORTS = {}
_ARTIFACT_DIR = Path("reports") / "artifacts"


def pytest_addoption(parser):
    group = parser.getgroup("blog-report")
    group.addoption(
        "--html-report",
        action="store",
        default="",
        help="生成 HTML 测试报告到指定路径，例如 reports/report.html",
    )
    group.addoption(
        "--report-title",
        action="store",
        default="博客系统自动化测试报告",
        help="HTML 报告标题",
    )


def pytest_sessionstart(session):
    session.config._report_started_at = time.time()


def pytest_runtest_logreport(report):
    record = _REPORTS.setdefault(
        report.nodeid,
        {
            "nodeid": report.nodeid,
            "outcome": "passed",
            "duration": 0.0,
            "message": "",
            "stage": "call",
        },
    )
    record["duration"] += report.duration

    if report.failed:
        record["outcome"] = "failed"
        record["stage"] = report.when
        record["message"] = report.longreprtext
    elif report.skipped and record["outcome"] != "failed":
        record["outcome"] = "skipped"
        record["message"] = report.longreprtext


def pytest_sessionfinish(session, exitstatus):
    target = session.config.getoption("--html-report")
    if not target:
        return

    path = Path(target)
    path.parent.mkdir(parents=True, exist_ok=True)

    records = list(_REPORTS.values())
    duration = time.time() - session.config._report_started_at
    summary = {
        "total": len(records),
        "passed": sum(1 for r in records if r["outcome"] == "passed"),
        "failed": sum(1 for r in records if r["outcome"] == "failed"),
        "skipped": sum(1 for r in records if r["outcome"] == "skipped"),
        "duration": round(duration, 2),
        "exit_status": int(exitstatus),
        "api_url": settings.api_url,
        "base_url": settings.base_url,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    (path.parent / "report.json").write_text(
        json.dumps({"summary": summary, "tests": records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    path.write_text(
        _render_html(session.config.getoption("--report-title"), summary, records),
        encoding="utf-8",
    )


def _artifact(nodeid):
    """失败截图：ui/conftest.py 按同样规则命名。"""
    name = re.sub(r"[^\w.-]+", "_", nodeid) + ".png"
    path = _ARTIFACT_DIR / name
    return path if path.exists() else None


def _render_html(title, summary, records):
    rows = []
    for record in sorted(records, key=lambda r: r["nodeid"]):
        outcome = record["outcome"]
        badge = {"passed": "通过", "failed": "失败", "skipped": "跳过"}.get(outcome, outcome)
        detail = ""
        if record["message"]:
            detail = f"<pre class='stack'>{html.escape(record['message'])}</pre>"
        shot = _artifact(record["nodeid"])
        if shot:
            detail += f"<img class='shot' src='artifacts/{shot.name}' alt='失败截图'>"
        rows.append(
            f"<tr class='{outcome}'>"
            f"<td>{html.escape(record['nodeid'])}</td>"
            f"<td><span class='badge {outcome}'>{badge}</span></td>"
            f"<td class='num'>{record['duration']:.2f}s</td>"
            f"</tr>"
            + (f"<tr class='detail-row'><td colspan='3'>{detail}</td></tr>" if detail else "")
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
         margin: 0; padding: 32px; background: #f6f7fb; color: #1f2430; }}
  h1 {{ font-size: 22px; margin: 0 0 6px; }}
  .meta {{ color: #6b7280; font-size: 13px; margin-bottom: 20px; }}
  .cards {{ display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 24px; }}
  .card {{ background: #fff; border-radius: 12px; padding: 16px 22px; min-width: 110px;
           box-shadow: 0 1px 3px rgba(16,24,40,.08); }}
  .card .k {{ font-size: 12px; color: #6b7280; }}
  .card .v {{ font-size: 26px; font-weight: 600; margin-top: 4px; }}
  .v.passed {{ color: #16a34a; }} .v.failed {{ color: #dc2626; }} .v.skipped {{ color: #d97706; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 12px; overflow: hidden;
           box-shadow: 0 1px 3px rgba(16,24,40,.08); }}
  th, td {{ padding: 10px 14px; text-align: left; font-size: 13px; vertical-align: top; }}
  th {{ background: #f1f3f9; color: #4b5563; font-weight: 600; }}
  tr.passed td {{ border-top: 1px solid #eef1f6; }}
  tr.failed td {{ background: #fff5f5; border-top: 1px solid #fee2e2; }}
  tr.skipped td {{ background: #fffbeb; border-top: 1px solid #fef3c7; }}
  .num {{ white-space: nowrap; color: #6b7280; }}
  .badge {{ padding: 2px 10px; border-radius: 999px; font-size: 12px; }}
  .badge.passed {{ background: #dcfce7; color: #15803d; }}
  .badge.failed {{ background: #fee2e2; color: #b91c1c; }}
  .badge.skipped {{ background: #fef3c7; color: #b45309; }}
  .stack {{ margin: 0; padding: 12px; background: #1f2430; color: #e5e7eb; border-radius: 8px;
            font-size: 12px; overflow-x: auto; white-space: pre-wrap; }}
  .shot {{ margin-top: 10px; max-width: 100%; border-radius: 8px; border: 1px solid #e5e7eb; }}
</style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <div class="meta">
    生成时间 {summary['generated_at']} · API {html.escape(summary['api_url'])}
    · 前端 {html.escape(summary['base_url'])} · 总耗时 {summary['duration']}s
  </div>
  <div class="cards">
    <div class="card"><div class="k">用例总数</div><div class="v">{summary['total']}</div></div>
    <div class="card"><div class="k">通过</div><div class="v passed">{summary['passed']}</div></div>
    <div class="card"><div class="k">失败</div><div class="v failed">{summary['failed']}</div></div>
    <div class="card"><div class="k">跳过</div><div class="v skipped">{summary['skipped']}</div></div>
  </div>
  <table>
    <thead><tr><th>用例</th><th>结果</th><th>耗时</th></tr></thead>
    <tbody>
      {''.join(rows)}
    </tbody>
  </table>
</body>
</html>
"""
