# -*- coding: utf-8 -*-
"""
katiecad/ui/etagenleiste.py - the storey choice as a bar docked left or right of the drawing
area (BSD-3-Clause).

Same choice as View > Storey... ("All" and every storey of the drawing), but it stays open and
works with one click. In the model it shows one storey / all storeys; in a layout it sets the
storey of the active viewport. The list follows the drawing (new storeys appear by themselves).

Opened with the button "Dock" in the window View > Storey... (the ✕ closes it). Dragging the
header moves the bar to the other side (as does the ⇄ button); its inner edge changes the width.
Side and width are kept in the configuration ("etagenleiste_seite", "etagenleiste_breite"). Both bars (block
browser and storey) can be docked on the same side. The methods of CadApp are in
EtagenleisteMixin.
"""

import tkinter as tk
from tkinter import ttk

from katiecad.common.config import lade_konfiguration, speichere_konfiguration
from katiecad.common.i18n import tr
from katiecad.model.core import FARBEN, Viewport

BREITE_STANDARD = 200
BREITE_MIN = 120
BREITE_MAX = 400
SEITEN = ("links", "rechts")


class Etagenleiste(ttk.Frame):
    def __init__(self, parent, app, breite=None):
        super().__init__(parent, padding=(6, 6))
        self.app = app
        self.seite = "rechts"
        self.breite = max(BREITE_MIN, min(BREITE_MAX, int(breite or BREITE_STANDARD)))
        self.configure(width=self.breite)
        self.pack_propagate(False)
        self._stand = None
        self.var = tk.StringVar(value="gesamt")
        # drag handle between bar and drawing area (a sibling in the main window)
        self.griff = tk.Frame(parent, width=5, cursor="sb_h_double_arrow", bg=FARBEN["bg_mittel"])
        self.griff.bind("<Enter>", lambda e: self.griff.config(bg=FARBEN["cyan"]))
        self.griff.bind("<Leave>", lambda e: self.griff.config(bg=FARBEN["bg_mittel"]))
        self.griff.bind("<B1-Motion>", self._ziehen)
        self.griff.bind("<ButtonRelease-1>", lambda e: self.app._etagenleiste_merken())
        kopf = ttk.Frame(self, cursor="fleur")
        kopf.pack(fill=tk.X)
        titel = ttk.Label(kopf, text=tr("menu.ansicht.etage"), style="Title.TLabel", cursor="fleur")
        titel.pack(side=tk.LEFT, fill=tk.X, expand=True)
        for w in (kopf, titel):              # drag the header to the other side of the window
            w.bind("<B1-Motion>", self._kopf_ziehen)
        ttk.Button(kopf, text="✕", width=3,
                   command=lambda: self.app.etagenleiste_setzen("")).pack(side=tk.RIGHT)
        ttk.Button(kopf, text="⇄", width=3,
                   command=self.app.etagenleiste_seite_wechseln).pack(side=tk.RIGHT, padx=(0, 4))
        self.dach_var = tk.BooleanVar(value=False)        # hide the roof surfaces (walls stay cut)
        ttk.Checkbutton(self, text=tr("txt.etage.dach_aus"), variable=self.dach_var,
                        command=lambda: self.app.dach_ausblenden_setzen(self.dach_var.get())
                        ).pack(side=tk.BOTTOM, anchor=tk.W, pady=(6, 0))
        self.liste = ttk.Frame(self)
        self.liste.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

    # ---------------------------------------------------- content
    def aktualisieren(self, etagen, aktuell, hinweis="", dach_aus=False):
        """Builds the radio buttons anew when the storeys or the choice changed."""
        self.dach_var.set(bool(dach_aus))
        stand = (tuple(etagen), aktuell, hinweis)
        if stand == self._stand:
            return
        self._stand = stand
        for w in list(self.liste.winfo_children()):
            w.destroy()
        self.var.set("gesamt" if aktuell is None else str(aktuell))
        wahl = [("gesamt", tr("menu.ansicht.etage_gesamt"))]
        wahl += [(str(n), tr("menu.ansicht.etage_n", n=n)) for n in etagen]
        for wert, text in wahl:
            ttk.Radiobutton(self.liste, text=text, value=wert, variable=self.var,
                            command=lambda w=wert: self.app.etagenleiste_waehlen(w)
                            ).pack(anchor=tk.W, pady=3)
        if hinweis:
            ttk.Label(self.liste, text=hinweis, style="Hint.TLabel", justify=tk.LEFT,
                      wraplength=max(60, self.breite - 20)).pack(anchor=tk.W, pady=(8, 0))
        elif not etagen:
            ttk.Label(self.liste, text=tr("dlg.etage_ansicht.leer"), style="Hint.TLabel",
                      justify=tk.LEFT, wraplength=max(60, self.breite - 20)).pack(
                anchor=tk.W, pady=(8, 0))

    # ---------------------------------------------------- docking
    def andocken(self, seite, vor):
        """Shows the bar on `seite` next to the drawing area, packed before `vor`."""
        self.seite = seite
        self.pack_forget()
        self.griff.pack_forget()
        s = tk.LEFT if seite == "links" else tk.RIGHT
        self.pack(side=s, fill=tk.Y, before=vor)
        self.griff.pack(side=s, fill=tk.Y, before=vor)

    def abdocken(self):
        self.pack_forget()
        self.griff.pack_forget()

    def _kopf_ziehen(self, ev):
        top = self.winfo_toplevel()
        x = ev.x_root - top.winfo_rootx()
        seite = "links" if x < top.winfo_width() / 2 else "rechts"
        if seite != self.seite:
            self.app.etagenleiste_setzen(seite)

    def _ziehen(self, ev):
        if self.seite == "links":
            neu = ev.x_root - self.winfo_rootx()
        else:
            neu = self.winfo_rootx() + self.winfo_width() - ev.x_root
        neu = max(BREITE_MIN, min(BREITE_MAX, int(neu)))
        if neu != self.breite:
            self.breite = neu
            self.configure(width=neu)
            self._stand = None
            self.app._etagenleiste_aktualisieren()


