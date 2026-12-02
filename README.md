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

Доказ роботи ШІ-системи — у [AI_WORKFLOW_DEMO.md](AI_WORKFLOW_DEMO.md) (реальні виводи в `docs/demo/`).

## Структура

```text
qa-ai-project/
├── CLAUDE.md                     # головний контекст для агента: структура, стек, команди, обмеження
├── .mcp.json                     # MCP-сервер Playwright (інспекція DOM), без секретів
├── .claude/
│   ├── settings.json             # дозволи + хуки PreToolUse / PostToolUse / Stop
│   ├── rules/                    # правила, прив'язані до шляхів (frontmatter `paths:`)
│   ├── skills/                   # test-design, failure-triage, locator-healing
│   ├── commands/                 # /gen-test, /review-qa, /analyze-fail
│   ├── agents/                   # qa-reviewer (лише читання), test-writer (запис + pytest)
│   └── hooks/                    # block_secrets.py, lint_and_check.py, run_affected_tests.sh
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
| Контекст репозиторію | `CLAUDE.md` | Структура, стек, команди pytest / Allure / behave / ruff, глобальні обмеження (POM, без `sleep`, без секретів). Claude Code читає його автоматично. |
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
| Хук якості | `.claude/hooks/lint_and_check.py` | PostToolUse (Write/Edit `*.py`): `ruff check` файлу + заборона `time.sleep` у `tests/ui`, `tests/bdd`, `pages`. |
| Хук верифікації | `.claude/hooks/run_affected_tests.sh` | Stop: запускає змінені/нові тести (pytest) і `behave --dry-run` для `.feature`; поки падають — агент не може завершити. |
| Git-хуки | `.pre-commit-config.yaml` | ruff + перевірка секретів + заборона `sleep` при кожному коміті. |
| MCP | `.mcp.json` | `@playwright/mcp` (headless Chromium): агент бачить реальний DOM saucedemo, а не вигадує локатори. |
| CI/CD | `.github/workflows/tests.yml`, `Dockerfile` | GitHub Actions: ruff, запобіжники, self-test хука, pytest (headless), behave, звіт Allure як артефакт. |

## Встановлення

Потрібні: Python 3.13 через [uv](https://docs.astral.sh/uv/), Chromium/Chrome (+ chromedriver або
Selenium Manager), Node.js (для `npx`: Allure CLI і Playwright MCP), Java (для Allure CLI).

```bash
git clone https://github.com/TimoteyPolyanskiy/qa-ai-saucedemo.git
cd qa-ai-saucedemo
uv sync                      # створює .venv з усіма залежностями
cp .env.example .env         # за потреби змініть значення; .env не потрапляє в Git
uv run pre-commit install    # Git-хуки (ruff + секрети + sleep)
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

1. **`block_secrets.py` (PreToolUse: Write | Edit | MultiEdit | Bash).** Шукає в новому вмісті файлів
   присвоєння ключів/паролів/токенів рядковим літералам і відомі формати ключів (`sk-…`, `ghp_…`, `AKIA…`,
   приватні ключі). Дозволено лише публічні демо-значення (`secret_sauce`, `reqres-free-v1`). Для Bash
   блокує `rm -rf /` чи `~`, `git push --force`, `curl … | sh`, `mkfs`, `dd of=/dev/…`.
2. **`lint_and_check.py` (PostToolUse: Write | Edit `*.py`).** Запускає `ruff check` для зміненого файлу
   і шукає `time.sleep` у `tests/ui/`, `tests/bdd/`, `pages/`. Помилки повертаються агенту.
3. **`run_affected_tests.sh` (Stop).** Бере змінені й нові файли відносно `HEAD`, запускає змінені тести
   pytest і `behave --dry-run` (потім `behave`) для змінених `.feature`/кроків. Поки тести падають, агент
   не може завершити задачу (після 3 спроб хук пропускає з попередженням, щоб не було нескінченного циклу).
4. **pre-commit** повторює ці перевірки для кожного коміту — і людини, і агента. CI повторює їх на GitHub.

Відтворити демонстрацію хуків: `bash docs/demo/run_hook_demo.sh` (вивід — `docs/demo/hooks_demo.txt`).
