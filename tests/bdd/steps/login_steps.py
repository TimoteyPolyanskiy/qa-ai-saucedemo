from behave import given, then, when

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@given("the login page is open")
def step_open_login(context):
    context.login_page = LoginPage(context.driver).open()


@when('I log in as "{username}" with password "{password}"')
def step_login(context, username, password):
    context.login_page.login(username, password)


@then("the products catalogue is shown")
def step_catalogue(context):
    assert InventoryPage(context.driver).is_opened()


@then('I see the error "{error}"')
def step_error(context, error):
    assert context.login_page.get_error_message() == error


@then("I stay on the login page")
def step_still_login(context):
    assert context.login_page.is_opened()
    assert "inventory" not in context.login_page.get_current_url()
