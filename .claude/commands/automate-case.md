---
description: Automate a test case using its READY_FOR_AUTOMATION review as input; post-hook enforces code standards; run headless until green; mark it Automated in the plan
argument-hint: <TC-NN>
allowed-tools: Read, Grep, Glob, Write, Edit, Agent, Bash(uv run pytest:*), Bash(uv run ruff:*), Bash(uv run python tools/qa_cases.py:*), Bash(uv run python tools/build_test_plan.py:*)
---
Automate test case: **$ARGUMENTS**

Input: the review `.qa/reviews/$ARGUMENTS.md` written by `/analyze-case $ARGUMENTS`. If it does not end with
`Verdict: READY_FOR_AUTOMATION`, refuse (the pre-hook `check_test_plan.py` blocks this too).

Read `.claude/skills/automate-case/SKILL.md` and follow it exactly (or invoke the `automate-case` skill;
you may delegate the writing to the `test-writer` subagent):
1. Use the review's step → Page Object mapping; add only the Page Object methods it names.
2. Write the test following `.claude/rules/code-standards.md`; fix everything the post-hook
   `check_standards.py` reports.
3. `uv run pytest "<node id>" -q` (headless) until it passes.
4. Mark the case `Automated` in `tools/build_test_plan.py`, rebuild the .docx, show `qa_cases.py get $ARGUMENTS`.
5. Append the automation result to the review and answer in the skill's output template.
