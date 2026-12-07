"""Redact personal, non-project items (user plugins, claude.ai connectors) from the init line of a stream log.

Only the `init` and `commands_changed` system messages are changed; every tool call, hook event and result stays byte-for-byte.
"""
import json
import sys
from pathlib import Path

PROJECT_SKILLS = {p.name for p in Path(".claude/skills").iterdir()}
PROJECT_AGENTS = {p.stem for p in Path(".claude/agents").glob("*.md")}
PROJECT_COMMANDS = {p.stem for p in Path(".claude/commands").glob("*.md")}

path = Path(sys.argv[1])
lines = path.read_text(encoding="utf-8").splitlines()
for i, line in enumerate(lines):
    msg = json.loads(line)
    if msg.get("type") == "system" and msg.get("subtype") == "init":
        msg["mcp_servers"] = [s for s in msg.get("mcp_servers", []) if s.get("source") == "project"]
        msg["skills"] = [s for s in msg.get("skills", []) if s in PROJECT_SKILLS]
        msg["agents"] = [a for a in msg.get("agents", []) if a in PROJECT_AGENTS]
        msg["slash_commands"] = [c for c in msg.get("slash_commands", []) if c in PROJECT_COMMANDS | PROJECT_SKILLS]
        msg["tools"] = [t for t in msg.get("tools", []) if not t.startswith("mcp__") or t.startswith(("mcp__playwright", "mcp__allure-ci"))]
        for key in ("plugins", "commands"):
            msg.pop(key, None)
        msg["_redacted"] = "user-level plugins, skills and claude.ai connectors removed; project items kept"
        lines[i] = json.dumps(msg, ensure_ascii=False)
    elif msg.get("type") == "system" and msg.get("subtype") == "commands_changed":
        keep = PROJECT_SKILLS | PROJECT_COMMANDS
        msg["commands"] = [c for c in msg.get("commands", []) if c.get("name") in keep]
        msg["_redacted"] = "user-level commands and skills removed; project items kept"
        lines[i] = json.dumps(msg, ensure_ascii=False)
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
