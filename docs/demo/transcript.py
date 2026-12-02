"""Turn a `claude -p --output-format stream-json --verbose` log into a readable markdown transcript."""
import json
import sys

lines = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8") if line.strip()]
out = []
for msg in lines:
    kind = msg.get("type")
    if kind == "system" and msg.get("subtype") == "init":
        out.append(f"**Session** model=`{msg.get('model')}` cwd=`{msg.get('cwd')}`\n")
        out.append(f"Slash commands available: {', '.join(msg.get('slash_commands', []))}\n")
        out.append(f"Agents: {', '.join(msg.get('agents', []))}; skills: {', '.join(msg.get('skills', []) or [])}\n")
    elif kind == "system" and msg.get("subtype") == "hook_response":
        text = (msg.get("stderr") or msg.get("stdout") or "").strip()
        out.append(f"**Hook** `{msg.get('hook_name')}` -> exit {msg.get('exit_code')} ({msg.get('outcome')})"
                   + (f"\n\n```\n{text[:2000]}\n```" if text else "") + "\n")
    elif kind == "system" and msg.get("subtype") in ("hook_started", "hook_progress", "thinking_tokens"):
        continue
    elif kind == "system":
        out.append(f"> system/{msg.get('subtype')}: {json.dumps({k: v for k, v in msg.items() if k not in ('type', 'session_id', 'uuid')}, ensure_ascii=False)[:600]}\n")
    elif kind == "assistant":
        for block in msg["message"].get("content", []):
            if block.get("type") == "text" and block["text"].strip():
                out.append(f"**Claude:**\n\n{block['text']}\n")
            elif block.get("type") == "tool_use":
                args = json.dumps(block["input"], ensure_ascii=False)
                out.append(f"**Tool call** `{block['name']}`: `{args[:400]}{'…' if len(args) > 400 else ''}`\n")
    elif kind == "user":
        content = msg["message"].get("content", [])
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_result":
                text = block.get("content")
                if isinstance(text, list):
                    text = "\n".join(c.get("text", "") for c in text if isinstance(c, dict))
                text = str(text)
                flag = " (error)" if block.get("is_error") else ""
                out.append(f"<details><summary>Tool result{flag}</summary>\n\n```\n{text[:3000]}\n```\n</details>\n")
    elif kind == "result":
        out.append("---\n## Final result\n")
        out.append(f"subtype={msg.get('subtype')} turns={msg.get('num_turns')} "
                   f"duration={msg.get('duration_ms', 0) / 1000:.0f}s cost_usd={msg.get('total_cost_usd')}\n")
        out.append(str(msg.get("result", "")))
print("\n".join(out))
