"""behave hooks: one Chrome per scenario, screenshot to Allure on failure."""
import sys
from pathlib import Path

import allure

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root, for pages/ and utils/

from utils.driver_factory import create_driver  # noqa: E402


def before_scenario(context, scenario):
    context.driver = create_driver()


def after_scenario(context, scenario):
    if scenario.status == "failed":
        allure.attach(context.driver.get_screenshot_as_png(), name="screenshot",
                      attachment_type=allure.attachment_type.PNG)
    context.driver.quit()
