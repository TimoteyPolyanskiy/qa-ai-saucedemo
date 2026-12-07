---
paths:
  - "tests/ui/**/*.py"
  - "pages/**/*.py"
  - "tests/bdd/**/*.py"
---
# UI tests: Selenium + Page Object Model

1. **POM is mandatory.** Tests in `tests/ui/` call Page Object methods only. No `driver.find_element`,
   no `By.*`, no raw selectors in tests. New page or widget → new class in `pages/` that inherits `BasePage`.
2. **Locators** are class-level tuples `NAME = (By.X, "...")` in the page class. Priority:
   `By.ID` → CSS on `data-test` attribute (`[data-test='...']`) → other stable CSS → XPath only when you must
   match by text or ancestor (e.g. "button inside the card with name X"). Never absolute XPath (`/html/body/...`),
   never index-based (`(//div)[3]`), never generated class names (`.css-1x2y3z`). Use the `locator-healing`
   skill to fix brittle ones.
3. **No `time.sleep()`** anywhere (blocked by the PostToolUse hook `check_standards.py`). Wait with `WebDriverWait` + expected
   conditions through `BasePage.find / click / wait_for_url / is_absent`.
4. Page methods that perform user actions or read state are decorated with `@allure.step("...")` (English, see code-standards.md).
5. Tests get the browser only from the `driver` fixture (`conftest.py`); each test logs in itself
   (`tests/ui/flows.py`) — no dependency on another test's state or order.
6. Each test ends with explicit asserts on visible results (text, URL, count, price). Cover negative
   paths (empty fields, wrong password, locked user) next to happy paths.
7. Data variations → `@pytest.mark.parametrize` with readable `ids`. Product names and users come from
   `utils/config.py`; random customer data from `utils/data_generator.py`.
8. Headless by default (`HEADLESS=1`), window 1920x1080; do not change driver options in tests.
