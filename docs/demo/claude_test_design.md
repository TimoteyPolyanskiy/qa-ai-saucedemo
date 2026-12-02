**Session** model=`claude-sonnet-5-5` cwd=`/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project`

Slash commands available: analyze-fail, gen-test, review-qa

Agents: qa-reviewer, test-writer; skills: failure-triage, locator-healing, test-design

**Tool call** `Skill`: `{"skill": "test-design"}`

<details><summary>Tool result</summary>

```
Launching skill: test-design
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/test_login.py"}`

<details><summary>Tool result</summary>

```
1	import allure
2	import pytest
3	
4	from pages.login_page import LoginPage
5	from tests.ui.flows import login_as_standard_user
6	from utils.config import LOCKED_OUT_USER, PASSWORD, STANDARD_USER
7	
8	
9	@allure.feature("Авторизація")
10	@allure.story("Відмова у вході")
11	@allure.title("Вхід відхилено: {case}")
12	@allure.severity(allure.severity_level.CRITICAL)
13	@pytest.mark.parametrize(("case", "username", "password", "error"), [
14	    ("заблокований користувач", LOCKED_OUT_USER, PASSWORD,
15	     "Epic sadface: Sorry, this user has been locked out."),
16	    ("неправильний пароль", STANDARD_USER, "wrong_password",
17	     "Epic sadface: Username and password do not match any user in this service"),
18	    ("порожній логін", "", PASSWORD, "Epic sadface: Username is required"),
19	    ("порожній пароль", STANDARD_USER, "", "Epic sadface: Password is required"),
20	], ids=["locked_out_user", "wrong_password", "empty_username", "empty_password"])
21	def test_login_rejected(driver, case, username, password, error):
22	    login_page = LoginPage(driver).open()
23	    login_page.login(username, password)
24	    assert login_page.get_error_message() == error
25	    assert login_page.get_username_value() == username
26	    login_page.close_error()
27	    assert login_page.is_error_hidden()
28	    assert login_page.is_opened()
29	    assert login_page.get_current_url().rstrip("/").endswith("saucedemo.com")
30	
31	
32	@allure.feature("Авторизація")
33	@allure.story("Вихід із системи")
34	@allure.title("Вихід через бічне меню повертає на сторінку входу")
35	@allure.severity(allure.severity_level.NORMAL)
36	def test_logout(driver):
37	    inventory = login_as_standard_user(driver)
38	    inventory.open_menu()
39	    inventory.click_logout()
40	
41	    login_page = LoginPage(driver)
42	    assert login_page.is_opened()
43	    assert login_page.get_current_url().rstrip("/").endswith("saucedemo.com")
44	    assert login_page.get_username_value() == ""
45	
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/pages/login_page.py"}`

<details><summary>Tool result</summary>

```
1	import allure
2	from selenium.webdriver.common.by import By
3	
4	from pages.base_page import BasePage
5	from utils.config import BASE_URL
6	
7	
8	class LoginPage(BasePage):
9	    USERNAME_INPUT = (By.ID, "user-name")
10	    PASSWORD_INPUT = (By.ID, "password")
11	    LOGIN_BUTTON = (By.ID, "login-button")
12	    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
13	    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, "[data-test='error-button']")
14	
15	    @allure.step("Користувач відкриває сторінку входу")
16	    def open(self):
17	        self.open_url(BASE_URL)
18	        return self
19	
20	    @allure.step("Користувач вводить логін {username}")
21	    def enter_username(self, username):
22	        self.type_text(self.USERNAME_INPUT, username)
23	
24	    @allure.step("Користувач вводить пароль")
25	    def enter_password(self, password):
26	        self.type_text(self.PASSWORD_INPUT, password)
27	
28	    @allure.step("Користувач натискає кнопку «Login»")
29	    def click_login(self):
30	        self.click(self.LOGIN_BUTTON)
31	
32	    @allure.step("Користувач входить як {username}")
33	    def login(self, username, password):
34	        self.enter_username(username)
35	        self.enter_password(password)
36	        self.click_login()
37	
38	    @allure.step("Перевірити, що відображається форма входу")
39	    def is_opened(self):
40	        return self.is_displayed(self.LOGIN_BUTTON)
41	
42	    @allure.step("Отримати значення поля логіна")
43	    def get_username_value(self):
44	        return self.get_value(self.USERNAME_INPUT)
45	
46	    @allure.step("Отримати текст повідомлення про помилку")
47	    def get_error_message(self):
48	        return self.get_text(self.ERROR_MESSAGE)
49	
50	    @allure.step("Користувач закриває повідомлення про помилку")
51	    def close_error(self):
52	        self.click(self.ERROR_CLOSE_BUTTON)
53	
54	    @allure.step("Перевірити, що повідомлення про помилку зникло")
55	    def is_error_hidden(self):
56	        return self.is_absent(self.ERROR_MESSAGE)
57	
58	    @allure.step("Отримати поточну адресу сторінки")
59	    def get_current_url(self):
60	        return self.current_url
61	
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/utils/config.py"}`

