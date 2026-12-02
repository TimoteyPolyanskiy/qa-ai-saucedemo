import allure
import pytest

from tests.ui.flows import open_checkout_form
from utils.config import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT
from utils.data_generator import random_customer


@allure.feature("Оформлення замовлення")
@allure.story("Покупка кількох товарів")
@allure.title("Покупка трьох товарів від входу до підтвердження")
@allure.severity(allure.severity_level.CRITICAL)
def test_buy_several_items(driver):
    products = [BACKPACK, BIKE_LIGHT, BOLT_TSHIRT]
    checkout = open_checkout_form(driver, products)
    checkout.fill_shipping_info(**random_customer())
    checkout.click_continue()
    assert checkout.get_summary_item_names() == products
    checkout.click_finish()
    assert checkout.get_complete_message() == "Thank you for your order!"


@allure.feature("Оформлення замовлення")
@allure.story("Підсумок замовлення")
@allure.title("Сума товарів і податок дають підсумкову суму")
@allure.severity(allure.severity_level.NORMAL)
def test_order_total_arithmetic(driver):
    products = [BACKPACK, BIKE_LIGHT]
    checkout = open_checkout_form(driver, products)
    checkout.fill_shipping_info(**random_customer())
    checkout.click_continue()
    assert checkout.get_summary_item_names() == products

    prices = checkout.get_summary_item_prices()
    item_total = checkout.get_item_total()
    tax = checkout.get_tax()
    total = checkout.get_total()
    assert item_total == pytest.approx(sum(prices))
    assert total == pytest.approx(item_total + tax)


@allure.feature("Оформлення замовлення")
@allure.story("Перевірка форми доставки")
@allure.title("Форма доставки відхиляє порожнє поле: {missing}")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(("missing", "error"), [
    ("first_name", "Error: First Name is required"),
    ("last_name", "Error: Last Name is required"),
    ("postal_code", "Error: Postal Code is required"),
])
def test_checkout_form_validation(driver, missing, error):
    customer = random_customer()
    customer[missing] = ""
    checkout = open_checkout_form(driver, [BACKPACK])
    checkout.fill_shipping_info(**customer)
    checkout.click_continue()
    assert checkout.get_error_message() == error
