"""Build docs/test_plan.docx (IEEE 829-style test plan for saucedemo.com) from the content below.

The .docx is the source of truth for `tools/qa_cases.py`; this script only keeps it reproducible.
Edit the CASES list (or the plan header), then run:  uv run python tools/build_test_plan.py
The output is byte-for-byte deterministic: same content -> same SHA-256 (fixed zip timestamps and metadata).
"""
import datetime as dt
import io
import zipfile
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "test_plan.docx"

PLAN_HEADER = [
    ("Test plan identifier", "TP-SWAG-01, version 1.1, 2026-12-07"),
    ("Introduction", "Functional UI testing of the Swag Labs demo web shop. The plan lists the test cases that "
                     "the AI workflow (get-case -> analyze-case -> automate-case) reads, reviews and automates."),
    ("Test items", "Swag Labs web shop at https://www.saucedemo.com (public demo build, current version)."),
    ("Features to be tested", "Login and logout, product catalogue and sorting, product details page, cart, "
                              "checkout (shipping form, overview, totals, confirmation), side menu."),
    ("Features not to be tested", "Payment processing (not implemented by the site), performance, "
                                  "accessibility, visual layout, the external Sauce Labs marketing site."),
    ("Approach", "Black-box functional testing. Each case has at least 10 atomic steps with an expected result. "
                 "Regression cases are automated with pytest + Selenium (Page Object Model) and reported in "
                 "Allure; the automation status of every case is kept in this plan."),
    ("Item pass/fail criteria", "A case passes when every step matches its expected result. "
                                "Any mismatch is a failure and is triaged (product defect, test defect, "
                                "flaky environment)."),
    ("Environment", "Linux, Chromium (headless by default), Python 3.13, pytest 9, Selenium 4, Allure; "
                    "demo users standard_user, locked_out_user and problem_user with password secret_sauce."),
    ("Entry criteria", "The site is reachable; the demo users can log in; the test environment is installed "
                       "(uv sync)."),
    ("Exit criteria", "All High priority cases are executed; every automated case passes or is linked to a "
                      "known product defect; the Allure report is generated."),
]

LOGGED_IN = "A new browser session; user standard_user exists; the cart is empty."


def login_steps(user="standard_user"):
    """The five atomic steps every logged-in case starts with."""
    return [
        ("Open https://www.saucedemo.com", "The login page with the Username and Password fields is shown"),
        (f'Enter "{user}" in the Username field', f'The Username field shows "{user}"'),
        ('Enter "secret_sauce" in the Password field', "The Password field shows masked characters"),
        ('Click the "Login" button', "The browser navigates to /inventory.html"),
        ("Check the page title", 'The title "Products" is shown'),
    ]


