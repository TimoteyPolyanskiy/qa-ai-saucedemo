# AI Workflow Demo — доказ роботи ШІ-системи

## 0. Workflow: get → analyze → automate (ревізія 2, 07.12.2026)

Реалізовано процес, описаний на лекції 04.12: тест-план у Doc-файлі → `/get-case` (кеш або повторне
витягнення) → `/analyze-case` (пре-хук + рев'ю з вердиктом) → `/automate-case` (на вході рев'ю, пост-хук
стандартів, headless-прогін) → Allure → MCP-сервер `allure-ci`. Головний файл інструкцій — [`AGENTS.md`](AGENTS.md).

Шість headless-викликів Claude Code (Sonnet, Claude Code 2.1.337, Chromium 158) зроблено скриптом
[`docs/demo/workflow/run_claude.sh`](docs/demo/workflow/run_claude.sh). Для кожного збережено
`<NN>_<name>_prompt.txt`, `_stream.jsonl` (усі події, включно з хуками) і `.md` (стенограма).

| # | Виклик | Що показує | Результат | Вартість |
|---|---|---|---|---|
| 1 | `/get-case TC-16` | кеш тест-плану | `source: cache` | $0.12 |
| 2 | `/get-case TC-16` після виправлення описки в плані | повторне витягнення | `source: test plan (re-extracted)`, `changed ['TC-16']` | $0.12 |
| 3 | `/analyze-case TC-17` | пре-хук на неповному кейсі | 3 прогалини, `Verdict: NEEDS_WORK` + виправлена таблиця кроків | $0.23 |
| 4 | `/analyze-case TC-15` | рев'ю повного кейсу | `Verdict: READY_FOR_AUTOMATION` + мапінг на Page Objects | $0.26 |
| 5 | `/automate-case TC-15` | автоматизація за рев'ю, пост-хук | 1 блокування пост-хуком → виправлено → `1 passed`, TC-15 → Automated | $0.29 |
| 6 | запит до MCP `allure-ci` | MCP-інтеграція з Allure/Jenkins | 47 тестів, 0 failed; Jenkins «not configured» | $0.13 |

Виклик `00_name_conflict` (до виклику 1, модель не запускалась, $0) зафіксував реальну проблему:
скіл і команда з однаковою назвою конфліктують. Тому `/get-case`, `/analyze-case`, `/automate-case` — це
самі скіли (`argument-hint`, `$ARGUMENTS`); окремі файли `.claude/commands/*-case.md` прибрано (див. `CLAUDE.md`).

### 0.1 Тест-план у Doc-файлі і сховище кейсів

[`docs/test_plan.docx`](docs/test_plan.docx) — план за IEEE 829 (ідентифікатор, scope, items, approach,
environment, entry/exit criteria) і 17 кейсів TC-01…TC-17. Кожен кейс має пріоритет, передумови, тестові
дані, статус автоматизації і ≥10 кроків з очікуваним результатом (окрім навмисно неповного TC-17).
Вміст генерує [`tools/build_test_plan.py`](tools/build_test_plan.py) (детерміновано: однаковий вміст дає
однаковий SHA-256). Розбирає .docx [`tools/qa_cases.py`](tools/qa_cases.py); кеш — [`.qa/cases.json`](.qa/cases.json)
і [`.qa/test_plan.sha256`](.qa/test_plan.sha256).

Стан після демо: 17 кейсів, 15 Automated (14 з проєкту 2 і ревізії 1, плюс TC-15 з виклику 5), 2 Not automated
(TC-16 повний, TC-17 навмисно неповний).

### 0.2 `/get-case`: кеш і повторне витягнення (виклики 1–2)

Виклик 1 ([`01_get_case_cache.md`](docs/demo/workflow/01_get_case_cache.md)): план не змінювався.

```text
**Hook** `UserPromptSubmit` -> exit 0 (success)
**Tool call** `Bash`: `{"command": "uv run python tools/qa_cases.py get TC-16", ...}`
test plan: docs/test_plan.docx (sha256 626215cd890c...)
source: cache
...
| 10 | Check the cart icon | The cart badge shwos 1 |
```

Агент сам помітив описку («shwos»). Її виправлено в `tools/build_test_plan.py`, .docx перезібрано
(коміт «Fix typo in TC-16 step 10 of the test plan»). Виклик 2
([`02_get_case_reextract.md`](docs/demo/workflow/02_get_case_reextract.md)):

