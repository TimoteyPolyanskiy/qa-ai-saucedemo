#!/usr/bin/env python3
"""PostToolUse quality gate for Python files written/edited by the agent (also used by pre-commit).

1. Runs `ruff check` on the changed file.
2. Fails on forbidden patterns: time.sleep in UI code (tests/ui/, tests/bdd/, pages/).
Exit 2 + stderr -> Claude Code shows the problems to the agent, which must fix them.
CLI mode: `lint_and_check.py --files f1 f2 ...` (pattern check only; ruff runs as its own pre-commit hook).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
UI_DIRS = ("tests/ui/", "tests/bdd/", "pages/")
SLEEP = re.compile(r"\btime\.sleep\s*\(|^\s*from\s+time\s+import\s+.*\bsleep\b|(?<![\w.])sleep\s*\(")


def relative(path):
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def forbidden_patterns(path):
    rel = relative(path)
    if not rel.startswith(UI_DIRS):
        return []
    problems = []
    for lineno, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if SLEEP.search(line) and not line.lstrip().startswith("#"):
            problems.append(f"{rel}:{lineno}: time.sleep is forbidden in UI code -> use WebDriverWait "
                            f"(BasePage.find/click/wait_for_url): {line.strip()}")
    return problems


def run_ruff(path):
    result = subprocess.run(
        ["uv", "run", "--quiet", "ruff", "check", "--output-format", "concise", str(path)],
        cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--files":
        problems = [p for f in sys.argv[2:] if f.endswith(".py") for p in forbidden_patterns(f)]
        print("\n".join(problems), file=sys.stderr) if problems else None
        sys.exit(1 if problems else 0)

    data = json.loads(sys.stdin.read() or "{}")
    path = (data.get("tool_input") or {}).get("file_path", "")
    if not path.endswith(".py") or not Path(path).is_file():
        return
    problems = run_ruff(path) + forbidden_patterns(path)
    if problems:
        print(f"lint_and_check.py found problems in {relative(path)} - fix them before continuing:\n"
              + "\n".join(problems), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
