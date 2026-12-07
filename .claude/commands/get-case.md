---
description: Get a test case from the Doc-file test plan (cache if the plan is unchanged, re-extract if it changed)
argument-hint: [TC-NN]   (empty = list all cases)
allowed-tools: Read, Bash(uv run python tools/qa_cases.py:*)
---
Get test case: **$ARGUMENTS**

Read `.claude/skills/get-case/SKILL.md` and follow it exactly (or invoke the `get-case` skill):
1. Run `uv run python tools/qa_cases.py get $ARGUMENTS`.
2. Quote the `source:` line (cache vs test plan re-extracted) and the `changes:` line if printed.
3. Show the case in the skill's output template and name the next step (`/analyze-case $ARGUMENTS`).
Do not edit files.
