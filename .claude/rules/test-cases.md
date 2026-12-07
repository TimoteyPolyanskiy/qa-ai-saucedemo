---
paths:
  - "docs/test_plan.docx"
  - "tools/build_test_plan.py"
  - "tools/qa_cases.py"
  - ".qa/**"
---
# Test cases in the test plan (docs/test_plan.docx)

The .docx is the source of truth. Its content is generated from `tools/build_test_plan.py` (edit there,
then `uv run python tools/build_test_plan.py`). `tools/qa_cases.py validate` checks rules TC1–TC9
mechanically; the pre-hook `check_test_plan.py` runs it before `/analyze-case` and `/automate-case`.

| Rule | Requirement | Checked by |
|---|---|---|
| TC1 | ID format `TC-NN` (two digits), unique in the plan | validate |
| TC2 | Title in **sentence case**: only the first word is capitalised, plus proper nouns (Swag Labs, product names). UI labels go in double quotes: `Click "Continue Shopping"` | validate |
| TC3 | **At least 10 atomic steps.** One user action per step; "Log in as X" is not atomic — use the 5 standard login steps | validate |
| TC4 | **Every step has an expected result** that can be observed (text, URL, count, button state) | validate |
| TC5 | Preconditions are present; priority is High / Medium / Low; test data is given (or "-" with a reason) | validate |
| TC6 | **English only**: no Cyrillic, no binding to a UI language in the plan | validate |
| TC7 | **No typos**: spell-checked offline (`pyspellchecker`); real domain words go to `tools/qa_vocabulary.txt`, never misspellings | validate |
| TC8 | **One behaviour per case.** A title with "and" is a warning: split the case if it checks two behaviours | validate (warning) |
| TC9 | Automation status is `Automated: <test path>` (the file must exist) or `Not automated` | validate |
| TC10 | Expected results come from the real site (inspect it, see `.claude/rules/ui-selenium-pom.md`); never invent UI elements or messages | review (analyze-case) |
| TC11 | The case is automatable with the existing Page Objects, or the missing PO methods are named | review (analyze-case) |

## Review verdicts (`.qa/reviews/TC-NN.md`, written by the `analyze-case` skill)
- `Verdict: READY_FOR_AUTOMATION` — TC1–TC11 pass; the review lists the Page Object methods to use/add.
- `Verdict: NEEDS_WORK` — any gap; the review contains the concrete fixed step table to put into the plan.
`/automate-case` refuses (and the pre-hook blocks it) without a READY_FOR_AUTOMATION review.
