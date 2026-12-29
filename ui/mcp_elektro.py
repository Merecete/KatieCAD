# -*- coding: utf-8 -*-
"""
katiecad/ui/mcp_elektro.py - MCP tools for projects, symbols and electrical diagrams.

Mixin of `McpSchnittstelle` (mcp_schnittstelle.py). All methods run in the main thread of the
program. They do what the dialogs of the program do, only without asking.
"""

import os

from katiecad.model.blocks import block_laden, symbol_ordner, blockdateien, unterordner
from katiecad.model.core import (BlockReferenz, Verbindungspunkt, Klemme, Kabel, Querverweis,
                                 Verbindung, Leitung, E_LINES, E_CLAMPS, E_CABLE)
from katiecad.model.project import Projekt, ProjektFehler
from katiecad.reports import seiten as SEI
from katiecad.reports.netz import Netz, knoten_text
from katiecad.electrical.logic import leitungen_automatisch

_NUM = {"type": "number"}
_STR = {"type": "string"}


def _schema(eig, pflicht=()):
    return {"type": "object", "properties": eig, "required": list(pflicht)}


TOOLS_ELEKTRO = [
    # ---- project ----
    {"name": "project_info",
     "description": "The open project: name, folder, sheets (index, number, name, location, kind, "
                    "description, active) and the project data (customer, order number, ...). "
                    "Without a project only a hint is returned.",
     "inputSchema": _schema({})},
    {"name": "project_create",
     "description": "Creates a new project with one empty sheet 'Blatt 1' in the folder "
                    "<ordner>/<name> and opens it. Fails if there are unsaved changes.",
     "inputSchema": _schema({"name": _STR, "ordner": _STR}, ["name", "ordner"])},
    {"name": "project_open",
     "description": "Opens a project file (.kproj). Fails if there are unsaved changes.",
     "inputSchema": _schema({"pfad": _STR}, ["pfad"])},
    {"name": "project_set_data",
     "description": "Sets project data for the title blocks, e.g. {\"anlage\": ..., \"kunde\": ..., "
                    "\"auftrag\": ..., \"zeichnungsnr\": ..., \"firma\": ..., \"gezeichnet\": ...}. "
                    "Existing keys not mentioned stay. See project_info for the keys in use.",
     "inputSchema": _schema({"daten": {"type": "object"}}, ["daten"])},
    {"name": "sheet_add",
     "description": "Adds a new empty sheet at the end of the project and makes it the active "
                    "one. einbauort = installation location (e.g. 'Cabinet UV1'), art = kind.",
     "inputSchema": _schema({"name": _STR, "einbauort": _STR, "art": _STR,
                             "beschreibung": _STR}, ["name"])},
    {"name": "sheet_update",
     "description": "Renames a sheet or changes its location / kind / description "
                    "(default: the active sheet).",
     "inputSchema": _schema({"index": {"type": "integer"}, "name": _STR, "einbauort": _STR,
                             "art": _STR, "beschreibung": _STR})},
    {"name": "sheet_switch",
     "description": "Makes sheet <index> (0 = first) the active one. Draw only on the active sheet.",
     "inputSchema": _schema({"index": {"type": "integer"}}, ["index"])},
    # ---- symbols ----
    {"name": "symbol_search",
     "description": "Searches the symbol library (and optionally the project blocks) by words in "
                    "the file or folder name, e.g. 'contact', 'motor', 'coil', 'fuse'. Without "
                    "query all folders and the number of symbols are listed.",
     "inputSchema": _schema({"query": _STR, "limit": {"type": "integer"}})},
    {"name": "symbol_info",
     "description": "What a symbol offers: attribute tags with default values (IND = device "
                    "designation, MAN, TYP, PER = function/name), the role (haupt / hilfs), the "
                    "pins with local coordinates (mm, relative to the insertion point) and the "
                    "variants.",
     "inputSchema": _schema({"datei": _STR}, ["datei"])},
    {"name": "insert_symbol",
     "description": "Inserts a symbol at x, y (the insertion point; see symbol_info for the pin "
                    "positions relative to it). attribute: {TAG: value} e.g. {\"IND\": \"-K1\", "
                    "\"TYP\": \"3RT2015\"}. winkel in degrees (counterclockwise), variante = index. "
                    "Returns id and the pins with their world coordinates. Wires between pins "
                    "that lie exactly in line appear automatically.",
     "inputSchema": _schema({"datei": _STR, "x": _NUM, "y": _NUM, "winkel": _NUM,
                             "skalierung": _NUM, "variante": {"type": "integer"},
                             "rolle": {"type": "string", "enum": ["haupt", "hilfs"]},
                             "attribute": {"type": "object"}}, ["datei", "x", "y"])},
    {"name": "set_attributes",
     "description": "Changes attribute values of a placed symbol, e.g. {\"IND\": \"-Q1\"} "
                    "(known tags only, see symbol_info).",
     "inputSchema": _schema({"id": {"type": "integer"}, "attribute": {"type": "object"}},
                            ["id", "attribute"])},
    {"name": "get_pins",
     "description": "Pins of a placed symbol with label and world coordinates, and its "
                    "attribute values.",
     "inputSchema": _schema({"id": {"type": "integer"}}, ["id"])},
    # ---- electrical elements ----
    {"name": "add_terminal",
     "description": "Places a terminal at x, y with two connections: top at (x, y+1) and "
                    "bottom at (x, y-1). IND = terminal strip, NUM = number, TYP, PER, MAN "
                    "optional. darstellung: kreis | kasten.",
     "inputSchema": _schema({"x": _NUM, "y": _NUM, "IND": _STR, "NUM": _STR, "TYP": _STR,
                             "PER": _STR, "MAN": _STR, "darstellung": _STR}, ["x", "y"])},
    {"name": "add_crossref",
     "description": "Places a cross reference arrow (continues a wire on another sheet; the "
                    "same text on both sheets belongs together). art: abgehend | ankommend, "
                    "richtung: 0 east, 90 north, 180 west, 270 south. extern=true for "
                    "feed-ins without a counterpart.",
     "inputSchema": _schema({"x": _NUM, "y": _NUM, "text": _STR, "art": _STR,
                             "richtung": {"type": "integer"}, "extern": {"type": "boolean"}},
                            ["x", "y", "text"])},
    {"name": "add_junction",
     "description": "Places a wire junction (corner, T-piece or crossing). arme = directions of "
                    "the arms (0, 90, 180, 270), at least two. punkt=true: with dot "
                    "(connected).",
     "inputSchema": _schema({"x": _NUM, "y": _NUM,
                             "arme": {"type": "array", "items": {"type": "integer"}},
                             "punkt": {"type": "boolean"}}, ["x", "y", "arme"])},
    {"name": "add_cable",
     "description": "Places a cable: a horizontal line from x, y to x+laenge with CAB = cable "
                    "name (e.g. W1). Vertical wires crossing it become cores.",
     "inputSchema": _schema({"x": _NUM, "y": _NUM, "laenge": _NUM, "CAB": _STR, "TYP": _STR,
                             "MAN": _STR}, ["x", "y", "laenge"])},
    {"name": "add_wire",
     "description": "Draws a wire by hand between two points (normally not needed: wires "
                    "between aligned connection points appear on their own).",
     "inputSchema": _schema({"x1": _NUM, "y1": _NUM, "x2": _NUM, "y2": _NUM},
                            ["x1", "y1", "x2", "y2"])},
    # ---- checking ----
    {"name": "project_check",
     "description": "Runs the project check (duplicate devices, auxiliary parts without a "
                    "main device, duplicate terminals, cross references without counterpart, "
                    "open terminal connections ...). Returns findings with level, text, sheet "
                    "and position.",
     "inputSchema": _schema({})},
    {"name": "unconnected_pins",
     "description": "All pins and terminal sides without a wire (sheet, device, pin, position). "
                    "Pins that are meant to stay open are listed too.",
     "inputSchema": _schema({})},
    {"name": "project_lists",
     "description": "A list of the whole project as rows: geraete, klemmen, kabel, verbindungen "
                    "(from-to connection list across all sheets), stueckliste, querverweise, "
                    "potenziale, stecker, etiketten, sps. Without a project: the current sheet.",
     "inputSchema": _schema({"typ": _STR, "limit": {"type": "integer"}}, ["typ"])},
]


