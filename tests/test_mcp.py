"""MCP server (standard library only): protocol, token, Origin / Host protection, errors."""
import json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from katiecad.common.mcp_protokoll import McpServer, neues_token
from katiecad.ui import mcp_schnittstelle as M

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1

def echo(name, args):
    if name == "boom":
        raise ValueError("kaputt")
    return [{"type": "text", "text": json.dumps(args)}]

tok = neues_token()
check(len(tok) >= 30 and tok != neues_token(), "Token ist lang und zufaellig")
tools = [{"name": "echo", "description": "x", "inputSchema": {"type": "object"}},
         {"name": "boom", "description": "x", "inputSchema": {"type": "object"}}]
srv = McpServer("t", "1", tools, echo, tok)
port = srv.start()
check(port and port != 0, "Port vergeben")
url = f"http://127.0.0.1:{port}/mcp"

def post(body, token=tok, headers=None, roh=False):
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    h.update(headers or {})
    data = body if roh else json.dumps(body).encode()
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method="POST"))
        t = r.read()
        return r.status, (json.loads(t) if t else None)
    except urllib.error.HTTPError as e:
        return e.code, None

s, a = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
check(s == 200 and a["result"]["protocolVersion"] == "2025-06-18" and a["result"]["serverInfo"]["name"] == "t", "initialize")
s, a = post({"jsonrpc": "2.0", "id": 2, "method": "initialize", "params": {"protocolVersion": "1999"}})
check(a["result"]["protocolVersion"] == "2025-03-26", "unbekannte Version -> Standard")
s, a = post({"jsonrpc": "2.0", "method": "notifications/initialized"})
check(s == 202 and a is None, "Notification: 202 ohne Antwort")
s, a = post({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
check([t["name"] for t in a["result"]["tools"]] == ["echo", "boom"], "tools/list")
s, a = post({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "echo", "arguments": {"a": 1}}})
check(a["result"]["isError"] is False and json.loads(a["result"]["content"][0]["text"]) == {"a": 1}, "tools/call")
s, a = post({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "boom"}})
check(a["result"]["isError"] is True and "kaputt" in a["result"]["content"][0]["text"], "Werkzeugfehler -> isError")
s, a = post({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "gibtsnicht"}})
check("error" in a or a["result"]["isError"], "unbekanntes Werkzeug")
s, a = post({"jsonrpc": "2.0", "id": 7, "method": "nix"})
check(a["error"]["code"] == -32601, "unbekannte Methode")
s, a = post([{"jsonrpc": "2.0", "id": 8, "method": "ping"}, {"jsonrpc": "2.0", "method": "x"}])
check(s == 200 and len(a) == 1 and a[0]["id"] == 8, "Batch")
check(post(b"{kaputt", roh=True)[0] == 400, "kaputtes JSON -> 400")
check(post({"jsonrpc": "2.0", "id": 1, "method": "ping"}, token=None)[0] == 403, "ohne Token -> 403")
check(post({"jsonrpc": "2.0", "id": 1, "method": "ping"}, token="falsch")[0] == 403, "falsches Token -> 403")
check(post({"jsonrpc": "2.0", "id": 1, "method": "ping"}, headers={"Origin": "https://boese.example"})[0] == 403, "fremder Origin -> 403")
check(post({"jsonrpc": "2.0", "id": 1, "method": "ping"}, headers={"Host": "boese.example"})[0] == 403, "fremder Host -> 403")
check(post({"jsonrpc": "2.0", "id": 1, "method": "ping"}, headers={"Origin": "http://localhost:3000"})[0] == 200, "Origin localhost ok")
try:
    urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": "Bearer " + tok}))
    check(False, "GET muss abgelehnt werden")
except urllib.error.HTTPError as e:
    check(e.code == 405, "GET -> 405")
srv.stop()
try:
    urllib.request.urlopen(urllib.request.Request(url, data=b"{}", method="POST"), timeout=2)
    check(False, "nach stop() darf nichts antworten")
except (urllib.error.URLError, OSError):
    check(True, "gestoppt")

# tool list of KatieCAD: names unique, each has a callable handler
namen = [t["name"] for t in M.TOOLS]
check(len(namen) == len(set(namen)), "Werkzeugnamen eindeutig")
check(all(hasattr(M.McpSchnittstelle, "_t_" + n) for n in namen), "jedes Werkzeug hat einen Handler")
check(all(t["inputSchema"]["type"] == "object" for t in M.TOOLS), "Schemas sind Objekte")
print(f"OK ({ok} Pruefungen)")
