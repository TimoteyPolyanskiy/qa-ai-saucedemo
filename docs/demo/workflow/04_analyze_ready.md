**Hook** `UserPromptSubmit` -> exit 0 (success)

```
{"systemMessage": "pre-hook: TC-15 is complete (13 steps, 0 gaps)", "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "PRE-HOOK check_test_plan.py: TC-15 passed the mechanical test-case rules (.claude/rules/test-cases.md): 13 steps, 0 gaps, warnings: none. Continue the analysis."}}
```

**Session** model=`claude-sonnet-5-5` cwd=`/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project`

Slash commands available: analyze-case, automate-case, failure-triage, get-case, locator-healing, test-design, analyze-fail, gen-test, review-qa

Agents: qa-reviewer, test-writer; skills: analyze-case, automate-case, failure-triage, get-case, locator-healing, test-design

> system/informational: {"subtype": "informational", "content": "UserPromptSubmit says: pre-hook: TC-15 is complete (13 steps, 0 gaps)", "level": "notice", "written_at": "2026-12-07T19:25:29.206Z"}

**Tool call** `Bash`: `{"command": "uv run python tools/qa_cases.py get TC-15; uv run python tools/qa_cases.py validate TC-15", "description": "Get and validate test case TC-15"}`

**Hook** `PreToolUse:Bash` -> exit 0 (success)

**Hook** `PreToolUse:Bash` -> exit 0 (success)

<details><summary>Tool result</summary>

```
test plan: docs/test_plan.docx (sha256 0553354b99a5...)
source: cache
cases: 17 (14 automated, 3 not automated)

## TC-15 Cancel on the checkout overview keeps the cart
Priority: Medium
Preconditions: A new browser session; user standard_user exists; the cart is empty.
Test data: Sauce Labs Backpack; random first name, last name and postal code.
Automation: Not automated
| # | Action | Expected result |
|---|---|---|
| 1 | Open https://www.saucedemo.com | The login page with the Username and Password fields is shown |
| 2 | Enter "standard_user" in the Username field | The Username field shows "standard_user" |
| 3 | Enter "secret_sauce" in the Password field | The Password field shows masked characters |
| 4 | Click the "Login" button | The browser navigates to /inventory.html |
| 5 | Check the page title | The title "Products" is shown |
| 6 | Click "Add to cart" on the Sauce Labs Backpack card | The cart badge shows 1 |
| 7 | Click the cart icon | Sauce Labs Backpack is listed on /cart.html |
| 8 | Click "Checkout" | The shipping form /checkout-step-one.html is shown |
| 9 | Fill in First Name, Last Name and Postal Code | The fields show the entered values |
| 10 | Click "Continue" | The overview /checkout-step-two.html lists Sauce Labs Backpack |
| 11 | Click "Cancel" | The browser navigates to /inventory.html with the title "Products" |
| 12 | Check the cart icon | The cart badge still shows 1 |
| 13 | Click the cart icon | Sauce Labs Backpack is still listed in the cart |
{
  "case": "TC-15",
  "found": true,
  "title": "Cancel on the checkout overview keeps the cart",
  "complete": true,
  "steps": 13,
  "automation": "Not automated",
  "gaps": [],
  "warnings": [],
  "source": "cache"
}
```
</details>

**Tool call** `Bash`: `{"command": "ls -R pages tests/ui .qa; grep -rn \"TC-15\" tests .qa/reviews; cat .claude/rules/test-cases.md", "description": "List pages and tests, find TC-15 references, show rules"}`

**Hook** `PreToolUse:Bash` -> exit 0 (success)

**Hook** `PreToolUse:Bash` -> exit 0 (success)

<details><summary>Tool result</summary>

