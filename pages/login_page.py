import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.config import BASE_URL


class LoginPage(BasePage):
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, "[data-test='error-button']")

    @allure.step("Open the login page")
    def open(self):
        self.open_url(BASE_URL)
        return self

    @allure.step("Enter username {username}")
    def enter_username(self, username):
        self.type_text(self.USERNAME_INPUT, username)

    @allure.step("Enter the password")
    def enter_password(self, password):
        self.type_text(self.PASSWORD_INPUT, password)

    @allure.step('Click "Login"')
    def click_login(self):
        self.click(self.LOGIN_BUTTON)

    @allure.step("Log in as {username}")
    def login(self, username, password):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    @allure.step("Check that the login form is shown")
    def is_opened(self):
        return self.is_displayed(self.LOGIN_BUTTON)

    @allure.step("Get the username field value")
    def get_username_value(self):
        return self.get_value(self.USERNAME_INPUT)

    @allure.step("Get the login error message")
    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    @allure.step("Close the error message")
    def close_error(self):
        self.click(self.ERROR_CLOSE_BUTTON)

    @allure.step("Check that the error message is hidden")
    def is_error_hidden(self):
        return self.is_absent(self.ERROR_MESSAGE)

    @allure.step("Get the current page URL")
    def get_current_url(self):
        return self.current_url
