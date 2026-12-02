---
description: Generate a parametrized UI / API / BDD autotest for a requirement, endpoint or page, following project rules
argument-hint: <requirement | "API: METHOD /endpoint ..." | "UI: page ..." | "BDD: ...">
allowed-tools: Read, Grep, Glob, Write, Edit, Bash(uv run pytest:*), Bash(uv run ruff:*), Bash(uv run behave:*)
---
Generate an automated test for: **$ARGUMENTS**

Workflow (follow in order, do not skip):
1. **Choose the layer** from the argument: "API"/endpoint/HTTP method → `tests/api/`; "BDD"/"Gherkin"/"scenario"
   → `tests/bdd/` (`.feature` + steps in `tests/bdd/steps/`); otherwise UI → `tests/ui/` (+ `pages/`).
   Read the matching rules in `.claude/rules/` (ui-selenium-pom.md, api-requests.md, reporting-logging.md)
   and `CLAUDE.md`.
2. **Design the data** with the `test-design` skill (`.claude/skills/test-design/SKILL.md`): at least
   equivalence classes + boundary values (+ decision table if conditions combine). Print the short
   test-case table first.
3. **Reuse before writing:** read existing `pages/`, `tests/ui/flows.py`, `utils/` and similar tests. Add
   Page Object methods/locators only if missing; never invent elements — check the real page (Playwright MCP)
   or existing locators; for API, check a real response.
4. **Write the test** with `@pytest.mark.parametrize` (readable `ids`), Allure feature/story/title, explicit
   asserts (status code first for API), negative cases, no `time.sleep`, no secrets, independent tests.
   File name `test_<area>.py`; add to an existing file if the area already has one.
5. **Verify:** `uv run ruff check <files>` and `uv run pytest <new test file> -q` (BDD: `uv run behave
   --dry-run` then `uv run behave <feature>`). Fix until green. If a case fails because of the product, keep it
   out of the suite and report it via the `failure-triage` skill instead of weakening the assert.

Final answer format:
- Test-case table (from step 2)
- Files created/changed
- Test names (node ids) and the real pytest result line
