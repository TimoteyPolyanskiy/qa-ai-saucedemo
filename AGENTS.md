# AGENTS.md — qa-ai-saucedemo (AI-native QA repository)

Main instruction file for any coding agent (Claude Code, Cursor, Codex, Gemini / Antigravity).
Claude-Code-specific notes are in `CLAUDE.md`, which imports this file.

Test automation for **Swag Labs** (https://www.saucedemo.com, UI) and **ReqRes** (https://reqres.in/api,
REST API), driven by a Doc-file test plan and an AI workflow **get-case → analyze-case → automate-case**
with deterministic pre/post hooks and an Allure/CI MCP server.

## Stack
Python 3.13 (**uv**), pytest 9, Selenium 4 (Chromium, headless by default), requests, behave (Gherkin),
allure-pytest + allure-behave, ruff, pre-commit, python-docx + pyspellchecker (test plan tooling),
MCP Python SDK (`mcp`), Docker, GitHub Actions.

## Repository map
```
AGENTS.md            this file (main context)      CLAUDE.md   Claude Code notes, imports AGENTS.md
docs/test_plan.docx  test plan (IEEE 829, 17 cases) - source of truth for the workflow
tools/               build_test_plan.py (plan content -> .docx), qa_cases.py (get / validate, SHA-256 cache),
                     qa_vocabulary.txt (typo-check words), mcp_handshake.py (CI smoke check)
.qa/                 case store: cases.json + test_plan.sha256 (cache), reviews/TC-NN.md (analyze verdicts)
pages/               Page Objects: locators + @allure.step methods. BasePage = explicit waits
tests/ui/            Selenium tests (Page Object methods only); shared flows in tests/ui/flows.py
tests/api/           requests tests via the `api` fixture (utils/api_client.py)
tests/bdd/           behave: *.feature, steps/, environment.py
utils/               config.py (URLs, demo users), driver_factory.py, api_client.py, data_generator.py
mcp_servers/         allure_ci_server.py - MCP server: run tests, Allure summary/failures, Jenkins status
.claude/             rules/, skills/, commands/, agents/, hooks/, settings.json
docs/demo/           saved real outputs (docs/demo/workflow/ = get -> analyze -> automate runs)
reports/             allure-results / allure-report (git-ignored)
```

## Commands
| Purpose | Command |
|---|---|
| Install | `uv sync` |
| All pytest tests (UI + API) | `uv run pytest` (only UI / API: `-m ui` / `-m api`) |
| BDD | `uv run behave` (syntax only: `uv run behave --dry-run`) |
| Lint | `uv run ruff check .` |
| Test plan: list / one case | `uv run python tools/qa_cases.py get [TC-NN]` |
| Test plan: check a case | `uv run python tools/qa_cases.py validate TC-NN` (or `all`) |
| Rebuild the .docx after editing cases | `uv run python tools/build_test_plan.py` |
| Allure report | `npx -y allure-commandline@2.46.1 generate reports/allure-results -o reports/allure-report --clean` |
| Open Allure | `npx -y allure-commandline@2.46.1 open reports/allure-report` |
| Headed browser | `HEADLESS=0 uv run pytest -m ui` |
| Docker | `docker build -t qa-ai . && docker run --rm -v "$PWD/reports:/app/reports" qa-ai` |

## AI workflow: get → analyze → automate
1. **get-case `TC-NN`** — `tools/qa_cases.py get`: SHA-256 of `docs/test_plan.docx` vs `.qa/test_plan.sha256`.
   Unchanged → cases from `.qa/cases.json` (`source: cache`). Changed → all cases re-extracted from the .docx
   (`source: test plan (re-extracted)` + added / changed / removed IDs).