```
pages:
base_page.py
cart_page.py
checkout_page.py
__init__.py
inventory_page.py
login_page.py
product_page.py
__pycache__

pages/__pycache__:
base_page.cpython-313.pyc
cart_page.cpython-313.pyc
checkout_page.cpython-313.pyc
__init__.cpython-313.pyc
inventory_page.cpython-313.pyc
login_page.cpython-313.pyc
product_page.cpython-313.pyc

.qa:
cases.json
reviews
test_plan.sha256

.qa/reviews:
TC-17.md

tests/ui:
flows.py
__init__.py
__pycache__
test_buying_process.py
test_cart.py
test_checkout.py
test_login.py
test_problem_user.py
test_product_details.py
test_sorting.py

tests/ui/__pycache__:
flows.cpython-313.pyc
__init__.cpython-313.pyc
test_buying_process.cpython-313-pytest-9.2.0.pyc
test_cart.cpython-313-pytest-9.2.0.pyc
test_checkout.cpython-313-pytest-9.2.0.pyc
test_login.cpython-313-pytest-9.2.0.pyc
test_problem_user.cpython-313-pytest-9.2.0.pyc
test_product_details.cpython-313-pytest-9.2.0.pyc
test_sorting.cpython-313-pytest-9.2.0.pyc
---
paths:
  - "docs/test_plan.docx"
  - "tools/build_test_plan.py"
  - "tools/qa_cases.py"
  - ".qa/**"
---
# Test cases in the test plan (docs/test_plan.docx)

The .docx is the source of truth. Its content is generated from `tools/build_test_plan.py` (edit there,
then `uv run python tools/build_test_plan.py`). `tools/qa_cases.py validate` checks rules TC1–TC9
mechanically; the pre-hook `check_test_plan.py` runs it before `/analyze-case` and `/automate-case`.

| Rule | Requirement | Checked by |
|---|---|---|
| TC1 | ID format `TC-NN` (two digits), unique in the plan | validate |
| TC2 | Title in **sentence case**: only the first word is capitalised, plus proper nouns (Swag Labs, product names). UI labels go in double quotes: `Click "Continue Shopping"` | validate |
| TC3 | **At least 10 atomic steps.** One user action per step; "Log in as X" is not atomic — use the 5 standard login steps | validate |
| TC4 | **Every step has an expected result** that can be observed (text, URL, count, button state) | validate |
| TC5 | Preconditions are present; priority is High / Medium / Low; test data is given (or "-" with a reason) | validate |
| TC6 | **English only**: no Cyrillic, no binding to a UI language in the plan | validate |
| TC7 | **No typos**: spell-checked offline (`pyspellchecker`); real domain words go to `tools/qa_vocabulary.txt`, never misspellings | validate |
| TC8 | **One behaviour per case.** A title with "and" is a warning: split the case if it checks two behaviours | validate (warning) |
| TC9 | Automation status is `Automated: <test path>` (the file must exist) or `Not automated` | validate |
| TC10 | Expected results come from the real site (inspect it, see `.claude/rules/ui-selenium-pom.md`); never invent UI elements or messages | review (analyze-case) |
| TC11 | The case is automatable with the existing Page Objects, or the missing PO methods are named | review (analyze-case) |

## Review verdicts (`.qa/reviews/TC-NN.md`, written by the `analyze-case` skill)
- `Verdict: READY_FOR_AUTOMATION` — T
```
</details>

**Tool call** `Bash`: `{"command": "cd /home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project; for f in pages/*.py tests/ui/flows.py tests/ui/test_checkout.py; do echo \"=== $f\"; cat \"$f\"; done; echo \"=== others\"; grep -n '\"\"\"\\|def test_\\|TC-' tests/ui/test_*.py; cat utils/data_generator.py", "description": "Read page objects, flows and checkout tests"}`

**Hook** `PreToolUse:Bash` -> exit 0 (success)

**Hook** `PreToolUse:Bash` -> exit 0 (success)

> system/permission_denied: {"subtype": "permission_denied", "tool_name": "Bash", "tool_use_id": "toolu_016LrzCgNvsXkqq5VCjwdbRX", "decision_reason_type": "other", "decision_reason": "A variable in this command can't be checked before it runs", "message": "A variable in this command can't be checked before it runs", "written_at": "2026-12-07T19:25:33.446Z"}

<details><summary>Tool result (error)</summary>

```
A variable in this command can't be checked before it runs
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/pages/base_page.py"}`

<details><summary>Tool result</summary>

