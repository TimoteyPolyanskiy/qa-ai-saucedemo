import allure
import pytest

from pages.inventory_page import InventoryPage
from tests.ui.flows import login_as_standard_user


def _is_sorted(values, descending):
    return values == sorted(values, reverse=descending)


@allure.feature("Product catalogue")
@allure.story("Sorting")
@allure.title("Sorting: {option}")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(("option", "by_price", "descending"), [
    (InventoryPage.SORT_NAME_ASC, False, False),
    (InventoryPage.SORT_NAME_DESC, False, True),
    (InventoryPage.SORT_PRICE_ASC, True, False),
    (InventoryPage.SORT_PRICE_DESC, True, True),
], ids=["name_a_z", "name_z_a", "price_low_high", "price_high_low"])
def test_sorting(driver, option, by_price, descending):
    """TC-04: Catalogue sort options reorder the products."""
    inventory = login_as_standard_user(driver)
    default_names = inventory.get_item_names()
    assert len(default_names) == 6

    inventory.sort_by(option)
    assert inventory.get_selected_sort() == option
    if by_price:
        assert _is_sorted(inventory.get_item_prices(), descending)
    else:
        assert _is_sorted(inventory.get_item_names(), descending)
    assert sorted(inventory.get_item_names()) == sorted(default_names)
