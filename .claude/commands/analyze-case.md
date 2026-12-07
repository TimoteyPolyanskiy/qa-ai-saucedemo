---
description: Review a test case against the test-case rules and Page Objects; write .qa/reviews/TC-NN.md with verdict READY_FOR_AUTOMATION or NEEDS_WORK
argument-hint: <TC-NN>
allowed-tools: Read, Grep, Glob, Write, Bash(uv run python tools/qa_cases.py:*)
---
Analyze test case: **$ARGUMENTS**

The pre-hook `check_test_plan.py` has already validated this case; its `PRE-HOOK ...` context (gaps and a
suggested completion) is your input.

Read `.claude/skills/analyze-case/SKILL.md` and follow it exactly (or invoke the `analyze-case` skill):
1. `uv run python tools/qa_cases.py get $ARGUMENTS` and `uv run python tools/qa_cases.py validate $ARGUMENTS`.
2. Check rules TC1–TC11 (`.claude/rules/test-cases.md`) and map every step to the Page Objects in `pages/`.
3. Write `.qa/reviews/$ARGUMENTS.md` with the checklist, the mapping and, for NEEDS_WORK, the proposed fixed
   step table for the test plan. Last line: `Verdict: READY_FOR_AUTOMATION` or `Verdict: NEEDS_WORK`.
Write no file other than the review.
