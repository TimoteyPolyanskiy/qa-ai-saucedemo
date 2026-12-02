"""Start the MCP server from .mcp.json over stdio, list tools, navigate to saucedemo and snapshot."""
import json, os, re, subprocess, sys, time
cfg = json.load(open(".mcp.json"))["mcpServers"]["playwright"]
args = [re.sub(r"\$\{(\w+):-([^}]*)\}", lambda m: os.environ.get(m.group(1), m.group(2)), a) for a in cfg["args"]]
cmd = [cfg["command"], *args]
print("$", " ".join(cmd))
p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
def call(i, method, params=None):
    msg = {"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}}
    p.stdin.write(json.dumps(msg) + "\n"); p.stdin.flush()
    while True:
        line = p.stdout.readline()
        if not line: print("EOF", p.stderr.read()); sys.exit(1)
        r = json.loads(line)
        if r.get("id") == i: return r
init = call(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "probe", "version": "1"}})
print("server:", init["result"]["serverInfo"])
p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n"); p.stdin.flush()
tools = call(2, "tools/list")["result"]["tools"]
print("tools:", len(tools), [t["name"] for t in tools][:12])
r = call(3, "tools/call", {"name": "browser_navigate", "arguments": {"url": "https://www.saucedemo.com/"}})
text = "\n".join(c.get("text", "") for c in r["result"]["content"])
print("navigate result (first 40 lines):"); print("\n".join(text.splitlines()[:40]))
call(4, "tools/call", {"name": "browser_close", "arguments": {}})
p.terminate()
