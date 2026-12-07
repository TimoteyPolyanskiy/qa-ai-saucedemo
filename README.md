# qa-ai-saucedemo — AI-Native QA Repository

Проєкт №3 з курсу «Якість та тестування ПЗ» (ЛНУ) — «ШІ в тестуванні».
Тестовий репозиторій з вбудованою ШІ-системою для **Claude Code**: агент сам «знає» архітектуру
проєкту і правила команди, має QA-скіли й slash-команди, а критичні перевірки (секрети, лінтер,
`time.sleep`, запуск змінених тестів) виконуються **детерміновано** хуками, а не на розсуд моделі.

Об'єкти тестування:
- **Swag Labs** — https://www.saucedemo.com (UI, Selenium + Page Object Model, BDD на behave);
- **ReqRes** — https://reqres.in/api (REST API, `requests`, заголовок `x-api-key` з публічним
  безкоштовним ключем `reqres-free-v1`, читається зі змінної середовища `REQRES_API_KEY`).

Код тестів (POM, Allure, Docker) узято з проєкту 2
([saucedemo-autotests](https://github.com/TimoteyPolyanskiy/saucedemo-autotests)), API-тести — з ЛР5,
і адаптовано під нову структуру.

Ревізія 2 (07.12.2026) додає процес із лекції 04.12: тест-план у Doc-файлі → `/get-case` (кеш або повторне
витягнення) → `/analyze-case` (пре-хук + рев'ю з вердиктом) → `/automate-case` (автоматизація на основі рев'ю,
пост-хук стандартів коду) → Allure → власний MCP-сервер `allure-ci`. Головний файл інструкцій — `AGENTS.md`.

Доказ роботи ШІ-системи — у [AI_WORKFLOW_DEMO.md](AI_WORKFLOW_DEMO.md) (реальні виводи в `docs/demo/`,
для ревізії 2 — у `docs/demo/workflow/`).

## Структура

```text
qa-ai-project/
├── AGENTS.md                     # головний контекст для будь-якого агента: структура, стек, workflow, правила
├── CLAUDE.md                     # імпортує AGENTS.md (@AGENTS.md) + нотатки саме для Claude Code
├── .mcp.json                     # MCP-сервери allure-ci (власний) і Playwright, без секретів
├── docs/test_plan.docx           # тест-план (IEEE 829, 17 кейсів) — джерело для get-case
├── tools/                        # build_test_plan.py (генерує .docx), qa_cases.py (get/validate + кеш)
├── .qa/                          # кеш кейсів (cases.json + test_plan.sha256), reviews/TC-NN.md
├── mcp_servers/                  # allure_ci_server.py — MCP: прогін тестів, Allure, Jenkins
├── .claude/
│   ├── settings.json             # дозволи + хуки UserPromptSubmit / PreToolUse / PostToolUse / Stop
│   ├── rules/                    # 5 правил з `paths:` (+ test-cases, code-standards)
│   ├── skills/                   # get-case, analyze-case, automate-case, test-design, failure-triage, locator-healing
│   ├── commands/                 # /gen-test, /review-qa, /analyze-fail
│   ├── agents/                   # qa-reviewer (лише читання), test-writer (запис + pytest)
│   └── hooks/                    # check_test_plan.py (пре), check_standards.py (пост), block_secrets.py,
│                                 # lint_and_check.py, run_affected_tests.sh
├── .pre-commit-config.yaml       # ті самі запобіжники для кожного git commit
├── .github/workflows/tests.yml   # CI: ruff + запобіжники + pytest + behave + Allure
├── pages/                        # Page Object класи (локатори + @allure.step)
├── tests/ui/                     # UI-тести Selenium (тільки виклики Page Object)
├── tests/api/                    # API-тести requests (фікстура `api`)
├── tests/bdd/                    # behave: login.feature, steps/, environment.py
├── utils/                        # config, driver_factory, api_client, data_generator
├── conftest.py, pytest.ini       # фікстури driver/api, маркери ui/api, скріншот при падінні
├── pyproject.toml, uv.lock       # залежності (uv), налаштування ruff і behave
├── requirements.txt              # експорт для Docker
├── Dockerfile                    # ізольований запуск з Chromium
├── docs/demo/                    # збережені реальні виводи (хуки, виклики Claude, Allure)
└── AI_WORKFLOW_DEMO.md           # доказ роботи
```

## Архітектура ШІ-системи

| Компонент | Файл | Що робить |
|---|---|---|
| Контекст репозиторію | `AGENTS.md` (+ `CLAUDE.md` з `@AGENTS.md`) | Структура, стек, команди, workflow get → analyze → automate, індекс правил, хуки, MCP, глобальні обмеження. Читають Claude Code, Cursor, Codex, Gemini. |
| Тест-план | `docs/test_plan.docx`, `tools/build_test_plan.py` | 17 кейсів TC-01…TC-17 (≥10 кроків з очікуваним результатом, статус автоматизації); 15 автоматизовано. |
| Сховище кейсів | `tools/qa_cases.py`, `.qa/` | `get`: SHA-256 плану збігається → кеш (`source: cache`), інакше повторне витягнення всіх кейсів + список змінених ID. `validate`: перевірка за правилом test-cases. |
| Правило тест-кейсів | `.claude/rules/test-cases.md` | TC-NN, назва в sentence case, ≥10 атомарних кроків, очікуваний результат у кожному, передумови, лише англійська, без описок, одна поведінка. |
| Правило стандартів коду | `.claude/rules/code-standards.md` | Лише POM, явні очікування, Allure-мітки, `TC-NN` у docstring тесту, англійська, без дублювання (рефакторинг), ruff. |
| Скіл/команда get-case | `.claude/skills/get-case/SKILL.md` | `/get-case [TC-NN]` → кейс із кешу або з перечитаного плану. |
| Скіл/команда analyze-case | `.claude/skills/analyze-case/SKILL.md` | `/analyze-case TC-NN` → рев'ю `.qa/reviews/TC-NN.md`: чек-лист, мапінг кроків на Page Objects, `READY_FOR_AUTOMATION` або `NEEDS_WORK` з виправленими кроками. |
| Скіл/команда automate-case | `.claude/skills/automate-case/SKILL.md` | `/automate-case TC-NN` → без READY-рев'ю відмовляє; на основі рев'ю пише тест і методи Page Object, проганяє headless, позначає кейс Automated у плані. |
| Пре-хук | `.claude/hooks/check_test_plan.py` | UserPromptSubmit (+ запасний PreToolUse): кейсу немає → блок і пропозиція написати; кейс неповний → прогалини і пропозиції в контекст агента; automate без READY → блок. |
| Пост-хук | `.claude/hooks/check_standards.py` | PostToolUse (Write/Edit): стандарти S1–S7 (обгортає `lint_and_check.py`), exit 2 зі списком порушень. |
| MCP (власний) | `mcp_servers/allure_ci_server.py`, `.mcp.json` | `run_tests`, `allure_summary`, `failed_tests`, `test_result`, `jenkins_last_build` (Jenkins лише через env). |
| Правило UI | `.claude/rules/ui-selenium-pom.md` | Для `tests/ui/**`, `pages/**`, кроків BDD: обов'язковий POM, пріоритет локаторів (id → `data-test` CSS → XPath), явні очікування, без `time.sleep`. |
| Правило API | `.claude/rules/api-requests.md` | Для `tests/api/**`: `requests` через фікстуру, спершу статус-код, ізольовані дані, ключі лише з env. |
| Правило звітності | `.claude/rules/reporting-logging.md` | Для тестів, `conftest.py`, `utils/`: `@allure.step`, назви тестів, рівні логування, фікстури. |
| Скіл тест-дизайну | `.claude/skills/test-design/SKILL.md` | Класи еквівалентності + граничні значення + таблиця рішень → таблиця тест-кейсів і пропозиція `parametrize`. |
| Скіл тріажу | `.claude/skills/failure-triage/SKILL.md` | Класифікує падіння: дефект продукту / дефект автотесту / нестабільне середовище; баг-репорт у форматі Jira. |
| Скіл на вибір | `.claude/skills/locator-healing/SKILL.md` | Знаходить крихкі XPath/CSS і замінює на стабільні (перевірка на живому DOM). |
| Команда | `.claude/commands/gen-test.md` | `/gen-test <вимога>` → тест-дизайн → тест у `tests/ui|api|bdd` з параметризацією → ruff + pytest. |
| Команда | `.claude/commands/review-qa.md` | `/review-qa <файл|PR>` → рев'ю на антипатерни (немає assert, залежні тести, крихкі локатори, немає негативних сценаріїв) через субагента qa-reviewer. |
| Команда | `.claude/commands/analyze-fail.md` | `/analyze-fail <лог|allure-results>` → скіл failure-triage → виправлення або баг-репорт. |
| Субагент | `.claude/agents/qa-reviewer.md` | Рев'юер, інструменти тільки `Read, Grep, Glob`: файлів не змінює. |
| Субагент | `.claude/agents/test-writer.md` | Пише/виправляє тести, інструменти `Read, Write, Edit, Bash` (для pytest/behave/ruff). |
| Хук безпеки | `.claude/hooks/block_secrets.py` | PreToolUse (Write/Edit/Bash): блокує ключі/паролі в коді та `rm -rf /`, `git push --force`, `curl … \| sh` (exit 2). |
| Хук якості | `.claude/hooks/lint_and_check.py` | `ruff check` файлу + заборона `time.sleep`; з ревізії 2 викликається з `check_standards.py`. |
| Хук верифікації | `.claude/hooks/run_affected_tests.sh` | Stop: запускає змінені/нові тести (pytest) і `behave --dry-run` для `.feature`; поки падають — агент не може завершити. |
| Git-хуки | `.pre-commit-config.yaml` | ruff + перевірка секретів + стандарти коду (`check_standards.py --files`) при кожному коміті. |
| MCP Playwright | `.mcp.json` | `@playwright/mcp` (headless Chromium): агент бачить реальний DOM saucedemo, а не вигадує локатори. |
| CI/CD | `.github/workflows/tests.yml`, `Dockerfile` | GitHub Actions: ruff, запобіжники, кеш тест-плану синхронний з .docx, handshake MCP `allure-ci`, self-test хука, pytest (headless), behave, звіт Allure як артефакт. |

## Встановлення

Потрібні: Python 3.13 через [uv](https://docs.astral.sh/uv/), Chromium/Chrome (+ chromedriver або
Selenium Manager), Node.js (для `npx`: Allure CLI і Playwright MCP), Java (для Allure CLI).

```bash
git clone https://github.com/TimoteyPolyanskiy/qa-ai-saucedemo.git
cd qa-ai-saucedemo
uv sync                      # створює .venv з усіма залежностями
cp .env.example .env         # за потреби змініть значення; .env не потрапляє в Git
uv run pre-commit install    # Git-хуки (ruff + секрети + стандарти коду)
```

## Запуск тестів

```bash
uv run pytest                 # усі UI (headless) + API тести
uv run pytest -m ui           # лише UI
uv run pytest -m api          # лише API
HEADLESS=0 uv run pytest -m ui   # з видимим браузером
uv run behave                 # BDD-сценарії (tests/bdd)
uv run behave --dry-run       # лише перевірка синтаксису .feature і наявності кроків
uv run ruff check .           # лінтер
```

Allure (результати pytest і behave пишуться в одну теку `reports/allure-results`):

```bash
npx -y allure-commandline@2.46.1 generate reports/allure-results -o reports/allure-report --clean
npx -y allure-commandline@2.46.1 open reports/allure-report
```

Docker:

```bash
docker build -t qa-ai .
docker run --rm -v "$PWD/reports:/app/reports" qa-ai
```

## Workflow get → analyze → automate

```text
/get-case                 # список усіх кейсів плану (source: cache | test plan (re-extracted))
/get-case TC-16           # один кейс
/analyze-case TC-17       # пре-хук знайде прогалини → NEEDS_WORK + запропоновані кроки для плану
/analyze-case TC-15       # повний кейс → .qa/reviews/TC-15.md: READY_FOR_AUTOMATION
/automate-case TC-15      # тест за рев'ю → пост-хук → pytest headless → TC-15 Automated у плані
```

Змінити план: відредагувати `CASES` у `tools/build_test_plan.py` → `uv run python tools/build_test_plan.py`
→ наступний `/get-case` сам побачить новий SHA-256 і перечитає всі кейси. Без агента:
`uv run python tools/qa_cases.py get TC-15`, `uv run python tools/qa_cases.py validate all`.

MCP `allure-ci` у сесії Claude Code: «Покажи allure_summary і failed_tests останнього прогону». Jenkins:
задайте `JENKINS_URL`, `JENKINS_USER`, `JENKINS_TOKEN` у `.env` (без цього `jenkins_last_build` відповідає
«not configured»).

## Як користуватися командами (Claude Code)

Відкрийте Claude Code у корені репозиторію (`claude`); `CLAUDE.md`, правила, скіли, субагенти, хуки
і MCP підхоплюються автоматично (при першому запуску підтвердіть довіру до теки і MCP-сервер).

```text
/gen-test UI: сторінка деталей товару — назва, опис і ціна збігаються з карткою каталогу
/gen-test API: GET /users/{id} — існуючі id 1..12 → 200, неіснуючі → 404
/review-qa tests/ui/test_cart.py
/analyze-fail docs/demo/failing_run.log
```

Без інтерактивного режиму (так створено докази в `docs/demo/`):

```bash
claude -p "/analyze-fail docs/demo/failing_run.log" --model sonnet
```

Скіли можна викликати й словами: «Застосуй test-design до вимоги …», «Полагодь крихкі локатори в pages/cart_page.py».

## Як працюють хуки

Claude Code передає хуку JSON з описом дії (`tool_name`, `tool_input`). Код виходу **2** означає
«заборонено»: дія не виконується (PreToolUse) або агент отримує повідомлення і мусить виправити
(PostToolUse, Stop).

0. **`check_test_plan.py` (пре-хук: UserPromptSubmit для `/analyze-case`, `/automate-case`; запасний
   PreToolUse на Bash|Skill).** Перевіряє кейс у тест-плані до початку аналізу. Кейсу немає → exit 2 і
   пропозиція написати його; неповний → прогалини і варіант доповнення в контекст агента (вердикт лише
   NEEDS_WORK); `/automate-case` без `Verdict: READY_FOR_AUTOMATION` у `.qa/reviews/TC-NN.md` → exit 2.
1. **`block_secrets.py` (PreToolUse: Write | Edit | MultiEdit | Bash).** Шукає в новому вмісті файлів
   присвоєння ключів/паролів/токенів рядковим літералам і відомі формати ключів (`sk-…`, `ghp_…`, `AKIA…`,
   приватні ключі). Дозволено лише публічні демо-значення (`secret_sauce`, `reqres-free-v1`). Для Bash
   блокує `rm -rf /` чи `~`, `git push --force`, `curl … | sh`, `mkfs`, `dd of=/dev/…`.
2. **`check_standards.py` (пост-хук, PostToolUse: Write | Edit `*.py`).** Обгортає `lint_and_check.py`
   (ruff + `time.sleep`) і додає правила `code-standards.md`: локатори/`find_element` у тестах, кирилиця,
   Allure-мітки, `TC-NN` у docstring UI-тесту (ID має бути в плані), дубльовані блоки по 4 рядки між
   тестами. Порушення повертаються агенту списком (exit 2).
3. **`run_affected_tests.sh` (Stop).** Бере змінені й нові файли відносно `HEAD`, запускає змінені тести
   pytest і `behave --dry-run` (потім `behave`) для змінених `.feature`/кроків. Поки тести падають, агент
   не може завершити задачу (після 3 спроб хук пропускає з попередженням, щоб не було нескінченного циклу).
4. **pre-commit** повторює ці перевірки для кожного коміту — і людини, і агента. CI повторює їх на GitHub.

Відтворити демонстрацію хуків: `bash docs/demo/run_hook_demo.sh` (вивід — `docs/demo/hooks_demo.txt`;
у ревізії 1 там був ще окремий `lint_and_check.py`) і `bash docs/demo/workflow/hooks_workflow_demo.sh`
(пре- і пост-хук workflow, вивід — `docs/demo/workflow/hooks_workflow_demo.txt`).
