---
name: get-case
description: Get one test case (or the list of all cases) from the Doc-file test plan docs/test_plan.docx through the SHA-256 cache in .qa/. Use when the user asks for a test case by ID (TC-NN), asks what is in the test plan, or as step 1 of the get -> analyze -> automate workflow (/get-case).
argument-hint: "[TC-NN]   (empty = list all cases)"
allowed-tools: Read, Bash(uv run python tools/qa_cases.py:*)
---
# Skill: get-case (step 1 of get -> analyze -> automate)

Requested case: **$ARGUMENTS** (empty = list all cases).

## When to activate
- `/get-case [TC-NN]`, "show test case TC-NN", "what cases are in the test plan", "which cases are not automated".
- Before `analyze-case` or `automate-case` when the case text is not in the context yet.
- Do NOT activate to change the plan (edit `tools/build_test_plan.py` for that) or to review a case.

## Inputs
1. Case ID `TC-NN` (optional; without it, list all cases).

## Steps
1. Run exactly: `uv run python tools/qa_cases.py get <TC-NN>` (or without an ID for the list).
   Never parse the .docx yourself and never read `.qa/cases.json` instead of running the tool: the tool is
   what decides between cache and re-extraction.
2. The tool computes SHA-256 of `docs/test_plan.docx` and compares it with `.qa/test_plan.sha256`:
   - unchanged → cases come from `.qa/cases.json` → it prints `source: cache`;
   - changed → it re-extracts **all** cases from the .docx, rewrites the cache and prints
     `source: test plan (re-extracted)` plus `changes: added [...], changed [...], removed [...]`.
3. Report the `source:` line and (if present) the `changes:` line verbatim — they are the proof of the cache.
4. Show the case: ID, title, priority, preconditions, test data, automation status, step table.
5. If the case is not found (exit code 2): say so, list the known IDs and propose adding the case to the plan
   (`tools/build_test_plan.py` → `uv run python tools/build_test_plan.py`). Do not invent the case content.
6. Do not edit any file.

## Output template
```
### get-case <TC-NN>
Source: <cache | test plan (re-extracted)>   (plan sha256 <first 12 chars>)
Changes since the last extraction: <added/changed/removed or "n/a (cache hit)">

<the case: title, priority, preconditions, test data, automation, step table>

Next step: /analyze-case <TC-NN>   (or: already automated in <test path>)
```
