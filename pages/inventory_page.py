import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    SORT_NAME_ASC = "Name (A to Z)"
    SORT_NAME_DESC = "Name (Z to A)"
    SORT_PRICE_ASC = "Price (low to high)"
    SORT_PRICE_DESC = "Price (high to low)"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SORT_SELECT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    # Add/Remove button inside the product card with the given name.
    ITEM_BUTTON = ("//div[@data-test='inventory-item']"
                   "[.//div[@data-test='inventory-item-name' and text()='{}']]//button")

    # Parts of the product card with the given name.
    ITEM_NAME_LINK = "//div[@data-test='inventory-item-name' and text()='{}']"
    ITEM_DESC = ("//div[@data-test='inventory-item']"
                 "[.//div[@data-test='inventory-item-name' and text()='{}']]"
                 "//div[@data-test='inventory-item-desc']")
    ITEM_PRICE = ("//div[@data-test='inventory-item']"
                  "[.//div[@data-test='inventory-item-name' and text()='{}']]"
                  "//div[@data-test='inventory-item-price']")

    @allure.step("Перевірити, що відкрито каталог товарів")
    def is_opened(self):
        self.wait_for_url("/inventory.html")
        return self.get_text(self.TITLE) == "Products"

    @allure.step("Користувач додає до кошика товар {name}")
    def add_to_cart(self, name):
        self.click((By.XPATH, self.ITEM_BUTTON.format(name)))

    @allure.step("Користувач прибирає з кошика товар {name} на сторінці каталогу")
    def remove_from_cart(self, name):
        self.click((By.XPATH, self.ITEM_BUTTON.format(name)))

    @allure.step("Отримати кількість товарів на значку кошика")
    def get_cart_count(self):
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Перевірити, що значок кошика зник")
    def is_cart_badge_hidden(self):
        return self.is_absent(self.CART_BADGE)

    @allure.step("Користувач відкриває сторінку товару {name}")
    def open_product(self, name):
        self.click((By.XPATH, self.ITEM_NAME_LINK.format(name)))

    @allure.step("Отримати опис товару {name} з картки каталогу")
    def get_item_description(self, name):
        return self.get_text((By.XPATH, self.ITEM_DESC.format(name)))

    @allure.step("Отримати ціну товару {name} з картки каталогу")
    def get_item_price(self, name):
        return self.get_text((By.XPATH, self.ITEM_PRICE.format(name)))

    @allure.step("Користувач переходить до кошика")
    def open_cart(self):
        self.click(self.CART_LINK)

    @allure.step("Користувач сортує товари: {option}")
    def sort_by(self, option):
        Select(self.find(self.SORT_SELECT)).select_by_visible_text(option)

    @allure.step("Отримати вибраний варіант сортування")
    def get_selected_sort(self):
        return Select(self.find(self.SORT_SELECT)).first_selected_option.text

    @allure.step("Отримати назви товарів у каталозі")
    def get_item_names(self):
        return [item.text for item in self.find_all(self.ITEM_NAMES)]

    @allure.step("Отримати ціни товарів у каталозі")
    def get_item_prices(self):
        return [float(item.text.lstrip("$")) for item in self.find_all(self.ITEM_PRICES)]

    @allure.step("Користувач відкриває бічне меню")
    def open_menu(self):
        self.click(self.MENU_BUTTON)

    @allure.step("Користувач натискає «Logout»")
    def click_logout(self):
        self.click(self.LOGOUT_LINK)
