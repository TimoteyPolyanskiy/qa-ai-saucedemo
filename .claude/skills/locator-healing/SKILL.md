---
name: locator-healing
description: Find brittle Selenium locators (absolute/indexed XPath, generated CSS classes, text-only matches) in pages/ and replace them with stable ones (id, data-test CSS, relative XPath) verified against the live DOM. Use when a UI test fails with NoSuchElementException/TimeoutException on a locator, when /review-qa flags unstable locators, or when the user asks to stabilise locators.
---
# Skill: Locator Healing

## When to activate
- Failure-triage classified a failure as "test defect: stale/brittle locator".
- `/review-qa` reported locators like `/html/body/...`, `(//div)[3]`, `.inventory_item:nth-child(2)`,
  `.css-xyz123`, or `//*[text()='...']` without an anchor.
- The user asks to "fix/heal/stabilise locators" for a page.

## Inputs
1. The page object file(s) in `pages/` or the failing locator + test node id.
2. Live DOM of the page: inspect with the Playwright MCP server (`browser_navigate`, `browser_snapshot`)
   or, if MCP is unavailable, a short Selenium run printing `element.get_attribute("outerHTML")`.

## Steps
1. List every locator constant in the file with its strategy.
2. Score each: **stable** = `By.ID`, `[data-test='...']`, `[name='...']`; **acceptable** = relative XPath
   anchored on `data-test` (e.g. product card by name); **brittle** = absolute path, positional index,
   generated/style classes, deep descendant chains, text-only match on non-unique text.
3. For each brittle locator, find the target element in the live DOM and choose the replacement by priority:
   id → data-test → name/aria-label → relative XPath anchored on a stable ancestor.
4. Verify uniqueness: the new locator must match exactly 1 element (or the intended list) on the live page.
5. Edit only the constant in `pages/` (tests stay untouched), keep `@allure.step` methods as they are.
6. Run the affected tests: `uv run pytest <tests using that page> -q`; both lint and Stop hooks must pass.

## Output template
```
| Page / constant | Old locator | Problem | New locator | Matches on live page |
|---|---|---|---|---|

Changed files: pages/<file>.py
Verification: uv run pytest <files> -q  ->  N passed
```
