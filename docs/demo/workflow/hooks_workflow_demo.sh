#!/usr/bin/env bash
# Control triggers for the workflow hooks: pipes real Claude Code hook-input JSON into each hook script.
# Usage (repo root): bash docs/demo/workflow/hooks_workflow_demo.sh > docs/demo/workflow/hooks_workflow_demo.txt 2>&1
set -u
export CLAUDE_PROJECT_DIR="$PWD"
H=.claude/hooks
PRE="uv run --quiet python $H/check_test_plan.py"

run() {  # run <title> <hook command> <json>
  echo "=================================================================="
  echo "### $1"
  echo "--- hook input:"; echo "$3"
  echo "--- hook output:"
  echo "$3" | eval "$2"
  echo "--- exit code: $?"
  echo
}

echo "# 1. Pre-hook check_test_plan.py"
run "/analyze-case TC-99: case is missing from the plan (must block, propose to write it)" "$PRE" \
'{"session_id":"demo-1","hook_event_name":"UserPromptSubmit","prompt":"/analyze-case TC-99"}'
run "/automate-case TC-17: incomplete case (must block)" "$PRE" \
'{"session_id":"demo-2","hook_event_name":"UserPromptSubmit","prompt":"/automate-case TC-17"}'
run "/automate-case TC-16: complete case but no READY review (must block)" "$PRE" \
'{"session_id":"demo-3","hook_event_name":"UserPromptSubmit","prompt":"/automate-case TC-16"}'
run "PreToolUse fallback: agent runs qa_cases.py validate TC-17 (inject gaps, allow)" "$PRE" \
'{"session_id":"demo-4","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"uv run python tools/qa_cases.py validate TC-17"}}'
rm -rf reports/.pre_hook

echo "# 2. Post-hook check_standards.py"
F=tests/ui/test_demo_standards.py
cat > $F <<'PY'
import time

import allure
from selenium.webdriver.common.by import By

from pages.product_page import ProductPage
from tests.ui.flows import login_as_standard_user
from utils.config import BACKPACK


@allure.title("Перевірка кнопки")
def test_add_button(driver):
    inventory = login_as_standard_user(driver)
    inventory.open_product(BACKPACK)
    details = ProductPage(driver)
    details.wait_until_opened()
    time.sleep(2)
    assert driver.find_element(By.ID, "add-to-cart").is_displayed()


@allure.feature("Product catalogue")
@allure.story("Product details")
@allure.title("Remove button")
@allure.severity(allure.severity_level.NORMAL)
def test_remove_button(driver):
    """TC-08: Add to cart button toggles on the product details page."""
    inventory = login_as_standard_user(driver)
    inventory.open_product(BACKPACK)
    details = ProductPage(driver)
    details.wait_until_opened()
    details.add_to_cart()
    assert details.is_remove_button_shown()
PY
echo "--- file written by the 'agent' ($F):"; cat -n $F
run "Agent wrote a test that breaks S2-S7 (must block with a list)" "python3 $H/check_standards.py" \
"{\"session_id\":\"demo\",\"hook_event_name\":\"PostToolUse\",\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$PWD/$F\"},\"tool_response\":{\"success\":true}}"
cat > $F <<'PY'
import allure

from tests.ui.flows import open_product_details
from utils.config import BACKPACK


@allure.feature("Product catalogue")
@allure.story("Product details")
@allure.title("Add to cart button turns into Remove on the details page")
@allure.severity(allure.severity_level.NORMAL)
def test_add_button_turns_into_remove(driver):
    """TC-08: Add to cart button toggles on the product details page."""
    _, details = open_product_details(driver, BACKPACK)
    assert details.is_add_button_shown()
    details.add_to_cart()
    assert details.is_remove_button_shown()
PY
echo "--- fixed file:"; cat -n $F
run "Same file after the fix (must pass)" "python3 $H/check_standards.py" \
"{\"session_id\":\"demo\",\"hook_event_name\":\"PostToolUse\",\"tool_name\":\"Edit\",\"tool_input\":{\"file_path\":\"$PWD/$F\"},\"tool_response\":{\"success\":true}}"
rm -f $F
