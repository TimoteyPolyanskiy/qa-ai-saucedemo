---
name: failure-triage
description: Analyse a failing pytest/behave/Allure run (log text or a path to a log or allure-results), classify the root cause as product defect, test (automation) defect or flaky environment, and produce a fix recommendation or a Jira-style bug report. Use when a test fails, when the user pastes a traceback, or via /analyze-fail.
---
# Skill: Failure Triage & Bug Report

## When to activate
- Input contains a pytest/behave failure (`FAILED`, `AssertionError`, `TimeoutException`, `Traceback`),
  a path to a log file, or a path to `reports/allure-results`.
- The user asks "why did it fail", "is it a bug", "write a bug report", or runs `/analyze-fail`.

## Inputs
1. The failure log or path (required). For `allure-results`, read `*-result.json` with `"status": "failed"`
   or `"broken"` (fields `statusDetails.message`, `statusDetails.trace`, `steps`).
2. The test source and the Page Objects / client it uses (read them; never guess).
3. Optional: re-run result of the single test (`uv run pytest <nodeid>` up to 2 times) to check flakiness.

## Steps
1. **Locate the failure:** test node id, failing line, failing step, exception type, expected vs actual.
2. **Collect evidence:** test code, page object / API client code, recent changes (`git diff HEAD -- <files>`),
   screenshot/attachments if present.
3. **Classify** using this table (pick exactly one, give confidence High/Medium/Low):

| Class | Typical signals |
|---|---|
| Product defect | Assertion on business result fails with a plausible actual value that contradicts the requirement; reproducible manually; HTTP 5xx or wrong body from API |
| Test defect | Wrong expected value/typo in test, stale or brittle locator (`NoSuchElement`, `Timeout` on a selector that does not exist in the DOM), wrong test data, missing wait, test depends on another test |
| Flaky / environment | Passes on re-run; network errors (`ConnectionError`, `ReadTimeout`), 429/503 from a third party, browser/driver crash, DNS, CI resource limits |

4. **Decide the output:**
   - Test defect → concrete fix (file:line, before/after code) and how to verify (`uv run pytest <nodeid>`).
   - Flaky/environment → mitigation (retry at infra level, longer explicit wait, mock, quarantine marker)
     and note that no product bug is filed.
   - Product defect → Jira bug report (template below). Never claim a product bug without evidence that the
     actual behaviour contradicts the requirement.

## Output template
```
## Triage
- Test: <nodeid>
- Failure: <exception>: <message> (at <file>:<line>)
- Classification: Product defect | Test defect | Flaky environment  (confidence: High/Medium/Low)
- Evidence: <bullets>
- Recommendation: <fix or next step>

## Bug report (Jira)              <- only for product defects, or as a draft marked "if confirmed manually"
Summary: [Area] <short what is wrong where>
Environment: <URL, browser, OS, build/commit>
Preconditions: ...
Steps to Reproduce:
1. ...
Actual Result: ...
Expected Result: ...
Severity: Blocker | Critical | Major | Minor | Trivial   (impact on the user)
Priority: P1 | P2 | P3 | P4                               (urgency to fix)
Attachments: <log path, screenshot, allure result>
```
