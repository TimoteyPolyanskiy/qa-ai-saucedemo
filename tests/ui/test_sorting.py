import allure
import pytest

from pages.inventory_page import InventoryPage
from tests.ui.flows import login_as_standard_user


def _is_sorted_by_name(names, descending):
    return names == sorted(names, reverse=descending)


def _is_sorted_by_price(prices, descending):
    return prices == sorted(prices, reverse=descending)


@allure.feature("Каталог товарів")
@allure.story("Сортування")
@allure.title("Сортування: {option}")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(("option", "by_price", "descending"), [
    (InventoryPage.SORT_NAME_ASC, False, False),
    (InventoryPage.SORT_NAME_DESC, False, True),
    (InventoryPage.SORT_PRICE_ASC, True, False),
    (InventoryPage.SORT_PRICE_DESC, True, True),
], ids=["name_a_z", "name_z_a", "price_low_high", "price_high_low"])
def test_sorting(driver, option, by_price, descending):
    inventory = login_as_standard_user(driver)
    default_names = inventory.get_item_names()
    assert len(default_names) == 6

    inventory.sort_by(option)
    assert inventory.get_selected_sort() == option
    if by_price:
        assert _is_sorted_by_price(inventory.get_item_prices(), descending)
    else:
        assert _is_sorted_by_name(inventory.get_item_names(), descending)
    assert sorted(inventory.get_item_names()) == sorted(default_names)
