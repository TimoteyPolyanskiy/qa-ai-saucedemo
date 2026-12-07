#!/usr/bin/env bash
# One headless Claude Code call (Sonnet) inside the repo for the get -> analyze -> automate demo.
# Saves prompt, raw stream (incl. hook events) and a readable transcript to docs/demo/workflow/.
# Usage (repo root): bash docs/demo/workflow/run_claude.sh <name> "<prompt>"
set -u
name="$1"; prompt="$2"
out="docs/demo/workflow/${name}"
printf '%s\n' "$prompt" > "${out}_prompt.txt"
claude -p "$prompt" --model sonnet --permission-mode acceptEdits \
  --output-format stream-json --verbose --include-hook-events \
  --allowedTools "Bash(uv run python tools/qa_cases.py:*)" "Bash(uv run python tools/build_test_plan.py:*)" \
    "Bash(uv run pytest:*)" "Bash(uv run ruff:*)" "Bash(git diff:*)" "Bash(git status:*)" "Bash(ls:*)" \
    "mcp__allure-ci" "mcp__playwright" "Skill" "Agent" "Task" \
  < /dev/null > "${out}_stream.jsonl" 2> "${out}_stderr.txt"
echo "claude exit code: $?" >> "${out}_stderr.txt"
python3 docs/demo/workflow/sanitize.py "${out}_stream.jsonl"
python3 docs/demo/transcript.py "${out}_stream.jsonl" > "${out}.md"
