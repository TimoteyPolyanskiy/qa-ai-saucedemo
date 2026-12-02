#!/usr/bin/env bash
# Stop hook: before the agent may finish, run the tests it changed or added (vs HEAD).
#   - changed/new tests/ui|api/**/test_*.py  -> uv run pytest <files>
#   - changed/new tests/bdd/*.feature or steps -> uv run behave --dry-run (syntax + undefined steps), then behave
# Exit 2 + stderr blocks stopping and tells Claude what failed. After 3 blocks in one session it lets the
# agent stop (with a warning) so a broken environment cannot cause an endless loop.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" || exit 0

input="$(cat)"
session="$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("session_id","manual"))' 2>/dev/null || echo manual)"

changed="$( { git diff --name-only HEAD 2>/dev/null || git ls-files; git ls-files --others --exclude-standard; } | sort -u)"
tests="$(printf '%s\n' "$changed" | grep -E '^tests/(ui|api)/(.*/)?test_[^/]*\.py$' | while read -r f; do [ -f "$f" ] && echo "$f"; done)"
bdd="$(printf '%s\n' "$changed" | grep -E '^tests/bdd/.*\.(feature|py)$' | while read -r f; do [ -f "$f" ] && echo "$f"; done)"

if [ -z "$tests" ] && [ -z "$bdd" ]; then
  echo "run_affected_tests: no changed tests - nothing to verify."
  exit 0
fi

log="$(mktemp)"
status=0
if [ -n "$tests" ]; then
  echo "run_affected_tests: pytest $(echo $tests)" | tee -a "$log"
  # shellcheck disable=SC2086
  uv run --quiet pytest -q -p no:cacheprovider $tests >>"$log" 2>&1 || status=1
fi
if [ -n "$bdd" ]; then
  echo "run_affected_tests: behave --dry-run tests/bdd" | tee -a "$log"
  uv run --quiet behave --dry-run --format progress --outfile /dev/null --no-summary tests/bdd >>"$log" 2>&1 || status=1
  if [ "$status" -eq 0 ]; then
    uv run --quiet behave --format progress --outfile /dev/stdout tests/bdd >>"$log" 2>&1 || status=1
  fi
fi

if [ "$status" -eq 0 ]; then
  tail -n 3 "$log"
  echo "run_affected_tests: PASS - the agent may finish."
  rm -f "$log"; exit 0
fi

counter="reports/.stop_blocks_${session}"
mkdir -p reports
blocks=$(( $(cat "$counter" 2>/dev/null || echo 0) + 1 ))
echo "$blocks" >"$counter"
if [ "$blocks" -gt 3 ]; then
  echo "run_affected_tests: tests still FAIL after 3 attempts - stopping allowed, report the failure to the user." >&2
  tail -n 30 "$log" >&2; rm -f "$log"; exit 0
fi
{
  echo "run_affected_tests: changed tests FAIL - fix them before finishing (attempt $blocks/3)."
  echo "----- last lines of the run -----"
  tail -n 40 "$log"
} >&2
rm -f "$log"
exit 2
