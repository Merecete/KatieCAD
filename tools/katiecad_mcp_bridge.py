#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/katiecad_mcp_bridge.py - stdio bridge to the MCP interface of the running KatieCAD.

For programs that can only start local MCP programs (e.g. Claude Desktop). Port and token are
read from the KatieCAD configuration, so no arguments are needed. KatieCAD must be running with
Settings > MCP interface switched on.

Claude Desktop (claude_desktop_config.json):
    {"mcpServers": {"katiecad": {"command": "python3",
                                 "args": ["/path/to/KatieCAD/tools/katiecad_mcp_bridge.py"]}}}
"""
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from katiecad.common import config as CFG          # noqa: E402


def main():
    d = CFG.lade_konfiguration()
    token = os.environ.get("KATIECAD_MCP_TOKEN") or d.get("mcp_token")
    port = os.environ.get("KATIECAD_MCP_PORT") or d.get("mcp_port") or 47731
    url = f"http://127.0.0.1:{port}/mcp"
    for zeile in sys.stdin:
        zeile = zeile.strip()
        if not zeile:
            continue
        try:
            req = urllib.request.Request(
                url, data=zeile.encode("utf-8"), method="POST",
                headers={"Content-Type": "application/json",
                         "Authorization": "Bearer " + str(token)})
            with urllib.request.urlopen(req, timeout=60) as r:
                antwort = r.read().decode("utf-8") if r.status == 200 else ""
        except (urllib.error.URLError, OSError) as e:
            try:
                rid = json.loads(zeile).get("id")
            except ValueError:
                rid = None
            if rid is None:
                continue
            antwort = json.dumps({"jsonrpc": "2.0", "id": rid, "error": {
                "code": -32000, "message": f"KatieCAD is not reachable ({e}). Is the program "
                                           f"running with the MCP interface switched on?"}})
        if antwort:
            sys.stdout.write(antwort + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
