---
description: Review test code (file, folder or PR/branch diff) for QA anti-patterns and rule violations
argument-hint: <path to test file/folder | PR number | git range>
allowed-tools: Read, Grep, Glob, Bash(git diff:*), Bash(git log:*), Bash(gh pr diff:*), Task
---
Review for QA anti-patterns: **$ARGUMENTS**

1. Resolve the target: a path → read those files; a number → `gh pr diff <n>`; a git range → `git diff <range>`.
   Also read the Page Objects / fixtures the tests use.
2. Delegate the read-only inspection to the **qa-reviewer** subagent (`.claude/agents/qa-reviewer.md`) when
   available; otherwise do it yourself without editing files. Apply `.claude/rules/*` for the file types.
3. Check every test for:
   - **Missing or weak assertions** (no assert, `assert True`, asserting only "not None", assert inside try/except).
   - **Dependent tests** (shared mutable state, module-level data changed by tests, order assumptions,
     one test using what another created).
   - **Unstable locators** (absolute/indexed XPath, generated classes, locators inside tests instead of pages/)
     → point to the `locator-healing` skill.
   - **Missing negative scenarios** (only happy path; no empty/invalid/boundary/unauthorised cases)
     → propose cases via the `test-design` skill.
   - Waits: `time.sleep`, implicit waits mixed with explicit; hard-coded secrets; missing Allure metadata;
     non-parametrized copy-paste; unclear names.
4. Do NOT modify files. Output:

```
## QA review: <target>
| # | Severity (High/Med/Low) | File:line | Anti-pattern | Why it matters | Suggested fix |
|---|---|---|---|---|---|

Missing negative scenarios: <list>
Verdict: APPROVE | REQUEST CHANGES  (one line why)
```
