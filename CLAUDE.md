# qa-ai-saucedemo — AI-native QA repository

Test automation for **Swag Labs** (https://www.saucedemo.com, UI) and **ReqRes** (https://reqres.in/api, REST API),
with a Claude Code layer (rules, skills, commands, subagents, hooks) that keeps generated tests to team standards.

## Stack
Python 3.13 (managed by **uv**), pytest 9, Selenium 4 (Chrome/Chromium, headless by default), requests,
behave (BDD, Gherkin), allure-pytest + allure-behave, ruff (lint), pre-commit, Docker, GitHub Actions.

## Repository map
```
pages/            Page Objects: locators + @allure.step methods. BasePage = explicit waits.
tests/ui/         Selenium tests. Use only Page Object methods; shared flows in tests/ui/flows.py
tests/api/        requests tests via the `api` fixture (utils/api_client.py)
tests/bdd/        behave: *.feature, steps/, environment.py (driver per scenario)
utils/            config.py (URLs, demo users), driver_factory.py, api_client.py, data_generator.py
conftest.py       fixtures: driver, api; ui/api markers; screenshot on failure
.claude/          rules/, skills/, commands/, agents/, hooks/, settings.json (hooks + permissions)
docs/demo/        saved real outputs that prove the AI workflow (see AI_WORKFLOW_DEMO.md)
reports/          allure-results / allure-report (git-ignored)
```

## Commands
| Purpose | Command |
|---|---|
| Install | `uv sync` |
| All pytest tests (UI + API) | `uv run pytest` |
| Only UI / only API | `uv run pytest -m ui` / `uv run pytest -m api` |
| One file | `uv run pytest tests/ui/test_cart.py` |
| BDD | `uv run behave` (syntax only: `uv run behave --dry-run`) |
| Lint | `uv run ruff check .` (autofix: `--fix`) |
| Allure report | `npx -y allure-commandline@2.46.1 generate reports/allure-results -o reports/allure-report --clean` |
| Open Allure | `npx -y allure-commandline@2.46.1 open reports/allure-report` |
| Headed browser | `HEADLESS=0 uv run pytest -m ui` |
| Docker | `docker build -t qa-ai . && docker run --rm -v "$PWD/reports:/app/reports" qa-ai` |

Results of pytest and behave both go to `reports/allure-results` (one combined report).

## Global constraints
- Never call `time.sleep()` in `pages/` or `tests/` — use `WebDriverWait` via `BasePage` methods (hook-enforced).
- No locators inside tests: locators live only as class constants in `pages/`.
- No secrets in code. Only the public demo values are allowed (`standard_user`/`secret_sauce`, ReqRes free key
  read from env `REQRES_API_KEY`). Real keys go to `.env` (git-ignored); see `.env.example` (hook-enforced).
- Every test asserts something concrete; tests are independent (no shared state, no order).
- Prefer `@pytest.mark.parametrize` for data variations; give readable ids.
- Test titles/steps for Allure are in Ukrainian; code, identifiers, comments in English.
- Never invent UI elements or API fields: inspect the real page (Playwright MCP) or a real response first.
- A task is finished only when `ruff check` is clean and the changed tests pass (Stop hook runs them).
- Do not run `pip`; use `uv add` / `uv run`. Never `git push --force`.

## AI layer (details in README.md)
- Rules: `.claude/rules/` (ui-selenium-pom, api-requests, reporting-logging), loaded by path.
- Skills: `test-design`, `failure-triage`, `locator-healing` in `.claude/skills/`.
- Commands: `/gen-test`, `/review-qa`, `/analyze-fail` in `.claude/commands/`.
- Subagents: `qa-reviewer` (read-only), `test-writer` (writes + runs pytest) in `.claude/agents/`.
- Hooks: `.claude/hooks/` wired in `.claude/settings.json`; same checks in `.pre-commit-config.yaml`.
- MCP: Playwright MCP in `.mcp.json` for live DOM inspection of saucedemo.