```
1	"""Base class with Selenium wrappers shared by all page objects."""
2	from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
3	from selenium.webdriver.support import expected_conditions as EC
4	from selenium.webdriver.support.ui import WebDriverWait
5	
6	from utils.config import TIMEOUT
7	
8	
9	class BasePage:
10	    def __init__(self, driver, timeout=TIMEOUT):
11	        self.driver = driver
12	        # React may re-render an element between locating and reading it: retry instead of failing.
13	        self.wait = WebDriverWait(driver, timeout, ignored_exceptions=(StaleElementReferenceException,))
14	
15	    def open_url(self, url):
16	        self.driver.get(url)
17	
18	    def find(self, locator):
19	        """Wait until the element is visible and return it."""
20	        return self.wait.until(EC.visibility_of_element_located(locator))
21	
22	    def find_all(self, locator):
23	        return self.wait.until(EC.visibility_of_all_elements_located(locator))
24	
25	    def click(self, locator):
26	        """Wait until the element is clickable, then click it."""
27	        self.wait.until(EC.element_to_be_clickable(locator)).click()
28	
29	    def type_text(self, locator, text):
30	        element = self.find(locator)
31	        element.clear()
32	        element.send_keys(text)
33	
34	    def get_text(self, locator):
35	        """Visible text of the element; re-locates it if the DOM was re-rendered meanwhile."""
36	        return self.wait.until(lambda driver: self._visible_text(locator))
37	
38	    def _visible_text(self, locator):
39	        element = EC.visibility_of_element_located(locator)(self.driver)
40	        return element.text if element else False
41	
42	    def is_displayed(self, locator):
43	        """True if the element becomes visible within the timeout."""
44	        try:
45	            self.find(locator)
46	            return True
47	        except TimeoutException:
48	            return False
49	
50	    def is_absent(self, locator):
51	        """True if the element is not visible (or not in the DOM) within the timeout."""
52	        return self.wait.until(EC.invisibility_of_element_located(locator))
53	
54	    def wait_for_url(self, part):
55	        self.wait.until(EC.url_contains(part))
56	
57	    def get_value(self, locator):
58	        return self.find(locator).get_attribute("value")
59	
60	    @property
61	    def current_url(self):
62	        return self.driver.current_url
63	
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
15	    @allure.step("Open the login page")
16	    def open(self):
17	        self.open_url(BASE_URL)
18	        return self
19	
20	    @allure.step("Enter username {username}")
21	    def enter_username(self, username):
22	        self.type_text(self.USERNAME_INPUT, username)
23	
24	    @allure.step("Enter the password")
25	    def enter_password(self, password):
26	        self.type_text(self.PASSWORD_INPUT, password)
27	
28	    @allure.step('Click "Login"')
29	    def click_login(self):
30	        self.click(self.LOGIN_BUTTON)
31	
32	    @allure.step("Log in as {username}")
33	    def login(self, username, password):
34	        self.enter_username(username)
35	        self.enter_password(password)
36	        self.click_login()
37	
38	    @allure.step("Check that the login form is shown")
39	    def is_opened(self):
40	        return self.is_displayed(self.LOGIN_BUTTON)
41	
42	    @allure.step("Get the username field value")
43	    def get_username_value(self):
44	        return self.get_value(self.USERNAME_INPUT)
45	
46	    @allure.step("Get the login error message")
47	    def get_error_message(self):
48	        return self.get_text(self.ERROR_MESSAGE)
49	
50	    @allure.step("Close the error message")
51	    def close_error(self):
52	        self.click(self.ERROR_CLOSE_BUTTON)
53	
54	    @allure.step("Check that the error message is hidden")
55	    def is_error_hidden(self):
56	        return self.is_absent(self.ERROR_MESSAGE)
57	
58	    @allure.step("Get the current page URL")
59	    def get_current_url(self):
60	        return self.current_url
61	
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/pages/inventory_page.py"}`

<details><summary>Tool result</summary>