<details><summary>Tool result</summary>

```
1	"""Test configuration: target sites and public demo accounts.
2	
3	Nothing here is a real secret: saucedemo credentials and the ReqRes free-tier key
4	are published by the sites themselves. Real keys go to .env (git-ignored).
5	"""
6	import os
7	
8	BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com/")
9	STANDARD_USER = "standard_user"
10	LOCKED_OUT_USER = "locked_out_user"
11	PASSWORD = os.getenv("SAUCE_PASSWORD", "secret_sauce")
12	HEADLESS = os.getenv("HEADLESS", "1") == "1"
13	TIMEOUT = 10
14	
15	API_BASE_URL = os.getenv("API_BASE_URL", "https://reqres.in/api")
16	API_TIMEOUT = 10
17	
18	# Product names as they appear in the catalogue.
19	BACKPACK = "Sauce Labs Backpack"
20	BIKE_LIGHT = "Sauce Labs Bike Light"
21	BOLT_TSHIRT = "Sauce Labs Bolt T-Shirt"
22	
```
</details>

**Tool call** `Edit`: `{"replace_all": false, "file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/test_login.py", "old_string": "@pytest.mark.parametrize((\"case\", \"username\", \"password\", \"error\"), [\n    (\"заблокований користувач\", LOCKED_OUT_USER, PASSWORD,\n     \"Epic sadface: Sorry, this user has been locked out.\"),\n    (\"неправильний пароль\", STANDARD_USER, \"wr…`

**Hook** `PreToolUse:Edit` -> exit 0 (success)

**Hook** `PostToolUse:Edit` -> exit 2 (error)

```
lint_and_check.py found problems in tests/ui/test_login.py - fix them before continuing:
tests/ui/test_login.py:14:60: F821 Undefined name `ERROR_LOCKED_OUT`
tests/ui/test_login.py:15:62: F821 Undefined name `ERROR_NO_MATCH`
tests/ui/test_login.py:16:56: F821 Undefined name `ERROR_NO_MATCH`
tests/ui/test_login.py:17:66: F821 Undefined name `ERROR_NO_MATCH`
tests/ui/test_login.py:18:38: F821 Undefined name `ERROR_USERNAME_REQUIRED`
tests/ui/test_login.py:19:40: F821 Undefined name `ERROR_USERNAME_REQUIRED`
tests/ui/test_login.py:20:44: F821 Undefined name `ERROR_PASSWORD_REQUIRED`
Found 7 errors.
```

<details><summary>Tool result</summary>

```
The file /home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/test_login.py has been updated successfully. (file state is current in your context — no need to Read it back)
```
</details>

**Tool call** `Edit`: `{"replace_all": false, "file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/test_login.py", "old_string": "\n\n@allure.feature(\"Авторизація\")\n@allure.story(\"Відмова у вході\")", "new_string": "\nERROR_USERNAME_REQUIRED = \"Epic sadface: Username is required\"\nERROR_PASSWORD_REQUIRED = \"Epic sadface: Password is required\"\nERROR_NO_MATCH = \"Epic sadfac…`

**Hook** `PreToolUse:Edit` -> exit 0 (success)

**Hook** `PostToolUse:Edit` -> exit 0 (success)

<details><summary>Tool result</summary>

```
The file /home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/test_login.py has been updated successfully. (file state is current in your context — no need to Read it back)
```
</details>

**Tool call** `Bash`: `{"command": "uv run ruff check . && uv run pytest tests/ui/test_login.py -v 2>&1 | tail -25"}`

**Hook** `PreToolUse:Bash` -> exit 0 (success)

