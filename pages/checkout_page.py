import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    POSTAL_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    FINISH_BUTTON = (By.ID, "finish")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    SUMMARY_ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    SUMMARY_ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")

    @allure.step("Користувач вводить ім'я {first_name}")
    def enter_first_name(self, first_name):
        self.type_text(self.FIRST_NAME_INPUT, first_name)

    @allure.step("Користувач вводить прізвище {last_name}")
    def enter_last_name(self, last_name):
        self.type_text(self.LAST_NAME_INPUT, last_name)

    @allure.step("Користувач вводить поштовий індекс {postal_code}")
    def enter_postal_code(self, postal_code):
        self.type_text(self.POSTAL_CODE_INPUT, postal_code)

    @allure.step("Користувач заповнює форму доставки")
    def fill_shipping_info(self, first_name, last_name, postal_code):
        self.enter_first_name(first_name)
        self.enter_last_name(last_name)
        self.enter_postal_code(postal_code)

    @allure.step("Користувач натискає кнопку «Continue»")
    def click_continue(self):
        self.click(self.CONTINUE_BUTTON)

    @allure.step("Отримати текст помилки форми доставки")
    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    @allure.step("Отримати список товарів у підсумку замовлення")
    def get_summary_item_names(self):
        self.wait_for_url("/checkout-step-two.html")
        return [item.text for item in self.find_all(self.SUMMARY_ITEM_NAMES)]

    @allure.step("Отримати ціни товарів у підсумку замовлення")
    def get_summary_item_prices(self):
        return [float(item.text.lstrip("$")) for item in self.find_all(self.SUMMARY_ITEM_PRICES)]

    @allure.step("Отримати суму товарів (Item total)")
    def get_item_total(self):
        return self._get_amount(self.SUBTOTAL_LABEL)

    @allure.step("Отримати суму податку (Tax)")
    def get_tax(self):
        return self._get_amount(self.TAX_LABEL)

    @allure.step("Отримати підсумкову суму (Total)")
    def get_total(self):
        return self._get_amount(self.TOTAL_LABEL)

    def _get_amount(self, locator):
        return float(self.get_text(locator).split("$")[1])

    @allure.step("Користувач натискає кнопку «Finish»")
    def click_finish(self):
        self.click(self.FINISH_BUTTON)

    @allure.step("Отримати фінальне повідомлення")
    def get_complete_message(self):
        self.wait_for_url("/checkout-complete.html")
        return self.get_text(self.COMPLETE_HEADER)
