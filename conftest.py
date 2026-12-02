"""Shared pytest fixtures: Chrome driver for UI tests, API client for API tests."""
import allure
import pytest

from utils.api_client import ApiClient
from utils.driver_factory import create_driver


@pytest.fixture
def driver():
    browser = create_driver()
    yield browser
    browser.quit()


@pytest.fixture(scope="session")
def api():
    return ApiClient()


def pytest_collection_modifyitems(items):
    """Mark tests by folder so `-m ui` / `-m api` work."""
    for item in items:
        if "tests/ui/" in item.nodeid:
            item.add_marker(pytest.mark.ui)
        elif "tests/api/" in item.nodeid:
            item.add_marker(pytest.mark.api)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach a screenshot to the Allure report when a UI test fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "driver" in item.fixturenames:
        browser = item.funcargs["driver"]
        allure.attach(browser.get_screenshot_as_png(), name="screenshot",
                      attachment_type=allure.attachment_type.PNG)
