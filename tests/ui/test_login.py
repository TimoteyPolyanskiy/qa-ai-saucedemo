import allure
import pytest

from pages.login_page import LoginPage
from tests.ui.flows import login_as_standard_user
from utils.config import LOCKED_OUT_USER, PASSWORD, STANDARD_USER


@allure.feature("Авторизація")
@allure.story("Відмова у вході")
@allure.title("Вхід відхилено: {case}")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.parametrize(("case", "username", "password", "error"), [
    ("заблокований користувач", LOCKED_OUT_USER, PASSWORD,
     "Epic sadface: Sorry, this user has been locked out."),
    ("неправильний пароль", STANDARD_USER, "wrong_password",
     "Epic sadface: Username and password do not match any user in this service"),
    ("порожній логін", "", PASSWORD, "Epic sadface: Username is required"),
    ("порожній пароль", STANDARD_USER, "", "Epic sadface: Password is required"),
], ids=["locked_out_user", "wrong_password", "empty_username", "empty_password"])
def test_login_rejected(driver, case, username, password, error):
    login_page = LoginPage(driver).open()
    login_page.login(username, password)
    assert login_page.get_error_message() == error
    assert login_page.get_username_value() == username
    login_page.close_error()
    assert login_page.is_error_hidden()
    assert login_page.is_opened()
    assert login_page.get_current_url().rstrip("/").endswith("saucedemo.com")


@allure.feature("Авторизація")
@allure.story("Вихід із системи")
@allure.title("Вихід через бічне меню повертає на сторінку входу")
@allure.severity(allure.severity_level.NORMAL)
def test_logout(driver):
    inventory = login_as_standard_user(driver)
    inventory.open_menu()
    inventory.click_logout()

    login_page = LoginPage(driver)
    assert login_page.is_opened()
    assert login_page.get_current_url().rstrip("/").endswith("saucedemo.com")
    assert login_page.get_username_value() == ""
