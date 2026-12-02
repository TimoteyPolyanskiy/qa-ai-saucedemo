"""Reusable user flows shared by tests (they only call Page Object methods)."""
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.config import PASSWORD, STANDARD_USER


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