2. **analyze-case `TC-NN`** — **pre-hook** `check_test_plan.py` validates the case first (missing → blocked
   with a proposal to write it; incomplete → gaps + suggested completion injected). The review checks
   `.claude/rules/test-cases.md` and maps every step to Page Objects, then writes `.qa/reviews/TC-NN.md` with
   `Verdict: READY_FOR_AUTOMATION` or `Verdict: NEEDS_WORK` (+ proposed fixed steps for the plan).
3. **automate-case `TC-NN`** — refuses without a READY review (pre-hook blocks too); uses the review as input,
   writes the test + Page Object methods, **post-hook** `check_standards.py` enforces
   `.claude/rules/code-standards.md` after every write, runs the test headless until green, marks the case
   `Automated` in the plan and rebuilds the .docx.
4. Results → Allure; the **allure-ci MCP server** reports summary / failures / Jenkins build to the agent.

## Rules index (`.claude/rules/`, loaded by `paths:`)
| File | Applies to | Essence |
|---|---|---|
| `test-cases.md` | test plan, `tools/`, `.qa/` | TC-NN, sentence-case title, ≥10 atomic steps, expected result per step, preconditions, English only, no typos, one behaviour |
| `code-standards.md` | `tests/**`, `pages/**` | POM only, explicit waits, Allure metadata, TC-NN in test docstring, English, no duplicated code, ruff clean |
| `ui-selenium-pom.md` | UI tests, pages, BDD steps | locator priority, no sleep, flows, negative paths |
| `api-requests.md` | API tests, client | status code first, isolated data, no tokens in code |
| `reporting-logging.md` | tests, pages, utils, conftest | Allure steps/titles (English), logging levels, fixtures |

## Global constraints
- Never `time.sleep()` in `pages/` or `tests/`; wait with `WebDriverWait` via `BasePage` (hook-enforced).
- No locators inside tests: locators live only as class constants in `pages/`.
- Code, identifiers, comments, Allure titles and steps, the test plan: **English**.
- No secrets in code. Allowed public demo values: `standard_user`/`secret_sauce`, ReqRes free key from env
  `REQRES_API_KEY`. Jenkins credentials only via env (`.env`, git-ignored; see `.env.example`).
- Every test asserts something concrete; tests are independent; parametrize data variations with ids.
- Never invent UI elements, messages or API fields: inspect the real page (Playwright MCP) or a real response.
- A task is finished only when `ruff check` is clean and the changed tests pass (Stop hook runs them).
- `uv` only (no `pip`). Never `git push --force`.

## Hooks (deterministic guardrails, `.claude/hooks/`)
| Hook | Event | Does |
|---|---|---|
| `check_test_plan.py` (**pre**) | UserPromptSubmit + PreToolUse(Bash\|Skill) | validates the case before analyze/automate; blocks missing cases / automation without READY review; injects gaps + proposals |
| `block_secrets.py` | PreToolUse(Write\|Edit\|Bash) | blocks hard-coded secrets and dangerous shell commands |
| `check_standards.py` (**post**) | PostToolUse(Write\|Edit) | code-standards S1–S7 (wraps `lint_and_check.py`: ruff + sleep) |
| `run_affected_tests.sh` | Stop | runs changed tests / behave before the agent may finish |
Same checks in `.pre-commit-config.yaml` and GitHub Actions.

## MCP servers (`.mcp.json`, no secrets)
- `allure-ci` (own, `mcp_servers/allure_ci_server.py`, stdio): `run_tests`, `allure_summary`, `failed_tests`,
  `test_result`, `jenkins_last_build` (needs `JENKINS_URL/USER/TOKEN` env; otherwise "not configured").
- `playwright` (`@playwright/mcp`): live DOM inspection of saucedemo for locators.

## Other skills, commands, agents
Workflow skills = slash commands `get-case`, `analyze-case`, `automate-case` (`.claude/skills/`). Skills
`test-design`, `failure-triage`, `locator-healing`; commands `/gen-test`, `/review-qa`,
`/analyze-fail`; subagents `qa-reviewer` (read-only) and `test-writer` (writes + runs pytest).
