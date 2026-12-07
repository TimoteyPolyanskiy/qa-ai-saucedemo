---
paths:
  - "tests/**/*.py"
  - "pages/**/*.py"
---
# Code standards for automated tests and Page Objects

Enforced after every Write/Edit by the post-hook `.claude/hooks/check_standards.py` (S1–S7, exit 2 on
violation) and in pre-commit / CI with `check_standards.py --files`. S8 is checked in review.

| Rule | Requirement |
|---|---|
| S1 | `uv run ruff check` is clean (E, F, W, I, B, PT rule sets from `pyproject.toml`). |
| S2 | No `time.sleep()` anywhere. Wait with `WebDriverWait` through `BasePage` (`find`, `click`, `wait_for_url`, `is_absent`). |
| S3 | **POM only.** No `By.*`, `find_element(s)` or raw selectors in `tests/`; locators are class constants in `pages/`. |
| S4 | **English only** in code, identifiers, comments, docstrings, Allure titles and steps (no Cyrillic). |
| S5 | Allure metadata: every test has `@allure.feature`, `@allure.story`, `@allure.title` (UI tests also `@allure.severity`), on the function or its class. Every public Page Object method has `@allure.step("...")`. |
| S6 | Every UI test's docstring starts with the test case it automates: `"""TC-15: Cancel on the checkout overview keeps the cart."""`. The ID must exist in the test plan (`.qa/cases.json`). |
| S7 | **No duplicated code.** The same 4 consecutive statements in two tests → extract a helper into `tests/ui/flows.py` (or a fixture / Page Object method). Refactor existing code when a change touches it. |
| S8 | Readable, independent tests: `test_<what>_<expected>` names, parametrize data variations with ids, one behaviour per test, explicit asserts on visible results, no shared state. |

Before writing a new test: reuse `tests/ui/flows.py` (`login_as_standard_user`, `open_checkout_form`,
`open_checkout_overview`, `open_product_details`) and existing Page Object methods.
