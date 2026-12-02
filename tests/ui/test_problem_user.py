import allure
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.config import BACKPACK, PASSWORD


@allure.feature("Оформлення замовлення")
@allure.story("Відомий дефект продукту")
@pytest.mark.xfail(strict=True, reason="Product defect (see AI_WORKFLOW_DEMO.md, /analyze-fail): "
                   "problem_user's Last Name field does not keep typed text")
@allure.title("problem_user може заповнити форму доставки і перейти до підсумку")
def test_problem_user_can_fill_shipping_form(driver):
    LoginPage(driver).open().login("problem_user", PASSWORD)
    inventory = InventoryPage(driver)
    assert inventory.is_opened()
    inventory.add_to_cart(BACKPACK)
    inventory.open_cart()
    CartPage(driver).click_checkout()
    checkout = CheckoutPage(driver)
    checkout.fill_shipping_info("Taras", "Shevchenko", "79000")
    checkout.click_continue()
    assert checkout.get_summary_item_names() == [BACKPACK]
