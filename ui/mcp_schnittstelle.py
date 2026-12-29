# -*- coding: utf-8 -*-
"""
katiecad/ui/mcp_schnittstelle.py - MCP interface of the running program (live).

An assistant (e.g. Claude) can read and change the open drawing through the Model Context
Protocol. Every change happens in the main thread of the program, can be undone with Ctrl+Z
and is visible at once (the changed elements are selected). The server only listens on
127.0.0.1 and needs a secret token; it is off until the user switches it on in the settings.
"""

import base64
import json
import os
import queue
import tempfile
import threading
import weakref

from katiecad.common import config as CFG
from katiecad.common.mcp_protokoll import McpServer, neues_token
from katiecad.ui.mcp_elektro import ElektroWerkzeuge, TOOLS_ELEKTRO
from katiecad.manifest import VERSION

KONFIG_SCHALTER = "mcp_aktiv"
KONFIG_TOKEN = "mcp_token"
KONFIG_PORT = "mcp_port"
STANDARD_PORT = 47731
MAX_ELEMENTE_AUSGABE = 500
WARTEZEIT_S = 30

HINWEIS = (
    "KatieCAD is a 2D CAD program (electrical diagrams, building plans, 3D). Coordinates are in "
    "millimetres, the Y axis points up. All changes are made in the open drawing, can be undone "
    "with katiecad_undo and are visible for the user at once. Element types: linie, kreis, "
    "rechteck, text, polylinie, bogen. Use katiecad_status first, then list_elements. "
    "Electrical diagrams: project_info, symbol_search / symbol_info / insert_symbol (wires between "
    "aligned pins appear automatically), add_terminal, add_crossref, then project_check, "
    "unconnected_pins and project_lists to verify your work.")

_FELDER = (
    "linie: x1,y1,x2,y2 | kreis: cx,cy,r | rechteck: x1,y1,x2,y2 (opposite corners) | "
    "text: x,y,inhalt,hoehe(3.5),winkel(0),einfuegepunkt(unten_links) | "
    "polylinie: punkte=[[x,y],...],geschlossen(false) | bogen: cx,cy,r,start,ende (degrees, ccw). "
    "Every element also takes layer (existing layer name, default current), farbe (#rrggbb) "
    "and eig_farbe (true = own colour instead of the layer colour).")


def _schema(eigenschaften, pflicht=()):
    return {"type": "object", "properties": eigenschaften, "required": list(pflicht)}


_IDS = {"type": "array", "items": {"type": "integer"}, "description": "element ids"}

TOOLS = [
    {"name": "katiecad_status",
     "description": "State of the open drawing: file, unit, current layer, number of elements "
                    "and selected elements, view (2D model / layout / 3D).",
     "inputSchema": _schema({})},
    {"name": "list_layers",
     "description": "All layers with colour, line weight and visibility.",
     "inputSchema": _schema({})},
    {"name": "list_elements",
     "description": "Elements of the current drawing (id, type, layer, bounding box). "
                    "At most 500 per call, use offset for more.",
     "inputSchema": _schema({"layer": {"type": "string"}, "typ": {"type": "string"},
                             "offset": {"type": "integer"}, "limit": {"type": "integer"}})},
    {"name": "get_element",
     "description": "All properties of one element.",
     "inputSchema": _schema({"id": {"type": "integer"}}, ["id"])},
    {"name": "add_elements",
     "description": "Draws new elements (undoable as ONE step). " + _FELDER,
     "inputSchema": _schema({"elements": {
         "type": "array", "items": {"type": "object", "properties": {"typ": {"type": "string"}},
                                    "required": ["typ"]}}}, ["elements"])},
    {"name": "update_element",
     "description": "Changes properties of one element (same field names as get_element).",
     "inputSchema": _schema({"id": {"type": "integer"},
                             "aenderungen": {"type": "object"}}, ["id", "aenderungen"])},
    {"name": "move_elements",
     "description": "Moves elements by dx, dy millimetres.",
     "inputSchema": _schema({"ids": _IDS, "dx": {"type": "number"}, "dy": {"type": "number"}},
                            ["ids", "dx", "dy"])},
    {"name": "delete_elements",
     "description": "Deletes elements.",
     "inputSchema": _schema({"ids": _IDS}, ["ids"])},
    {"name": "select_elements",
     "description": "Selects elements in the program (empty list: clears the selection).",
     "inputSchema": _schema({"ids": _IDS}, ["ids"])},
    {"name": "add_layer",
     "description": "Creates a layer (or changes colour and line weight of an existing one).",
     "inputSchema": _schema({"name": {"type": "string"}, "farbe": {"type": "string"},
                             "staerke": {"type": "number"}}, ["name"])},
    {"name": "zoom_all",
     "description": "Shows the whole drawing.",
     "inputSchema": _schema({})},
    {"name": "katiecad_undo", "description": "Undoes the last step.", "inputSchema": _schema({})},
    {"name": "katiecad_redo", "description": "Redoes the last undone step.",
     "inputSchema": _schema({})},
    {"name": "screenshot",
     "description": "Picture of the program window, to check the result visually.",
     "inputSchema": _schema({})},
    {"name": "save",
     "description": "Saves the drawing or project. Only works if it already has a file name.",
     "inputSchema": _schema({})},
]