CASES = [
    {
        "id": "TC-01", "title": "User logs in with valid credentials", "priority": "High",
        "preconditions": "A new browser session; user standard_user exists.",
        "test_data": 'Username "standard_user", password "secret_sauce".',
        "automation": "Automated", "test": "tests/bdd/login.feature",
        "steps": [
            ("Open https://www.saucedemo.com", "The login page with the Username and Password fields is shown"),
            ("Click the Username field", "The Username field gets the input focus"),
            ('Type "standard_user"', 'The Username field shows "standard_user"'),
            ("Click the Password field", "The Password field gets the input focus"),
            ('Type "secret_sauce"', "The Password field shows masked characters"),
            ('Click the "Login" button', "The browser navigates to /inventory.html"),
            ("Check the page title", 'The title "Products" is shown'),
            ("Count the products in the catalogue", "Six products are shown"),
            ("Check the cart icon in the header", "The cart icon is shown without a number badge"),
            ("Check the sort dropdown", 'The option "Name (A to Z)" is selected'),
            ("Check the header", "The side menu button is shown in the top left corner"),
        ],
    },
    {
        "id": "TC-02", "title": "Login is rejected for invalid credentials", "priority": "High",
        "preconditions": "A new browser session; the login page is reachable.",
        "test_data": "Seven variants: locked out user, wrong password, unknown user, upper case username, "
                     "empty username, empty username and password, empty password.",
        "automation": "Automated", "test": "tests/ui/test_login.py::test_login_rejected",
        "steps": [
            ("Open https://www.saucedemo.com", "The login page is shown"),
            ("Enter the username from the test data in the Username field", "The field shows the entered value"),
            ("Enter the password from the test data in the Password field", "The field shows masked characters"),
            ('Click the "Login" button', "The login is not performed"),
            ("Read the error message above the button", "The error text matches the variant from the test data"),
            ("Check the Username field", "The entered username is kept in the field"),
            ("Check the address bar", "The browser stays on https://www.saucedemo.com/"),
            ("Click the close icon of the error message", "The error message disappears"),
            ("Check the error area", "No error message is shown"),
            ('Check the "Login" button', 'The "Login" button is still shown'),
            ("Check the page content", "The product catalogue is not shown"),
        ],
    },
    {
        "id": "TC-03", "title": "User logs out through the side menu", "priority": "High",
        "preconditions": LOGGED_IN,
        "test_data": 'Username "standard_user", password "secret_sauce".',
        "automation": "Automated", "test": "tests/ui/test_login.py::test_logout",
        "steps": login_steps() + [
            ("Click the menu button in the top left corner", 'The side menu opens with the "Logout" link'),
            ('Click the "Logout" link', "The login page is shown"),
            ("Check the address bar", "The URL is https://www.saucedemo.com/"),
            ("Check the Username field", "The Username field is empty"),
            ("Check the Password field", "The Password field is empty"),
            ("Open https://www.saucedemo.com/inventory.html in the address bar",
             "The login page shows \"Epic sadface: You can only access '/inventory.html' when you are "
             "logged in.\""),
        ],
    },
    {
        "id": "TC-04", "title": "Catalogue sort options reorder the products", "priority": "Medium",
        "preconditions": LOGGED_IN,
        "test_data": 'Four options: "Name (A to Z)", "Name (Z to A)", "Price (low to high)", '
                     '"Price (high to low)".',
        "automation": "Automated", "test": "tests/ui/test_sorting.py::test_sorting",
        "steps": login_steps() + [
            ("Check the sort dropdown", 'The option "Name (A to Z)" is selected by default'),
            ("Note the list of product names", "Six product names are shown"),
            ("Select the sort option from the test data", "The dropdown shows the selected option"),
            ("Read the product names for a name option", "The names are in alphabetical or reverse order"),
            ("Read the product prices for a price option", "The prices are in ascending or descending order"),
            ("Compare the product names with the list from step 7",
             "The same six products are shown, only the order changed"),
        ],
    },
    {
        "id": "TC-05", "title": "Cart badge shows the number of products in the cart", "priority": "Medium",
        "preconditions": LOGGED_IN,
        "test_data": "Sauce Labs Backpack, Sauce Labs Bike Light, Sauce Labs Bolt T-Shirt.",
        "automation": "Automated", "test": "tests/ui/test_cart.py::test_cart_badge_count",
        "steps": login_steps() + [
            ("Check the cart icon", "The cart icon has no number badge"),
            ('Click "Add to cart" on the Sauce Labs Backpack card', 'The badge shows 1, the button shows "Remove"'),
            ('Click "Add to cart" on the Sauce Labs Bike Light card', "The badge shows 2"),
            ('Click "Add to cart" on the Sauce Labs Bolt T-Shirt card', "The badge shows 3"),
            ('Click "Remove" on the Sauce Labs Bike Light card', "The badge shows 2"),
            ("Check the button on the Sauce Labs Bike Light card", 'The button shows "Add to cart" again'),
        ],
    },
    {
        "id": "TC-06", "title": "Products can be removed on the cart page", "priority": "Medium",
        "preconditions": LOGGED_IN,
        "test_data": "Sauce Labs Backpack, Sauce Labs Bike Light.",
        "automation": "Automated", "test": "tests/ui/test_cart.py::test_remove_items_from_cart",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ('Click "Add to cart" on the Sauce Labs Bike Light card', "The cart badge shows 2"),
            ("Click the cart icon", "The cart page /cart.html is shown"),
            ("Check the cart rows", "Sauce Labs Backpack and Sauce Labs Bike Light are listed in this order"),
            ('Click "Remove" in the Sauce Labs Backpack row', "Only Sauce Labs Bike Light is listed"),
            ('Click "Remove" in the Sauce Labs Bike Light row', "The cart has no product rows"),
            ("Check the cart icon", "The cart icon has no number badge"),
        ],
    },
    {
        "id": "TC-07", "title": "Product details page matches the catalogue card", "priority": "High",
        "preconditions": LOGGED_IN,
        "test_data": "Five products: Backpack, Bike Light, Bolt T-Shirt, Fleece Jacket, Onesie.",
        "automation": "Automated",
        "test": "tests/ui/test_product_details.py::TestProductDetails::test_details_match_catalogue_card",
        "steps": login_steps() + [
            ("Read the description on the card of the product from the test data", "The description is noted"),
            ("Read the price on the same card", "The price is noted"),
            ("Click the product name", "The details page inventory-item.html?id= is opened"),
            ("Check the product name on the details page", "The name equals the product from the test data"),
            ("Check the description on the details page", "The description equals the one from step 6"),
            ("Check the price on the details page", "The price equals the one from step 7"),
        ],
    },
    {
        "id": "TC-08", "title": "Add to cart button toggles on the product details page", "priority": "High",
        "preconditions": LOGGED_IN,
        "test_data": "Five products: Backpack, Bike Light, Bolt T-Shirt, Fleece Jacket, Onesie.",
        "automation": "Automated",
        "test": "tests/ui/test_product_details.py::TestProductDetails::test_add_and_remove_on_details_page",
        "steps": login_steps() + [
            ("Click the name of the product from the test data", "The product details page is opened"),
            ("Check the button under the price", 'The "Add to cart" button is shown'),
            ('Click "Add to cart"', "The cart badge shows 1"),
            ("Check the button under the price", 'The "Remove" button is shown'),
            ('Click "Remove"', "The cart badge disappears"),
            ("Check the button under the price", 'The "Add to cart" button is shown again'),
        ],
    },
    {
        "id": "TC-09", "title": "Back to products button returns to the catalogue", "priority": "Medium",
        "preconditions": LOGGED_IN,
        "test_data": "Five products: Backpack, Bike Light, Bolt T-Shirt, Fleece Jacket, Onesie.",
        "automation": "Automated",
        "test": "tests/ui/test_product_details.py::TestProductDetails::test_back_to_products_returns_to_catalogue",
        "steps": login_steps() + [
            ("Click the name of the product from the test data", "The product details page is opened"),
            ("Check the address bar", "The URL contains inventory-item.html?id="),
            ("Check the header", 'The "Back to products" button is shown'),
            ('Click "Back to products"', "The browser navigates to /inventory.html"),
            ("Check the page title", 'The title "Products" is shown'),
            ("Check the product list", "The product from the test data is listed"),
        ],
    },
    {
        "id": "TC-10", "title": "User buys several products in one order", "priority": "High",
        "preconditions": LOGGED_IN,
        "test_data": "Backpack, Bike Light, Bolt T-Shirt; random first name, last name and postal code.",
        "automation": "Automated", "test": "tests/ui/test_checkout.py::test_buy_several_items",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ('Click "Add to cart" on the Sauce Labs Bike Light card', "The cart badge shows 2"),
            ('Click "Add to cart" on the Sauce Labs Bolt T-Shirt card', "The cart badge shows 3"),
            ("Click the cart icon", "The three products are listed in the order they were added"),
            ('Click "Checkout"', "The shipping form /checkout-step-one.html is shown"),
            ("Fill in First Name, Last Name and Postal Code", "The fields show the entered values"),
            ('Click "Continue"', "The overview /checkout-step-two.html lists the three products"),
            ('Click "Finish"', 'The message "Thank you for your order!" is shown'),
        ],
    },
    {
        "id": "TC-11", "title": "Order total equals item total plus tax", "priority": "Medium",
        "preconditions": LOGGED_IN,
        "test_data": "Backpack, Bike Light; random first name, last name and postal code.",
        "automation": "Automated", "test": "tests/ui/test_checkout.py::test_order_total_arithmetic",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ('Click "Add to cart" on the Sauce Labs Bike Light card', "The cart badge shows 2"),
            ("Click the cart icon", "The two products are listed"),
            ('Click "Checkout"', "The shipping form is shown"),
            ("Fill in First Name, Last Name and Postal Code", "The fields show the entered values"),
            ('Click "Continue"', "The overview lists the two products"),
            ("Read the item prices and the Item total", "Item total equals the sum of the item prices"),
            ("Read the Tax and the Total", "Total equals Item total plus Tax"),
        ],
    },
    {
        "id": "TC-12", "title": "Shipping form requires every field", "priority": "High",
        "preconditions": LOGGED_IN,
        "test_data": "Three variants: empty First Name, empty Last Name, empty Postal Code.",
        "automation": "Automated", "test": "tests/ui/test_checkout.py::test_checkout_form_validation",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ("Click the cart icon", "Sauce Labs Backpack is listed"),
            ('Click "Checkout"', "The shipping form /checkout-step-one.html is shown"),
            ("Fill in the fields, leaving the field from the test data empty", "The other two fields are filled"),
            ('Click "Continue"', 'The error "Error: <field> is required" for the empty field is shown'),
            ("Check the address bar", "The browser stays on /checkout-step-one.html"),
        ],
    },
    {
        "id": "TC-13", "title": "User buys one product from login to confirmation", "priority": "High",
        "preconditions": LOGGED_IN,
        "test_data": "Sauce Labs Backpack; random first name, last name and postal code.",
        "automation": "Automated", "test": "tests/ui/test_buying_process.py::test_buying_process",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ("Click the cart icon", "Only Sauce Labs Backpack is listed"),
            ('Click "Checkout"', "The shipping form is shown"),
            ("Enter the first name", "The First Name field shows the value"),
            ("Enter the last name", "The Last Name field shows the value"),
            ("Enter the postal code", "The Postal Code field shows the value"),
            ('Click "Continue"', "The overview lists Sauce Labs Backpack"),
            ('Click "Finish"', 'The message "Thank you for your order!" is shown'),
        ],
    },
    {
        "id": "TC-14", "title": "Problem user can fill in the shipping form", "priority": "Low",
        "preconditions": "A new browser session; user problem_user exists (known defect: xfail in automation).",
        "test_data": 'First name "Taras", last name "Shevchenko", postal code "79000".',
        "automation": "Automated", "test": "tests/ui/test_problem_user.py::test_problem_user_can_fill_shipping_form",
        "steps": login_steps("problem_user") + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ("Click the cart icon", "Sauce Labs Backpack is listed"),
            ('Click "Checkout"', "The shipping form is shown"),
            ("Enter the first name from the test data", "The First Name field shows the value"),
            ("Enter the last name from the test data", "The Last Name field shows the value"),
            ("Enter the postal code from the test data", "The Postal Code field shows the value"),
            ('Click "Continue"', "The overview lists Sauce Labs Backpack"),
        ],
    },
    {
        "id": "TC-15", "title": "Cancel on the checkout overview keeps the cart", "priority": "Medium",
        "preconditions": LOGGED_IN,
        "test_data": "Sauce Labs Backpack; random first name, last name and postal code.",
        "automation": "Automated", "test": "tests/ui/test_checkout.py::test_cancel_on_overview_keeps_cart",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ("Click the cart icon", "Sauce Labs Backpack is listed on /cart.html"),
            ('Click "Checkout"', "The shipping form /checkout-step-one.html is shown"),
            ("Fill in First Name, Last Name and Postal Code", "The fields show the entered values"),
            ('Click "Continue"', "The overview /checkout-step-two.html lists Sauce Labs Backpack"),
            ('Click "Cancel"', 'The browser navigates to /inventory.html with the title "Products"'),
            ("Check the cart icon", "The cart badge still shows 1"),
            ("Click the cart icon", "Sauce Labs Backpack is still listed in the cart"),
        ],
    },
    {
        "id": "TC-16", "title": "Continue shopping returns from the cart to the catalogue", "priority": "Low",
        "preconditions": LOGGED_IN,
        "test_data": "Sauce Labs Backpack, Sauce Labs Bike Light.",
        "automation": "Not automated", "test": "",
        "steps": login_steps() + [
            ('Click "Add to cart" on the Sauce Labs Backpack card', "The cart badge shows 1"),
            ("Click the cart icon", "Sauce Labs Backpack is listed on /cart.html"),
            ("Check the buttons under the cart", 'The "Continue Shopping" button is shown'),
            ('Click "Continue Shopping"', 'The browser navigates to /inventory.html with the title "Products"'),
            ("Check the cart icon", "The cart badge shows 1"),
            ("Check the button on the Sauce Labs Backpack card", 'The button shows "Remove"'),
            ('Click "Add to cart" on the Sauce Labs Bike Light card', "The cart badge shows 2"),
        ],
    },
    {
        # Deliberately incomplete: used to demonstrate the pre-hook (too few steps, a missing expected result).
        "id": "TC-17", "title": "About link opens the Sauce Labs website", "priority": "Low",
        "preconditions": "User standard_user is logged in.",
        "test_data": "",
        "automation": "Not automated", "test": "",
        "steps": [
            ("Log in as standard_user", "The catalogue is shown"),
            ("Click the menu button in the top left corner", "The side menu opens"),
            ('Click the "About" link', ""),
            ("Check the address bar", "The URL starts with https://saucelabs.com"),
            ("Click the browser back button", "The catalogue is shown again"),
            ("Check the page title", 'The title "Products" is shown'),
        ],
    },
]

