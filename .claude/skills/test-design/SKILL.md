---
name: test-design
description: Turn a text requirement (form field, business rule, API parameter) into a structured set of test cases using equivalence partitioning, boundary value analysis and a decision table. Use when the user gives a requirement and asks for test cases, a checklist, test design, coverage analysis, or before /gen-test writes parametrized tests.
---
# Skill: Test Design (EP + BVA + Decision Table)

## When to activate
- The input is a requirement, user story, acceptance criterion, form spec or API parameter description.
- The user asks for "test cases", "checklist", "test design", "what should we test", or `/gen-test` needs
  data for `@pytest.mark.parametrize`.
- Do NOT activate for analysing a failing run (that is `failure-triage`).

## Inputs
1. Requirement text (required). 2. Target: UI page / API endpoint / BDD feature (optional).
3. Known constraints from the real system (inspect saucedemo via Playwright MCP or existing Page Objects —
   never invent fields or messages; if a message text is unknown, mark it "to verify").

## Steps
1. **Extract inputs and conditions:** list every input variable and every rule (required, range, format,
   role/state). Write them as `V1..Vn`, `R1..Rn`.
2. **Equivalence partitioning:** for each variable list valid and invalid classes (`EC-xx`), one
   representative value per class.
3. **Boundary values:** for each ordered/limited variable give min-1, min, min+1, max-1, max, max+1
   (for length: 0, 1, max). If a variable has no boundary (e.g. free text without limits), say so.
4. **Decision table:** for rules that combine conditions (e.g. which field is empty → which error),
   build a table conditions × rules with the expected action per column; collapse impossible columns.
5. **Merge into test cases:** remove duplicates, keep at least one case per class, boundary and table column.
   Mark priority: High = happy path + each distinct error, Medium = boundaries, Low = rest.
6. **Automation hint:** group cases that share steps into one parametrized test and propose the
   `parametrize` table (argnames, values, ids) and target file (`tests/ui|api|bdd`).

## Output template
```
### Inputs and rules
| ID | Variable / rule | Notes |

### Equivalence classes
| EC | Variable | Class | Valid? | Representative |

### Boundary values
| Variable | Value | Expected |

### Decision table
| Condition / Rule | R1 | R2 | ... |
| ...             | Y  | N  |     |
| **Action**      | .. | .. |     |

### Test cases
| TC-ID | Title | Technique (EC/BVA/DT) | Test data | Expected result | Priority |

### Automation proposal
file: tests/<layer>/test_<area>.py
@pytest.mark.parametrize(("...", "..."), [...], ids=[...])
```
