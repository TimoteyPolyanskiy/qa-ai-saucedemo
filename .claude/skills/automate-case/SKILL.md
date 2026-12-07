---
name: automate-case
description: Automate one test case from docs/test_plan.docx as a pytest + Selenium POM test, using its analyze-case review (.qa/reviews/TC-NN.md, verdict READY_FOR_AUTOMATION) as the input; run it headless until it passes and mark the case Automated in the plan. Use for /automate-case, "automate TC-NN", step 3 of get -> analyze -> automate.
argument-hint: "<TC-NN>"
allowed-tools: Read, Grep, Glob, Write, Edit, Agent, Bash(uv run pytest:*), Bash(uv run ruff:*), Bash(uv run python tools/qa_cases.py:*), Bash(uv run python tools/build_test_plan.py:*)
---
# Skill: automate-case (step 3 of get -> analyze -> automate)

Case to automate: **$ARGUMENTS**. Input: `.qa/reviews/$ARGUMENTS.md` written by `/analyze-case $ARGUMENTS`.

## When to activate
- `/automate-case TC-NN`, "automate test case TC-NN", "write the autotest for TC-NN".
- Do NOT activate when there is no review or the verdict is NEEDS_WORK: refuse and say to run
  `/analyze-case TC-NN` (the pre-hook `check_test_plan.py` blocks this case too).

## Inputs
1. Case ID `TC-NN` (required).
2. **The review `.qa/reviews/TC-NN.md` — the mandatory input.** Use its step → Page Object mapping and
   automation notes; do not redo the analysis.

## Steps
1. Read `.qa/reviews/TC-NN.md`. If its last line is not `Verdict: READY_FOR_AUTOMATION`, stop and refuse.
2. `uv run python tools/qa_cases.py get TC-NN` — the case text and test data.
3. Read `.claude/rules/code-standards.md`, `ui-selenium-pom.md`, `reporting-logging.md`, the Page Objects and
   `tests/ui/flows.py` named in the review.
4. Add the missing Page Object methods / locators from the review to `pages/` (class constants, priority
   id → data-test CSS; `@allure.step("...")` in English). Use the Playwright MCP to confirm a new locator on
   the live page when it is enabled; otherwise the headless test run in step 7 is the proof. Never guess
   elements that are neither in the review nor on the page.
5. Write the test in the matching `tests/ui/test_<area>.py` (add to an existing file for the area):
   - docstring first line `TC-NN: <case title>.`; `@allure.feature/story/title/severity` in English;
   - reuse flows (`login_as_standard_user`, `open_checkout_form`, `open_checkout_overview`, ...);
   - one assert per observable expected result that the steps produce; no `time.sleep`, no locators in tests.
   You may delegate writing to the `test-writer` subagent, passing it the review and these rules.
6. **Post-hook:** after every Write/Edit `check_standards.py` checks S1–S7. If it blocks (exit 2), fix every
   listed item and write again. Never weaken a rule to pass the hook.
7. Run headless: `uv run pytest "<node id>" -q` until it passes (max 3 fix attempts). If the site behaves
   differently from the expected result, stop and report it with the `failure-triage` format instead of
   changing the assert.
8. Mark the case automated in the plan: in `tools/build_test_plan.py` set the case's
   `"automation": "Automated"` and `"test": "<file>::<test name>"`, then run
   `uv run python tools/build_test_plan.py` and `uv run python tools/qa_cases.py get TC-NN`
   (shows `source: test plan (re-extracted)`, `changed ['TC-NN']`) and `... validate TC-NN` (complete).
9. Append `## Automation result` to `.qa/reviews/TC-NN.md`: files changed, node id, the real pytest line.

## Output template
```
### automate-case TC-NN
Input review: .qa/reviews/TC-NN.md (READY_FOR_AUTOMATION)
Files: pages/<...>.py (+ methods), tests/ui/test_<area>.py::<test name>
Post-hook check_standards.py: <passed | blocked N times: what was fixed>
pytest: <real summary line>
Test plan: TC-NN -> Automated (<node id>), plan re-extracted: changed ['TC-NN']
```