```text
test plan: docs/test_plan.docx (sha256 0553354b99a5...)
source: test plan (re-extracted)
changes: added [], changed ['TC-16'], removed []
...
| 10 | Check the cart icon | The cart badge shows 1 |
```

### 0.3 Пре-хук і `/analyze-case` на неповному кейсі (виклик 3)

Пре-хук [`check_test_plan.py`](.claude/hooks/check_test_plan.py) спрацював на `UserPromptSubmit` до того,
як модель почала роботу ([`03_analyze_incomplete.md`](docs/demo/workflow/03_analyze_incomplete.md)):

```text
**Hook** `UserPromptSubmit` -> exit 0 (success)
{"systemMessage": "pre-hook: TC-17 is INCOMPLETE (3 gaps) - propose plan fixes", "hookSpecificOutput":
 {"hookEventName": "UserPromptSubmit", "additionalContext": "PRE-HOOK check_test_plan.py: TC-17 'About link
 opens the Sauce Labs website' is INCOMPLETE in docs/test_plan.docx. Gaps: only 6 steps, at least 10 atomic
 steps are required; step 1 is not atomic ('Log in as standard_user'): ...; step 3 has no expected result.
 ... Suggested completion: add at least 4 atomic steps ... || replace the combined login step with the 5
 standard login steps ... || write a concrete, observable expected result for step 3. ..."}}
```

Рев'ю [`.qa/reviews/TC-17.md`](.qa/reviews/TC-17.md), уривок:

```text
| TC3 >= 10 atomic steps | FAIL | 6 steps; step 1 "Log in as standard_user" is not atomic |
| TC4 Expected result per step | FAIL | Step 3 has none |
| TC10 Real UI elements/messages | NOT VERIFIED | The "About" link and its URL are not in `pages/`; verify on the live page |
## Proposed fix for the test plan
| 6 | Click the menu button in the top left corner | The side menu opens |
| 7 | Check the side menu links | The "About" link is shown |
| 8 | Click the "About" link | The browser leaves the catalogue in the same tab |
| 9 | Check the address bar | The URL starts with https://saucelabs.com |
...
Verdict: NEEDS_WORK
```

Агент запропонував 11 кроків і готовий запис `CASES` для плану, але сам план не змінював. Пропозицію не
застосовано навмисно: TC-17 лишається прикладом для пре-хука.

### 0.4 `/analyze-case` на повному кейсі (виклик 4)

```text
**Hook** `UserPromptSubmit` -> exit 0 (success)
{"systemMessage": "pre-hook: TC-15 is complete (13 steps, 0 gaps)", ...}
```

[`.qa/reviews/TC-15.md`](.qa/reviews/TC-15.md): усі правила TC1–TC11 PASS, кожен крок зіставлено з методом
Page Object, бракує лише `CheckoutPage.click_cancel` (агент позначив id `cancel` як «verify on the live page»).

```text
| 11 | Click "Cancel" | `CheckoutPage.click_cancel` to add; then `InventoryPage.is_opened` | **Missing** |
Steps 1-10 are covered by `open_checkout_overview(driver, [BACKPACK])`.
Verdict: READY_FOR_AUTOMATION
```

### 0.5 `/automate-case` і пост-хук (виклик 5)

Пре-хук пропустив виклик, бо рев'ю має READY_FOR_AUTOMATION. Агент читав рев'ю як вхід, додав
`CANCEL_BUTTON` і `click_cancel()` у `pages/checkout_page.py` і написав тест. Пост-хук
[`check_standards.py`](.claude/hooks/check_standards.py) заблокував одну проміжну правку
([`05_automate.md`](docs/demo/workflow/05_automate.md)):

