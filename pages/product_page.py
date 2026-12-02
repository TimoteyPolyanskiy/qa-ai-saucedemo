import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductPage(BasePage):
    # Only the details page has this container; scoping to it avoids matching catalogue cards
    # that are still in the DOM right after navigation (StaleElementReferenceException in CI).
    CONTAINER = "#inventory_item_container"
    NAME = (By.CSS_SELECTOR, f"{CONTAINER} [data-test='inventory-item-name']")
    DESCRIPTION = (By.CSS_SELECTOR, f"{CONTAINER} [data-test='inventory-item-desc']")
    PRICE = (By.CSS_SELECTOR, f"{CONTAINER} [data-test='inventory-item-price']")
    ADD_BUTTON = (By.CSS_SELECTOR, f"{CONTAINER} [data-test='add-to-cart']")
    REMOVE_BUTTON = (By.CSS_SELECTOR, f"{CONTAINER} [data-test='remove']")
    BACK_BUTTON = (By.CSS_SELECTOR, "[data-test='back-to-products']")  # in the header, outside CONTAINER
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")

    @allure.step("Дочекатися відкриття сторінки товару")
    def wait_until_opened(self):
        self.wait_for_url("inventory-item.html?id=")

    @allure.step("Отримати назву товару на сторінці деталей")
    def get_name(self):
        return self.get_text(self.NAME)

    @allure.step("Отримати опис товару на сторінці деталей")
    def get_description(self):
        return self.get_text(self.DESCRIPTION)

    @allure.step("Отримати ціну товару на сторінці деталей")
    def get_price(self):
        return self.get_text(self.PRICE)

    @allure.step("Користувач натискає «Add to cart» на сторінці товару")
    def add_to_cart(self):
        self.click(self.ADD_BUTTON)

    @allure.step("Користувач натискає «Remove» на сторінці товару")
    def remove_from_cart(self):
        self.click(self.REMOVE_BUTTON)

    @allure.step("Перевірити, що показано кнопку «Remove»")
    def is_remove_button_shown(self):
        return self.is_displayed(self.REMOVE_BUTTON)

    @allure.step("Перевірити, що показано кнопку «Add to cart»")
    def is_add_button_shown(self):
        return self.is_displayed(self.ADD_BUTTON)

    @allure.step("Отримати кількість товарів на значку кошика")
    def get_cart_count(self):
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Перевірити, що значок кошика зник")
    def is_cart_badge_hidden(self):
        return self.is_absent(self.CART_BADGE)

    @allure.step("Користувач натискає «Back to products»")
    def back_to_products(self):
        self.click(self.BACK_BUTTON)