<details><summary>Tool result (error)</summary>

```
Exit code 1
E401 [*] Multiple imports on one line
 --> docs/demo/mcp_probe.py:2:1
  |
1 | """Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
2 | import json, os, re, subprocess, sys, time
  | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
3 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
4 | args = [re.sub(r"\$\{(\w+):-([^}]*)\}", lambda m: os.environ.get(m.group(1), m.group(2)), a) for a in cfg["args"]]
  |
help: Split imports
  |
1 | """Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
  - import json, os, re, subprocess, sys, time
2 + import json
3 + import os
4 + import re
5 + import subprocess
6 + import sys
7 + import time
8 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
  |

I001 [*] Import block is un-sorted or un-formatted
 --> docs/demo/mcp_probe.py:2:1
  |
1 | """Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
2 | import json, os, re, subprocess, sys, time
  | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
3 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
4 | args = [re.sub(r"\$\{(\w+):-([^}]*)\}", lambda m: os.environ.get(m.group(1), m.group(2)), a) for a in cfg["args"]]
  |
help: Organize imports
  |
1 | """Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
  - import json, os, re, subprocess, sys, time
2 + import json
3 + import os
4 + import re
5 + import subprocess
6 + import sys
7 + import time
8 +
9 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
  |

F401 [*] `time` imported but unused
 --> docs/demo/mcp_probe.py:2:39
  |
1 | """Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
2 | import json, os, re, subprocess, sys, time
  |                                       ^^^^
3 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
4 | args = [re.sub(r"\$\{(\w+):-([^}]*)\}", lambda m: os.environ.get(m.group(1), m.group(2)), a) for a in cfg["args"]]
  |
help: Remove unused import: `time`
  |
1 | """Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
  - import json, os, re, subprocess, sys, time
2 + import json, os, re, subprocess, sys
3 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
  |

E501 Line too long (114 > 110)
 --> docs/demo/mcp_probe.py:4:111
  |
2 | import json, os, re, subprocess, sys, time
3 | cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
4 | args = [re.sub(r"\$\{(\w+):-([^}]*)\}", lambda m: os.environ.get(m.group(1), m.group(2)), a) for a in cfg["args"]]
  |                                                                                                               ^^^^
5 | cmd = [cfg["command"], *args]
6 | print("$", " ".join(cmd))
  |

E702 Multiple statements on one line (semicolon)
  --> docs/demo/mcp_probe.py:10:42
   |
 
```
</details>

**Tool call** `Bash`: `{"command": "uv run ruff check tests pages utils conftest.py && uv run pytest tests/ui/test_login.py -v 2>&1 | tail -25"}`

**Hook** `PreToolUse:Bash` -> exit 0 (success)

> system/task_started: {"subtype": "task_started", "task_id": "bz3tw1srt", "run_id": "0mx5mcdk9-efe37850", "tool_use_id": "toolu_01XezonezH42pvmkw1s2K3rw", "description": "uv run ruff check tests pages utils conftest.py && uv run pytest tests/ui/test_login.py -v 2>&1 | tail -25", "is_backgrounded": false, "task_type": "local_bash", "written_at": "2026-12-02T04:21:27.081Z"}

> system/task_notification: {"subtype": "task_notification", "task_id": "bz3tw1srt", "run_id": "0mx5mcdk9-efe37850", "tool_use_id": "toolu_01XezonezH42pvmkw1s2K3rw", "status": "completed", "output_file": "", "summary": "uv run ruff check tests pages utils conftest.py && uv run pytest tests/ui/test_login.py -v 2>&1 | tail -25", "duration_ms": 7711, "written_at": "2026-12-02T04:21:31.790Z"}

<details><summary>Tool result</summary>

```
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- /home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/.venv/bin/python
cachedir: reports/.pytest_cache
rootdir: /home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project
configfile: pytest.ini
plugins: allure-pytest-2.16.2, platformdirs-4.14.9
collecting ... collected 8 items

tests/ui/test_login.py::test_login_rejected[locked_out_user] PASSED      [ 12%]
tests/ui/test_login.py::test_login_rejected[wrong_password] PASSED       [ 25%]
tests/ui/test_login.py::test_login_rejected[unknown_user] PASSED         [ 37%]
tests/ui/test_login.py::test_login_rejected[username_uppercase] PASSED   [ 50%]
tests/ui/test_login.py::test_login_rejected[empty_username] PASSED       [ 62%]
tests/ui/test_login.py::test_login_rejected[both_empty] PASSED           [ 75%]
tests/ui/test_login.py::test_login_rejected[empty_password] PASSED       [ 87%]
tests/ui/test_login.py::test_logout PASSED                               [100%]

============================== 8 passed in 7.48s ===============================
```
</details>