```
1	import allure
2	from selenium.webdriver.common.by import By
3	from selenium.webdriver.support.ui import Select
4	
5	from pages.base_page import BasePage
6	
7	
8	class InventoryPage(BasePage):
9	    SORT_NAME_ASC = "Name (A to Z)"
10	    SORT_NAME_DESC = "Name (Z to A)"
11	    SORT_PRICE_ASC = "Price (low to high)"
12	    SORT_PRICE_DESC = "Price (high to low)"
13	
14	    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
15	    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
16	    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
17	    SORT_SELECT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
18	    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
19	    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
20	    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
21	    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
22	    # Add/Remove button inside the product card with the given name.
23	    ITEM_BUTTON = ("//div[@data-test='inventory-item']"
24	                   "[.//div[@data-test='inventory-item-name' and text()='{}']]//button")
25	
26	    # Parts of the product card with the given name.
27	    ITEM_NAME_LINK = "//div[@data-test='inventory-item-name' and text()='{}']"
28	    ITEM_DESC = ("//div[@data-test='inventory-item']"
29	                 "[.//div[@data-test='inventory-item-name' and text()='{}']]"
30	                 "//div[@data-test='inventory-item-desc']")
31	    ITEM_PRICE = ("//div[@data-test='inventory-item']"
32	                  "[.//div[@data-test='inventory-item-name' and text()='{}']]"
33	                  "//div[@data-test='inventory-item-price']")
34	
35	    @allure.step("Check that the product catalogue is open")
36	    def is_opened(self):
37	        self.wait_for_url("/inventory.html")
38	        return self.get_text(self.TITLE) == "Products"
39	
40	    @allure.step("Add {name} to the cart")
41	    def add_to_cart(self, name):
42	        self.click((By.XPATH, self.ITEM_BUTTON.format(name)))
43	
44	    @allure.step("Remove {name} from the cart on the catalogue page")
45	    def remove_from_cart(self, name):
46	        self.click((By.XPATH, self.ITEM_BUTTON.format(name)))
47	
48	    @allure.step("Get the cart badge count")
49	    def get_cart_count(self):
50	        return int(self.get_text(self.CART_BADGE))
51	
52	    @allure.step("Check that the cart badge is hidden")
53	    def is_cart_badge_hidden(self):
54	        return self.is_absent(self.CART_BADGE)
55	
56	    @allure.step("Open the details page of {name}")
57	    def open_product(self, name):
58	        self.click((By.XPATH, self.ITEM_NAME_LINK.format(name)))
59	
60	    @allure.step("Get the catalogue card description of {name}")
61	    def get_item_description(self, name):
62	        return self.get_text((By.XPATH, self.ITEM_DESC.format(name)))
63	
64	    @allure.step("Get the catalogue card price of {name}")
65	    def get_item_price(self, name):
66	        return self.get_text((
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/pages/cart_page.py"}`

<details><summary>Tool result</summary>

```
1	import allure
2	from selenium.webdriver.common.by import By
3	
4	from pages.base_page import BasePage
5	
6	
7	class CartPage(BasePage):
8	    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
9	    CHECKOUT_BUTTON = (By.ID, "checkout")
10	    # Remove button inside the cart row with the given product name.
11	    REMOVE_BUTTON = ("//div[@data-test='inventory-item']"
12	                     "[.//div[@data-test='inventory-item-name' and text()='{}']]//button")
13	
14	    @allure.step("Get the product names in the cart")
15	    def get_item_names(self):
16	        self.wait_for_url("/cart.html")
17	        return [item.text for item in self.find_all(self.ITEM_NAMES)]
18	
19	    @allure.step("Remove {name} from the cart")
20	    def remove_item(self, name):
21	        self.click((By.XPATH, self.REMOVE_BUTTON.format(name)))
22	
23	    @allure.step("Check that the cart is empty")
24	    def is_empty(self):
25	        return self.is_absent(self.ITEM_NAMES)
26	
27	    @allure.step('Click "Checkout"')
28	    def click_checkout(self):
29	        self.click(self.CHECKOUT_BUTTON)
30	
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/pages/checkout_page.py"}`

<details><summary>Tool result</summary>

