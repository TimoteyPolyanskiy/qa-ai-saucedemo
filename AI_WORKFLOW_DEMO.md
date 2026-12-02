# AI Workflow Demo — доказ роботи ШІ-системи

Усе нижче — **реальні** запуски 02.12.2026 на Linux (Python 3.13, Chromium 155, Claude Code 2.1.334).
Повні сирі виводи лежать у [`docs/demo/`](docs/demo/); тут наведено цитати.

Виклики Claude Code робилися без інтерактиву, усередині репозиторію, лише моделлю **Sonnet**:
`claude -p "<prompt>" --model sonnet --output-format stream-json --include-hook-events`
(скрипт [`docs/demo/run_claude.sh`](docs/demo/run_claude.sh)). Для кожного виклику збережено:
`claude_<name>_prompt.txt` (промпт), `claude_<name>_stream.jsonl` (повний потік подій, включно з подіями хуків),
`claude_<name>.md` (читабельна стенограма). У першому рядку потоку прибрано лише особисті
плагіни/конектори користувача ([`sanitize.py`](docs/demo/sanitize.py)); проєктні елементи, усі виклики
інструментів, хуків і результати не змінювались.

| # | Виклик | Що демонструє | Результат | Вартість |
|---|---|---|---|---|
| 1 | `/analyze-fail docs/demo/failing_run.log` | команда + скіл failure-triage | дефект продукту, баг-репорт Jira | $0.17 |
| 2 | запит на test-design (вимога до форми входу) | скіл test-design + рефакторинг тесту + хуки PostToolUse/Stop | 7 кейсів `test_login_rejected` (3 нові), 8 passed | $0.21 |
| 3 | `/gen-test UI: сторінка деталей товару` (спроба 1) | правило «не вигадувати елементи» | агент **відмовився** писати тест без доступу до DOM | $0.19 |
| 4 | `/gen-test …` (спроба 2, дозволено Playwright MCP) | команда + MCP + субагент qa-reviewer + хуки | `ProductPage` + 15 тестів, 15 passed; рев'ю 13 зауважень | $0.46 |

## Автотести, створені або відрефакторені через команди і скіли

| Тест | Як створено | Стан |
|---|---|---|
| `tests/ui/test_product_details.py::TestProductDetails::test_details_match_catalogue_card[5 товарів]` | `/gen-test` (виклик 4) | 5 passed |
| `…::test_add_and_remove_on_details_page[5 товарів]` | `/gen-test` (виклик 4) | 5 passed |
| `…::test_back_to_products_returns_to_catalogue[5 товарів]` | `/gen-test` (виклик 4) | 5 passed |
| `pages/product_page.py` (новий Page Object), методи `open_product`, `get_item_description`, `get_item_price` у `pages/inventory_page.py` | `/gen-test` (виклик 4), локатори взято з живого DOM через Playwright MCP | використовуються тестами вище |
| `tests/ui/test_login.py::test_login_rejected` — 7 кейсів (`unknown_user`, `username_uppercase`, `both_empty` нові; 4 старі переписано на константи) | скіл `test-design` (виклик 2) | 7 passed |
| `tests/ui/test_problem_user.py::test_problem_user_can_fill_shipping_form` | рекомендація `/analyze-fail` (виклик 1): зберегти як `xfail(strict=True)` | xfailed (відомий дефект) |

Разом через ШІ-команди/скіли: **22 робочі тест-кейси** (15 + 7) і 1 зафіксований дефект.

## 1. Виклик кастомної команди і результат

### 1.1 `/gen-test` → нові тести (виклик 4)

Промпт: [`docs/demo/claude_gen_test_prompt.txt`](docs/demo/claude_gen_test_prompt.txt),
стенограма: [`docs/demo/claude_gen_test.md`](docs/demo/claude_gen_test.md).

Агент спершу подивився реальну сторінку через MCP-сервер Playwright (з `.mcp.json`):