**Claude:**

Тести пройшли. Ось повний результат за шаблоном skill `test-design`, потім що змінено в коді.

### Inputs and rules
| ID | Змінна / правило | Нотатки |
|---|---|---|
| V1 | Username | текст, обов'язкове, регістрозалежне |
| V2 | Password | текст, обов'язкове |
| R1 | Username порожній → «Username is required» | перевіряється першим |
| R2 | Username заповнений, Password порожній → «Password is required» | |
| R3 | Відомий логін + хибний пароль, або невідомий логін → «Username and password do not match any user in this service» | |
| R4 | `locked_out_user` + правильний пароль → «Sorry, this user has been locked out.» | |
| R5 | Валідний користувач + `secret_sauce` → сторінка Products | |
| R6 | Кнопка X закриває помилку | |
| R7 | Логін регістрозалежний | |

### Equivalence classes
| EC | Змінна | Клас | Valid? | Представник |
|---|---|---|---|---|
| EC-01 | Username | валідний активний | так | `standard_user` |
| EC-02 | Username | валідний заблокований | так, але відмова | `locked_out_user` |
| EC-03 | Username | невідомий | ні | `unknown_user` |
| EC-04 | Username | інший регістр | ні | `STANDARD_USER` |
| EC-05 | Username | порожній | ні | `""` |
| EC-06 | Password | правильний | так | `secret_sauce` |
| EC-07 | Password | хибний | ні | `wrong_password` |
| EC-08 | Password | порожній | ні | `""` |

### Boundary values
Верхньої межі довжини в вимогах немає. Межа тільки знизу, «порожнє / не порожнє».

| Змінна | Значення | Очікувано |
|---|---|---|
| Username | довжина 0 | Username is required |
| Username | довжина 1 (`a`) | do not match (поле заповнене, логін невідомий) |
| Password | довжина 0 (логін валідний) | Password is required |
| Password | довжина 1 (`a`) | do not match |

Максимальну довжину не тестуємо: у вимогах її немає, а вигадувати її не можна.

### Decision table
| Умова / правило | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Username заповнений | N | Y | Y | Y | Y |
| Password заповнений | N/Y | N | Y | Y | Y |
| Логін відомий (точний регістр) | – | – | N або пароль хибний | Y, заблокований | Y |
| Пароль правильний | – | – | N | Y | Y |
| **Дія** | Username is required | Password is required | do not match | locked out | Products |

Стовпці «Username порожній» з різним Password схлопнуті в R1, бо результат однаковий.

### Test cases
| TC-ID | Title | Technique | Test data | Expected | Priority |
|---|---|---|---|---|---|
| TC-01 | Вхід валідним користувачем | EC/DT | `standard_user` / `secret_sauce` | Products | High |
| TC-02 | Заблокований користувач | EC/DT | `locked_out_user` / `secret_sauce` | locked out | High |
| TC-03 | Хибний пароль | EC/DT | `standard_user` / `wrong_password` | do not match | High |
| TC-04 | Невідомий логін | EC | `unknown_user` / `secret_sauce` | do not match | High |
| TC-05 | Порожній логін | EC/BVA/DT | `""` / `secret_sauce` | Username is required | High |
| TC-06 | Порожній пароль | EC/BVA/DT | `standard_user` / `""` | Password is required | High |
| TC-07 | Обидва поля порожні | DT | `""` / `""` | Username is required | Medium |
| TC-08 | Логін в іншому регістрі | EC | `STANDARD_USER` / `secret_sauce` | do not match | Medium |
| TC-09 | Закриття помилки кнопкою X | EC | після будь-якої помилки | помилка зникає | Medium |
| TC-10 | Однозначні значення (`a`/`a`) | BVA | `a` / `a` | do not match | Low |

