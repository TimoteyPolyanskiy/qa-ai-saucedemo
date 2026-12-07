"""Test-case store for the AI workflow: read cases from docs/test_plan.docx with a SHA-256 cache.

  uv run python tools/qa_cases.py get [TC-ID]        # cache if the plan is unchanged, else re-extract
  uv run python tools/qa_cases.py validate TC-ID|all # check cases against .claude/rules/test-cases.md

`get` compares the SHA-256 of the .docx with .qa/test_plan.sha256. Unchanged -> cases come from .qa/cases.json
("source: cache"). Changed -> every case is parsed again from the .docx, the cache is rewritten and the
added / changed / removed IDs are printed. No network access.
`validate` prints JSON; exit code 0 = complete, 1 = gaps found, 2 = case not found.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs" / "test_plan.docx"
STORE = ROOT / ".qa"
CACHE = STORE / "cases.json"
HASH_FILE = STORE / "test_plan.sha256"
VOCABULARY = Path(__file__).with_name("qa_vocabulary.txt")

ID_RE = re.compile(r"^TC-\d{2}$")
HEADING_RE = re.compile(r"^(TC-\d+)\s+(.+)$")
CYRILLIC_RE = re.compile(r"[Ѐ-ӿ]")
QUOTED_RE = re.compile(r'"[^"]*"|\'[^\']*\'|<[^>]*>')
URL_RE = re.compile(r"https?://\S+|/\S+\.html\S*|\S+\.html\S*")
WORD_RE = re.compile(r"[A-Za-z]+(?:'[a-z]+)?")
MIN_STEPS = 10
PRIORITIES = {"High", "Medium", "Low"}


# ---------- extraction ----------

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_plan(path=PLAN):
    """Parse every 'TC-xx Title' heading followed by a key/value table and a steps table."""
    cases, current, tables_seen = [], None, 0
    for block in Document(path).iter_inner_content():
        if isinstance(block, Paragraph):
            match = HEADING_RE.match(block.text.strip())
            if match and block.style.name.startswith("Heading"):
                current = {"id": match.group(1), "title": match.group(2).strip()}
                cases.append(current)
                tables_seen = 0
        elif isinstance(block, Table) and current is not None:
            tables_seen += 1
            if tables_seen == 1:
                current.update(_parse_meta(block))
            elif tables_seen == 2:
                current["steps"] = _parse_steps(block)
    return cases


def _parse_meta(table):
    meta = {row.cells[0].text.strip().lower(): row.cells[1].text.strip() for row in table.rows}
    automation = meta.get("automation", "")
    status, _, test = automation.partition(":")
    return {
        "priority": meta.get("priority", ""),
        "preconditions": meta.get("preconditions", ""),
        "test_data": meta.get("test data", ""),
        "automation": status.strip(),
        "test": test.strip(),
    }


def _parse_steps(table):
    steps = []
    for row in table.rows[1:]:
        cells = [cell.text.strip() for cell in row.cells]
        steps.append({"n": int(cells[0]) if cells[0].isdigit() else cells[0],
                      "action": cells[1], "expected": cells[2]})
    return steps


def load_cases():
    """Return (cases, source, changes). Re-extracts only when the .docx hash differs from the cached one."""
    digest = sha256(PLAN)
    cached_digest = HASH_FILE.read_text().strip() if HASH_FILE.exists() else ""
    if digest == cached_digest and CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8")), "cache", None, digest

    old = {c["id"]: c for c in json.loads(CACHE.read_text(encoding="utf-8"))} if CACHE.exists() else {}
    cases = parse_plan()
    new = {c["id"]: c for c in cases}
    changes = {
        "added": sorted(new.keys() - old.keys()),
        "changed": sorted(i for i in new.keys() & old.keys() if new[i] != old[i]),
        "removed": sorted(old.keys() - new.keys()),
    }
    STORE.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HASH_FILE.write_text(digest + "\n")
    return cases, "test plan (re-extracted)", changes, digest


def find_case(cases, case_id):
    return next((c for c in cases if c["id"].upper() == case_id.upper()), None)


# ---------- validation (.claude/rules/test-cases.md) ----------

def _spellchecker():
    from spellchecker import SpellChecker

    checker = SpellChecker()
    if VOCABULARY.exists():
        words = [w.strip().lower() for w in VOCABULARY.read_text().splitlines()
                 if w.strip() and not w.startswith("#")]
        checker.word_frequency.load_words(words)
    return checker


def _typos(checker, text):
    plain = URL_RE.sub(" ", QUOTED_RE.sub(" ", text))
    words = {w.lower() for w in WORD_RE.findall(plain) if len(w) > 2 and not w.isupper()}
    return sorted(checker.unknown(words))


def _sentence_case_problems(title):
    plain = QUOTED_RE.sub("", title)
    words = WORD_RE.findall(plain)
    if not words or not words[0][0].isupper():
        return ["title must start with a capital letter"]
    proper = {"Swag", "Labs", "Sauce", "Backpack", "Bike", "Light", "Bolt", "Fleece", "Jacket", "Onesie",
              "Chromium", "Allure"}
    wrong = [w for w in words[1:] if w[0].isupper() and not w.isupper() and w not in proper]
    return [f"title is not in sentence case: capitalised word(s) {wrong}"] if wrong else []


def validate_case(case, checker, known_ids=None):
    gaps, warnings = [], []
    if not ID_RE.match(case["id"]):
        gaps.append(f"ID '{case['id']}' does not match TC-NN")
    if known_ids and known_ids.count(case["id"]) > 1:
        gaps.append(f"ID {case['id']} is used more than once")
    gaps += _sentence_case_problems(case["title"])
    if " and " in f" {case['title'].lower()} ":
        warnings.append("title contains 'and': check that the case tests one behaviour")
    if case.get("priority") not in PRIORITIES:
        gaps.append(f"priority must be one of {sorted(PRIORITIES)}")
    if not case.get("preconditions"):
        gaps.append("preconditions are missing")
    if not case.get("test_data"):
        warnings.append("test data is empty")
    steps = case.get("steps", [])
    if len(steps) < MIN_STEPS:
        gaps.append(f"only {len(steps)} steps, at least {MIN_STEPS} atomic steps are required")
    for step in steps:
        if not step["action"]:
            gaps.append(f"step {step['n']} has no action")
        if not step["expected"]:
            gaps.append(f"step {step['n']} has no expected result")
        if re.search(r"\blog in as\b", step["action"], re.I):
            gaps.append(f"step {step['n']} is not atomic ('{step['action']}'): split it into open page, "
                        "enter username, enter password, click Login, check catalogue")

    texts = [("title", case["title"]), ("preconditions", case.get("preconditions", ""))]
    texts += [(f"step {s['n']}", f"{s['action']} {s['expected']}") for s in steps]
    for where, text in texts:
        if CYRILLIC_RE.search(text):
            gaps.append(f"{where}: Cyrillic text, the plan must be in English only")
        unknown = _typos(checker, text)
        if unknown:
            gaps.append(f"{where}: possible typo(s) {unknown}")

    if case.get("automation") == "Automated":
        test_file = case.get("test", "").split("::")[0]
        if not test_file or not (ROOT / test_file).exists():
            gaps.append(f"marked Automated but the test '{case.get('test')}' does not exist")
    elif case.get("automation") != "Not automated":
        gaps.append("automation must be 'Automated: <test path>' or 'Not automated'")
    return {"case": case["id"], "found": True, "title": case["title"], "complete": not gaps,
            "steps": len(steps), "automation": case.get("automation"), "gaps": gaps, "warnings": warnings}


# ---------- CLI ----------

def print_header(source, changes, digest, cases):
    print(f"test plan: {PLAN.relative_to(ROOT)} (sha256 {digest[:12]}...)")
    print(f"source: {source}")
    if changes is not None:
        print("changes: " + ", ".join(f"{k} {v or '[]'}" for k, v in changes.items()))
    automated = sum(c["automation"] == "Automated" for c in cases)
    print(f"cases: {len(cases)} ({automated} automated, {len(cases) - automated} not automated)")


def format_case(case):
    lines = [f"## {case['id']} {case['title']}",
             f"Priority: {case['priority']}",
             f"Preconditions: {case['preconditions']}",
             f"Test data: {case['test_data'] or '-'}",
             f"Automation: {case['automation']}" + (f" ({case['test']})" if case["test"] else ""),
             "| # | Action | Expected result |", "|---|---|---|"]
    lines += [f"| {s['n']} | {s['action']} | {s['expected'] or '(missing)'} |" for s in case["steps"]]
    return "\n".join(lines)


def cmd_get(case_id):
    cases, source, changes, digest = load_cases()
    print_header(source, changes, digest, cases)
    if not case_id:
        print("\n| ID | Title | Priority | Steps | Automation |\n|---|---|---|---|---|")
        for c in cases:
            print(f"| {c['id']} | {c['title']} | {c['priority']} | {len(c['steps'])} | {c['automation']} |")
        return 0
    case = find_case(cases, case_id)
    if case is None:
        print(f"\n{case_id} not found. Known IDs: {', '.join(c['id'] for c in cases)}")
        return 2
    print("\n" + format_case(case))
    return 0


def validate(case_id):
    """Return (exit_code, result) for one case or 'all'; used by the CLI and by the pre-hook."""
    cases, source, _, _ = load_cases()
    checker = _spellchecker()
    ids = [c["id"] for c in cases]
    if case_id.lower() == "all":
        results = [validate_case(c, checker, ids) for c in cases]
        return (0 if all(r["complete"] for r in results) else 1), {"source": source, "results": results}
    case = find_case(cases, case_id)
    if case is None:
        return 2, {"case": case_id.upper(), "found": False, "source": source, "known_ids": ids}
    result = validate_case(case, checker, ids)
    result["source"] = source
    return (0 if result["complete"] else 1), result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    get = sub.add_parser("get", help="print one case or the case list (cache-aware)")
    get.add_argument("case_id", nargs="?")
    val = sub.add_parser("validate", help="check a case (or all) against the test-case rules, print JSON")
    val.add_argument("case_id")
    args = parser.parse_args(argv)
    if args.command == "get":
        return cmd_get(args.case_id)
    code, result = validate(args.case_id)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
