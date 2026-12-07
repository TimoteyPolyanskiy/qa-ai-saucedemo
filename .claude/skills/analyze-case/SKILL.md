---
name: analyze-case
description: Review one test case from docs/test_plan.docx against .claude/rules/test-cases.md and the existing Page Objects, write .qa/reviews/TC-NN.md with a checklist and the verdict READY_FOR_AUTOMATION or NEEDS_WORK (with concrete fixes for the plan). Use for /analyze-case, "review test case", "is TC-NN ready for automation", step 2 of get -> analyze -> automate.
argument-hint: "<TC-NN>"
allowed-tools: Read, Grep, Glob, Write, Bash(uv run python tools/qa_cases.py:*)
---
# Skill: analyze-case (step 2 of get -> analyze -> automate)

Case to analyze: **$ARGUMENTS**. The pre-hook `check_test_plan.py` has already validated it; its `PRE-HOOK ...` context is your input. Write no file other than `.qa/reviews/$ARGUMENTS.md`.

## When to activate
- `/analyze-case TC-NN`, "review / analyze test case TC-NN", "can TC-NN be automated".
- Before `automate-case`: automation is allowed only with a READY_FOR_AUTOMATION review.
- Do NOT activate for code review of tests (that is `/review-qa`) or for failing runs (`failure-triage`).

## Inputs
1. Case ID `TC-NN` (required).
2. Pre-hook context: `check_test_plan.py` runs before this skill and injects `PRE-HOOK ...` text with the
   mechanical gaps and a suggested completion. Treat it as authoritative input; do not repeat its work by hand.

## Steps
1. `uv run python tools/qa_cases.py get TC-NN` — the case text (cache-aware, see `get-case`).
2. `uv run python tools/qa_cases.py validate TC-NN` — JSON with `gaps` (rules TC1–TC9) and `warnings`.
3. Manual review (rules TC10–TC11 in `.claude/rules/test-cases.md`):
   - Read `pages/*.py` and `tests/ui/flows.py`. Map **every step** to an existing Page Object method or flow,
     or mark it "missing" and name the method + locator to add (use only locators already in `pages/`,
     ids/data-test values seen in existing code, or say "verify on the live page"). Never invent elements.
   - Check each expected result is observable by the automation (text, URL, count, button state).
   - Check the case is not already automated (status, or a test docstring with the same TC-ID).
4. Decide the verdict:
   - `READY_FOR_AUTOMATION` — 0 gaps from step 2 and every step is mappable (missing PO methods are OK when
     they are named precisely).
   - `NEEDS_WORK` — any gap. Then write the **proposed fix for the test plan**: the full rewritten step table
     (≥10 atomic steps, each with an expected result, sentence case, English, no typos) and the ready-to-paste
     `CASES` entry for `tools/build_test_plan.py`. Propose only; do not edit the plan — a human accepts it.
5. Write the review to `.qa/reviews/TC-NN.md` (overwrite) using the template below. The last line must be
   exactly `Verdict: READY_FOR_AUTOMATION` or `Verdict: NEEDS_WORK` — `automate-case` and the pre-hook
   read it.
6. Edit no other file.

## Output template (`.qa/reviews/TC-NN.md` and the answer)
```
# Review TC-NN: <title>
Date: <YYYY-MM-DD> | Source: <cache | test plan (re-extracted)> | Steps: <n>

## Checklist (.claude/rules/test-cases.md)
| Rule | Result | Note |
|---|---|---|
| TC1 ID format | PASS/FAIL | |
| TC2 Sentence-case title | | |
| TC3 >= 10 atomic steps | | |
| TC4 Expected result per step | | |
| TC5 Preconditions, priority, test data | | |
| TC6 English only | | |
| TC7 No typos | | |
| TC8 One behaviour | | |
| TC9 Automation status | | |
| TC10 Real UI elements/messages | | |
| TC11 Automatable with Page Objects | | |

## Step -> Page Object mapping
| # | Step | Page Object method / flow | Exists |
|---|---|---|---|

## Gaps
- ...

## Proposed fix for the test plan            (NEEDS_WORK only)
<rewritten step table + CASES entry>

## Automation notes                          (READY_FOR_AUTOMATION only)
Target file / test name / flows to reuse / Page Object methods to add (with locators).

Verdict: READY_FOR_AUTOMATION | NEEDS_WORK
```