```text
**Hook** `PostToolUse:Edit` -> exit 2 (error)
POST-HOOK check_standards.py: tests/ui/test_checkout.py violates .claude/rules/code-standards.md. Fix every item, then continue:
- S1 ruff: tests/ui/test_checkout.py:4:29: F401 [*] `pages.cart_page.CartPage` imported but unused
- S1 ruff: tests/ui/test_checkout.py:5:34: F401 [*] `pages.inventory_page.InventoryPage` imported but unused
...
**Hook** `PostToolUse:Edit` -> exit 0 (success)
check_standards.py: tests/ui/test_checkout.py meets code-standards.md (S1-S7)
...
tests/ui/test_checkout.py .                                              [100%]
============================== 1 passed in 1.88s ===============================
...
source: test plan (re-extracted)
changes: added [], changed ['TC-15'], removed []
cases: 17 (15 automated, 2 not automated)
...
**Hook** `Stop` -> exit 0 (success)
run_affected_tests: pytest tests/ui/test_checkout.py
============================== 6 passed in 8.97s ===============================
```

Створений тест (`tests/ui/test_checkout.py::test_cancel_on_overview_keeps_cart`):

```python
@allure.feature("Checkout")
@allure.story("Order overview")
@allure.title("Cancel on the order overview keeps the cart")
@allure.severity(allure.severity_level.NORMAL)
def test_cancel_on_overview_keeps_cart(driver):
    """TC-15: Cancel on the checkout overview keeps the cart."""
    checkout = open_checkout_overview(driver, [BACKPACK])
    checkout.click_cancel()

    inventory = InventoryPage(driver)
    assert inventory.is_opened()
    assert inventory.get_cart_count() == 1
    inventory.open_cart()
    assert CartPage(driver).get_item_names() == [BACKPACK]
```

### 0.6 Контрольні тригери пре- і пост-хука

[`docs/demo/workflow/hooks_workflow_demo.sh`](docs/demo/workflow/hooks_workflow_demo.sh) подає в хуки JSON у
форматі Claude Code; вивід — [`hooks_workflow_demo.txt`](docs/demo/workflow/hooks_workflow_demo.txt).

| Хук | Ситуація | Exit |
|---|---|---|
| пре `check_test_plan.py` | `/analyze-case TC-99`: кейсу немає в плані → пропозиція написати його | **2** |
| пре `check_test_plan.py` | `/automate-case TC-17`: кейс неповний | **2** |
| пре `check_test_plan.py` | `/automate-case TC-16`: немає READY-рев'ю | **2** |
| пре `check_test_plan.py` | PreToolUse: агент запускає `qa_cases.py validate TC-17` → прогалини додано в контекст | 0 |
| пост `check_standards.py` | тест з `time.sleep`, `By.ID` у тесті, кирилицею, без Allure-міток і TC-id, з дублюванням | **2** |
| пост `check_standards.py` | той самий тест після рефакторингу (через `open_product_details`) | 0 |

```text
- S2 tests/ui/test_demo_standards.py:17: time.sleep is forbidden in UI code -> use WebDriverWait ...
- tests/ui/test_demo_standards.py:11: S4 Cyrillic text - code, Allure titles and steps are English only: @allure.title("Перевірка кнопки")
- tests/ui/test_demo_standards.py:12: S5 test_add_button misses Allure metadata ['allure.feature', 'allure.severity', 'allure.story']
- tests/ui/test_demo_standards.py:12: S6 test_add_button has no docstring naming its test case (first docstring line like: TC-NN: <case title>.)
- tests/ui/test_demo_standards.py: S7 duplicated block in ['test_add_button', 'test_remove_button'] -> extract a helper ...
- tests/ui/test_demo_standards.py:18: S3 locator/find_element in a test -> move it to a Page Object in pages/: assert driver.find_element(By.ID, "add-to-cart").is_displayed()
--- exit code: 2
```

Той самий `check_standards.py` спершу знайшов порушення і в наявному коді (немає TC-id у docstring,
дубль у `test_product_details.py`, українські Allure-тексти). Код виправлено: Allure-тексти англійською,
docstring `TC-NN` у кожному UI-тесті, спільні кроки винесено в `tests/ui/flows.py`.

### 0.7 MCP-сервер `allure-ci` (виклик 6 і клієнтський handshake)

Власний сервер [`mcp_servers/allure_ci_server.py`](mcp_servers/allure_ci_server.py) (офіційний MCP SDK, stdio)
підключено в [`.mcp.json`](.mcp.json). У сесії Claude він мав статус
`{"name": "allure-ci", "status": "connected", "source": "project"}`
([`06_mcp_allure.md`](docs/demo/workflow/06_mcp_allure.md)):