```
1	import allure
2	from selenium.webdriver.common.by import By
3	
4	from pages.base_page import BasePage
5	
6	
7	class CheckoutPage(BasePage):
8	    FIRST_NAME_INPUT = (By.ID, "first-name")
9	    LAST_NAME_INPUT = (By.ID, "last-name")
10	    POSTAL_CODE_INPUT = (By.ID, "postal-code")
11	    CONTINUE_BUTTON = (By.ID, "continue")
12	    FINISH_BUTTON = (By.ID, "finish")
13	    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
14	    SUMMARY_ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
15	    SUMMARY_ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
16	    SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
17	    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
18	    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")
19	    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
20	
21	    @allure.step("Enter first name {first_name}")
22	    def enter_first_name(self, first_name):
23	        self.type_text(self.FIRST_NAME_INPUT, first_name)
24	
25	    @allure.step("Enter last name {last_name}")
26	    def enter_last_name(self, last_name):
27	        self.type_text(self.LAST_NAME_INPUT, last_name)
28	
29	    @allure.step("Enter postal code {postal_code}")
30	    def enter_postal_code(self, postal_code):
31	        self.type_text(self.POSTAL_CODE_INPUT, postal_code)
32	
33	    @allure.step("Fill in the shipping form")
34	    def fill_shipping_info(self, first_name, last_name, postal_code):
35	        self.enter_first_name(first_name)
36	        self.enter_last_name(last_name)
37	        self.enter_postal_code(postal_code)
38	
39	    @allure.step('Click "Continue"')
40	    def click_continue(self):
41	        self.click(self.CONTINUE_BUTTON)
42	
43	    @allure.step("Get the shipping form error")
44	    def get_error_message(self):
45	        return self.get_text(self.ERROR_MESSAGE)
46	
47	    @allure.step("Get the product names on the overview")
48	    def get_summary_item_names(self):
49	        self.wait_for_url("/checkout-step-two.html")
50	        return [item.text for item in self.find_all(self.SUMMARY_ITEM_NAMES)]
51	
52	    @allure.step("Get the product prices on the overview")
53	    def get_summary_item_prices(self):
54	        return [float(item.text.lstrip("$")) for item in self.find_all(self.SUMMARY_ITEM_PRICES)]
55	
56	    @allure.step("Get the item total")
57	    def get_item_total(self):
58	        return self._get_amount(self.SUBTOTAL_LABEL)
59	
60	    @allure.step("Get the tax")
61	    def get_tax(self):
62	        return self._get_amount(self.TAX_LABEL)
63	
64	    @allure.step("Get the order total")
65	    def get_total(self):
66	        return self._get_amount(self.TOTAL_LABEL)
67	
68	    def _get_amount(self, locator):
69	        return float(self.get_text(locator).split("$")[1])
70	
71	    @allure.step('Click "Finish"')
72	    def click_finish(self):
73	        self.click(self.FINISH_BUTTON)
74	
75	    @allure.step("Get the order confir
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/flows.py"}`

<details><summary>Tool result</summary>

```
1	"""Reusable user flows shared by tests (they only call Page Object methods)."""
2	from pages.cart_page import CartPage
3	from pages.checkout_page import CheckoutPage
4	from pages.inventory_page import InventoryPage
5	from pages.login_page import LoginPage
6	from pages.product_page import ProductPage
7	from utils.config import PASSWORD, STANDARD_USER
8	from utils.data_generator import random_customer
9	
10	
11	def login_as_standard_user(driver):
12	    """Open the login page, sign in as standard_user and check the catalogue."""
13	    LoginPage(driver).open().login(STANDARD_USER, PASSWORD)
14	    inventory = InventoryPage(driver)
15	    assert inventory.is_opened()
16	    return inventory
17	
18	
19	def open_checkout_form(driver, products):
20	    """Sign in, put the products into the cart and open the shipping form."""
21	    inventory = login_as_standard_user(driver)
22	    for product in products:
23	        inventory.add_to_cart(product)
24	    assert inventory.get_cart_count() == len(products)
25	    inventory.open_cart()
26	
27	    cart = CartPage(driver)
28	    assert cart.get_item_names() == list(products)
29	    cart.click_checkout()
30	    return CheckoutPage(driver)
31	
32	
33	def open_checkout_overview(driver, products):
34	    """Open the shipping form, fill it with random data and continue to the order overview."""
35	    checkout = open_checkout_form(driver, products)
36	    checkout.fill_shipping_info(**random_customer())
37	    checkout.click_continue()
38	    assert checkout.get_summary_item_names() == list(products)
39	    return checkout
40	
41	
42	def open_product_details(driver, product):
43	    """Sign in and open the details page of the product; return (inventory, details) page objects."""
44	    inventory = login_as_standard_user(driver)
45	    inventory.open_product(product)
46	    details = ProductPage(driver)
47	    details.wait_until_opened()
48	    return inventory, details
49	
```
</details>

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/tests/ui/test_checkout.py"}`

<details><summary>Tool result</summary>

