import allure

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from tests.ui.flows import login_as_standard_user
from utils.config import BACKPACK
from utils.data_generator import random_customer


@allure.feature("Checkout")
@allure.story("End-to-end purchase")
@allure.title("Buy Sauce Labs Backpack from login to confirmation")
@allure.severity(allure.severity_level.CRITICAL)
def test_buying_process(driver):
    """TC-13: User buys one product from login to confirmation."""
    customer = random_customer()

    inventory = login_as_standard_user(driver)
    inventory.add_to_cart(BACKPACK)
    assert inventory.get_cart_count() == 1
    inventory.open_cart()

    cart = CartPage(driver)
    assert cart.get_item_names() == [BACKPACK]
    cart.click_checkout()

    checkout = CheckoutPage(driver)
    checkout.fill_shipping_info(**customer)
    checkout.click_continue()
    assert checkout.get_summary_item_names() == [BACKPACK]
    checkout.click_finish()

    assert checkout.get_complete_message() == "Thank you for your order!"