FIXED_TIME = dt.datetime(2026, 12, 7, tzinfo=dt.UTC)


def add_key_value_table(document, rows):
    table = document.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for key, value in rows:
        cells = table.add_row().cells
        cells[0].text = key
        cells[1].text = value
        cells[0].paragraphs[0].runs[0].bold = True
    return table


def add_case(document, case):
    document.add_heading(f"{case['id']} {case['title']}", level=2)
    automation = case["automation"] + (f": {case['test']}" if case["test"] else "")
    add_key_value_table(document, [
        ("Priority", case["priority"]),
        ("Preconditions", case["preconditions"]),
        ("Test data", case["test_data"]),
        ("Automation", automation),
    ])
    document.add_paragraph()
    steps = document.add_table(rows=1, cols=3)
    steps.style = "Table Grid"
    for cell, text in zip(steps.rows[0].cells, ("#", "Action", "Expected result"), strict=True):
        cell.text = text
        cell.paragraphs[0].runs[0].bold = True
    for number, (action, expected) in enumerate(case["steps"], start=1):
        cells = steps.add_row().cells
        cells[0].text, cells[1].text, cells[2].text = str(number), action, expected


def build_document():
    document = Document()
    document.styles["Normal"].font.name = "Calibri"
    document.styles["Normal"].font.size = Pt(10)
    props = document.core_properties
    props.title = "Test plan TP-SWAG-01: Swag Labs web shop"
    props.author = "QA team"
    props.last_modified_by = "QA team"
    props.created = props.modified = FIXED_TIME
    props.revision = 1

    document.add_heading("Test plan TP-SWAG-01: Swag Labs web shop (saucedemo.com)", level=0)
    document.add_paragraph("Structure follows IEEE 829. The test cases in section 2 are parsed by "
                           "tools/qa_cases.py; keep the heading and table layout unchanged.")
    document.add_heading("1. Plan", level=1)
    add_key_value_table(document, PLAN_HEADER)
    document.add_heading("2. Test cases", level=1)
    summary = document.add_table(rows=1, cols=4)
    summary.style = "Table Grid"
    for cell, text in zip(summary.rows[0].cells, ("ID", "Title", "Priority", "Automation"), strict=True):
        cell.text = text
    for case in CASES:
        cells = summary.add_row().cells
        cells[0].text, cells[1].text, cells[2].text, cells[3].text = (
            case["id"], case["title"], case["priority"], case["automation"])
    for case in CASES:
        add_case(document, case)
    return document


def deterministic_bytes(document):
    """Save the .docx with fixed zip timestamps so the same content always has the same SHA-256."""
    raw = io.BytesIO()
    document.save(raw)
    out = io.BytesIO()
    with zipfile.ZipFile(raw) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            info = zipfile.ZipInfo(item.filename, date_time=(2026, 12, 7, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            dst.writestr(info, src.read(item.filename))
    return out.getvalue()


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(deterministic_bytes(build_document()))
    print(f"written {OUTPUT.relative_to(ROOT)} ({len(CASES)} test cases)")


if __name__ == "__main__":
    main()
