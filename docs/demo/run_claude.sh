#!/usr/bin/env bash
# Runs one headless Claude Code call inside the repo (Sonnet) and saves prompt, raw stream and readable transcript.
# Usage: bash docs/demo/run_claude.sh <name> "<prompt>"
set -u
name="$1"; prompt="$2"
out="docs/demo/claude_${name}"
printf '%s\n' "$prompt" > "${out}_prompt.txt"
claude -p "$prompt" --model sonnet --permission-mode acceptEdits \
  --output-format stream-json --verbose --include-hook-events \
  --allowedTools "Bash(uv run pytest:*)" "Bash(uv run ruff:*)" "Bash(uv run behave:*)" "Bash(git diff:*)" "Bash(git status:*)" "Bash(ls:*)" "mcp__playwright" "Agent" "Task" \
  < /dev/null > "${out}_stream.jsonl" 2> "${out}_stderr.txt"
echo "claude exit code: $?" >> "${out}_stderr.txt"
python3 docs/demo/sanitize.py "${out}_stream.jsonl"
python3 docs/demo/transcript.py "${out}_stream.jsonl" > "${out}.md"
