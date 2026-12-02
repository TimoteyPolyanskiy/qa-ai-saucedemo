---
description: Triage a failing test run (log text or path to log / allure-results) and return a fix or a Jira bug report
argument-hint: <path to pytest/behave log | path to reports/allure-results | pasted traceback>
allowed-tools: Read, Grep, Glob, Bash(uv run pytest:*), Bash(git diff:*), Bash(ls:*)
---
Analyse this test failure: **$ARGUMENTS**

1. If the argument is a path, read it (for `allure-results`, read failed/broken `*-result.json`); otherwise
   treat it as the pasted log.
2. Apply the **failure-triage** skill (`.claude/skills/failure-triage/SKILL.md`) exactly: locate the
   failure, read the test and Page Object / API client code, check `git diff HEAD` for those files.
3. To separate "flaky" from a stable failure, re-run only the failing node id once:
   `uv run pytest "<nodeid>" -q -p no:cacheprovider`. Never edit files in this command.
4. If the cause is a brittle locator, include the `locator-healing` replacement proposal.
5. Output exactly the failure-triage template: Triage block, then either the concrete fix
   (file:line before/after + verification command) or the Jira bug report
   (Summary, Steps to Reproduce, Actual Result, Expected Result, Severity, Priority).
