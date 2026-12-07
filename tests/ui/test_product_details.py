import allure
import pytest

from pages.product_page import ProductPage
from tests.ui.flows import login_as_standard_user, open_product_details
from utils.config import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT, FLEECE_JACKET, ONESIE

PRODUCTS = [BACKPACK, BIKE_LIGHT, BOLT_TSHIRT, FLEECE_JACKET, ONESIE]
PRODUCT_IDS = ["backpack", "bike_light", "bolt_tshirt", "fleece_jacket", "onesie"]


@allure.feature("Product catalogue")
@allure.story("Product details")
@pytest.mark.parametrize("product", PRODUCTS, ids=PRODUCT_IDS)
class TestProductDetails:
    @allure.title("Details page of {product} matches the catalogue card")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_details_match_catalogue_card(self, driver, product):
        """TC-07: Product details page matches the catalogue card."""
        inventory = login_as_standard_user(driver)
        card_description = inventory.get_item_description(product)
        card_price = inventory.get_item_price(product)

        inventory.open_product(product)
        details = ProductPage(driver)
        details.wait_until_opened()

        assert "inventory-item.html?id=" in details.current_url
        assert details.get_name() == product
        assert details.get_description() == card_description
        assert details.get_price() == card_price

    @allure.title("Add to cart / Remove on the details page of {product}")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_and_remove_on_details_page(self, driver, product):
        """TC-08: Add to cart button toggles on the product details page."""
        _, details = open_product_details(driver, product)

        details.add_to_cart()
        assert details.get_cart_count() == 1
        assert details.is_remove_button_shown()

        details.remove_from_cart()
        assert details.is_cart_badge_hidden()
        assert details.is_add_button_shown()

    @allure.title("Back to products returns to the catalogue from {product}")
    @allure.severity(allure.severity_level.NORMAL)
    def test_back_to_products_returns_to_catalogue(self, driver, product):
        """TC-09: Back to products button returns to the catalogue."""
        inventory, details = open_product_details(driver, product)

        details.back_to_products()

        assert inventory.is_opened()
        assert product in inventory.get_item_names()
