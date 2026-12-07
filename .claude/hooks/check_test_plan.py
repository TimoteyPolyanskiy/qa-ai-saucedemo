#!/usr/bin/env python3
"""Pre-hook: check the test case in docs/test_plan.docx before /analyze-case or /automate-case runs.

Wired twice in .claude/settings.json (whichever fires first handles the case, the other one skips):
  - UserPromptSubmit: the prompt starts with `/analyze-case TC-xx` or `/automate-case TC-xx`;
  - PreToolUse (Bash | Skill): the agent runs `tools/qa_cases.py validate TC-xx` or calls the skill.
Decisions (rules: .claude/rules/test-cases.md):
  - case missing from the plan          -> exit 2 (blocked) + proposal to add the case to the plan;
  - case incomplete, /analyze-case      -> allowed; gaps + suggested completion are injected as context,
                                           so the agent proposes how to fill the holes (verdict NEEDS_WORK);
  - case incomplete, /automate-case     -> exit 2 (blocked): fix the plan first;
  - /automate-case without a READY_FOR_AUTOMATION review in .qa/reviews/TC-xx.md -> exit 2 (blocked).
Runs with the project venv: `uv run --project "$CLAUDE_PROJECT_DIR" python .claude/hooks/check_test_plan.py`.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import qa_cases  # noqa: E402

PROMPT_RE = re.compile(r"^\s*/(analyze-case|automate-case)\b\s*(\S*)", re.I)
# Only a real invocation (start of the command or after ; & |), not the text inside a heredoc or string.
BASH_RE = re.compile(
    r"(?:^|[;&|]\s*)(?:uv run (?:--\S+ )*)?python3? \S*qa_cases\.py\s+validate\s+(TC-\d+)", re.I)
REVIEWS = ROOT / ".qa" / "reviews"
MARKERS = ROOT / "reports" / ".pre_hook"
LOGIN_STEPS = [f"{a} -> {e}" for a, e in [
    ("Open https://www.saucedemo.com", "The login page with the Username and Password fields is shown"),
    ('Enter "standard_user" in the Username field', 'The Username field shows "standard_user"'),
    ('Enter "secret_sauce" in the Password field', "The Password field shows masked characters"),
    ('Click the "Login" button', "The browser navigates to /inventory.html"),
    ("Check the page title", 'The title "Products" is shown'),
]]


def detect(data):
    """Return (command, case_id) when this hook call concerns analyze/automate, else None."""
    event = data.get("hook_event_name")
    if event == "UserPromptSubmit":
        match = PROMPT_RE.match(data.get("prompt", ""))
        return (match.group(1).lower(), match.group(2).upper()) if match else None
    tool_input = data.get("tool_input") or {}
    if data.get("tool_name") == "Skill":
        skill = str(tool_input.get("skill", "")).split(":")[-1]
        args = str(tool_input.get("args") or "").split()
        if skill in ("analyze-case", "automate-case"):
            return skill, (args[0].upper() if args else "")
    if data.get("tool_name") == "Bash":
        match = BASH_RE.search(tool_input.get("command", ""))
        if match:
            return "validate", match.group(1).upper()
    return None


def suggestions(result):
    ideas = []
    for gap in result["gaps"]:
        if "steps, at least" in gap:
            missing = qa_cases.MIN_STEPS - result["steps"]
            ideas.append(f"add at least {missing} atomic steps (one action + one expected result each)")
        elif "not atomic" in gap:
            ideas.append("replace the combined login step with the 5 standard login steps: "
                         + " | ".join(LOGIN_STEPS))
        elif "no expected result" in gap:
            ideas.append(f"write a concrete, observable expected result for {gap.split(' has')[0]}")
        elif "typo" in gap:
            ideas.append(f"fix the spelling: {gap}")
        else:
            ideas.append(f"fix: {gap}")
    return ideas


def respond(event, user_message, context):
    print(json.dumps({"systemMessage": user_message,
                      "hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}))
    sys.exit(0)


def block(message):
    print(f"PRE-HOOK check_test_plan.py BLOCKED: {message}", file=sys.stderr)
    sys.exit(2)


def main():
    raw = sys.stdin.read()
    data = json.loads(raw) if raw.strip() else {}
    found = detect(data)
    if not found:
        return
    command, case_id = found
    event = data.get("hook_event_name", "PreToolUse")
    marker = MARKERS / f"{data.get('session_id', 'manual')}-{case_id}"
    if event != "UserPromptSubmit" and marker.exists():
        return  # already handled for this session and case
    MARKERS.mkdir(parents=True, exist_ok=True)
    marker.touch()

    if not re.fullmatch(r"TC-\d+", case_id or ""):
        block(f"/{command} needs a test case ID, e.g. `/{command} TC-15`. "
              "List the cases with `/get-case` or `uv run python tools/qa_cases.py get`.")

    code, result = qa_cases.validate(case_id)
    if code == 2:
        block(f"{case_id} is not in docs/test_plan.docx (known: {', '.join(result['known_ids'])}). "
              f"Proposal: write {case_id} first - add it to CASES in tools/build_test_plan.py with a "
              "sentence-case title, priority, preconditions, test data and at least 10 atomic steps, "
              "each with an expected result; rebuild with `uv run python tools/build_test_plan.py`; then run "
              f"`/get-case {case_id}` and `/analyze-case {case_id}`.")

    if command == "automate-case":
        if code != 0:
            block(f"{case_id} is incomplete in the test plan ({'; '.join(result['gaps'])}). "
                  f"Fix the plan and run `/analyze-case {case_id}` before automating.")
        review = REVIEWS / f"{case_id}.md"
        text = review.read_text(encoding="utf-8") if review.exists() else ""
        if "Verdict: READY_FOR_AUTOMATION" not in text:
            block(f"no READY_FOR_AUTOMATION review for {case_id} in .qa/reviews/{case_id}.md. "
                  f"Run `/analyze-case {case_id}` first; automate-case uses its result as input.")
        respond(event, f"pre-hook: {case_id} complete, review READY_FOR_AUTOMATION found",
                f"PRE-HOOK check_test_plan.py: {case_id} passed the test-case rules and "
                f".qa/reviews/{case_id}.md has 'Verdict: READY_FOR_AUTOMATION'. Use that review as the input "
                "for automation.")

    if code == 0:
        respond(event, f"pre-hook: {case_id} is complete ({result['steps']} steps, 0 gaps)",
                f"PRE-HOOK check_test_plan.py: {case_id} passed the mechanical test-case rules "
                f"(.claude/rules/test-cases.md): {result['steps']} steps, 0 gaps, "
                f"warnings: {result['warnings'] or 'none'}. Continue the analysis.")

    ideas = suggestions(result)
    respond(event, f"pre-hook: {case_id} is INCOMPLETE ({len(result['gaps'])} gaps) - propose plan fixes",
            f"PRE-HOOK check_test_plan.py: {case_id} '{result['title']}' is INCOMPLETE in "
            "docs/test_plan.docx. Gaps: " + "; ".join(result["gaps"])
            + ". Warnings: " + ("; ".join(result["warnings"]) or "none")
            + ". Suggested completion: " + " || ".join(ideas)
            + f". You MUST give verdict NEEDS_WORK and propose the concrete missing or fixed steps "
            f"(full rewritten step table) for {case_id} so the test plan can be completed.")


if __name__ == "__main__":
    main()