### Automation proposal
```
file: tests/ui/test_login.py
@pytest.mark.parametrize(("case", "username", "password", "error"), [
    ("заблокований користувач", LOCKED_OUT_USER, PASSWORD, ERROR_LOCKED_OUT),
    ("неправильний пароль", STANDARD_USER, "wrong_password", ERROR_NO_MATCH),
    ("невідомий користувач", "unknown_user", PASSWORD, ERROR_NO_MATCH),
    ("логін з іншим регістром", STANDARD_USER.upper(), PASSWORD, ERROR_NO_MATCH),
    ("порожній логін", "", PASSWORD, ERROR_USERNAME_REQUIRED),
    ("порожні логін і пароль", "", "", ERROR_USERNAME_REQUIRED),
    ("порожній пароль", STANDARD_USER, "", ERROR_PASSWORD_REQUIRED),
], ids=["locked_out_user", "wrong_password", "unknown_user", "username_uppercase",
        "empty_username", "both_empty", "empty_password"])
```
TC-01 і TC-10 залишені поза цією таблицею: TC-01 виконує `test_logout` через `login_as_standard_user`, а TC-10 має низький пріоритет.

### Що змінено в коді
У `tests/ui/test_login.py` я зробив два рефакторинги:
- Тексти помилок винесені в константи `ERROR_*`, і вони більше не повторюються.
- Було 4 кейси, стало 7. Додані `unknown_user`, `username_uppercase` і `both_empty`.

POM, метадані Allure і тіло тесту без змін. Тексти помилок узяті з вашої вимоги, нових я не вигадував.

### Результат
- `uv run pytest tests/ui/test_login.py`: **8 passed** за 7.48 с. Це 7 параметризованих кейсів і `test_logout`. Усі нові кейси пройшли на живому сайті, тож регістрозалежність логіна підтверджена.
- `ruff check tests pages utils conftest.py`: чисто.
- `uv run ruff check .` по всьому репозиторію ще показує 16 помилок. Усі вони в `docs/demo/` (`mcp_probe.py`, `problem_user_check.py`, `transcript.py`), і це не мої зміни. Я їх не чіпав: це збережені демо-скрипти, і правка змінила б доказові файли. Якщо треба, Stop-хук може на них спрацювати. Скажіть, і я виправлю або виключу `docs/demo` з ruff.
- Нічого не комітив.

**Hook** `Stop` -> exit 0 (success)

```
run_affected_tests: pytest tests/ui/test_login.py
tests/ui/test_login.py ........                                          [100%]

============================== 8 passed in 12.77s ==============================
run_affected_tests: PASS - the agent may finish.
```

---
## Final result

subtype=success turns=10 duration=52s cost_usd=0.2109151

Тести пройшли. Ось повний результат за шаблоном skill `test-design`, потім що змінено в коді.

### Inputs and rules
| ID | Змінна / правило | Нотатки |
|---|---|---|
| V1 | Username | текст, обов'язкове, регістрозалежне |
| V2 | Password | текст, обов'язкове |
| R1 | Username порожній → «Username is required» | перевіряється першим |
| R2 | Username заповнений, Password порожній → «Password is required» | |
| R3 | Відомий логін + хибний пароль, або невідомий логін → «Username and password do not match any user in this service» | |
| R4 | `locked_out_user` + правильний пароль → «Sorry, this user has been locked out.» | |
| R5 | Валідний користувач + `secret_sauce` → сторінка Products | |
| R6 | Кнопка X закриває помилку | |
| R7 | Логін регістрозалежний | |

### Equivalence classes
| EC | Змінна | Клас | Valid? | Представник |
|---|---|---|---|---|
| EC-01 | Username | валідний активний | так | `standard_user` |
| EC-02 | Username | валідний заблокований | так, але відмова | `locked_out_user` |
| EC-03 | Username | невідомий | ні | `unknown_user` |
| EC-04 | Username | інший регістр | ні | `STANDARD_USER` |
| EC-05 | Username | порожній | ні | `""` |
| EC-06 | Password | правильний | так | `secret_sauce` |
| EC-07 | Password | хибний | ні | `wrong_password` |
| EC-08 | Password | порожній | ні | `""` |

### Boundary values
Верхньої межі довжини в вимогах немає. Межа тільки знизу, «порожнє / не порожнє».

| Змінна | Значення | Очікувано |
|---|---|---|
| Username | довжина 0 | Username is required |
| Username | довжина 1 (`a`) | do not match (поле заповнене, логін невідомий) |
| Password | довжина 0 (логін валідний) | Password is required |
| Password | довжина 1 (`a`) | do not match |

