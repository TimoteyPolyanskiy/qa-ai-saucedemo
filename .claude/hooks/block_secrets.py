#!/usr/bin/env python3
"""PreToolUse guardrail (Write | Edit | MultiEdit | Bash) and pre-commit secret check.

Agent mode : reads the hook JSON from stdin. Exit 2 + message on stderr blocks the tool call.
CLI mode   : `block_secrets.py --files f1 f2 ...` (used by pre-commit) scans file contents.
Stdlib only, so it runs without the project venv.
"""
import json
import re
import sys
from pathlib import Path

# Public demo values that are allowed on purpose (published by saucedemo / ReqRes).
ALLOWED_VALUES = {"secret_sauce", "reqres-free-v1", "wrong_password", "wrong_pass"}
# References to environment variables are not secrets: "${JENKINS_TOKEN}", "${JENKINS_TOKEN:-}".
ENV_REFERENCE = re.compile(r"\$\{[A-Z_][A-Z0-9_]*(:-[^}]*)?\}")

SECRET_PATTERNS = [
    ("hard-coded credential",
     re.compile(r"""(?i)\b\w*(api[_-]?key|secret|token|passw(or)?d|pwd|auth[_-]?key)\w*["']?\s*[:=]\s*["']([^"'\s]{6,})["']""")),
    ("OpenAI/Anthropic-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{12,}")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("private key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("bearer token", re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{20,}")),
]

DANGEROUS_COMMANDS = [
    ("recursive delete of / or home",
     re.compile(r"\brm\s+(-\S*\s+)*-\S*[rR]\S*\s+(-\S+\s+)*(/\*?|~/?|\$HOME/?|--no-preserve-root)(\s|;|&|\||$)")),
    ("force push", re.compile(r"\bgit\s+push\b[^;&|\n]*(--force\b|--force-with-lease|\s-f\b|\s\+\S)")),
    ("pipe from network to shell", re.compile(r"\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(ba|z|da|fi)?sh\b")),
    ("disk wipe", re.compile(r"\b(mkfs(\.\w+)?\s|dd\s+[^\n]*of=/dev/(sd|nvme|hd))")),
]

# Files whose content is scanned for secrets (tests, page objects, configs, CI).
SCANNED_SUFFIXES = {".py", ".feature", ".ini", ".toml", ".cfg", ".yml", ".yaml", ".json", ".sh"}
SKIPPED_PARTS = (".claude/hooks/", "docs/demo/")  # hook sources and saved demo logs contain the patterns


def find_secrets(text):
    problems = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for name, pattern in SECRET_PATTERNS:
            match = pattern.search(line)
            if not match:
                continue
            value = match.group(match.lastindex) if name == "hard-coded credential" else match.group(0)
            if value in ALLOWED_VALUES or ENV_REFERENCE.fullmatch(value):
                continue
            problems.append(f"line {lineno}: {name}: {line.strip()[:100]}")
    return problems


def should_scan(path):
    p = str(path).replace("\\", "/")
    if Path(p).name == ".env.example":
        return True
    if any(part in p for part in SKIPPED_PARTS):
        return False
    return Path(p).suffix in SCANNED_SUFFIXES


def block(message):
    print(f"BLOCKED by block_secrets.py: {message}", file=sys.stderr)
    sys.exit(2)


def check_hook_input(data):
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input", {}) or {}
    if tool == "Bash":
        command = tool_input.get("command", "")
        for name, pattern in DANGEROUS_COMMANDS:
            if pattern.search(command):
                block(f"dangerous shell command ({name}): `{command[:120]}`. "
                      "Run a safer, scoped command or ask the user.")
        problems = find_secrets(command)
        if problems:
            block("command contains a possible secret: " + "; ".join(problems))
        return
    path = tool_input.get("file_path", "")
    if not should_scan(path):
        return
    if tool == "Write":
        text = tool_input.get("content", "")
    elif tool == "Edit":
        text = tool_input.get("new_string", "")
    elif tool == "MultiEdit":
        text = "\n".join(e.get("new_string", "") for e in tool_input.get("edits", []))
    else:
        return
    problems = find_secrets(text)
    if problems:
        block(f"possible secret in {path}:\n  " + "\n  ".join(problems)
              + "\nRead keys from environment variables (os.getenv) and put real values in .env "
                "(git-ignored); see .env.example and .claude/rules/api-requests.md.")


def check_files(paths):
    failed = False
    for path in paths:
        if not should_scan(path) or not Path(path).is_file():
            continue
        problems = find_secrets(Path(path).read_text(encoding="utf-8", errors="ignore"))
        for problem in problems:
            print(f"{path}: {problem}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--files":
        sys.exit(check_files(sys.argv[2:]))
    raw = sys.stdin.read()
    if not raw.strip():
        return
    check_hook_input(json.loads(raw))


if __name__ == "__main__":
    main()