```
1	import allure
2	import pytest
3	
4	from tests.ui.flows import open_checkout_form, open_checkout_overview
5	from utils.config import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT
6	from utils.data_generator import random_customer
7	
8	
9	@allure.feature("Checkout")
10	@allure.story("Several products")
11	@allure.title("Buy three products from login to confirmation")
12	@allure.severity(allure.severity_level.CRITICAL)
13	def test_buy_several_items(driver):
14	    """TC-10: User buys several products in one order."""
15	    products = [BACKPACK, BIKE_LIGHT, BOLT_TSHIRT]
16	    checkout = open_checkout_overview(driver, products)
17	    checkout.click_finish()
18	    assert checkout.get_complete_message() == "Thank you for your order!"
19	
20	
21	@allure.feature("Checkout")
22	@allure.story("Order overview")
23	@allure.title("Order total equals item total plus tax")
24	@allure.severity(allure.severity_level.NORMAL)
25	def test_order_total_arithmetic(driver):
26	    """TC-11: Order total equals item total plus tax."""
27	    products = [BACKPACK, BIKE_LIGHT]
28	    checkout = open_checkout_overview(driver, products)
29	
30	    prices = checkout.get_summary_item_prices()
31	    item_total = checkout.get_item_total()
32	    tax = checkout.get_tax()
33	    total = checkout.get_total()
34	    assert item_total == pytest.approx(sum(prices))
35	    assert total == pytest.approx(item_total + tax)
36	
37	
38	@allure.feature("Checkout")
39	@allure.story("Shipping form validation")
40	@allure.title("Shipping form rejects an empty field: {missing}")
41	@allure.severity(allure.severity_level.NORMAL)
42	@pytest.mark.parametrize(("missing", "error"), [
43	    ("first_name", "Error: First Name is required"),
44	    ("last_name", "Error: Last Name is required"),
45	    ("postal_code", "Error: Postal Code is required"),
46	])
47	def test_checkout_form_validation(driver, missing, error):
48	    """TC-12: Shipping form requires every field."""
49	    customer = random_customer()
50	    customer[missing] = ""
51	    checkout = open_checkout_form(driver, [BACKPACK])
52	    checkout.fill_shipping_info(**customer)
53	    checkout.click_continue()
54	    assert checkout.get_error_message() == error
55	
```
</details>

**Claude:**

The mapping shows one missing action, "Cancel" on the overview, and no existing code gives its locator. I'll check it and steps 11–13 on the live site, without writing any files.

**Tool call** `Read`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/utils/driver_factory.py"}`

<details><summary>Tool result</summary>

```
1	"""Creates Chrome WebDriver instances for pytest (conftest.py) and behave (environment.py)."""
2	import shutil
3	
4	from selenium import webdriver
5	from selenium.webdriver.chrome.options import Options
6	from selenium.webdriver.chrome.service import Service
7	
8	from utils.config import HEADLESS
9	
10	
11	def chrome_options():
12	    options = Options()
13	    if HEADLESS:
14	        options.add_argument("--headless=new")
15	    options.add_argument("--no-sandbox")
16	    options.add_argument("--disable-dev-shm-usage")
17	    options.add_argument("--window-size=1920,1080")
18	    # Chrome's password-leak popup can cover the page after login on saucedemo.
19	    options.add_experimental_option("prefs", {
20	        "credentials_enable_service": False,
21	        "profile.password_manager_enabled": False,
22	        "profile.password_manager_leak_detection": False,
23	    })
24	    return options
25	
26	
27	def create_driver():
28	    """Chrome with the system chromedriver (Linux, Docker, GitHub Actions) or Selenium Manager."""
29	    driver_path = shutil.which("chromedriver")
30	    service = Service(driver_path) if driver_path else Service()
31	    return webdriver.Chrome(service=service, options=chrome_options())
32	
```
</details>

**Tool call** `Bash`: `{"command": "PYTHONDONTWRITEBYTECODE=1 uv run python -c '\nfrom selenium.webdriver.common.by import By\nfrom pages.cart_page import CartPage\nfrom tests.ui.flows import open_checkout_overview\nfrom utils.config import BACKPACK\nfrom utils.driver_factory import create_driver\n\nd = create_driver()\ntry:\n    open_checkout_overview(d, [BACKPACK])\n    b = d.find_element(By.ID, \"cancel\")\n    print…`

**Hook** `PreToolUse:Bash` -> exit 0 (success)

**Hook** `PreToolUse:Bash` -> exit 0 (success)