def _lies_felder(ref):
    return {ad.tag: ref.attribute.get(ad.tag, ad.wert) for ad in ref.attribut_definitionen()}


class ElektroWerkzeuge:
    # ------------------------------------------------------------ project
    def _projekt(self, noetig=True):
        p = self.app.projekt
        if p is None and noetig:
            raise RuntimeError("No project is open. Use project_create or project_open first.")
        return p

    def _ohne_ungespeichertes(self):
        app = self.app
        if getattr(app, "_dirty", False):
            raise RuntimeError("There are unsaved changes in the program. Ask the user to save "
                               "them (or use save) before opening another project.")

    def _blatt_info(self, p):
        return [{"index": i, "nummer": p.nummer(i), "name": b.name, "einbauort": b.einbauort,
                 "art": b.art, "beschreibung": b.beschreibung, "bericht": bool(b.bericht),
                 "aktiv": i == p.aktiv} for i, b in enumerate(p.blaetter)]

    def _t_project_info(self, a):
        p = self._projekt(noetig=False)
        if p is None:
            return {"projekt": None, "hinweis": "No project open (single drawing)."}
        return {"projekt": p.name, "ordner": p.ordner, "blaetter": self._blatt_info(p),
                "daten": p.daten}

    def _t_project_create(self, a):
        app = self.app
        self._ohne_ungespeichertes()
        name, basis = str(a["name"]).strip(), os.path.expanduser(str(a["ordner"]))
        if not os.path.isdir(basis):
            raise ValueError(f"folder does not exist: {basis}")
        neuer_tab = app._tabs_da() and not app._tab_unberuehrt()
        try:
            p = Projekt.erstellen(name, basis)
            b = p.blatt_hinzufuegen("Blatt 1")
            p.dateien_angleichen()
            app._json_atomar_schreiben(
                p.blatt_pfad(b), app._leere_zeichnung_daten(einstellungen_uebernehmen=False))
            p.speichern()
        except ProjektFehler as e:
            raise ValueError(f"project could not be created: {e}")
        if neuer_tab:
            app.tab_neu()
        app.projekt = p
        app._einpolig_sync()
        app._undo_pro_blatt = {}
        app._blatt_laden(0)
        p.speichern()
        app._letzten_projektordner_merken(p)
        return {"projekt": p.name, "ordner": p.ordner, "blaetter": self._blatt_info(p)}

    def _t_project_open(self, a):
        app = self.app
        self._ohne_ungespeichertes()
        pfad = os.path.expanduser(str(a["pfad"]))
        if not os.path.isfile(pfad):
            raise ValueError(f"file not found: {pfad}")
        neuer_tab = app._tabs_da() and not app._tab_unberuehrt()
        app.projekt_aus_datei_oeffnen(pfad, neuer_tab=neuer_tab)
        if app.projekt is None:
            raise RuntimeError("the project could not be opened")
        return {"projekt": app.projekt.name, "blaetter": self._blatt_info(app.projekt)}

    def _t_project_set_data(self, a):
        app = self.app
        p = self._projekt()
        d = a.get("daten")
        if not isinstance(d, dict) or not d:
            raise ValueError("daten: an object is required")
        neu = dict(p.daten)
        neu.update({str(k): v for k, v in d.items()})
        p.daten = neu
        p.speichern()
        app._titelfelder_aktualisieren()
        app.redraw()
        app._mark_dirty()
        return {"daten": p.daten}

    def _t_sheet_add(self, a):
        app = self.app
        p = self._projekt()
        name = str(a["name"]).strip()
        if not name:
            raise ValueError("name is empty")
        if not app._blatt_sichern():
            raise RuntimeError("the current sheet could not be saved")
        daten = app._leere_zeichnung_daten(einstellungen_uebernehmen=True)
        b = p.blatt_hinzufuegen(name)
        b.einbauort = str(a.get("einbauort", "") or "")
        b.art = str(a.get("art", "") or "")
        b.beschreibung = str(a.get("beschreibung", "") or "")
        try:
            app._json_atomar_schreiben(p.blatt_pfad(b), daten)
            p.speichern()
        except OSError as e:
            p.blaetter.remove(b)
            raise RuntimeError(str(e))
        app._stacks_merken(p.blatt_pfad(p.aktiv))
        app._blatt_laden(p.blaetter.index(b))
        p.speichern()
        app._dateien_angleichen()
        return {"blaetter": self._blatt_info(p)}

    def _t_sheet_update(self, a):
        app = self.app
        p = self._projekt()
        i = int(a["index"]) if a.get("index") is not None else p.aktiv
        if not (0 <= i < len(p.blaetter)):
            raise ValueError("unknown sheet index")
        b = p.blaetter[i]
        if "name" in a:
            if not str(a["name"]).strip():
                raise ValueError("name is empty")
            b.name = str(a["name"]).strip()
        if not b.bericht:
            for k in ("einbauort", "art", "beschreibung"):
                if k in a:
                    setattr(b, k, str(a[k] or ""))
        p.speichern()
        app._dateien_angleichen()
        app._titelfelder_aktualisieren()
        app.seitenleiste.aktualisieren()
        app.redraw()
        return {"blaetter": self._blatt_info(p)}

    def _t_sheet_switch(self, a):
        p = self._projekt()
        if not self.app.blatt_wechseln(int(a["index"])):
            raise RuntimeError("could not switch to that sheet")
        return {"aktiv": p.aktiv, "name": p.blaetter[p.aktiv].name}

    # ------------------------------------------------------------ symbols
    def _symbol_pfad(self, datei):
        """'<folder>/<file>' relative to the symbol library (or an absolute path)."""
        d = str(datei)
        if os.path.isabs(d) and os.path.isfile(d):
            return d
        pf = os.path.normpath(os.path.join(symbol_ordner(), d))
        if not pf.startswith(os.path.normpath(symbol_ordner()) + os.sep):
            raise ValueError("file is outside the symbol library")
        if os.path.isfile(pf):
            return pf
        p = self.app.projekt
        if p is not None:
            pf = os.path.normpath(os.path.join(p.bloecke_ordner, d))
            if os.path.isfile(pf):
                return pf
        raise ValueError(f"symbol not found: {d} (use symbol_search)")

    def _alle_symbole(self):
        wurzel = symbol_ordner()
        out = []
        for ordner in self._unterordner_rek(wurzel):
            for n, voll in blockdateien(ordner):
                out.append(os.path.relpath(voll, wurzel).replace(os.sep, "/"))
        p = self.app.projekt
        if p is not None and os.path.isdir(p.bloecke_ordner):
            for n, voll in blockdateien(p.bloecke_ordner):
                out.append(n)
        return out

    def _unterordner_rek(self, pfad):
        yield pfad
        for u in unterordner(pfad):
            yield from self._unterordner_rek(os.path.join(pfad, u))

    def _t_symbol_search(self, a):
        alle = self._alle_symbole()
        q = [w for w in str(a.get("query", "")).lower().split() if w]
        if not q:
            ordner = {}
            for s in alle:
                o = s.rsplit("/", 1)[0] if "/" in s else "(project blocks)"
                ordner[o] = ordner.get(o, 0) + 1
            return {"ordner": ordner, "gesamt": len(alle)}
        treffer = [s for s in alle if all(w in s.lower() for w in q)]
        lim = max(1, min(200, int(a.get("limit", 50))))
        return {"gesamt": len(treffer), "symbole": treffer[:lim]}

    def _definition(self, datei):
        pf = self._symbol_pfad(datei)
        return block_laden(pf, self.app._dict_zu_element)

    def _pins(self, ref):
        out = []
        for k in ref.aufgeloest():
            if isinstance(k, Verbindungspunkt):
                out.append({"pin": (k.wert or "").strip(), "tag": k.tag,
                            "x": round(k.x, 3), "y": round(k.y, 3),
                            "richtungen": k.richtungen})
        return out

    def _t_symbol_info(self, a):
        d = self._definition(a["datei"])
        ref = BlockReferenz(0.0, 0.0, d.name, d.elemente, varianten=d.varianten)
        m = ref.geraet_maske()
        return {"name": d.name, "attribute": _lies_felder(ref),
                "rolle": m.rolle if m is not None else None,
                "pins": self._pins(ref),
                "varianten": [n for n, _e in getattr(d, "varianten", [])],
                "bbox": [round(float(v), 2) for v in ref.bbox()]}

    def _t_insert_symbol(self, a):
        app = self.app
        self._pruefen_2d()
        if app._ist_layout():
            raise RuntimeError("Symbols go into the model, not into a layout.")
        d = self._definition(a["datei"])
        app.block_bibliothek.setze(d, persistieren=False)
        blk_layer = app._block_layer(d.elemente)
        app._block_layer_sicherstellen(blk_layer, d)
        ref = BlockReferenz(float(a["x"]), float(a["y"]), d.name, d.elemente,
                            varianten=d.varianten, layer=blk_layer,
                            winkel=float(a.get("winkel", 0) or 0),
                            skalierung=float(a.get("skalierung", 1) or 1),
                            farbe=app.zeichenfarbe, linientyp=app.linientyp.get(),
                            eig_farbe=app.eigene_farbe.get(), staerke=app._staerke_neu())
        if a.get("variante") is not None:
            if not ref.varianten:
                raise ValueError("this symbol has no variants")
            ref.setze_variante(int(a["variante"]))
        self._attribute_setzen(ref, a.get("attribute"))
        m = ref.geraet_maske()
        if a.get("rolle") and m is not None:
            m.rolle = a["rolle"]
        app._snapshot()
        app._ziel_liste().append(ref)
        app._einrasten([ref])
        app.auswahl = [ref]
        app.redraw()
        return {"id": self._id(ref), "name": d.name, "attribute": _lies_felder(ref),
                "pins": self._pins(ref)}

    @staticmethod
    def _attribute_setzen(ref, werte):
        if not werte:
            return
        if not isinstance(werte, dict):
            raise ValueError("attribute: an object {TAG: value} is required")
        bekannt = {ad.tag for ad in ref.attribut_definitionen()}
        fremd = [k for k in werte if k not in bekannt]
        if fremd:
            raise ValueError(f"unknown attribute tag(s) {fremd}; known: {sorted(bekannt)}")
        ref.setze_attribute(werte)

    def _block(self, i):
        el = self._suche([i])[0]
        if not isinstance(el, BlockReferenz):
            raise ValueError("this element is not a symbol (block)")
        return el

    def _t_set_attributes(self, a):
        app = self.app
        self._pruefen_2d()
        ref = self._block(a["id"])
        app._snapshot()
        self._attribute_setzen(ref, a["attribute"])
        app._geraete_aktualisieren()
        app.auswahl = [ref]
        app.redraw()
        return {"id": a["id"], "attribute": _lies_felder(ref)}

    def _t_get_pins(self, a):
        ref = self._block(a["id"])
        return {"attribute": _lies_felder(ref), "pins": self._pins(ref)}

    # ------------------------------------------------------------ electrical
    def _neu_setzen(self, el):
        app = self.app
        self._pruefen_2d()
        if app._ist_layout():
            raise RuntimeError("Electrical elements go into the model, not into a layout.")
        app._snapshot()
        app._ziel_liste().append(el)
        app._einrasten([el])
        app.auswahl = [el]
        app.redraw()
        return {"id": self._id(el), "typ": el.typ}

    def _t_add_terminal(self, a):
        w = {k: str(a[k]) for k in ("IND", "NUM", "TYP", "PER", "MAN") if a.get(k) is not None}
        daten = self.app._layer_daten_fuer(E_CLAMPS)
        daten["staerke"] = None
        kl = Klemme(float(a["x"]), float(a["y"]), w,
                    darstellung=a.get("darstellung") or "kreis", **daten)
        erg = self._neu_setzen(kl)
        erg["anschluss_oben"] = [round(v, 3) for v in kl.anschluss_oben()]
        erg["anschluss_unten"] = [round(v, 3) for v in kl.anschluss_unten()]
        return erg

    def _t_add_crossref(self, a):
        app = self.app
        art = a.get("art") or "abgehend"
        if art not in Querverweis.ARTEN:
            raise ValueError("art: abgehend or ankommend")
        richtung = int(a.get("richtung", 0))
        if richtung not in (0, 90, 180, 270):
            raise ValueError("richtung: 0, 90, 180 or 270")
        daten = app._layer_daten_fuer(E_LINES)
        if "Schrift" in app.layers:
            daten["farbe"] = app.layers["Schrift"].farbe
        daten["eig_farbe"] = True
        daten["staerke"] = None
        qv = Querverweis(float(a["x"]), float(a["y"]), str(a["text"]), art, richtung,
                         extern=bool(a.get("extern", False)), **daten)
        erg = self._neu_setzen(qv)
        erg["basis"] = [round(v, 3) for v in qv.basis_punkt()]
        erg["spitze"] = [round(v, 3) for v in qv.spitze_punkt()]
        return erg

    def _t_add_junction(self, a):
        arme = sorted({int(r) % 360 for r in a["arme"]})
        if len(arme) < 2 or any(r not in (0, 90, 180, 270) for r in arme):
            raise ValueError("arme: at least two of 0, 90, 180, 270")
        v = Verbindung(float(a["x"]), float(a["y"]), arme=arme,
                       punkt=bool(a.get("punkt", True)),
                       layer=self.app._elektro_layer(E_LINES))
        self.app._auf_leitung_einrasten(v.x, v.y)
        erg = self._neu_setzen(v)
        erg["anschluesse"] = [[round(ax, 3), round(ay, 3), d] for ax, ay, d in v.anschluesse()]
        return erg

    def _t_add_cable(self, a):
        w = {k: str(a[k]) for k in ("CAB", "TYP", "MAN") if a.get(k) is not None}
        daten = self.app._layer_daten_fuer(E_CABLE)
        daten["staerke"] = None
        return self._neu_setzen(Kabel(float(a["x"]), float(a["y"]), w,
                                      laenge=float(a["laenge"]), **daten))

    def _t_add_wire(self, a):
        l = Leitung(float(a["x1"]), float(a["y1"]), float(a["x2"]), float(a["y2"]),
                    layer=self.app._elektro_layer(E_LINES))
        return self._neu_setzen(l)

    # ------------------------------------------------------------ checking
    def _blaetter_fuer_auswertung(self):
        """-> (blaetter [(key, elements)], nummer(key), einbauorte {key: str}, namen {key: str})"""
        app = self.app
        p = app.projekt
        if p is None:
            el = app.elemente
            leitungen_automatisch(el)
            return [(0, el)], (lambda k: 1), {0: ""}, {0: "Blatt 1"}
        if not app._blatt_sichern():
            raise RuntimeError("the current sheet could not be saved")
        infos, indizes = app._zeichnungsblaetter_einlesen()
        if infos is None:
            raise RuntimeError("a sheet could not be read")
        blaetter = [(k, b.elemente) for k, b in enumerate(infos)]
        return (blaetter, lambda k: indizes[k] + 1,
                {k: b.einbauort for k, b in enumerate(infos)},
                {k: b.name for k, b in enumerate(infos)})

    def _t_project_check(self, a):
        app = self.app
        if app.projekt is None:
            from katiecad.electrical.pruefung import pruefe
            leitungen_automatisch(app.elemente)
            befunde = pruefe([(0, "Blatt 1", app.elemente)], {})
        else:
            if not app._blatt_sichern():
                raise RuntimeError("the current sheet could not be saved")
            befunde = app._pruefung_ausfuehren()
        return {"anzahl": len(befunde),
                "befunde": [{"stufe": b.stufe, "text": b.text, "blatt": b.blatt,
                             "blattname": b.blatt_name, "x": round(b.x, 1), "y": round(b.y, 1)}
                            for b in befunde[:300]]}

    def _t_unconnected_pins(self, a):
        blaetter, nummer, eo, namen = self._blaetter_fuer_auswertung()
        netz = Netz.aufbauen(blaetter)
        out = []
        for n in netz.knoten:
            if n.art in ("pin", "klemme") and not n.kanten:
                out.append({"blatt": nummer(n.blatt), "blattname": namen.get(n.blatt, ""),
                            "name": knoten_text(n), "x": round(n.x, 2), "y": round(n.y, 2)})
        return {"anzahl": len(out), "offen": out[:500]}

    def _t_project_lists(self, a):
        typ = str(a["typ"])
        if typ not in SEI.LISTEN:
            raise ValueError(f"unknown list '{typ}', known: {list(SEI.LISTEN)}")
        app = self.app
        blaetter, nummer, eo, _namen = self._blaetter_fuer_auswertung()
        p = app.projekt
        from katiecad.model import titleblock as TB
        programm = os.path.dirname(TB.program_folder())
        tab = SEI.tabellen_fuer_export(
            blaetter, nummer, SEI.spalten_ordner(programm, p.ordner if p else None),
            bool(p.doku.get("klemmen_geraete", True)) if p else True, eo,
            p.daten.get("bauteile", []) if p else [], p.daten if p else {})
        spalten, zeilen = tab[typ]
        lim = max(1, min(500, int(a.get("limit", 200))))
        keys = [s.key for s in spalten]
        return {"spalten": [{"key": s.key, "titel": s.titel} for s in spalten],
                "gesamt": len(zeilen),
                "zeilen": [{k: z.get(k, "") for k in keys} for z in zeilen[:lim]]}