class EtagenleisteMixin:
    """Methods of CadApp for the docked storey bar."""

    _etagenleiste = None

    _etagenleiste_seite = ""            # "", "links" or "rechts"

    def etagenleiste_setzen(self, seite):
        """Docks the storey bar left / right of the drawing area, "" closes it."""
        seite = seite if seite in SEITEN else ""
        el = self._etagenleiste
        if not seite:
            if el is not None:
                el.abdocken()
        else:
            if el is None:
                cfg = self._blockleiste_konfig()
                el = self._etagenleiste = Etagenleiste(self.root, self, cfg.get("etagenleiste_breite"))
            tabs = getattr(self, "_tab_leiste", None)
            el.andocken(seite, tabs if tabs is not None else self._zeichenflaeche())
            self._etagenleiste_aktualisieren()
        self._etagenleiste_seite = seite
        self._etagenleiste_merken()

    def etagenleiste_seite_wechseln(self):
        el = self._etagenleiste
        if el is not None:
            self.etagenleiste_setzen("links" if el.seite == "rechts" else "rechts")

    def _etagenleiste_offen(self):
        return self._etagenleiste is not None and self._etagenleiste.winfo_ismapped()

    def _etagenleiste_andocken(self):
        """Button "Dock" in the storey window: the bar on the side it had last (default right)."""
        seite = self._blockleiste_konfig().get("etagenleiste_seite") or "rechts"
        self.etagenleiste_setzen(seite)

    def _etagenleiste_wiederherstellen(self):
        """At start: the bar as it was when the program was closed."""
        seite = self._blockleiste_konfig().get("etagenleiste_seite") or ""
        if seite in SEITEN:
            self.etagenleiste_setzen(seite)

    def _etagenleiste_ziel(self):
        """(storeys, current choice, hint) for the bar: the model, or the active viewport."""
        if self._ist_layout():
            vp = self._aktiver_viewport
            if vp is None:
                vps = [e for e in self.auswahl if isinstance(e, Viewport)]
                vp = vps[0] if len(vps) == 1 else None
            if vp is None:
                return self._etagen_im_modell(), None, tr("msg.vp.etage_waehlen")
            etagen = self._etagen_im_modell()
            n = getattr(vp, "etage", None)
            if n is not None and n not in etagen:
                etagen = sorted(etagen + [n])
            return etagen, n, ""
        etagen = self._etagen_vorhanden()
        n = self._etage_filter
        if n is not None and n not in etagen:
            etagen = sorted(etagen + [n])
        return etagen, n, ""

    def _etagenleiste_aktualisieren(self):
        el = self._etagenleiste
        if el is None or not el.winfo_ismapped():
            return
        try:
            etagen, n, hinweis = self._etagenleiste_ziel()
            el.aktualisieren(etagen, n, hinweis, self._dach_ausblenden)
        except Exception as ex:
            print(f"[KatieCAD] Etagenleiste: {ex}")

    def etagenleiste_waehlen(self, wert):
        """A radio button of the bar was clicked: "gesamt" or a storey number."""
        n = None if wert == "gesamt" else int(wert)
        if self._ist_layout():
            vp = self._aktiver_viewport
            if vp is None:
                vps = [e for e in self.auswahl if isinstance(e, Viewport)]
                vp = vps[0] if len(vps) == 1 else None
            if vp is None:
                self.status.set(tr("msg.vp.etage_waehlen"))
                self._etagenleiste_aktualisieren()
                return
            self._vp_etage_setzen(vp, n)
        else:
            self.etage_ansicht_setzen(n)
        self._etagenleiste_aktualisieren()

    def _etagenleiste_merken(self):
        try:
            cfg = lade_konfiguration()
            cfg["etagenleiste_seite"] = self._etagenleiste_seite
            if self._etagenleiste is not None:
                cfg["etagenleiste_breite"] = int(self._etagenleiste.breite)
            speichere_konfiguration(cfg)
        except Exception as ex:
            print(f"[KatieCAD] Konfiguration: {ex}")