> system/permission_denied: {"subtype": "permission_denied", "tool_name": "Bash", "tool_use_id": "toolu_01PDjbyWTtURw9DfdW6qFnjf", "decision_reason_type": "other", "decision_reason": "This command requires approval", "message": "This command requires approval", "written_at": "2026-12-07T19:25:47.438Z"}

<details><summary>Tool result (error)</summary>

```
This command requires approval
```
</details>

**Claude:**

The live check needs approval that this session can't get, so I won't work around it. The review will mark the "Cancel" locator and the behaviour after the click as not verified.

**Tool call** `Write`: `{"file_path": "/home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/.qa/reviews/TC-15.md", "content": "# Review TC-15: Cancel on the checkout overview keeps the cart\nDate: 2026-12-07 | Source: cache | Steps: 13\n\n## Checklist (.claude/rules/test-cases.md)\n| Rule | Result | Note |\n|---|---|---|\n| TC1 ID format | PASS | |\n| TC2 Sentence-case title | PASS | |\n| TC3 >= 10 atomic…`

**Hook** `PreToolUse:Write` -> exit 0 (success)

**Hook** `PostToolUse:Write` -> exit 0 (success)

<details><summary>Tool result</summary>

```
File created successfully at: /home/tim/uni/sem_1/software_testing/projects/project3/qa-ai-project/.qa/reviews/TC-15.md (file state is current in your context — no need to Read it back)
```
</details>

**Claude:**

**TC-15 «Cancel on the checkout overview keeps the cart»: `READY_FOR_AUTOMATION`.** Рецензію записано в `.qa/reviews/TC-15.md`.

- **Кейс:** 13 кроків, механічна перевірка не знайшла ні прогалин, ні попереджень. Ще не автоматизований.
- **Кроки 1–10:** їх уже виконує `open_checkout_overview(driver, [BACKPACK])`. Проміжні результати кроків 3 (пароль замаскований) і 9 (значення у полях) цей flow не перевіряє. Це підготовка, а не те, що тестує кейс.
- **Чого бракує:** методу `CheckoutPage.click_cancel()` і локатора кнопки "Cancel".
- **Кроки 12–13:** бейдж і вміст кошика перевіряються наявними методами.

**Не перевірено на живому сайті:** локатор `(By.ID, "cancel")` є моїм припущенням, і результати кроків 11–13 я теж не бачив на сайті. Команда для перевірки вимагала дозволу, якого в цій сесії отримати не можна. Правило TC10 тому позначене як пройдене лише частково перевіреним.

**Далі:** `/automate-case TC-15`. Прогін тесту покаже, чи правильний локатор і чи справді кошик зберігається. Якщо сайт поведеться інакше, ніж у плані, перевірки під нього підганяти не треба: кейс слід переглянути ще раз.

**Hook** `Stop` -> exit 0 (success)

```
run_affected_tests: no changed tests - nothing to verify.
```

---
## Final result

subtype=success turns=14 duration=36s cost_usd=0.2554322

**TC-15 «Cancel on the checkout overview keeps the cart»: `READY_FOR_AUTOMATION`.** Рецензію записано в `.qa/reviews/TC-15.md`.

- **Кейс:** 13 кроків, механічна перевірка не знайшла ні прогалин, ні попереджень. Ще не автоматизований.
- **Кроки 1–10:** їх уже виконує `open_checkout_overview(driver, [BACKPACK])`. Проміжні результати кроків 3 (пароль замаскований) і 9 (значення у полях) цей flow не перевіряє. Це підготовка, а не те, що тестує кейс.
- **Чого бракує:** методу `CheckoutPage.click_cancel()` і локатора кнопки "Cancel".
- **Кроки 12–13:** бейдж і вміст кошика перевіряються наявними методами.

**Не перевірено на живому сайті:** локатор `(By.ID, "cancel")` є моїм припущенням, і результати кроків 11–13 я теж не бачив на сайті. Команда для перевірки вимагала дозволу, якого в цій сесії отримати не можна. Правило TC10 тому позначене як пройдене лише частково перевіреним.

**Далі:** `/automate-case TC-15`. Прогін тесту покаже, чи правильний локатор і чи справді кошик зберігається. Якщо сайт поведеться інакше, ніж у плані, перевірки під нього підганяти не треба: кейс слід переглянути ще раз.
