import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    # Remove button inside the cart row with the given product name.
    REMOVE_BUTTON = ("//div[@data-test='inventory-item']"
                     "[.//div[@data-test='inventory-item-name' and text()='{}']]//button")

    @allure.step("Get the product names in the cart")
    def get_item_names(self):
        self.wait_for_url("/cart.html")
        return [item.text for item in self.find_all(self.ITEM_NAMES)]

    @allure.step("Remove {name} from the cart")
    def remove_item(self, name):
        self.click((By.XPATH, self.REMOVE_BUTTON.format(name)))

    @allure.step("Check that the cart is empty")
    def is_empty(self):
        return self.is_absent(self.ITEM_NAMES)

    @allure.step('Click "Checkout"')
    def click_checkout(self):
        self.click(self.CHECKOUT_BUTTON)