```text
**Tool call** `mcp__allure-ci__allure_summary`: `{}`
**Tool call** `mcp__allure-ci__failed_tests`: `{}`
**Tool call** `mcp__allure-ci__test_result`: `{"name": "test_cancel_on_overview_keeps_cart"}`
**Tool call** `mcp__allure-ci__jenkins_last_build`: `{"job": "saucedemo-autotests"}`
...
| 47 | 46 | 0 | 0 | 1 | 97.9 % |
**Passed**, тривалість 2.0 с. ... Усі 16 кроків passed
**Статус збірки невідомий.** Jenkins не налаштований, тому запит до нього не надсилався.
```

Окремий клієнтський handshake ([`docs/demo/mcp_allure_probe.py`](docs/demo/mcp_allure_probe.py) →
[`mcp_allure_probe.txt`](docs/demo/mcp_allure_probe.txt)):

```text
server: allure-ci | protocol: 2025-11-25
tools: ['run_tests', 'allure_summary', 'failed_tests', 'test_result', 'jenkins_last_build']
>>> tools/call run_tests {"target": "tests/ui/test_cart.py"}
  "summary": "============================== 2 passed in 2.50s ==============================="
>>> tools/call allure_summary {}
  "total": 47, "passed": 46, "failed": 0, "broken": 0, "skipped": 1, ...
```

### 0.8 Підсумковий прогін ревізії 2

[`docs/demo/workflow/final_run.txt`](docs/demo/workflow/final_run.txt), headless:

```text
$ uv run pytest
======================== 43 passed, 1 xfailed in 59.50s ========================
$ uv run behave
1 feature passed, 0 failed, 0 skipped
3 scenarios passed, 0 failed, 0 skipped
11 steps passed, 0 failed, 0 skipped
```

Allure: 47 тест-кейсів, 46 passed + 1 skipped (xfail відомого дефекту `problem_user`), 0 failed — скриншот
[`docs/demo/allure_overview.png`](docs/demo/allure_overview.png) (розділ 5).

CI (GitHub Actions) на коміті `4b52dc4`: **success**. Пройшли всі кроки, зокрема «Test plan cache is in sync»
(`source: cache`), «MCP server handshake (allure-ci)», pytest `43 passed, 1 xfailed in 67.46s` і behave 3/3:
https://github.com/TimoteyPolyanskiy/qa-ai-saucedemo/actions/runs/47901121750. Попередній запуск 47900998116 впав
ще до старту jobs через помилку у YAML: `: ` усередині `run:` без блокового скаляра. Її виправлено комітом `4b52dc4`.

### 0.9 Обмеження ревізії 2

- Playwright MCP у демо-сесіях був вимкнений локально (`.claude/settings.local.json`). Тому локатор `cancel` агент
  підтвердив прогоном тесту на живому сайті. До цього той самий id було перевірено окремим Selenium-скриптом.
- Jenkins локально не запущено: `jenkins_last_build` чесно повертає «not configured», запиту немає.
- Перевірка описок словникова (`pyspellchecker` + `tools/qa_vocabulary.txt`), а «одна поведінка на кейс» —
  лише попередження за словом «and» у назві.
- Пре-хук зареєстровано на двох подіях. Фактично в усіх викликах спрацював `UserPromptSubmit`; запасний
  PreToolUse перевірено контрольним тригером.

---

# Ревізія 1 (02.12.2026): вимоги 2.1–2.6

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

Скриншот нижче оновлено в ревізії 2 (07.12): 47 тест-кейсів (+TC-15), назви англійською.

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

- (Ревізія 1) Через ліміт у 4 виклики `/review-qa` окремою командою не запускався. Рев'ю зроблено субагентом
  `qa-reviewer` у виклику 4 (саме йому делегує `/review-qa`). Зауваження рев'юера до
  `test_product_details.py` (#1 еталонні дані, #3 `pytest.param`, негативні сценарії) не виправлено: це беклог.
- Робочу теку не позначено як довірену, тому headless-сесії ігнорували `permissions.allow` з
  `.claude/settings.json`. Потрібні дозволи передано через `--allowedTools` у `run_claude.sh`. Хуки працювали
  (події `hook_response` є в потоці).
- Дефект `problem_user` закладено на saucedemo навмисно (демо-акаунт для помилок). Баг-репорт показує роботу
  скіла, а не нову знахідку.
