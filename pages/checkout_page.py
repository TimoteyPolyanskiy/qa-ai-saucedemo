import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    POSTAL_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    FINISH_BUTTON = (By.ID, "finish")
    CANCEL_BUTTON = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    SUMMARY_ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    SUMMARY_ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SUBTOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX_LABEL = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL_LABEL = (By.CSS_SELECTOR, "[data-test='total-label']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")

    @allure.step("Enter first name {first_name}")
    def enter_first_name(self, first_name):
        self.type_text(self.FIRST_NAME_INPUT, first_name)

    @allure.step("Enter last name {last_name}")
    def enter_last_name(self, last_name):
        self.type_text(self.LAST_NAME_INPUT, last_name)

    @allure.step("Enter postal code {postal_code}")
    def enter_postal_code(self, postal_code):
        self.type_text(self.POSTAL_CODE_INPUT, postal_code)

    @allure.step("Fill in the shipping form")
    def fill_shipping_info(self, first_name, last_name, postal_code):
        self.enter_first_name(first_name)
        self.enter_last_name(last_name)
        self.enter_postal_code(postal_code)

    @allure.step('Click "Continue"')
    def click_continue(self):
        self.click(self.CONTINUE_BUTTON)

    @allure.step("Get the shipping form error")
    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    @allure.step("Get the product names on the overview")
    def get_summary_item_names(self):
        self.wait_for_url("/checkout-step-two.html")
        return [item.text for item in self.find_all(self.SUMMARY_ITEM_NAMES)]

    @allure.step("Get the product prices on the overview")
    def get_summary_item_prices(self):
        return [float(item.text.lstrip("$")) for item in self.find_all(self.SUMMARY_ITEM_PRICES)]

    @allure.step("Get the item total")
    def get_item_total(self):
        return self._get_amount(self.SUBTOTAL_LABEL)

    @allure.step("Get the tax")
    def get_tax(self):
        return self._get_amount(self.TAX_LABEL)

    @allure.step("Get the order total")
    def get_total(self):
        return self._get_amount(self.TOTAL_LABEL)

    def _get_amount(self, locator):
        return float(self.get_text(locator).split("$")[1])

    @allure.step('Click "Cancel"')
    def click_cancel(self):
        self.click(self.CANCEL_BUTTON)

    @allure.step('Click "Finish"')
    def click_finish(self):
        self.click(self.FINISH_BUTTON)

    @allure.step("Get the order confirmation message")
    def get_complete_message(self):
        self.wait_for_url("/checkout-complete.html")
        return self.get_text(self.COMPLETE_HEADER)
