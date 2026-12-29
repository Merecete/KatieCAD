# -*- coding: utf-8 -*-
"""
katiecad/common/mcp_protokoll.py - Minimal MCP server (Model Context Protocol) with the Python
standard library only: JSON-RPC 2.0 over HTTP ("Streamable HTTP", answers as plain JSON).

The server only listens on 127.0.0.1, requires a secret token (Authorization: Bearer ...)
and rejects requests with a foreign Origin / Host header (protection against web pages in the
browser that try to reach the local port).

`ausfuehren(name, argumente)` is called in the server thread. The caller decides in which thread
the real work happens (KatieCAD: it hands the call over to the main thread of the program).
"""

import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROTOKOLL_VERSION = "2025-03-26"
UNTERSTUETZT = ("2025-06-18", "2025-03-26", "2024-11-05")
MAX_BODY = 4 * 1024 * 1024
ERLAUBTE_HOSTS = ("127.0.0.1", "localhost", "[::1]")


def neues_token():
    return secrets.token_urlsafe(24)


class McpServer:
    """tools: list of {"name", "description", "inputSchema"}; ausfuehren(name, args) returns a
    list of MCP content blocks ({"type": "text", "text": ...} / {"type": "image", ...}) or
    raises an exception (is reported as a tool error)."""

    def __init__(self, name, version, tools, ausfuehren, token, port=0, hinweis=""):
        self.name, self.version = name, version
        self.tools = list(tools)
        self.ausfuehren = ausfuehren
        self.token = token
        self.hinweis = hinweis
        self._httpd = None
        self._thread = None
        self._port_wunsch = port

    # -- lifecycle ---------------------------------------------------------
    def start(self):
        server = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_a):          # no console noise
                pass

            def _senden(self, code, daten=None, typ="application/json"):
                body = b"" if daten is None else (
                    daten if isinstance(daten, bytes) else json.dumps(daten).encode("utf-8"))
                self.send_response(code)
                if body:
                    self.send_header("Content-Type", typ)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if body:
                    self.wfile.write(body)

            def _erlaubt(self):
                host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
                if host not in ERLAUBTE_HOSTS:
                    return False
                origin = self.headers.get("Origin")
                if origin:
                    o = origin.split("://", 1)[-1].rsplit(":", 1)[0]
                    if o not in ERLAUBTE_HOSTS:
                        return False
                auth = self.headers.get("Authorization") or ""
                return secrets.compare_digest(auth, "Bearer " + server.token)

            def do_GET(self):
                self._senden(405)                # no server-initiated stream

            def do_DELETE(self):
                self._senden(405)

            def do_POST(self):
                if not self._erlaubt():
                    self._senden(403, {"error": "forbidden"})
                    return
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    n = -1
                if n <= 0 or n > MAX_BODY:
                    self._senden(413 if n > MAX_BODY else 400, {"error": "bad request"})
                    return
                try:
                    anfrage = json.loads(self.rfile.read(n).decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    self._senden(400, {"jsonrpc": "2.0", "id": None,
                                       "error": {"code": -32700, "message": "parse error"}})
                    return
                if isinstance(anfrage, list):    # batch
                    antworten = [a for a in (server.verarbeite(x) for x in anfrage) if a]
                    if antworten:
                        self._senden(200, antworten)
                    else:
                        self._senden(202)
                    return
                antwort = server.verarbeite(anfrage)
                if antwort is None:
                    self._senden(202)            # notification: no answer
                else:
                    self._senden(200, antwort)

        self._httpd = ThreadingHTTPServer(("127.0.0.1", self._port_wunsch), Handler)
        self._httpd.daemon_threads = True
        self._thread = threading.Thread(target=self._httpd.serve_forever, name="katiecad-mcp",
                                        daemon=True)
        self._thread.start()
        return self.port

    @property
    def port(self):
        return self._httpd.server_address[1] if self._httpd else None

    def stop(self):
        h, self._httpd = self._httpd, None
        if h is not None:
            h.shutdown()
            h.server_close()

    # -- JSON-RPC ----------------------------------------------------------
    def verarbeite(self, a):
        if not isinstance(a, dict) or a.get("jsonrpc") != "2.0" or "method" not in a:
            return None if not isinstance(a, dict) or "id" not in a else self._fehler(
                a.get("id"), -32600, "invalid request")
        methode, rid = a["method"], a.get("id")
        params = a.get("params") if isinstance(a.get("params"), dict) else {}
        if "id" not in a:                        # notification (e.g. notifications/initialized)
            return None
        try:
            if methode == "initialize":
                wunsch = params.get("protocolVersion")
                version = wunsch if wunsch in UNTERSTUETZT else PROTOKOLL_VERSION
                erg = {"protocolVersion": version,
                       "capabilities": {"tools": {"listChanged": False}},
                       "serverInfo": {"name": self.name, "version": self.version},
                       "instructions": self.hinweis}
            elif methode == "ping":
                erg = {}
            elif methode == "tools/list":
                erg = {"tools": self.tools}
            elif methode == "tools/call":
                erg = self._aufruf(params)
            else:
                return self._fehler(rid, -32601, "method not found: " + str(methode))
        except Exception as e:                   # never crash the server thread
            return self._fehler(rid, -32603, f"{type(e).__name__}: {e}")
        return {"jsonrpc": "2.0", "id": rid, "result": erg}

    def _aufruf(self, params):
        name = params.get("name")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if name not in {t["name"] for t in self.tools}:
            raise ValueError("unknown tool: " + str(name))
        try:
            inhalt = self.ausfuehren(name, args)
            return {"content": inhalt, "isError": False}
        except Exception as e:                   # tool errors go to the model, not to the transport
            return {"content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}],
                    "isError": True}

    @staticmethod
    def _fehler(rid, code, text):
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": text}}