```text
**Tool call** `mcp__playwright__browser_navigate`: `{"url": "https://www.saucedemo.com/"}`
**Tool call** `mcp__playwright__browser_type`: `{"target": "#user-name", "text": "standard_user"}`
**Tool call** `mcp__playwright__browser_click`: `{"target": "[data-test='inventory-item-name'] >> nth=0"}`
**Tool call** `mcp__playwright__browser_evaluate`: `{"function": "() => [...document.querySelectorAll('#inventory_item_container [data-test], …
**Tool call** `mcp__playwright__browser_click`: `{"target": "[data-test='add-to-cart']"}`
```

Потім створив файли (кожен запис пройшов через хуки PreToolUse/PostToolUse), а Stop-хук перед
завершенням сам прогнав нові тести:

```text
**Hook** `Stop` -> exit 0 (success)
run_affected_tests: pytest tests/ui/test_product_details.py
tests/ui/test_product_details.py ...............                         [100%]
============================= 15 passed in 28.82s ==============================
run_affected_tests: PASS - the agent may finish.
```

Відповідь агента (уривок):

> | TC-1 | Дані на сторінці товару збігаються з карткою каталогу | EC (клас «товар існує») | backpack, bike_light, bolt_tshirt, fleece_jacket, onesie | URL містить `inventory-item.html?id=`. Назва, опис і ціна такі самі, як на картці. | High |
> | TC-2 | Add to cart, потім Remove на сторінці товару | EC, перехід станів | ті самі 5 товарів | Після Add: бейдж `1` і кнопка «Remove». Після Remove: бейдж зник і знову кнопка «Add to cart». | High |
> | TC-3 | «Back to products» повертає до каталогу | EC | ті самі 5 товарів | Відкрито каталог («Products»), і товар є в списку. | Medium |
>
> Результат `uv run pytest tests/ui/test_product_details.py -q`: `15 passed in 19.14s`.

### 1.2 `/review-qa` → субагент qa-reviewer (той самий виклик 4)

У рамках бюджету викликів (≤ 4) рев'ю нового файлу виконано в тому ж виклику через субагента
`qa-reviewer`, якому `/review-qa` делегує роботу. Субагент має лише `Read, Grep, Glob` і нічого не змінював:

```text
**Tool call** `Agent`: `{"subagent_type": "qa-reviewer", "description": "Review product details tests", …
```

> | 1 | Medium | `test_product_details.py:20-30` | Еталон самореферентний: сторінку товару порівнюємо лише з карткою каталогу. Якщо обидві покажуть однакову хибну ціну, тест пройде. | Додати в `utils/config.py` таблицю очікуваних даних (назва, ціна) і звіряти з нею. |
> | 2 | Medium | весь файл | Немає негативних і граничних сценаріїв, а правило 6 їх вимагає. | Додати сценарії зі списку нижче, попередньо перевіривши їх на реальному сайті. |
> | 3 | Medium | `:8-9` | `PRODUCTS` і `PRODUCT_IDS` — два паралельні списки, які можуть розійтися. | Використати `pytest.param(..., id=...)`. |
> | … | | | (ще 10 зауважень Low/Info — у стенограмі) | |
>
> **Вердикт рев'юера:** REQUEST CHANGES (light).

Зауваження рев'юера залишено як беклог (див. «Обмеження» нижче).

### 1.3 Спроба 1 `/gen-test`: агент не став вигадувати локатори (виклик 3)

У першій спробі headless-режим не дав агенту дозволу ні на MCP, ні на `uv run python`. Агент не став
вгадувати локатори і зупинився, як вимагають `CLAUDE.md` та правило UI
([`claude_gen_test_attempt1.md`](docs/demo/claude_gen_test_attempt1.md)):

> Тест я не написав. Мені відмовили в запуску і `uv run`, і Playwright MCP, а без цього я не можу перевірити реальні локатори сторінки деталей і запустити тест. […] Правила проєкту забороняють вигадувати елементи, а `/gen-test` вимагає прогнати тест до зеленого.

Після цього в `run_claude.sh` додано дозвіл `mcp__playwright`, і спроба 2 (п. 1.1) вдалася.

## 2. Спрацювання хуків

### 2.1 Хуки всередині реальної сесії агента (виклик 2, test-design)

Агент відредагував `tests/ui/test_login.py`, але використав константи до того, як їх оголосив.
PostToolUse-хук `lint_and_check.py` (ruff) одразу повернув помилку агенту (exit 2), агент виправив файл,
і повторна перевірка пройшла. Перед завершенням Stop-хук прогнав змінений файл
([`claude_test_design.md`](docs/demo/claude_test_design.md)):

```text
**Hook** `PostToolUse:Edit` -> exit 2 (error)
lint_and_check.py found problems in tests/ui/test_login.py - fix them before continuing:
tests/ui/test_login.py:14:60: F821 Undefined name `ERROR_LOCKED_OUT`
tests/ui/test_login.py:15:62: F821 Undefined name `ERROR_NO_MATCH`
...
**Hook** `PostToolUse:Edit` -> exit 0 (success)
...
**Hook** `Stop` -> exit 0 (success)
run_affected_tests: pytest tests/ui/test_login.py
tests/ui/test_login.py ........                                          [100%]
============================== 8 passed in 12.77s ==============================
run_affected_tests: PASS - the agent may finish.
```

### 2.2 Контрольні тригери кожного хука

Скрипт [`docs/demo/run_hook_demo.sh`](docs/demo/run_hook_demo.sh) подає в хуки JSON у форматі Claude Code;
повний вивід: [`docs/demo/hooks_demo.txt`](docs/demo/hooks_demo.txt). Підсумок (exit 2 = заблоковано):

| Хук | Ситуація | Exit |
|---|---|---|
| PreToolUse `block_secrets.py` | Write тесту з `API_KEY = "sk-test-…"` | **2** |
| PreToolUse `block_secrets.py` | Edit `utils/config.py` з `ADMIN_PASSWORD = "…"` | **2** |
| PreToolUse `block_secrets.py` | Write з `os.getenv("REQRES_API_KEY")` | 0 |
| PreToolUse `block_secrets.py` | Bash `rm -rf /`, `rm -rf ~/`, `git push --force origin main`, `curl … \| sh` | **2** (кожна) |
| PreToolUse `block_secrets.py` | Bash `uv run pytest tests/api -q` | 0 |
| PostToolUse `lint_and_check.py` | UI-тест з `time.sleep(3)` і зайвим `import os` | **2** |
| PostToolUse `lint_and_check.py` | той самий файл після виправлення | 0 |
| Stop `run_affected_tests.sh` | новий API-тест з хибним очікуванням (`"Jane"` замість `"Janet"`) | **2** |
| Stop `run_affected_tests.sh` | після виправлення | 0 |
| Stop `run_affected_tests.sh` | новий `.feature` з невизначеним кроком (`behave --dry-run`) | **2** |

Блокування секрету:

```text
BLOCKED by block_secrets.py: possible secret in …/tests/api/test_auth.py:
  line 3: hard-coded credential: API_KEY = "sk-test-xxxxxxxxxxxxxxxxxxxx"
  line 3: OpenAI/Anthropic-style key: API_KEY = "sk-test-xxxxxxxxxxxxxxxxxxxx"
Read keys from environment variables (os.getenv) and put real values in .env (git-ignored); see .env.example and .claude/rules/api-requests.md.
--- exit code: 2
```

Блокування `time.sleep` і помилки лінтера:

```text
lint_and_check.py found problems in tests/ui/test_demo_sleep.py - fix them before continuing:
tests/ui/test_demo_sleep.py:1:8: F401 [*] `os` imported but unused
Found 1 error.
tests/ui/test_demo_sleep.py:9: time.sleep is forbidden in UI code -> use WebDriverWait (BasePage.find/click/wait_for_url): time.sleep(3)
--- exit code: 2
```

Небезпечна команда:

```text
BLOCKED by block_secrets.py: dangerous shell command (force push): `git push --force origin main`. Run a safer, scoped command or ask the user.
--- exit code: 2
```

Stop-хук не дає завершити з падаючим тестом:

```text
run_affected_tests: changed tests FAIL - fix them before finishing (attempt 1/3).
E       AssertionError: assert 'Janet' == 'Jane'
FAILED tests/api/test_demo_single_user.py::test_single_user - AssertionError:...
--- exit code: 2
...
============================== 1 passed in 0.13s ===============================
run_affected_tests: PASS - the agent may finish.
--- exit code: 0
```

### 2.3 Ті самі запобіжники в Git (pre-commit)

[`docs/demo/precommit_demo.txt`](docs/demo/precommit_demo.txt): спроба закомітити тест із ключем і `sleep`:

```text
block hard-coded secrets.................................................Failed
tests/ui/test_leak.py: line 3: hard-coded credential: API_KEY = "sk-test-xxxxxxxxxxxxxxxxxxxx"
no time.sleep in UI code.................................................Failed
tests/ui/test_leak.py:7: time.sleep is forbidden in UI code -> use WebDriverWait (BasePage.find/click/wait_for_url): time.sleep(1)
--- git commit exit code: 1
```

## 3. Баг-репорт і результат тест-дизайну, створені скілами

### 3.1 `/analyze-fail` → скіл failure-triage → баг-репорт Jira (виклик 1)

Вхід: реальний лог падіння [`docs/demo/failing_run.log`](docs/demo/failing_run.log). Тест
`test_problem_user_can_fill_shipping_form` упав з `TimeoutException`. Перед тріажем поведінку
перевірено окремим скриптом ([`problem_user_check.txt`](docs/demo/problem_user_check.txt)):

```text
standard_user: field values after typing = ['Taras', 'Shevchenko', '79000']; url = …/checkout-step-two.html; error = '-'
problem_user: field values after typing = ['o', '', '79000']; url = …/checkout-step-one.html; error = 'Error: Last Name is required'
```

Відповідь агента ([`claude_analyze_fail.md`](docs/demo/claude_analyze_fail.md)), уривок:

> - Classification: **Product defect** (confidence: High)
> - **Stable failure:** my re-run of the single node id failed the same way (`1 failed in 12.33s`) […] It is not flaky.
>
> **Summary:** [Checkout] For `problem_user`, shipping form fields receive wrong input (first name is truncated to "o", last name stays empty) and checkout cannot continue
>
> **Steps to Reproduce:** 1. Log in as `problem_user`. 2. Add "Sauce Labs Backpack" to the cart and open the cart. 3. Click Checkout. 4. Type `Taras` in First Name, `Shevchenko` in Last Name and `79000` in Postal Code. 5. Click Continue.
>
> **Actual Result:** The fields hold `['o', '', '79000']`. The page stays on `/checkout-step-one.html`. It shows `Error: Last Name is required`.
>
> **Expected Result:** Each field contains exactly what was typed […] Continue opens `/checkout-step-two.html`.
>
> **Severity:** Major · **Priority:** P3

Згідно з рекомендацією тест збережено як `@pytest.mark.xfail(strict=True)` у `tests/ui/test_problem_user.py`.
(Коміт `5cfe8b7`, на який посилається звіт, був у тимчасовій локальній гілці `triage-demo`, яку після демо видалено.)

### 3.2 Скіл test-design → таблиця тест-кейсів (виклик 2)

Вимога до форми входу Swag Labs → ([`claude_test_design.md`](docs/demo/claude_test_design.md)), уривок:

> ### Decision table
> | Умова / правило | R1 | R2 | R3 | R4 | R5 |
> |---|---|---|---|---|---|
> | Username заповнений | N | Y | Y | Y | Y |
> | Password заповнений | N/Y | N | Y | Y | Y |
> | Логін відомий (точний регістр) | – | – | N або пароль хибний | Y, заблокований | Y |
> | Пароль правильний | – | – | N | Y | Y |
> | **Дія** | Username is required | Password is required | do not match | locked out | Products |
>
> ### Test cases
> | TC-04 | Невідомий логін | EC | `unknown_user` / `secret_sauce` | do not match | High |
> | TC-07 | Обидва поля порожні | DT | `""` / `""` | Username is required | Medium |
> | TC-08 | Логін в іншому регістрі | EC | `STANDARD_USER` / `secret_sauce` | do not match | Medium |
>
> `uv run pytest tests/ui/test_login.py`: **8 passed**.

## 4. MCP: Playwright запускається з `.mcp.json`

[`docs/demo/mcp_playwright_probe.txt`](docs/demo/mcp_playwright_probe.txt) (скрипт `mcp_probe.py` запускає
сервер саме з `.mcp.json` і викликає `browser_navigate`):

```text
$ npx -y @playwright/mcp@0.0.85 --headless --browser chromium --executable-path /usr/bin/chromium --isolated
server: {'name': 'Playwright', 'version': '1.66.0-alpha-2026-11-09'}
tools: 25 ['browser_close', 'browser_resize', 'browser_console_messages', …]
- Page URL: https://www.saucedemo.com/
- Page Title: Swag Labs
```

У сесіях Claude Code сервер мав статус `{"name": "playwright", "status": "connected", "source": "project"}`.

## 5. Підсумковий прогін і Allure

[`docs/demo/final_run.txt`](docs/demo/final_run.txt), headless:

```text
$ uv run pytest
=================== 42 passed, 1 xfailed in 68.05s (0:01:08) ===================
$ uv run behave
1 feature passed, 0 failed, 0 skipped
3 scenarios passed, 0 failed, 0 skipped
11 steps passed, 0 failed, 0 skipped
```

Allure (pytest + behave в одному звіті): 46 тест-кейсів, 45 passed + 1 skipped (це xfail відомого дефекту), 0 failed.

![Allure overview](docs/demo/allure_overview.png)

## 6. CI (GitHub Actions) і нестабільний згенерований тест

Перший прогін CI ([`docs/demo/ci_run1_failed.log`](docs/demo/ci_run1_failed.log)) пройшов кроки
«Guardrails» і «Hook self-test» (хук повернув exit 2 на фейковий ключ), але pytest дав
`1 failed, 41 passed, 1 xfailed`:

```text
FAILED tests/ui/test_product_details.py::TestProductDetails::test_details_match_catalogue_card[backpack]
  - selenium.common.exceptions.StaleElementReferenceException: Message: stale element reference …
pages/product_page.py:22: in get_name
pages/base_page.py:34: in get_text
```

Тріаж за скілом failure-triage (вручну, бо ліміт викликів Claude вичерпано): **дефект автотесту**, а не
продукту. Локатор `ProductPage.NAME` (`[data-test='inventory-item-name']`) збігається і з картками
каталогу, які ще лишаються в DOM одразу після переходу. Swag Labs їх перемальовує, і знайдений елемент стає stale.
Перевірка DOM показала, що контейнер `#inventory_item_container` є лише на сторінці деталей.
Виправлення (як у скілі locator-healing):
- локатори `ProductPage` прив'язано до `#inventory_item_container`; «Back to products» лишився без прив'язки,
  бо він у шапці;
- `BasePage.get_text` перечитує елемент, якщо його перемалювали (`StaleElementReferenceException` у `ignored_exceptions`);
- `.python-version` = 3.13 (у CI uv спершу взяв Python 3.15).

Після виправлення локально: `15 passed` для `test_product_details.py` і повний прогін, наведений вище.
Повторний CI: **success**, `42 passed, 1 xfailed in 53.24s`, behave 3/3, артефакт `allure` —
https://github.com/TimoteyPolyanskiy/qa-ai-saucedemo/actions/runs/46811082772

## Обмеження (чесно)

- Через ліміт у 4 виклики `/review-qa` окремою командою не запускався. Рев'ю зроблено субагентом
  `qa-reviewer` у виклику 4 (саме йому делегує `/review-qa`). Зауваження рев'юера до
  `test_product_details.py` (#1 еталонні дані, #3 `pytest.param`, негативні сценарії) не виправлено: це беклог.
- Робочу теку не позначено як довірену, тому headless-сесії ігнорували `permissions.allow` з
  `.claude/settings.json`. Потрібні дозволи передано через `--allowedTools` у `run_claude.sh`. Хуки працювали
  (події `hook_response` є в потоці).
- Дефект `problem_user` закладено на saucedemo навмисно (демо-акаунт для помилок). Баг-репорт показує роботу
  скіла, а не нову знахідку.
