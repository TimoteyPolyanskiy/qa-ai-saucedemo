import allure

from pages.cart_page import CartPage
from tests.ui.flows import login_as_standard_user
from utils.config import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT


@allure.feature("Cart")
@allure.story("Cart badge")
@allure.title("Cart badge shows the number of products in the cart")
@allure.severity(allure.severity_level.NORMAL)
def test_cart_badge_count(driver):
    """TC-05: Cart badge shows the number of products in the cart."""
    inventory = login_as_standard_user(driver)
    for count, product in enumerate([BACKPACK, BIKE_LIGHT, BOLT_TSHIRT], start=1):
        inventory.add_to_cart(product)
        assert inventory.get_cart_count() == count
    inventory.remove_from_cart(BIKE_LIGHT)
    assert inventory.get_cart_count() == 2


@allure.feature("Cart")
@allure.story("Remove products")
@allure.title("Products can be removed on the cart page")
@allure.severity(allure.severity_level.NORMAL)
def test_remove_items_from_cart(driver):
    """TC-06: Products can be removed on the cart page."""
    inventory = login_as_standard_user(driver)
    inventory.add_to_cart(BACKPACK)
    inventory.add_to_cart(BIKE_LIGHT)
    assert inventory.get_cart_count() == 2
    inventory.open_cart()

    cart = CartPage(driver)
    assert cart.get_item_names() == [BACKPACK, BIKE_LIGHT]
    cart.remove_item(BACKPACK)
    assert cart.get_item_names() == [BIKE_LIGHT]
    cart.remove_item(BIKE_LIGHT)
    assert cart.is_empty()
