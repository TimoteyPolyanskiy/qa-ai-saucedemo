---
paths:
  - "**/conftest.py"
  - "pytest.ini"
  - "tests/**/*.py"
  - "pages/**/*.py"
  - "utils/**/*.py"
  - "tests/bdd/environment.py"
---
# Reporting, logging, pytest fixtures and Allure

1. **Allure steps:** every Page Object action/getter has `@allure.step("English description {param}")`.
   Multi-step blocks in tests or API client use `with allure.step(...)`. Do not put passwords in step text.
2. **Test metadata:** `@allure.feature` (area), `@allure.story` (scenario group), `@allure.title`
   (human-readable English, may use parametrize placeholders), `@allure.severity` for UI tests.
3. **Test names:** `test_<what>_<expected>` in English, e.g. `test_checkout_requires_postal_code`.
   Parametrize ids are short snake_case (`ids=["empty_username", ...]`).
4. **Logging:** use `logging.getLogger(__name__)`; `INFO` for requests/actions, `WARNING` for retries or
   unexpected-but-handled states, `ERROR` only with exception context. No `print()` in tests.
   `pytest.ini` captures `INFO` and attaches it to failed tests.
5. **Fixtures** live in the root `conftest.py`: `driver` (function scope, always `quit()` in teardown),
   `api` (session scope). New fixtures: smallest possible scope, yield + teardown, no hidden global state.
6. Failure evidence: the `pytest_runtest_makereport` hook attaches a PNG screenshot; behave does the same in
   `tests/bdd/environment.py`. Keep both.
7. Allure results always go to `reports/allure-results`; never commit `reports/`.
