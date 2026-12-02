"""Evidence for the triage: what problem_user really sees on the checkout form (run: PYTHONPATH=. uv run python docs/demo/problem_user_check.py)."""
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.config import BACKPACK, PASSWORD
from utils.driver_factory import create_driver

for user in ("standard_user", "problem_user"):
    driver = create_driver()
    try:
        LoginPage(driver).open().login(user, PASSWORD)
        inventory = InventoryPage(driver)
        inventory.is_opened()
        inventory.add_to_cart(BACKPACK)
        inventory.open_cart()
        CartPage(driver).click_checkout()
        checkout = CheckoutPage(driver)
        checkout.fill_shipping_info("Taras", "Shevchenko", "79000")
        values = [checkout.get_value(loc) for loc in
                  (checkout.FIRST_NAME_INPUT, checkout.LAST_NAME_INPUT, checkout.POSTAL_CODE_INPUT)]
        checkout.click_continue()
        error = checkout.get_error_message() if "step-one" in driver.current_url else "-"
        print(f"{user}: field values after typing = {values}; url = {driver.current_url}; error = {error!r}")
    finally:
        driver.quit()
