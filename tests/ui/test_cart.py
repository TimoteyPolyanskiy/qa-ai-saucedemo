import allure

from pages.cart_page import CartPage
from tests.ui.flows import login_as_standard_user
from utils.config import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT


@allure.feature("Кошик")
@allure.story("Лічильник товарів")
@allure.title("Значок кошика показує кількість доданих товарів")
@allure.severity(allure.severity_level.NORMAL)
def test_cart_badge_count(driver):
    inventory = login_as_standard_user(driver)
    for count, product in enumerate([BACKPACK, BIKE_LIGHT, BOLT_TSHIRT], start=1):
        inventory.add_to_cart(product)
        assert inventory.get_cart_count() == count
    inventory.remove_from_cart(BIKE_LIGHT)
    assert inventory.get_cart_count() == 2


@allure.feature("Кошик")
@allure.story("Видалення товару")
@allure.title("Видалення товарів з кошика")
@allure.severity(allure.severity_level.NORMAL)
def test_remove_items_from_cart(driver):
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
