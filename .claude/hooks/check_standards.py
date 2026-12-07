#!/usr/bin/env python3
"""PostToolUse post-hook: enforce .claude/rules/code-standards.md on tests/**/*.py and pages/**/*.py.

Wraps lint_and_check.py (ruff + time.sleep) and adds the checks the AI workflow needs after /automate-case:
  S1 ruff clean
  S2 no time.sleep
  S3 no locators / find_element in tests
  S4 English only (no Cyrillic)
  S5 Allure metadata (tests: feature/story/title, UI also severity; page methods: @allure.step)
  S6 every UI test docstring names an existing TC-xx from the test plan
  S7 no duplicated 4-line blocks between tests (extract a helper)
Agent mode: hook JSON on stdin; exit 2 + list on stderr -> Claude must fix the file.
CLI mode  : `check_standards.py --files f1 f2 ...` (pre-commit, CI); ruff is skipped there (own hook).
Stdlib only.
"""
import ast
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_and_check import ROOT, forbidden_patterns, relative, run_ruff  # noqa: E402

CASES_FILE = ROOT / ".qa" / "cases.json"
CYRILLIC = re.compile(r"[Ѐ-ӿ]")
LOCATOR_IN_TEST = re.compile(
    r"\bBy\.[A-Z_]+|\bfind_elements?\s*\(|from selenium\.webdriver\.common\.by import")
TC_ID = re.compile(r"\bTC-\d{2}\b")
DUP_WINDOW = 4


def in_scope(rel):
    return rel.endswith(".py") and rel.startswith(("tests/", "pages/"))


def decorator_names(node):
    names = set()
    for dec in node.decorator_list:
        target = dec.func if isinstance(dec, ast.Call) else dec
        names.add(ast.unparse(target))
    return names


def test_functions(tree):
    """Yield (function, enclosing class or None) for every test_* function."""
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            yield node, None
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name.startswith("test_"):
                    yield item, node


def known_case_ids():
    try:
        return {c["id"] for c in json.loads(CASES_FILE.read_text(encoding="utf-8"))}
    except (OSError, ValueError):
        return set()


def check_tests(rel, tree, lines):
    problems = []
    is_ui = rel.startswith("tests/ui/")
    required = {"allure.feature", "allure.story", "allure.title"} | ({"allure.severity"} if is_ui else set())
    case_ids = known_case_ids()
    for func, cls in test_functions(tree):
        names = decorator_names(func) | (decorator_names(cls) if cls else set())
        missing = sorted(required - names)
        if missing:
            problems.append(f"{rel}:{func.lineno}: S5 {func.name} misses Allure metadata {missing}")
        if is_ui:
            doc = ast.get_docstring(func) or ""
            ids = TC_ID.findall(doc)
            if not ids:
                problems.append(f"{rel}:{func.lineno}: S6 {func.name} has no docstring naming its test case "
                                "(first docstring line like: TC-NN: <case title>.)")
            elif case_ids and not set(ids) <= case_ids:
                problems.append(f"{rel}:{func.lineno}: S6 {func.name} names {ids}, not in the test plan "
                                "(run `uv run python tools/qa_cases.py get`)")
    problems += duplicated_blocks(rel, tree, lines)
    for lineno, line in enumerate(lines, start=1):
        if LOCATOR_IN_TEST.search(line) and not line.lstrip().startswith("#"):
            problems.append(f"{rel}:{lineno}: S3 locator/find_element in a test -> move it to a Page Object "
                            f"in pages/: {line.strip()}")
    return problems


def duplicated_blocks(rel, tree, lines):
    """S7: the same 4 consecutive statement lines in two different test functions."""
    seen = defaultdict(set)
    for func, _ in test_functions(tree):
        body_start = func.body[0].lineno if func.body else func.lineno
        body = [lines[i - 1].strip() for i in range(body_start, (func.end_lineno or body_start) + 1)]
        body = [b for b in body if b and not b.startswith(("#", '"""', "assert"))]
        for i in range(len(body) - DUP_WINDOW + 1):
            seen[tuple(body[i:i + DUP_WINDOW])].add(func.name)
    problems = []
    reported = set()
    for block, funcs in seen.items():
        if len(funcs) > 1 and frozenset(funcs) not in reported:
            reported.add(frozenset(funcs))
            problems.append(f"{rel}: S7 duplicated block in {sorted(funcs)} -> extract a helper "
                            f"(tests/ui/flows.py or a fixture): {' | '.join(block)}")
    return problems


def check_pages(rel, tree):
    if rel.endswith(("base_page.py", "__init__.py")):
        return []
    problems = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        for item in node.body:
            if (isinstance(item, ast.FunctionDef) and not item.name.startswith("_")
                    and "property" not in decorator_names(item)
                    and "allure.step" not in decorator_names(item)):
                problems.append(f"{rel}:{item.lineno}: S5 page method {node.name}.{item.name} has no "
                                "@allure.step(\"...\")")
    return problems


def check_file(path, with_ruff=True):
    rel = relative(path)
    if not rel.endswith(".py") or not Path(path).is_file():
        return []
    if not in_scope(rel):  # tools/, utils/, hooks...: lint only, as lint_and_check.py did
        return [f"S1 ruff: {p}" for p in run_ruff(path)] if with_ruff else []
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    problems = run_ruff(path) if with_ruff else []
    problems = [f"S1 ruff: {p}" for p in problems]
    problems += [f"S2 {p}" for p in forbidden_patterns(path)]
    for lineno, line in enumerate(lines, start=1):
        if CYRILLIC.search(line):
            problems.append(f"{rel}:{lineno}: S4 Cyrillic text - code, Allure titles and steps are English "
                            f"only: {line.strip()[:90]}")
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        return problems + [f"{rel}:{exc.lineno}: syntax error: {exc.msg}"]
    if rel.startswith("tests/") and Path(rel).name.startswith("test_"):
        problems += check_tests(rel, tree, lines)
    elif rel.startswith("pages/"):
        problems += check_pages(rel, tree)
    return problems


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--files":
        problems = [p for f in sys.argv[2:] for p in check_file(f, with_ruff=False)]
        if problems:
            print("check_standards.py:\n" + "\n".join(problems), file=sys.stderr)
        sys.exit(1 if problems else 0)

    data = json.loads(sys.stdin.read() or "{}")
    path = (data.get("tool_input") or {}).get("file_path", "")
    problems = check_file(path) if path else []
    if problems:
        print(f"POST-HOOK check_standards.py: {relative(path)} violates .claude/rules/code-standards.md. "
              "Fix every item, then continue:\n" + "\n".join(f"- {p}" for p in problems), file=sys.stderr)
        sys.exit(2)
    if path and in_scope(relative(path)):
        print(f"check_standards.py: {relative(path)} meets code-standards.md (S1-S7)")


if __name__ == "__main__":
    main()