Максимальну довжину не тестуємо: у вимогах її немає, а вигадувати її не можна.

### Decision table
| Умова / правило | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Username заповнений | N | Y | Y | Y | Y |
| Password заповнений | N/Y | N | Y | Y | Y |
| Логін відомий (точний регістр) | – | – | N або пароль хибний | Y, заблокований | Y |
| Пароль правильний | – | – | N | Y | Y |
| **Дія** | Username is required | Password is required | do not match | locked out | Products |

Стовпці «Username порожній» з різним Password схлопнуті в R1, бо результат однаковий.

### Test cases
| TC-ID | Title | Technique | Test data | Expected | Priority |
|---|---|---|---|---|---|
| TC-01 | Вхід валідним користувачем | EC/DT | `standard_user` / `secret_sauce` | Products | High |
| TC-02 | Заблокований користувач | EC/DT | `locked_out_user` / `secret_sauce` | locked out | High |
| TC-03 | Хибний пароль | EC/DT | `standard_user` / `wrong_password` | do not match | High |
| TC-04 | Невідомий логін | EC | `unknown_user` / `secret_sauce` | do not match | High |
| TC-05 | Порожній логін | EC/BVA/DT | `""` / `secret_sauce` | Username is required | High |
| TC-06 | Порожній пароль | EC/BVA/DT | `standard_user` / `""` | Password is required | High |
| TC-07 | Обидва поля порожні | DT | `""` / `""` | Username is required | Medium |
| TC-08 | Логін в іншому регістрі | EC | `STANDARD_USER` / `secret_sauce` | do not match | Medium |
| TC-09 | Закриття помилки кнопкою X | EC | після будь-якої помилки | помилка зникає | Medium |
| TC-10 | Однозначні значення (`a`/`a`) | BVA | `a` / `a` | do not match | Low |

### Automation proposal
```
file: tests/ui/test_login.py
@pytest.mark.parametrize(("case", "username", "password", "error"), [
    ("заблокований користувач", LOCKED_OUT_USER, PASSWORD, ERROR_LOCKED_OUT),
    ("неправильний пароль", STANDARD_USER, "wrong_password", ERROR_NO_MATCH),
    ("невідомий користувач", "unknown_user", PASSWORD, ERROR_NO_MATCH),
    ("логін з іншим регістром", STANDARD_USER.upper(), PASSWORD, ERROR_NO_MATCH),
    ("порожній логін", "", PASSWORD, ERROR_USERNAME_REQUIRED),
    ("порожні логін і пароль", "", "", ERROR_USERNAME_REQUIRED),
    ("порожній пароль", STANDARD_USER, "", ERROR_PASSWORD_REQUIRED),
], ids=["locked_out_user", "wrong_password", "unknown_user", "username_uppercase",
        "empty_username", "both_empty", "empty_password"])
```
TC-01 і TC-10 залишені поза цією таблицею: TC-01 виконує `test_logout` через `login_as_standard_user`, а TC-10 має низький пріоритет.

### Що змінено в коді
У `tests/ui/test_login.py` я зробив два рефакторинги:
- Тексти помилок винесені в константи `ERROR_*`, і вони більше не повторюються.
- Було 4 кейси, стало 7. Додані `unknown_user`, `username_uppercase` і `both_empty`.

POM, метадані Allure і тіло тесту без змін. Тексти помилок узяті з вашої вимоги, нових я не вигадував.

### Результат
- `uv run pytest tests/ui/test_login.py`: **8 passed** за 7.48 с. Це 7 параметризованих кейсів і `test_logout`. Усі нові кейси пройшли на живому сайті, тож регістрозалежність логіна підтверджена.
- `ruff check tests pages utils conftest.py`: чисто.
- `uv run ruff check .` по всьому репозиторію ще показує 16 помилок. Усі вони в `docs/demo/` (`mcp_probe.py`, `problem_user_check.py`, `transcript.py`), і це не мої зміни. Я їх не чіпав: це збережені демо-скрипти, і правка змінила б доказові файли. Якщо треба, Stop-хук може на них спрацювати. Скажіть, і я виправлю або виключу `docs/demo` з ruff.
- Нічого не комітив.
