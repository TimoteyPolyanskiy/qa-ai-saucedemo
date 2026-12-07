import allure
import pytest

from pages.login_page import LoginPage
from tests.ui.flows import login_as_standard_user
from utils.config import LOCKED_OUT_USER, PASSWORD, STANDARD_USER

ERROR_USERNAME_REQUIRED = "Epic sadface: Username is required"
ERROR_PASSWORD_REQUIRED = "Epic sadface: Password is required"
ERROR_NO_MATCH = "Epic sadface: Username and password do not match any user in this service"
ERROR_LOCKED_OUT = "Epic sadface: Sorry, this user has been locked out."


@allure.feature("Authentication")
@allure.story("Login rejected")
@allure.title("Login is rejected: {case}")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.parametrize(("case", "username", "password", "error"), [
    ("locked out user", LOCKED_OUT_USER, PASSWORD, ERROR_LOCKED_OUT),
    ("wrong password", STANDARD_USER, "wrong_password", ERROR_NO_MATCH),
    ("unknown user", "unknown_user", PASSWORD, ERROR_NO_MATCH),
    ("upper case username", STANDARD_USER.upper(), PASSWORD, ERROR_NO_MATCH),
    ("empty username", "", PASSWORD, ERROR_USERNAME_REQUIRED),
    ("empty username and password", "", "", ERROR_USERNAME_REQUIRED),
    ("empty password", STANDARD_USER, "", ERROR_PASSWORD_REQUIRED),
], ids=["locked_out_user", "wrong_password", "unknown_user", "username_uppercase",
        "empty_username", "both_empty", "empty_password"])
def test_login_rejected(driver, case, username, password, error):
    """TC-02: Login is rejected for invalid credentials."""
    login_page = LoginPage(driver).open()
    login_page.login(username, password)
    assert login_page.get_error_message() == error
    assert login_page.get_username_value() == username
    login_page.close_error()
    assert login_page.is_error_hidden()
    assert login_page.is_opened()
    assert login_page.get_current_url().rstrip("/").endswith("saucedemo.com")


@allure.feature("Authentication")
@allure.story("Logout")
@allure.title("Logout through the side menu returns to the login page")
@allure.severity(allure.severity_level.NORMAL)
def test_logout(driver):
    """TC-03: User logs out through the side menu."""
    inventory = login_as_standard_user(driver)
    inventory.open_menu()
    inventory.click_logout()

    login_page = LoginPage(driver)
    assert login_page.is_opened()
    assert login_page.get_current_url().rstrip("/").endswith("saucedemo.com")
    assert login_page.get_username_value() == ""