def _text(obj):
    return [{"type": "text", "text": obj if isinstance(obj, str)
             else json.dumps(obj, ensure_ascii=False, default=str)}]


TOOLS = TOOLS + TOOLS_ELEKTRO


class McpSchnittstelle(ElektroWerkzeuge):
    """Connects the app with the protocol server. All app access runs in the main thread."""

    def __init__(self, app):
        self.app = app
        self.server = None
        self._auftraege = queue.Queue()
        self._ids = weakref.WeakKeyDictionary()
        self._naechste_id = 1
        self._poll_id = None

    # -- switch on / off ---------------------------------------------------
    @property
    def aktiv(self):
        return self.server is not None

    def konfiguration(self):
        d = CFG.lade_konfiguration()
        token = d.get(KONFIG_TOKEN) or neues_token()
        port = d.get(KONFIG_PORT) if isinstance(d.get(KONFIG_PORT), int) else STANDARD_PORT
        if d.get(KONFIG_TOKEN) != token:
            d[KONFIG_TOKEN] = token
            CFG.speichere_konfiguration(d)
        return token, port

    def starten(self):
        """Starts the server. Returns (port, token); raises OSError if the port is taken."""
        if self.server is not None:
            return self.server.port, self.server.token
        token, port = self.konfiguration()
        srv = McpServer("katiecad", VERSION, TOOLS, self._von_thread, token, port, HINWEIS)
        try:
            srv.start()
        except OSError:
            srv = McpServer("katiecad", VERSION, TOOLS, self._von_thread, token, 0, HINWEIS)
            srv.start()                                  # port taken: any free one
        self.server = srv
        self._poll()
        return srv.port, token

    def stoppen(self):
        srv, self.server = self.server, None
        if srv is not None:
            srv.stop()
        if self._poll_id is not None:
            try:
                self.app.root.after_cancel(self._poll_id)
            except Exception:
                pass
            self._poll_id = None

    def neues_token_erzeugen(self):
        d = CFG.lade_konfiguration()
        d[KONFIG_TOKEN] = neues_token()
        CFG.speichere_konfiguration(d)
        lief = self.aktiv
        self.stoppen()
        if lief:
            self.starten()

    # -- hand-over to the main thread -------------------------------------
    def _von_thread(self, name, args):
        """Called in the server thread: waits for the main thread to do the work."""
        if threading.current_thread() is threading.main_thread():
            return self._ausfuehren(name, args)
        ergebnis = {}
        ereignis = threading.Event()
        self._auftraege.put((name, args, ergebnis, ereignis))
        if not ereignis.wait(WARTEZEIT_S):
            ergebnis["abgebrochen"] = True               # the main thread skips it later
            raise TimeoutError("KatieCAD is busy (a dialog may be open)")
        if "fehler" in ergebnis:
            raise ergebnis["fehler"]
        return ergebnis["wert"]

    def _poll(self):
        """Main thread: works off the waiting requests (every 40 ms)."""
        try:
            while True:
                name, args, erg, ev = self._auftraege.get_nowait()
                if erg.get("abgebrochen"):
                    continue
                try:
                    erg["wert"] = self._ausfuehren(name, args)
                except Exception as e:
                    erg["fehler"] = e
                ev.set()
        except queue.Empty:
            pass
        if self.server is not None:
            self._poll_id = self.app.root.after(40, self._poll)

    # -- tools (main thread) ----------------------------------------------
    def _id(self, el):
        i = self._ids.get(el)
        if i is None:
            i = self._ids[el] = self._naechste_id
            self._naechste_id += 1
        return i

    def _liste(self):
        return self.app._aktuelle_elemente_liste()

    def _suche(self, ids):
        liste = self._liste()
        karte = {self._id(e): e for e in liste}
        fehlt = [i for i in ids if i not in karte]
        if fehlt:
            raise ValueError(f"unknown element id(s): {fehlt}")
        return [karte[i] for i in ids]

    def _kurz(self, el):
        bb = el.bbox()
        return {"id": self._id(el), "typ": el.typ, "layer": el.layer,
                "bbox": [round(float(v), 3) for v in bb]}

    def _pruefen_2d(self):
        if self.app.ansicht3d_aktiv() and not self.app._ist_layout():
            raise RuntimeError("The 3D view is shown. Switch to the 2D model first.")

    def _ausfuehren(self, name, a):
        f = getattr(self, "_t_" + name, None)
        if f is None:
            raise ValueError("unknown tool " + name)
        erg = f(a)
        return erg if isinstance(erg, list) else _text(erg)

    def _t_katiecad_status(self, a):
        app = self.app
        ansicht = "3d" if app.ansicht3d_aktiv() and not app._ist_layout() else (
            "layout" if app._ist_layout() else "model")
        return {"programmversion": VERSION, "ansicht": ansicht,
                "datei": getattr(app, "_datei_pfad", None) or None,
                "projekt": getattr(getattr(app, "projekt", None), "name", None),
                "geaendert": bool(getattr(app, "_dirty", False)),
                "aktueller_layer": app.aktiver_layer.get(),
                "elemente": len(self._liste()), "ausgewaehlt": len(app.auswahl)}

    def _t_list_layers(self, a):
        return [{"name": n, "farbe": l.farbe, "staerke": l.staerke, "sichtbar": l.sichtbar}
                for n, l in self.app.layers.items()]

    def _t_list_elements(self, a):
        liste = self._liste()
        sel = [e for e in liste if (not a.get("layer") or e.layer == a["layer"])
               and (not a.get("typ") or e.typ == a["typ"])]
        off = max(0, int(a.get("offset", 0)))
        lim = max(1, min(MAX_ELEMENTE_AUSGABE, int(a.get("limit", 200))))
        return {"gesamt": len(sel), "offset": off, "elemente": [self._kurz(e) for e in sel[off:off + lim]]}

    def _t_get_element(self, a):
        el = self._suche([a["id"]])[0]
        d = el.to_dict()
        d["id"] = self._id(el)
        return d

    def _t_add_elements(self, a):
        app = self.app
        self._pruefen_2d()
        roh = a.get("elements")
        if not isinstance(roh, list) or not roh:
            raise ValueError("elements: a non-empty list is required")
        neue = []
        aktuell = app.aktiver_layer.get()
        for d in roh[:2000]:
            d = dict(d)
            d.setdefault("layer", aktuell)
            if d["layer"] not in app.layers:
                raise ValueError(f"unknown layer '{d['layer']}' (create it with add_layer)")
            if "farbe" not in d and not d.get("eig_farbe"):
                d["farbe"] = app.layers[d["layer"]].farbe
            try:
                el = app._dict_zu_element(d)
            except TypeError as e:
                raise ValueError(f"wrong fields for '{d.get('typ')}': {e}")
            if el is None:
                raise ValueError(f"invalid element: {str(d)[:120]}")
            neue.append(el)
        app._snapshot()
        liste = self._liste()
        liste.extend(neue)
        app.auswahl = list(neue)
        app.redraw()
        app.status.set(f"MCP: {len(neue)} +")
        return {"angelegt": [self._kurz(e) for e in neue]}

    def _t_update_element(self, a):
        app = self.app
        self._pruefen_2d()
        el = self._suche([a["id"]])[0]
        aend = a.get("aenderungen")
        if not isinstance(aend, dict) or not aend:
            raise ValueError("aenderungen: an object with the new values is required")
        d = el.to_dict()
        for k in aend:
            if k not in d or k == "typ":
                raise ValueError(f"unknown field '{k}' (see get_element)")
        d.update(aend)
        neu = app._dict_zu_element(d)
        if neu is None:
            raise ValueError("the new values are invalid")
        app._snapshot()
        liste = self._liste()
        liste[liste.index(el)] = neu
        self._ids[neu] = self._ids.pop(el, None) or self._id(neu)
        app.auswahl = [neu]
        app.redraw()
        return self._kurz(neu)

    def _t_move_elements(self, a):
        app = self.app
        self._pruefen_2d()
        els = self._suche(a["ids"])
        dx, dy = float(a["dx"]), float(a["dy"])
        app._snapshot()
        for e in els:
            e.verschieben(dx, dy)
        app.auswahl = els
        app.redraw()
        return {"verschoben": len(els)}

    def _t_delete_elements(self, a):
        app = self.app
        self._pruefen_2d()
        els = self._suche(a["ids"])
        app._snapshot()
        liste = self._liste()
        for e in els:
            liste.remove(e)
        app.auswahl = [e for e in app.auswahl if e not in els]
        app.redraw()
        return {"geloescht": len(els)}

    def _t_select_elements(self, a):
        els = self._suche(a["ids"]) if a["ids"] else []
        self.app.auswahl = els
        self.app.redraw()
        return {"ausgewaehlt": len(els)}

    def _t_add_layer(self, a):
        app = self.app
        name = str(a["name"]).strip()
        if not name:
            raise ValueError("name is empty")
        from katiecad.model.core import Layer
        vorhanden = app.layers.get(name)
        farbe = a.get("farbe") or (vorhanden.farbe if vorhanden else "#c29bff")
        if not (isinstance(farbe, str) and len(farbe) == 7 and farbe.startswith("#")):
            raise ValueError("farbe must look like #rrggbb")
        staerke = float(a.get("staerke", vorhanden.staerke if vorhanden else 0.35))
        app._snapshot()
        app.layers[name] = Layer(name, farbe, staerke, True)
        app.redraw()
        return {"layer": name}

    def _t_zoom_all(self, a):
        self.app.zoom_grenzen()
        return "ok"

    def _t_katiecad_undo(self, a):
        self.app.undo()
        self.app.redraw()
        return "ok"

    def _t_katiecad_redo(self, a):
        self.app.redo()
        self.app.redraw()
        return "ok"

    def _t_screenshot(self, a):
        from kivy.core.window import Window
        pfad = os.path.join(tempfile.gettempdir(), f"katiecad_mcp_{os.getpid()}.png")
        self.app.root.update_idletasks()
        erzeugt = Window.screenshot(name=pfad)
        if not erzeugt or not os.path.exists(erzeugt):
            raise RuntimeError("screenshot failed")
        try:
            with open(erzeugt, "rb") as f:
                daten = base64.b64encode(f.read()).decode("ascii")
        finally:
            try:
                os.remove(erzeugt)
            except OSError:
                pass
        return [{"type": "image", "data": daten, "mimeType": "image/png"}]

    def _t_save(self, a):
        app = self.app
        if app.projekt is None and not getattr(app, "_datei_pfad", None):
            raise RuntimeError("The drawing has no file name yet. The user has to save it once.")
        ok = app.speichern()
        return {"gespeichert": ok is not False}
