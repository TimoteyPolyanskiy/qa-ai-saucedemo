"""Lightweight MCP server (stdio) that connects the agent with test runs, Allure results and Jenkins.

Tools:
  run_tests(target)          - run pytest headless (path / node id / marker) into reports/allure-results
  allure_summary()           - passed / failed / broken / skipped counts from reports/allure-results
  failed_tests()             - names and error messages of failed or broken tests
  test_result(name)          - status, steps and error of one test (substring match on name or full name)
  jenkins_last_build(job)    - last build of a Jenkins job; needs JENKINS_URL / JENKINS_USER / JENKINS_TOKEN
Registered in .mcp.json as "allure-ci". Built with the official MCP Python SDK (mcp 2.x: MCPServer, the
renamed FastMCP). No secrets in the repo: Jenkins credentials come only from the environment (.env.example).
"""
import json
import os
import subprocess
from pathlib import Path

import requests
from mcp.server import MCPServer

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports" / "allure-results"
STATUSES = ("passed", "failed", "broken", "skipped", "unknown")

server = MCPServer("allure-ci",
                   instructions="Run the QA suite, read Allure results and Jenkins build status.")


def _latest_results():
    """One result per test (Allure historyId), the most recent run wins."""
    latest = {}
    for path in RESULTS.glob("*-result.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        key = data.get("historyId") or data.get("fullName") or path.name
        if key not in latest or data.get("stop", 0) > latest[key].get("stop", 0):
            latest[key] = data
    return list(latest.values())


@server.tool()
def run_tests(target: str = "tests") -> dict:
    """Run pytest headless on a path, node id or marker ("ui", "api") and return the summary line.

    Results are written to reports/allure-results, so call allure_summary() or failed_tests() afterwards.
    """
    args = ["-m", target] if target in ("ui", "api") else [target]
    cmd = ["uv", "run", "--quiet", "pytest", "-q", "--alluredir", "reports/allure-results", *args]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False,
                          env={**os.environ, "HEADLESS": "1"}, timeout=1800)
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    return {"command": " ".join(cmd[3:]), "exit_code": proc.returncode,
            "summary": lines[-1] if lines else proc.stderr.strip()[-500:]}


@server.tool()
def allure_summary() -> dict:
    """Count tests by status in reports/allure-results (latest result per test)."""
    results = _latest_results()
    if not results:
        return {"error": f"no Allure results in {RESULTS.relative_to(ROOT)}; run run_tests() first"}
    counts = dict.fromkeys(STATUSES, 0)
    for data in results:
        counts[data.get("status", "unknown")] = counts.get(data.get("status", "unknown"), 0) + 1
    total = len(results)
    return {"results_dir": str(RESULTS.relative_to(ROOT)), "total": total, **counts,
            "pass_rate_percent": round(100 * counts["passed"] / total, 1),
            "note": "allure-pytest reports xfail tests (known defects) as skipped"}


@server.tool()
def failed_tests() -> dict:
    """List failed and broken tests with their error message (first line) and full name."""
    out = []
    for data in _latest_results():
        if data.get("status") in ("failed", "broken"):
            details = data.get("statusDetails") or {}
            out.append({"name": data.get("name"), "status": data.get("status"),
                        "full_name": data.get("fullName"),
                        "message": next(iter((details.get("message") or "").strip().splitlines()), "")})
    return {"count": len(out), "tests": out}


@server.tool()
def test_result(name: str) -> list[dict]:
    """Status, labels, steps and error of tests whose name or full name contains `name`."""
    needle = name.lower()
    matches = []
    for data in _latest_results():
        if needle in (data.get("name") or "").lower() or needle in (data.get("fullName") or "").lower():
            labels = {lab["name"]: lab["value"] for lab in data.get("labels", [])
                      if lab["name"] in ("feature", "story", "severity")}
            matches.append({
                "name": data.get("name"), "status": data.get("status"), "labels": labels,
                "duration_ms": data.get("stop", 0) - data.get("start", 0),
                "steps": [f"{s.get('status')}: {s.get('name')}" for s in data.get("steps", [])],
                "message": ((data.get("statusDetails") or {}).get("message") or "").strip()[:500],
            })
    return matches or [{"error": f"no test matching '{name}'"}]


@server.tool()
def jenkins_last_build(job: str) -> dict:
    """Result of the last build of a Jenkins job (JENKINS_URL, JENKINS_USER, JENKINS_TOKEN from env)."""
    url, user, token = (os.getenv(k) for k in ("JENKINS_URL", "JENKINS_USER", "JENKINS_TOKEN"))
    if not url:
        return {"configured": False,
                "message": "Jenkins is not configured: set JENKINS_URL, JENKINS_USER and JENKINS_TOKEN "
                           "in .env (see .env.example). No call was made."}
    auth = (user, token) if user and token else None
    try:
        response = requests.get(f"{url.rstrip('/')}/job/{job}/lastBuild/api/json", auth=auth, timeout=10)
    except requests.RequestException as exc:
        return {"configured": True, "error": f"Jenkins is not reachable: {exc.__class__.__name__}"}
    if response.status_code != 200:
        return {"configured": True, "error": f"HTTP {response.status_code} for job '{job}'"}
    build = response.json()
    return {"configured": True, "job": job, "number": build.get("number"), "result": build.get("result"),
            "building": build.get("building"), "duration_ms": build.get("duration"), "url": build.get("url")}


if __name__ == "__main__":
    server.run("stdio")
