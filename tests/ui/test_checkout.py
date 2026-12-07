import allure
import pytest

from tests.ui.flows import open_checkout_form, open_checkout_overview
from utils.config import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT
from utils.data_generator import random_customer


@allure.feature("Checkout")
@allure.story("Several products")
@allure.title("Buy three products from login to confirmation")
@allure.severity(allure.severity_level.CRITICAL)
def test_buy_several_items(driver):
    """TC-10: User buys several products in one order."""
    products = [BACKPACK, BIKE_LIGHT, BOLT_TSHIRT]
    checkout = open_checkout_overview(driver, products)
    checkout.click_finish()
    assert checkout.get_complete_message() == "Thank you for your order!"


@allure.feature("Checkout")
@allure.story("Order overview")
@allure.title("Order total equals item total plus tax")
@allure.severity(allure.severity_level.NORMAL)
def test_order_total_arithmetic(driver):
    """TC-11: Order total equals item total plus tax."""
    products = [BACKPACK, BIKE_LIGHT]
    checkout = open_checkout_overview(driver, products)

    prices = checkout.get_summary_item_prices()
    item_total = checkout.get_item_total()
    tax = checkout.get_tax()
    total = checkout.get_total()
    assert item_total == pytest.approx(sum(prices))
    assert total == pytest.approx(item_total + tax)


@allure.feature("Checkout")
@allure.story("Shipping form validation")
@allure.title("Shipping form rejects an empty field: {missing}")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(("missing", "error"), [
    ("first_name", "Error: First Name is required"),
    ("last_name", "Error: Last Name is required"),
    ("postal_code", "Error: Postal Code is required"),
])
def test_checkout_form_validation(driver, missing, error):
    """TC-12: Shipping form requires every field."""
    customer = random_customer()
    customer[missing] = ""
    checkout = open_checkout_form(driver, [BACKPACK])
    checkout.fill_shipping_info(**customer)
    checkout.click_continue()
    assert checkout.get_error_message() == error
