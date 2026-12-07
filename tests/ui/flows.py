"""Reusable user flows shared by tests (they only call Page Object methods)."""
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.product_page import ProductPage
from utils.config import PASSWORD, STANDARD_USER
from utils.data_generator import random_customer


def login_as_standard_user(driver):
    """Open the login page, sign in as standard_user and check the catalogue."""
    LoginPage(driver).open().login(STANDARD_USER, PASSWORD)
    inventory = InventoryPage(driver)
    assert inventory.is_opened()
    return inventory


def open_checkout_form(driver, products):
    """Sign in, put the products into the cart and open the shipping form."""
    inventory = login_as_standard_user(driver)
    for product in products:
        inventory.add_to_cart(product)
    assert inventory.get_cart_count() == len(products)
    inventory.open_cart()

    cart = CartPage(driver)
    assert cart.get_item_names() == list(products)
    cart.click_checkout()
    return CheckoutPage(driver)


def open_checkout_overview(driver, products):
    """Open the shipping form, fill it with random data and continue to the order overview."""
    checkout = open_checkout_form(driver, products)
    checkout.fill_shipping_info(**random_customer())
    checkout.click_continue()
    assert checkout.get_summary_item_names() == list(products)
    return checkout


def open_product_details(driver, product):
    """Sign in and open the details page of the product; return (inventory, details) page objects."""
    inventory = login_as_standard_user(driver)
    inventory.open_product(product)
    details = ProductPage(driver)
    details.wait_until_opened()
    return inventory, details
