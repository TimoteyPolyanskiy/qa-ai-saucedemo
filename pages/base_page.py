"""Base class with Selenium wrappers shared by all page objects."""
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import TIMEOUT


class BasePage:
    def __init__(self, driver, timeout=TIMEOUT):
        self.driver = driver
        # React may re-render an element between locating and reading it: retry instead of failing.
        self.wait = WebDriverWait(driver, timeout, ignored_exceptions=(StaleElementReferenceException,))

    def open_url(self, url):
        self.driver.get(url)

    def find(self, locator):
        """Wait until the element is visible and return it."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def click(self, locator):
        """Wait until the element is clickable, then click it."""
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type_text(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        """Visible text of the element; re-locates it if the DOM was re-rendered meanwhile."""
        return self.wait.until(lambda driver: self._visible_text(locator))

    def _visible_text(self, locator):
        element = EC.visibility_of_element_located(locator)(self.driver)
        return element.text if element else False

    def is_displayed(self, locator):
        """True if the element becomes visible within the timeout."""
        try:
            self.find(locator)
            return True
        except TimeoutException:
            return False

    def is_absent(self, locator):
        """True if the element is not visible (or not in the DOM) within the timeout."""
        return self.wait.until(EC.invisibility_of_element_located(locator))

    def wait_for_url(self, part):
        self.wait.until(EC.url_contains(part))

    def get_value(self, locator):
        return self.find(locator).get_attribute("value")

    @property
    def current_url(self):
        return self.driver.current_url
