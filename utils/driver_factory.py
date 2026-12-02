"""Creates Chrome WebDriver instances for pytest (conftest.py) and behave (environment.py)."""
import shutil

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from utils.config import HEADLESS


def chrome_options():
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    # Chrome's password-leak popup can cover the page after login on saucedemo.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    return options


def create_driver():
    """Chrome with the system chromedriver (Linux, Docker, GitHub Actions) or Selenium Manager."""
    driver_path = shutil.which("chromedriver")
    service = Service(driver_path) if driver_path else Service()
    return webdriver.Chrome(service=service, options=chrome_options())
