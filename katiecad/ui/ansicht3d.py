# -*- coding: utf-8 -*-
"""
katiecad/ui/ansicht3d.py - 3D wireframe view inside the main window (BSD-3-Clause).

The 3D view replaces the 2D canvas (same window, same undo, same layer /
colour / weight toolbar). The flat 2D drawing lies on the ground plane
(z = 0), 3D bodies are drawn as wireframe. Orbit with the middle mouse
button, pan with Ctrl + middle mouse button (or the right button), zoom
with the wheel. An optional view cube sets standard views. The 3D
manipulator (X/Y/Z arrows) moves the selection along one axis; the Z arrow
also pulls closed 2D shapes up or down into solids ("push/pull").
"""

import math
import os
import re
import time
from copy import deepcopy
import tkinter as tk
from tkinter import ttk
from katiecad.ui import meldung as messagebox

from katiecad.common.i18n import tr
from katiecad.model.core import (KANAL_STIPPLE, BlockReferenz, XrefElement, FARBEN, UI_SCHRIFT, Wand, Oeffnung, Decke, Treppe, Dach, etage_basis, Koerper3D, Gruppe3D, Skizze3D, kanal_rechteck, kanal_kette, kanal_kette_schrank, kanal_fang, kanal_fang_anfang, kanal_schluss, kanal_versatz, kanal_aus_koerper, kanal_formstueck, Bemassung3D, Text3D, Viewport,
                                 quader, zylinder, kegel, pyramide, kugel)
VERDECKT_SCHNELL_S = 0.25      # hidden-line run faster than this (seconds): full quality while navigating
VERDECKT_GROB_S = 1.5          # coarse run slower than this: wireframe while navigating (very big models)
from katiecad.model import geom3d as G
from katiecad.model import szene3d as S
from katiecad.model import schrank as SCHR
from katiecad.model import montage as MON
from katiecad.model import hutschiene as HUT
from katiecad.model import kanalfuellung as KF
import numpy as np
from katiecad.ui import gpu3d as GPU
from katiecad.ui.dialogs import _modal, _LayoutNameDialog

# basic 2D tools of the toolbar -> their 3D counterparts (drawing on the work plane / 3D dimension)
PROFIL_3D = bool(os.environ.get("KATIECAD_PROFIL"))     # timing line per frame (diagnosis)
WERKZEUG_3D = {"linie": "linie", "polylinie": "poly", "kreis": "kreis", "rechteck": "rechteck",
               "bogen": "bogen", "ellipse": "ellipse", "spline": "spline",
               "bemassung": "bem", "text": "text", "kanal": "kanal", "kanal_sk": "kanal", "kanalverb": "kanalverb",
               "wand": "wand", "tuer": "tuer", "fenster": "fenster", "durchbruch": "durchbruch",
               "wandverb": "wandverb", "raum": "raum", "decke": "decke", "dach": "dach", "treppe": "treppe"}
BAU_PUNKTE = ("wand", "raum", "decke", "dach")                       # building tools: corner points on the floor
BAU_OEFFNUNG = ("tuer", "fenster", "durchbruch")    # click on a wall
BAU_MODI = BAU_PUNKTE + BAU_OEFFNUNG + ("wandverb", "treppe")

BTN_MITTE, BTN_RECHTS = (("3", "2") if (__import__("sys").platform == "darwin"
                         and not tk.__name__.startswith("katiecad.ui.kt")) else ("2", "3"))

ACHSEN_FARBE = {"x": "#ff4d4d", "y": "#3ddc84", "z": "#4da6ff"}
WUERFEL_MITTE = (100, 108)        # distance from the upper right corner
WUERFEL_GROESSE = 56
PARAMETER = {                    # field keys per body type
    "quader": ("breite", "tiefe", "hoehe"),
    "zylinder": ("radius", "hoehe"),
    "kegel": ("radius", "hoehe"),
    "pyramide": ("ecken", "breite", "tiefe", "hoehe"),
    "kugel": ("radius",),
}
VORGABE = {"breite": 40.0, "tiefe": 30.0, "hoehe": 20.0, "radius": 15.0, "ecken": 4}


def koerper_bauen(art, par, x, y, z):
    """Body of type `art` at the base point (x, y, z); par = values in mm."""
    if art == "quader":
        return quader(x, y, x + par["breite"], y + par["tiefe"], z, par["hoehe"])
    if art == "zylinder":
        return zylinder(x, y, par["radius"], z, par["hoehe"])
    if art == "kegel":
        return kegel(x, y, par["radius"], z, par["hoehe"])
    if art == "pyramide":
        return pyramide(x, y, z, par["hoehe"], int(par["ecken"]), par["breite"], par["tiefe"])
    if art == "kugel":
        return kugel(x, y, z + par["radius"], par["radius"])
    if art == "schrank":
        platte = (par["pb"], par["ph"]) if par.get("platte") else None
        return SCHR.schrank_bauen(par["breite"], par["hoehe"], par["tiefe"], x, y, z,
                                  platte, par.get("sockel", 0.0), bool(par.get("tuer")),
                                  bool(par.get("seite_l")), bool(par.get("seite_r")),
                                  bool(par.get("griff_links")), bool(par.get("rueckwand", 1)))
    if art == "montageplatte":
        return MON.montageplatte_bauen(par["breite"], par["hoehe"], x + par.get("seit", 0.0),
                                       y - par.get("vorn", 0.0), z - par.get("ab", 0.0),
                                       par.get("dicke", 3.0))
    if art == "sammelschiene":
        return MON.sammelschienen_bauen(
            par["breite"], par["dicke"], par["laenge"], int(par.get("pole", 3)),
            par.get("abstand", 60.0), bool(par.get("senkrecht")), bool(par.get("flach", 1)),
            bool(par.get("traeger", 1)), x + par.get("seit", 0.0), y - par.get("vorn", 0.0),
            z - par.get("ab", 0.0),
            int(par.get("anzahl", 1)), par.get("traeger_tiefe", MON.TRAEGER_TIEFE))
    raise ValueError(art)


class _BlockDialog(tk.Toplevel):
    """Base of the block dialogs (mounting plate, busbars): two columns (block data | insertion),
    result = (par, (x, y, z)) in mm. The insertion point is a defined corner of the
    block; with 'place with click' it snaps onto a snap point and is then moved DOWN by the
    entered height ('ab'), so nobody has to know absolute 3D coordinates."""
    TITEL = ""
    TITEL_BEARBEITEN = "d3.schiene.bearbeiten"

    def __init__(self, parent, faktor, einheit, ort, werte=None):
        super().__init__(parent)
        self.result = None
        self.werte = werte                  # (par, pos) of an existing block = edit mode (no click placement)
        self.f, self.einheit = faktor, einheit
        self.title(tr(self.TITEL if not werte else self.TITEL_BEARBEITEN))
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        self.aussen = ttk.Frame(self, padding=12)
        self.aussen.pack(fill=tk.BOTH, expand=True)
        self.vars = {}
        self.ort = ort
        self.spalte(0)

    def spalte(self, nr):
        self.rahmen = ttk.Frame(self.aussen)
        self.rahmen.grid(row=0, column=nr, sticky=tk.N, padx=(0 if nr == 0 else 14, 0))
        self.zeile = 0

    def liste(self, text, werte, start, befehl, breit=26):
        ttk.Label(self.rahmen, text=text).grid(row=self.zeile, column=0, sticky=tk.W, pady=3)
        v = tk.StringVar(value=start)
        cb = ttk.Combobox(self.rahmen, textvariable=v, values=werte, width=breit, state="readonly",
                          height=min(len(werte), 20))        # long lists: show all common entries
        cb.grid(row=self.zeile, column=1, padx=8, pady=3)
        cb.bind("<<ComboboxSelected>>", lambda e: befehl())
        self.zeile += 1
        return v

    def feld(self, key, text, wert, einheit=True):
        ttk.Label(self.rahmen, text=text + (f" ({self.einheit})" if einheit else "")
                  ).grid(row=self.zeile, column=0, sticky=tk.W, pady=3)
        v = tk.StringVar(value="%g" % wert)
        self.vars[key] = v
        e = ttk.Entry(self.rahmen, textvariable=v, width=12)
        e.grid(row=self.zeile, column=1, sticky=tk.W, padx=8, pady=3)
        self.zeile += 1
        return e

    def haken(self, key, text, wert):
        v = tk.BooleanVar(value=wert)
        self.vars[key] = v
        ttk.Checkbutton(self.rahmen, text=text, variable=v
                        ).grid(row=self.zeile, column=0, columnspan=2, sticky=tk.W, pady=2)
        self.zeile += 1

    def hinweis(self, text):
        ttk.Label(self.rahmen, text=text, wraplength=330, justify=tk.LEFT
                  ).grid(row=self.zeile, column=0, columnspan=2, sticky=tk.W, pady=(8, 2))
        self.zeile += 1

    def ort_felder(self):
        """Absolute position (only without click; with click the insertion point is clicked and
        the position relative to it is asked afterwards, see LageDialog)."""
        self.pos_felder = [self.feld(key, tr("d3.dlg." + key), wert) for key, wert in (
            ("x", self.ort[0] / self.f), ("y", self.ort[1] / self.f),
            ("z", (self.ort[2] / self.f) if len(self.ort) > 2 else 0.0))]

    def abschluss(self):
        bt = ttk.Frame(self.aussen)
        bt.grid(row=1, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self.destroy())
        _modal(self)

    def _zahl(self, key):
        return float(self.vars[key].get().strip().replace(",", "."))

    def _setze(self, key, mm):
        self.vars[key].set("%g" % round(mm / self.f, 3))

    def _ok(self):
        try:
            par = self.parameter()
            pos = (self._zahl("x") * self.f, self._zahl("y") * self.f, self._zahl("z") * self.f)
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        self.result = (par, pos)
        self.destroy()


class MontageplatteDialog(_BlockDialog):
    """Mounting plate without cabinet: standard size or free dimensions."""
    TITEL = "d3.neu.montageplatte"
    TITEL_BEARBEITEN = "d3.platte.bearbeiten"

    def __init__(self, parent, faktor, einheit, ort, werte=None):
        super().__init__(parent, faktor, einheit, ort, werte)
        frei = tr("d3.schrank.frei")
        self._namen = [frei] + [MON.platte_name(p) for p in MON.PLATTEN]
        self.auswahl = self.liste(tr("d3.schrank.auswahl"), self._namen, self._namen[1],
                                  self._gewaehlt)
        self.feld("breite", tr("d3.dlg.breite"), 499)
        self.feld("hoehe", tr("d3.dlg.hoehe"), 1496)
        self.feld("dicke", tr("d3.platte.dicke"), 3)
        self.spalte(1)
        self.hinweis(tr("d3.einf.fest"))
        self.ort_felder()
        self.abschluss()
        if werte:
            self._vorbelegen(*werte)
        else:
            self._gewaehlt()

    def _vorbelegen(self, par, pos):
        """Edit mode: fill all fields with the values of the existing plate."""
        i = next((i for i, p in enumerate(MON.PLATTEN)
                  if abs(p[0] - par["breite"]) < 0.01 and abs(p[1] - par["hoehe"]) < 0.01), -1)
        self.auswahl.set(self._namen[i + 1])
        for k in ("breite", "hoehe", "dicke"):
            self._setze(k, par[k])
        for k, v in zip(("x", "y", "z"), pos):
            self._setze(k, v)

    def _gewaehlt(self):
        i = self._namen.index(self.auswahl.get())
        if i:
            self._setze("breite", MON.PLATTEN[i - 1][0])
            self._setze("hoehe", MON.PLATTEN[i - 1][1])

    def parameter(self):
        par = {k: self._zahl(k) * self.f for k in ("breite", "hoehe", "dicke")}
        if min(par.values()) <= 0:
            raise ValueError
        return par


class SammelschienenDialog(_BlockDialog):
    """Busbar set (flat copper): profile (also double), length, poles, pole pitch, direction,
    distance to the housing (support height) and insertion point."""
    TITEL = "d3.neu.sammelschiene"

    def __init__(self, parent, faktor, einheit, ort, werte=None):
        super().__init__(parent, faktor, einheit, ort, werte)
        frei = tr("d3.schrank.frei")
        self._profile = [(p, 1) for p in MON.PROFILE] + [(p, 2) for p in MON.PROFILE]
        self._namen = [frei] + [MON.profil_name(p, n) + " mm" for p, n in self._profile]
        self.auswahl = self.liste(tr("d3.schiene.profil"), self._namen,
                                  MON.profil_name((30, 10)) + " mm", self._gewaehlt)
        self.feld("breite", tr("d3.schiene.breite"), 30)
        self.feld("dicke", tr("d3.schiene.dicke"), 10)
        self._anz = [tr("d3.schiene.anz1"), tr("d3.schiene.anz2")]
        self.anzahl = self.liste(tr("d3.schiene.anzahl"), self._anz, self._anz[0], lambda: None, 22)
        self.feld("laenge", tr("d3.schiene.laenge"), 1000)
        self.polwahl = self.liste(tr("d3.schiene.pole"),
                                  [f"{n}  ({' '.join(MON.POLNAMEN[:n])})" for n in range(1, 6)],
                                  f"3  ({' '.join(MON.POLNAMEN[:3])})", lambda: None)
        self._sys = [frei] + [f"{a} mm" for a in MON.POL_ABSTAENDE]
        self.system = self.liste(tr("d3.schiene.system"), self._sys, self._sys[1], self._system)
        self.feld("abstand", tr("d3.schiene.abstand"), 60)
        self.lage = self.liste(tr("d3.schiene.richtung"),
                               [tr("d3.schiene.waagerecht"), tr("d3.schiene.senkrecht")],
                               tr("d3.schiene.waagerecht"), lambda: None)
        self.profillage = self.liste(tr("d3.schiene.lage"),
                                     [tr("d3.schiene.flach"), tr("d3.schiene.hochkant")],
                                     tr("d3.schiene.flach"), lambda: None)
        self.spalte(1)
        self.haken("traeger", tr("d3.schiene.traeger"), True)
        self.feld("tiefe", tr("d3.schiene.tiefe"), MON.TRAEGER_TIEFE)
        self.hinweis(tr("d3.einf.fest"))
        self.ort_felder()
        self.abschluss()
        if werte:
            self._vorbelegen(*werte)
        else:
            self._gewaehlt()

    def _vorbelegen(self, par, pos):
        """Edit mode: fill all fields with the values of the existing busbar set."""
        self.auswahl.set(self._namen[0])
        for k in ("breite", "dicke", "laenge", "abstand"):
            self._setze(k, par[k])
        self._setze("tiefe", par["traeger_tiefe"])
        self.anzahl.set(self._anz[1 if par["anzahl"] > 1 else 0])
        n = int(par["pole"])
        self.polwahl.set(f"{n}  ({' '.join(MON.POLNAMEN[:n])})")
        a = round(par["abstand"])
        self.system.set(self._sys[1 + MON.POL_ABSTAENDE.index(a)]
                        if a in MON.POL_ABSTAENDE and abs(par["abstand"] - a) < 1e-6 else self._sys[0])
        self.lage.set(tr("d3.schiene.senkrecht" if par["senkrecht"] else "d3.schiene.waagerecht"))
        self.profillage.set(tr("d3.schiene.flach" if par["flach"] else "d3.schiene.hochkant"))
        self.vars["traeger"].set(bool(par["traeger"]))
        for k, v in zip(("x", "y", "z"), pos):
            self._setze(k, v)

    def _gewaehlt(self):
        i = self._namen.index(self.auswahl.get())
        if i:
            (b, d), n = self._profile[i - 1]
            self._setze("breite", b)
            self._setze("dicke", d)
            self.anzahl.set(self._anz[1 if n > 1 else 0])

    def _system(self):
        i = self._sys.index(self.system.get())
        if i:
            self._setze("abstand", MON.POL_ABSTAENDE[i - 1] * self.f)

    def parameter(self):
        par = {k: self._zahl(k) * self.f for k in ("breite", "dicke", "laenge", "abstand", "tiefe")}
        if min(par["breite"], par["dicke"], par["laenge"], par["abstand"]) <= 0 or par["tiefe"] < 0:
            raise ValueError
        par["traeger_tiefe"] = par.pop("tiefe")
        par["pole"] = int(self.polwahl.get().split()[0])
        par["anzahl"] = 2 if self.anzahl.get() == self._anz[1] else 1
        par["senkrecht"] = 1 if self.lage.get() == tr("d3.schiene.senkrecht") else 0
        par["flach"] = 1 if self.profillage.get() == tr("d3.schiene.flach") else 0
        par["traeger"] = 1 if self.vars["traeger"].get() else 0
        ext_p = MON.profil_ausdehnung(par["breite"], par["dicke"], par["anzahl"], par["flach"])[0]
        if par["pole"] > 1 and par["abstand"] <= ext_p:
            messagebox.showerror(tr("d3.titel"), tr("d3.schiene.abstand_zu_klein"), parent=self)
            raise _Abbruch()
        return par

    def _ok(self):
        try:
            super()._ok()
        except _Abbruch:
            pass


class _Abbruch(Exception):
    pass


class SchrankDialog(tk.Toplevel):
    """Standard control cabinet: pick a size or enter free dimensions. result as in
    Koerper3DDialog = (par, (x, y, z)) in mm."""

    def __init__(self, parent, faktor, einheit, ort, werte=None):
        """werte = (par, pos) of an existing cabinet: edit mode (values preset, no click placement)."""
        super().__init__(parent)
        self.result = None
        self.f = faktor
        self.title(tr("d3.schrank.bearbeiten" if werte else "d3.neu.schrank"))
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        self.vars = {}
        r = 0
        ttk.Label(f, text=tr("d3.schrank.auswahl")).grid(row=r, column=0, sticky=tk.W, pady=3)
        frei = tr("d3.schrank.frei")
        self._namen = [frei] + [SCHR.vorgabe_name(s) for s in SCHR.SCHRAENKE]
        self.auswahl = tk.StringVar(value=self._namen[1])
        cb = ttk.Combobox(f, textvariable=self.auswahl, values=self._namen, width=26,
                          state="readonly")
        cb.grid(row=r, column=1, padx=8, pady=3)
        cb.bind("<<ComboboxSelected>>", lambda e: self._gewaehlt())
        r += 1
        felder = [("breite", tr("d3.dlg.breite"), 600), ("hoehe", tr("d3.dlg.hoehe"), 1800),
                  ("tiefe", tr("d3.dlg.tiefe"), 300), ("pb", tr("d3.schrank.pb"), 499),
                  ("ph", tr("d3.schrank.ph"), 1696),
                  ("x", tr("d3.dlg.x"), ort[0] / faktor), ("y", tr("d3.dlg.y"), ort[1] / faktor),
                  ("z", tr("d3.dlg.z"), (ort[2] / faktor) if len(ort) > 2 else 0.0)]
        for key, text, wert in felder:
            ttk.Label(f, text=text + f" ({einheit})").grid(row=r, column=0, sticky=tk.W, pady=3)
            v = tk.StringVar(value="%g" % wert)
            self.vars[key] = v
            ttk.Entry(f, textvariable=v, width=12).grid(row=r, column=1, sticky=tk.W, padx=8, pady=3)
            r += 1
        self.platte = tk.BooleanVar(value=True)
        self.rueckwand = tk.BooleanVar(value=True)
        self.tuer = tk.BooleanVar(value=False)
        self.seite_l = tk.BooleanVar(value=False)
        self.seite_r = tk.BooleanVar(value=False)
        for var, key in ((self.platte, "platte"), (self.rueckwand, "rueckwand"), (self.tuer, "tuer"),
                         (self.seite_l, "seite_l"), (self.seite_r, "seite_r")):
            ttk.Checkbutton(f, text=tr("d3.schrank." + key), variable=var
                            ).grid(row=r, column=0, columnspan=2, sticky=tk.W, pady=2)
            r += 1
        ttk.Label(f, text=tr("d3.schrank.griff")).grid(row=r, column=0, sticky=tk.W, pady=3)
        self.griff = tk.StringVar(value=tr("d3.schrank.rechts"))
        ttk.Combobox(f, textvariable=self.griff, width=12, state="readonly",
                     values=[tr("d3.schrank.rechts"), tr("d3.schrank.links")]
                     ).grid(row=r, column=1, sticky=tk.W, padx=8, pady=3)
        r += 1
        ttk.Label(f, text=tr("d3.schrank.sockel")).grid(row=r, column=0, sticky=tk.W, pady=3)
        self.sockel = tk.StringVar(value=tr("d3.schrank.ohne"))
        ttk.Combobox(f, textvariable=self.sockel, width=12,          # list = suggestions, any height can be typed
                     values=[tr("d3.schrank.ohne")] + [f"{h} mm" for h in SCHR.SOCKEL_HOEHEN[1:]]
                     ).grid(row=r, column=1, sticky=tk.W, padx=8, pady=3)
        r += 1
        bt = ttk.Frame(f)
        bt.grid(row=r, column=0, columnspan=2, pady=(6, 0))
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self.destroy())
        if werte:
            self._vorbelegen(*werte)
        else:
            self._gewaehlt()
        _modal(self)

    def _vorbelegen(self, par, pos):
        """Edit mode: show the values of an existing cabinet."""
        for key in ("breite", "hoehe", "tiefe", "pb", "ph"):
            self._setze(key, par[key])
        for key, v in zip(("x", "y", "z"), pos):
            self._setze(key, v)
        self.platte.set(bool(par["platte"]))
        self.rueckwand.set(bool(par["rueckwand"]))
        self.tuer.set(bool(par["tuer"]))
        self.seite_l.set(bool(par["seite_l"]))
        self.seite_r.set(bool(par["seite_r"]))
        self.griff.set(tr("d3.schrank.links" if par["griff_links"] else "d3.schrank.rechts"))
        sk = par.get("sockel", 0.0)
        self.sockel.set(f"{sk:g} mm" if sk > 0 else tr("d3.schrank.ohne"))
        gleich = [i for i, s in enumerate(SCHR.SCHRAENKE)
                  if (abs(s[1] - par["breite"]) < 1e-6 and abs(s[0] - par["hoehe"]) < 1e-6
                      and abs(s[2] - par["tiefe"]) < 1e-6)]
        self.auswahl.set(self._namen[gleich[0] + 1] if gleich else self._namen[0])

    def _setze(self, key, mm):
        self.vars[key].set("%g" % round(mm / self.f, 3))

    def _gewaehlt(self):
        i = self._namen.index(self.auswahl.get())
        if i == 0:
            return                                    # free dimensions: keep the values
        h, b, t, pb, ph = SCHR.SCHRAENKE[i - 1]
        for key, v in (("breite", b), ("hoehe", h), ("tiefe", t), ("pb", pb), ("ph", ph)):
            self._setze(key, v)

    def _zahl(self, key):
        return float(self.vars[key].get().strip().replace(",", "."))

    def _ok(self):
        try:
            par = {k: self._zahl(k) * self.f for k in ("breite", "hoehe", "tiefe", "pb", "ph")}
            if min(par.values()) <= 0:
                raise ValueError
            par["platte"] = 1 if self.platte.get() else 0
            par["rueckwand"] = 1 if self.rueckwand.get() else 0
            par["tuer"] = 1 if self.tuer.get() else 0
            par["griff_links"] = 1 if self.griff.get() == tr("d3.schrank.links") else 0
            par["seite_l"] = 1 if self.seite_l.get() else 0
            par["seite_r"] = 1 if self.seite_r.get() else 0
            if par["platte"] and (par["pb"] >= par["breite"] or par["ph"] >= par["hoehe"]):
                raise ValueError
            sk = self.sockel.get().strip()
            if sk.lower().endswith("mm"):
                sk = sk[:-2].strip()
            if not sk or sk.lower() == tr("d3.schrank.ohne").lower():
                par["sockel"] = 0.0
            else:
                par["sockel"] = float(sk.replace(",", "."))               # typed height in mm
                if par["sockel"] < 0 or par["sockel"] > 5000:
                    raise ValueError
            pos = (self._zahl("x") * self.f, self._zahl("y") * self.f, self._zahl("z") * self.f)
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        self.result = (par, pos)
        self.destroy()


class Koerper3DDialog(tk.Toplevel):
    """Parameters of a new 3D body. result = (par, (x, y, z)) in mm."""

    def __init__(self, parent, art, faktor, einheit, ort):
        super().__init__(parent)
        self.result = None
        self.art, self.f = art, faktor
        self.title(tr("d3.neu." + art))
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        self.vars = {}
        zeilen = list(PARAMETER[art])
        felder = [(k, tr("d3.dlg." + k), VORGABE[k]) for k in zeilen]
        felder += [("x", tr("d3.dlg.x"), ort[0] / faktor), ("y", tr("d3.dlg.y"), ort[1] / faktor),
                   ("z", tr("d3.dlg.z"), (ort[2] / faktor) if len(ort) > 2 else 0.0)]
        for r, (key, text, wert) in enumerate(felder):
            ttk.Label(f, text=text + (f" ({einheit})" if key != "ecken" else "")
                      ).grid(row=r, column=0, sticky=tk.W, pady=3)
            v = tk.StringVar(value=("%g" % wert))
            self.vars[key] = v
            ttk.Entry(f, textvariable=v, width=12).grid(row=r, column=1, padx=8, pady=3)
        bt = ttk.Frame(f)
        bt.grid(row=len(felder), column=0, columnspan=2, pady=(6, 0))
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"),
            command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self.destroy())
        _modal(self)

    def _zahl(self, key):
        return float(self.vars[key].get().strip().replace(",", "."))

    def _ok(self):
        try:
            par = {}
            for k in PARAMETER[self.art]:
                par[k] = self._zahl(k) if k == "ecken" else self._zahl(k) * self.f
            if "ecken" in par:
                par["ecken"] = max(3, min(12, int(par["ecken"])))
            for k in ("breite", "tiefe", "hoehe", "radius"):
                if k in par and (par[k] == 0 or (k != "hoehe" and par[k] < 0)):
                    raise ValueError(k)
            pos = (self._zahl("x") * self.f, self._zahl("y") * self.f, self._zahl("z") * self.f)
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        self.result = (par, pos)
        self.destroy()



class TextDialog3D(tk.Toplevel):
    """Text, height and angle of a 3D text. result = (text, height in mm, angle in degrees)."""

    def __init__(self, parent, text, hoehe, winkel, faktor, einheit):
        super().__init__(parent)
        self.result = None
        self.f = faktor
        self.title(tr("d3.text.titel"))
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text=tr("d3.text.frage")).grid(row=0, column=0, sticky=tk.W, pady=3)
        self.t = tk.StringVar(value=text.replace("\n", " | "))
        e = ttk.Entry(f, textvariable=self.t, width=30)
        e.grid(row=0, column=1, padx=8, pady=3)
        ttk.Label(f, text=tr("d3.text.hoehe") + f" ({einheit})").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.h = tk.StringVar(value="%g" % round(hoehe / faktor, 4))
        ttk.Entry(f, textvariable=self.h, width=12).grid(row=1, column=1, sticky=tk.W, padx=8, pady=3)
        ttk.Label(f, text=tr("d3.text.winkel")).grid(row=2, column=0, sticky=tk.W, pady=3)
        self.w = tk.StringVar(value="%g" % winkel)
        ttk.Entry(f, textvariable=self.w, width=12).grid(row=2, column=1, sticky=tk.W, padx=8, pady=3)
        ttk.Label(f, text=tr("d3.text.hinweis"), style="Hint.TLabel").grid(
            row=3, column=0, columnspan=2, sticky=tk.W, pady=(2, 6))
        bt = ttk.Frame(f)
        bt.grid(row=4, column=0, columnspan=2)
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda ev: self._ok())
        self.bind("<Escape>", lambda ev: self.destroy())
        e.focus_set()
        _modal(self)

    def _ok(self):
        try:
            text = self.t.get().replace(" | ", "\n")
            h = float(self.h.get().strip().replace(",", ".")) * self.f
            w = float(self.w.get().strip().replace(",", "."))
            if not text.strip() or h <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        self.result = (text, h, w)
        self.destroy()


class DrehDialog(tk.Toplevel):
    """Axis (X/Y/Z) and angle for rotating 3D objects. result = (axis, degrees)."""

    def __init__(self, parent, nur_z=False):
        super().__init__(parent)
        self.result = None
        self.title(tr("d3.drehen.titel_z" if nur_z else "d3.drehen.titel"))
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        self.achse = tk.StringVar(value="z")
        if nur_z:                                    # plain "Rotate": only about the Z axis
            ttk.Label(f, text=tr("d3.drehen.achse_z")).grid(row=0, column=0, columnspan=3,
                                                              sticky=tk.W)
        else:
            ttk.Label(f, text=tr("d3.drehen.achse")).grid(row=0, column=0, columnspan=3,
                                                            sticky=tk.W)
            for i, a in enumerate(("x", "y", "z")):
                ttk.Radiobutton(f, text=a.upper(), value=a, variable=self.achse
                                ).grid(row=1, column=i, padx=8, pady=4)
        ttk.Label(f, text=tr("d3.drehen.winkel"), wraplength=320).grid(
            row=2, column=0, columnspan=3, sticky=tk.W, pady=(8, 2))
        self.winkel = tk.StringVar(value="90")
        e = ttk.Entry(f, textvariable=self.winkel, width=12)
        e.grid(row=3, column=0, columnspan=3, sticky=tk.W)
        bt = ttk.Frame(f)
        bt.grid(row=4, column=0, columnspan=3, pady=(10, 0))
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda ev: self._ok())
        self.bind("<Escape>", lambda ev: self.destroy())
        e.focus_set()
        _modal(self)

    def _ok(self):
        try:
            w = float(self.winkel.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        self.result = (self.achse.get(), w)
        self.destroy()


class AbrundDialog(tk.Toplevel):
    """Radius + which edges to round. result = (radius, vertical, top, bottom)."""

    def __init__(self, parent, einheit):
        super().__init__(parent)
        self.result = None
        self.title(tr("d3.abrunden.titel"))
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text=tr("d3.abrunden.radius") + f" ({einheit})").grid(row=0, column=0, sticky=tk.W)
        self.radius = tk.StringVar(value="5")
        e = ttk.Entry(f, textvariable=self.radius, width=10)
        e.grid(row=0, column=1, padx=8, pady=3)
        self.senkrecht = tk.BooleanVar(value=False)
        self.oben = tk.BooleanVar(value=True)
        self.unten = tk.BooleanVar(value=False)
        for r, (var, key) in enumerate(((self.oben, "oben"), (self.unten, "unten"),
                                        (self.senkrecht, "senkrecht")), start=1):
            ttk.Checkbutton(f, text=tr("d3.abrunden." + key), variable=var
                            ).grid(row=r, column=0, columnspan=2, sticky=tk.W, pady=2)
        bt = ttk.Frame(f)
        bt.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda ev: self._ok())
        self.bind("<Escape>", lambda ev: self.destroy())
        e.focus_set()
        _modal(self)

    def _ok(self):
        try:
            r = float(self.radius.get().strip().replace(",", "."))
            if r <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        if not (self.senkrecht.get() or self.oben.get() or self.unten.get()):
            return
        self.result = (r, bool(self.senkrecht.get()), bool(self.oben.get()), bool(self.unten.get()))
        self.destroy()


class MassDialog(tk.Toplevel):
    """Edit the dimensions of a body / sketch. result = {key: value} in display units."""

    def __init__(self, parent, titel, felder):
        super().__init__(parent)
        self.result = None
        self.title(titel)
        self.transient(parent)
        self.configure(bg=FARBEN["bg_mittel"])
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        self.vars = {}
        for r, (key, text, wert) in enumerate(felder):
            ttk.Label(f, text=text).grid(row=r, column=0, sticky=tk.W, pady=3)
            v = tk.StringVar(value="%g" % round(wert, 6))
            self.vars[key] = v
            ttk.Entry(f, textvariable=v, width=12).grid(row=r, column=1, padx=8, pady=3)
        bt = ttk.Frame(f)
        bt.grid(row=len(felder), column=0, columnspan=2, pady=(10, 0))
        ttk.Button(bt, text="OK", command=self._ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(bt, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.LEFT, padx=6)
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self.destroy())
        _modal(self)

    def _ok(self):
        try:
            res = {k: float(v.get().strip().replace(",", ".")) for k, v in self.vars.items()}
            if any(x <= 0 for x in res.values()):
                raise ValueError
        except ValueError:
            messagebox.showerror(tr("d3.titel"), tr("d3.msg.zahl"), parent=self)
            return
        self.result = res
        self.destroy()


def frage_zahl(parent, titel, text, vorgabe):
    """Number prompt in the program's own dialog style; None if cancelled."""
    dlg = _LayoutNameDialog(parent, titel, vorgabe, text)
    if dlg.result is None:
        return None
    try:
        return float(dlg.result.strip().replace(",", "."))
    except ValueError:
        return None


class _Info:
    """Writes messages to the status line of the main window."""

    def __init__(self, app):
        self.app = app

    def set(self, text):
        try:
            self.app.status.set(text)
        except Exception:
            pass


def _vorzeichen(k):
    """+1 / -1 for bodies whose pull direction is world Z (or on the ground), else 0."""
    if not getattr(k, "ebene", None):
        return 1.0
    wz = G.ebene_basis(k.ebene)[2][2]
    return (1.0 if wz > 0 else -1.0) if abs(wz) > 0.9 else 0.0


class Ansicht3D(tk.Frame):
    MODI = ("flaeche", "linie", "kreis", "rechteck", "poly", "bogen", "ellipse", "spline", "bem", "kanal", "kanalverb", "hutschiene", "pivot", "text", "messen", "verschieben", "strecken", "drehen") + BAU_MODI
    SKIZZEN = ("linie", "kreis", "rechteck", "poly", "bogen", "ellipse", "spline")

    def __init__(self, app, master=None):
        super().__init__(master if master is not None else app.root, bg=FARBEN["bg_mittel"])
        self.app = app
        z = app._3d_zustand()
        self.zustand = z
        self.kamera = z["kamera"]
        self.wuerfel_var, self.persp_var, self.hoehe_var = z["wuerfel"], z["persp"], z["hoehe"]
        self.raster_var = z["raster"]
        if "verdeckt" not in z:
            z["verdeckt"] = tk.BooleanVar(value=False)
        self.verdeckt_var = z["verdeckt"]          # hide hidden edges
        if "flaeche" not in z:
            z["flaeche"] = tk.BooleanVar(value=False)
        self.flaeche_var = z["flaeche"]            # "pick face (work plane)" is switched on
        self._fuellung_cache = []                  # light fill of the cable ducts (signature, result)
        self._verdeckt_cache = None                # (signature, result of the hidden-line run)
        self._verdeckt_aktuell = None              # result used by the current drawing
        self._verdeckt_dauer = None                # seconds of the last real hidden-line run
        self._verdeckt_dauer_grob = None           # same for the coarse run (while turning)
        self._ruhe_id = None                       # wheel zoom: draw fast until it stops
        self._gpu = None                           # GPU layer (ui/gpu3d.py) or None = classic drawing
        self._gpu_versucht = False
        self._gpu_jetzt = False                    # the current drawing came from the GPU layer
        self.breite, self.hoehe = 900, 600
        self._drag = None
        self._platz = None
        self._achse = None
        self._modus = None
        self._skiz = None             # sketch / dimension in progress
        self._messungen = []          # finished 3D distance measurements (mode "messen")
        self._maus = None
        self._hover = None
        self._manip_off = (0.0, 0.0, 0.0)          # manipulator origin relative to the centre
        self._manip_key = None
        self._spaeter_id = None
        self.wert_var = tk.StringVar()
        self.info_var = _Info(app)
        self._baue_leiste()
        self.canvas = tk.Canvas(self, bg=app.bg_modell, highlightthickness=1,
                                highlightbackground=FARBEN["rand"], cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self._binden()

    # ------------------------------------------------------------------
    # furniture
    # ------------------------------------------------------------------
    def _baue_leiste(self):
        bar = ttk.Frame(self, padding=(6, 2))
        bar.pack(side=tk.TOP, fill=tk.X)
        a, farbe = self.app, FARBEN["cyan"]
        ttk.Label(bar, text=tr("d3.titel"), style="Title.TLabel").pack(side=tk.LEFT, padx=(0, 8))
        a._umschalt_knopf(bar, "wuerfel", farbe, self.wuerfel_var, self.zeichne)
        a._umschalt_knopf(bar, "persp", farbe, self.persp_var, self._persp)
        a._umschalt_knopf(bar, "raster3d", farbe, self.raster_var, self.zeichne)
        a._umschalt_knopf(bar, "verdeckt3d", farbe, self.verdeckt_var, self.zeichne)
        a._befehl_knopf(bar, "iso3d", farbe, lambda: self.ansicht("iso_so"))
        ttk.Separator(bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)
        a._umschalt_knopf(bar, "hoehe3d", farbe, self.hoehe_var, lambda: None)
        ttk.Separator(bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)
        a._umschalt_knopf(bar, "flaeche3d", farbe, self.flaeche_var, self._flaeche_umschalten)
        ttk.Separator(bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)
        a._befehl_knopf(bar, "mass3d", farbe, self.massdialog)
        ttk.Separator(bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)

    def _binden(self):
        c = self.canvas
        c.bind("<Button-1>", self.on_klick)
        c.bind("<B1-Motion>", self.on_zug)
        c.bind("<ButtonRelease-1>", self.on_los)
        c.bind("<Double-Button-1>", self.on_doppel)
        c.bind(f"<Button-{BTN_MITTE}>", lambda e: self._start_navigation(e, "mitte"))
        c.bind(f"<B{BTN_MITTE}-Motion>", self.on_navigation)
        c.bind(f"<ButtonRelease-{BTN_MITTE}>", self.on_navigation_ende)
        c.bind(f"<Double-Button-{BTN_MITTE}>", lambda e: self.einpassen())
        c.bind(f"<Button-{BTN_RECHTS}>", lambda e: self._start_navigation(e, "rechts"))
        c.bind(f"<B{BTN_RECHTS}-Motion>", self.on_navigation)
        c.bind(f"<ButtonRelease-{BTN_RECHTS}>", self.on_navigation_ende)
        c.bind("<MouseWheel>", self.on_rad)
        c.bind("<Button-4>", lambda e: self._zoom(1.12))
        c.bind("<Button-5>", lambda e: self._zoom(1 / 1.12))
        c.bind("<Motion>", self.on_bewegt)
        c.bind("<Configure>", self.on_groesse)
        c.bind("<Return>", lambda e: self._skizze_abschliessen())
        c.bind("<Key>", self.on_taste)

    # ------------------------------------------------------------------
    # camera
    # ------------------------------------------------------------------
    def _mitte(self):
        return self.breite / 2.0, self.hoehe / 2.0

    def on_groesse(self, e):
        self.breite, self.hoehe = max(100, e.width), max(100, e.height)
        self.zeichne_spaeter()

    def einpassen(self, *_):
        pts = S.szene_punkte(self._sichtbare())
        if not pts:
            self.kamera.ziel = (0.0, 0.0, 0.0)
            self.kamera.skala = 2.0
        else:
            self.kamera.anpassen(pts, self.breite, self.hoehe)
        self.zeichne()

    def ansicht(self, name):
        self.kamera.ansicht_setzen(name)
        self.zeichne()

    def _persp(self):
        self.kamera.perspektive = bool(self.persp_var.get())
        self.zeichne()

    def _zoom(self, f):
        self.kamera.zoom(f)
        if self.verdeckt_var.get():               # fast wireframe while the wheel turns
            if self._ruhe_id is not None:
                try:
                    self.after_cancel(self._ruhe_id)
                except Exception:
                    pass
            self._ruhe_id = self.after(300, self._ruhe_ende)
        self.zeichne()

    def _ruhe_ende(self):
        self._ruhe_id = None
        self.zeichne()

    def on_rad(self, e):
        self._zoom(1.12 if e.delta > 0 else 1 / 1.12)

    def _start_navigation(self, e, taste):
        ctrl = bool(e.state & 0x4)
        art = "pan" if (taste == "rechts" or ctrl) else "orbit"
        self._drag = {"art": art, "x": e.x, "y": e.y, "x0": e.x, "y0": e.y,
                      "rechts": taste == "rechts"}

    def on_navigation(self, e):
        d = self._drag
        if not d or d["art"] not in ("orbit", "pan"):
            return
        dx, dy = e.x - d["x"], e.y - d["y"]
        d["x"], d["y"] = e.x, e.y
        if d["art"] == "orbit":
            self.kamera.orbit(dx, dy)
        else:
            self.kamera.pan(dx, dy)
        self.zeichne()

    def on_navigation_ende(self, e):
        d = self._drag
        if d and d["art"] in ("orbit", "pan"):
            self._drag = None
            if d.get("rechts") and abs(e.x - d["x0"]) + abs(e.y - d["y0"]) < 4:
                if self._auf_wuerfel(e.x, e.y):
                    self._wuerfel_menue(e)
                else:
                    self.kontextmenue(e)
            elif self.verdeckt_var.get():
                self.zeichne_spaeter()            # full hidden-line drawing after the move

    # ------------------------------------------------------------------
    # drawing (wireframe only)
    # ------------------------------------------------------------------
    def zeichne_spaeter(self):
        if self._spaeter_id is not None:
            try:
                self.after_cancel(self._spaeter_id)
            except Exception:
                pass
        self._spaeter_id = self.after(40, self.zeichne)

    def aktualisieren(self):
        """Called by the main window after changes (colour, layer, undo, ...)."""
        self.zeichne_spaeter()

    def _linie(self, p, q, farbe, breite=1, dash=None, tag="szene"):
        seg = self.kamera.proj_segment(p, q, *self._mitte())
        if seg is None:
            return
        kw = {"fill": farbe, "width": breite, "tags": tag}
        if dash:
            kw["dash"] = dash
        self.canvas.create_line(seg[0][0], seg[0][1], seg[1][0], seg[1][1], **kw)

    def _punktiert(self):
        try:
            return bool(self.app.raster_punktiert.get())
        except Exception:
            return False

    def _punkt(self, p, farbe, tag="szene"):
        q = self.kamera.proj(p, *self._mitte())
        if q is not None:
            self.canvas.create_rectangle(q[0] - 1, q[1] - 1, q[0] + 1, q[1] + 1, fill=farbe,
                                         outline=farbe, tags=tag)

    def _polylinie(self, pts, farbe, breite=1, dash=None, tag="szene", geschlossen=False):
        pts = list(pts) + ([pts[0]] if geschlossen and len(pts) > 2 else [])
        for a, b in zip(pts, pts[1:]):
            self._linie(a, b, farbe, breite, dash, tag)

    def _farbe(self, el):
        try:
            return self.app._effektive_zeichenfarbe(el)
        except Exception:
            return el.farbe

    @staticmethod
    def _breite(el):
        st = getattr(el, "staerke", None)
        if not st:
            return 1
        return max(1, min(4, int(round(st * 3))))

    def _sichtbar(self, el):
        l = self.app.layers.get(getattr(el, "layer", None))
        return not (l and not l.sichtbar) and not self.app._etage_ausgeblendet(el)

    def _text3(self, p, text, farbe, tag="szene"):
        q = self.kamera.proj(p, *self._mitte())
        if q is not None:
            self.canvas.create_text(q[0], q[1] - 8, text=text, fill=farbe,
                                    font=(UI_SCHRIFT, 9), tags=tag)

    def zeichne(self, *_):
        if not PROFIL_3D:
            return self._zeichne_roh()
        t0 = time.perf_counter()
        try:
            return self._zeichne_roh()
        finally:                                    # KATIECAD_PROFIL=1: one line per frame on the console
            dt = (time.perf_counter() - t0) * 1000
            n = len(getattr(self.canvas, "_kt_items", ()))
            print(f"[KatieCAD 3D] Aufbau {dt:6.1f} ms | Elemente {len(self.app.elemente)} | "
                  f"Canvas-Objekte {n} | verdeckt {'an' if self._verdeckt_an() else 'aus'} | "
                  f"Raster {'an' if self.raster_var.get() else 'aus'}", flush=True)

    def _zeichne_roh(self):
        self._spaeter_id = None
        if self.app._ansicht3d is not self:
            # the 3D view of a tile that is not the active one: the program state is that of
            # another drawing - the tile is drawn with its own drawing put in place
            f = getattr(self.app, "_kachel_3d_zeichnen", None)
            if f is not None:
                f(self)
            return
        c = self.canvas
        c.delete("all")
        try:
            c.configure(bg=self.app.bg_modell)
        except Exception:
            pass
        gpu = self._gpu_holen()
        if gpu is not None:
            # hidden-line at rest: the exact computation (every edge tested at its centre line);
            # the GPU depth buffer is used while turning / panning / zooming, where speed counts
            gpu_ruhe = bool(self.verdeckt_var.get()) and not self._navigiert()
            gpu.sichtbar(not gpu_ruhe)
            if gpu_ruhe:
                gpu = None
        self._gpu_jetzt = False
        if gpu is None:
            if self.raster_var.get():
                self._boden(*self._mitte())
            else:
                self._achsenkreuz()
        elemente = self._sichtbare()
        for el in elemente:
            if S.hat_netze(el):
                continue
            farbe, br = self._farbe(el), self._breite(el)
            for zug, geschlossen in S.zuege3(el):
                self._polylinie(zug, farbe, br, geschlossen=geschlossen)
            if isinstance(el, Bemassung3D):
                self._text3(el.text_pos3(), el.wert_text(), farbe)
            elif isinstance(el, Text3D) and el.ebene is None:
                q = self.kamera.proj(el.p, *self._mitte())
                if q is not None:
                    px = max(6, int(round(el.hoehe * self.kamera.skala * 0.9)))
                    self.canvas.create_text(q[0], q[1], text=el.inhalt, fill=farbe, anchor="sw",
                                            font=(UI_SCHRIFT, px), tags="szene")
        if self._modus == "messen" or self._messungen:
            for (a, b, t) in self._messungen:
                self._linie(a, b, FARBEN["gelb"], 1, (4, 3), "szene")
                self._text3(G.v_mul(G.v_add(a, b), 0.5), t, FARBEN["gelb"])
        if gpu is not None:
            try:
                self._gpu_bild(gpu, elemente)
                self._gpu_jetzt = True
            except Exception as ex:                    # anything odd: back to the classic drawing
                self._gpu_abschalten(ex)
                self.zeichne_spaeter()
                return
            paare, offen, erg = [], {}, None
            self._verdeckt_aktuell = None
        else:
            paare, offen = S.koerper_netze_offen(elemente)
            erg = self._verdeckt_ergebnis(paare, offen, self._verdeckt_grob()) if self._verdeckt_an() else None
            self._verdeckt_aktuell = erg
        for el, polys in KF.sichtbare_flaechen(paare, offen, self.kamera, *self._mitte(),
                                               verdeckt=erg is not None, cache=self._fuellung_cache):
            for p in polys:
                self.canvas.create_polygon(*[v for q in p for v in q], fill=self._farbe(el), outline="",
                                           stipple=KANAL_STIPPLE, tags="szene")
        if erg is not None:
            fertig = set()
            for el, _nz in paare:
                if id(el) in fertig:
                    continue
                fertig.add(id(el))
                farbe, br = self._farbe(el), self._breite(el)
                for pl in erg.get(id(el), ([], []))[0]:
                    self._zug_px(pl, farbe, br)
        else:
            for el, nz in paare:
                farbe, br = self._farbe(el), self._breite(el)
                for (i, j) in nz.kanten:
                    self._linie(nz.punkte[i], nz.punkte[j], farbe, br)
        self._ebene_zeichnen()
        self._auswahl_zeichnen()
        self._vorschau_zeichnen()
        if self.wuerfel_var.get():
            self._wuerfel_zeichnen()
        self._manip_zeichnen()
        self._hover_zeichnen()

    # ---- GPU layer ---------------------------------------------------------
    def _gpu_holen(self):
        if self._gpu is None and not self._gpu_versucht:
            self._gpu_versucht = True
            self._gpu = GPU.GpuSzene.erstellen(self.canvas)
        return self._gpu if (self._gpu is not None and self._gpu.aktiv) else None

    def _gpu_abschalten(self, ex):
        print(f"[KatieCAD] GPU-3D abgeschaltet ({type(ex).__name__}: {ex}) - klassische Darstellung")
        g = self._gpu
        if g is not None:
            g.weg()
        self._gpu = None
        self._gpu_jetzt = False

    def _gpu_bild(self, g, elemente):
        """Brings the GPU layer up to date: body geometry only when it changed (never while the
        view is being turned / zoomed - nothing can change then), floor when its grid changed,
        the camera always."""
        bg = GPU.hex_rgba(self.app.bg_modell, (0.07, 0.04, 0.12, 1.0))
        g.hintergrund(bg)
        verd = bool(self.verdeckt_var.get())
        if not (self._navigiert() and g._geom is not None and g._geom[0] == verd):
            self._gpu_koerper(g, elemente, verd, bg)
        self._gpu_boden(g)
        g.kamera(self.kamera, self.breite, self.hoehe, *self._mitte())

    def _gpu_koerper(self, g, elemente, verd, bg):
        paare, offen = S.koerper_netze_offen(elemente)
        gewaehlt = set()
        for el in self.app.auswahl:
            gewaehlt.add(id(el))
            for k in (el.welt3d() if isinstance(el, BlockReferenz) else [el]):
                gewaehlt.update(id(t) for t in S.farb_traeger(k))
        schl = [verd, tuple(bg)]
        je_el = {}
        for el, nz in paare:
            if id(el) not in je_el:
                sel = id(el) in gewaehlt or id(getattr(el, "xref_von", None)) in gewaehlt
                je_el[id(el)] = (GPU.hex_rgba(FARBEN["cyan"]) if sel else GPU.hex_rgba(self._farbe(el)),
                                 3.0 if sel else float(self._breite(el)))
            f, br = je_el[id(el)]
            schl.append((id(el), KF.ist_fuellung(nz) and self._farbe(el), len(nz.punkte), len(nz.kanten), round(sum(c for p in nz.punkte for c in p), 2),
                         offen.get(id(nz)), f, br))
        schl = tuple(schl)
        if g._geom == schl:
            return
        kanten, tris, fuell = [], ([] if verd else None), {}
        lo = np.full(3, np.inf)
        hi = np.full(3, -np.inf)
        for el, nz in paare:
            if not nz.punkte:
                continue
            pts = np.asarray(nz.punkte, dtype=np.float64)
            lo = np.minimum(lo, pts.min(axis=0))
            hi = np.maximum(hi, pts.max(axis=0))
            f, br = je_el[id(el)]
            if nz.kanten:
                k = np.asarray(nz.kanten, dtype=np.intp)
                kanten.append((pts[k[:, 0]], pts[k[:, 1]], f, br))
            if KF.ist_fuellung(nz):                       # cable duct: light fill in its colour
                fuell.setdefault(self._farbe(el), []).extend(KF.dreiecke_mitte(nz))
            elif verd:
                d = nz.dreiecke(offen.get(id(nz)))
                if d:
                    tris.append(np.asarray(d, dtype=np.float64))
        if np.isfinite(lo).all():
            mitte, rad = (lo + hi) / 2.0, float(np.linalg.norm(hi - lo)) / 2.0 + 1.0
            kugel = (tuple(mitte), rad, (tuple(lo), tuple(hi)))
        else:
            kugel = None
        g.koerper_setzen(schl, kanten, tris, bg, kugel,
                         [(np.asarray([t[:3] for t in d], dtype=np.float64),
                           np.asarray([t[3] for t in d], dtype=np.float64), GPU.hex_rgba(f)) for f, d in fuell.items()])

    def _gpu_boden(self, g):
        """Floor (grid or dots) and axes - rebuilt only when its grid or the axis length changed."""
        k = self.kamera
        raster = bool(self.raster_var.get())
        L = 60.0 / k.skala
        schl = ["boden", raster, round(L, 3)]
        linien, punkte, kugel = [], None, (tuple(float(v) for v in k.ziel), L * 2.0)
        if raster:
            schritt = self._raster_mm()
            radius = max(self.breite, self.hoehe) / k.skala / 2.0 * 1.3
            while radius / schritt > 40:
                schritt *= 2
            gx, gy = k.ziel[0], k.ziel[1]
            i0, i1 = int(math.floor((gx - radius) / schritt)), int(math.ceil((gx + radius) / schritt))
            j0, j1 = int(math.floor((gy - radius) / schritt)), int(math.ceil((gy + radius) / schritt))
            dot = self._punktiert()
            schl += [dot, schritt, i0, i1, j0, j1]
            kugel = ((gx, gy, 0.0), radius * 1.5 + L)
        if g._boden == tuple(schl):
            return
        if raster:
            if dot:
                ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
                p = np.stack([ii.ravel() * schritt, jj.ravel() * schritt, np.zeros(ii.size)], axis=1)
                punkte = (p, GPU.hex_rgba("#5b4a8a"), 3.0)
            else:
                f = GPU.hex_rgba("#2a2140")
                ii = np.arange(i0, i1 + 1) * schritt
                a = np.stack([ii, np.full(len(ii), j0 * schritt), np.zeros(len(ii))], axis=1)
                b = np.stack([ii, np.full(len(ii), j1 * schritt), np.zeros(len(ii))], axis=1)
                linien.append((a, b, f, 1.0))
                jj = np.arange(j0, j1 + 1) * schritt
                a = np.stack([np.full(len(jj), i0 * schritt), jj, np.zeros(len(jj))], axis=1)
                b = np.stack([np.full(len(jj), i1 * schritt), jj, np.zeros(len(jj))], axis=1)
                linien.append((a, b, f, 1.0))
        for name, a in S.ACHSEN.items():
            linien.append((np.zeros((1, 3)), np.array([[a[0] * L, a[1] * L, a[2] * L]]),
                           GPU.hex_rgba(ACHSEN_FARBE[name]), 2.0))
        g.boden_setzen(tuple(schl), linien, punkte, kugel)

    # ---- hidden edges ----------------------------------------------------
    def _navigiert(self):
        if self._ruhe_id is not None:
            return True
        d = self._drag
        return bool(d and d.get("art") in ("orbit", "pan"))

    def _verdeckt_grob(self):
        """Coarse hidden-line run (fewer samples): while turning / zooming a model whose full run
        is not quick."""
        return (self._navigiert() and self._verdeckt_dauer is not None
                and self._verdeckt_dauer >= VERDECKT_SCHNELL_S)

    def _verdeckt_an(self):
        """Hidden edges are removed. The view stays in hidden mode while it is turned or zoomed:
        in full quality when the run is quick, with a coarse run (fewer samples) when it is not.
        Only for really big models (even the coarse run is slow) the fast wireframe is shown
        while navigating."""
        if not self.verdeckt_var.get():
            return False
        if not self._navigiert():
            return True
        if self._verdeckt_dauer is None or self._verdeckt_dauer < VERDECKT_SCHNELL_S:
            return True
        g = self._verdeckt_dauer_grob
        return g is None or g < VERDECKT_GROB_S

    def _zug_px(self, pl, farbe, breite=1, tag="szene"):
        """Polyline given in pixels."""
        if len(pl) >= 2:
            self.canvas.create_line(*[v for p in pl for v in p], fill=farbe, width=breite, tags=tag)

    def _verdeckt_ergebnis(self, paare, offen, grob=False):
        """{id(element): (visible polylines, hidden polylines)} - cached as long as camera,
        window size and bodies stay the same."""
        alt = self._verdeckt_cache
        c = [alt] if alt else []
        t0 = time.perf_counter()
        erg = S.verdeckt_ergebnis(paare, offen, self.kamera, *self._mitte(), cache=c,
                                  signatur_extra=(self.breite, self.hoehe), grob=grob)
        self._verdeckt_cache = c[0] if c else None
        if self._verdeckt_cache is not alt:            # really computed (no cache hit)
            dt = time.perf_counter() - t0
            if os.environ.get("KATIECAD_3DLOG"):
                print("3D verdeckt: %.3f s (%s), %d Netze" % (dt, "grob" if grob else "fein", len(paare)))
            if grob:
                self._verdeckt_dauer_grob = dt
            else:
                # the fastest of the last runs counts: a single slow run (busy computer, first
                # run) must not switch the whole view to a coarser mode while turning
                self._verdeckt_dauern = (getattr(self, "_verdeckt_dauern", []) + [dt])[-3:]
                self._verdeckt_dauer = min(self._verdeckt_dauern)
        return erg

    def _achsenkreuz(self):
        L = 60.0 / self.kamera.skala
        for name, a in S.ACHSEN.items():
            self._linie((0.0, 0.0, 0.0), (a[0] * L, a[1] * L, a[2] * L), ACHSEN_FARBE[name], 2,
                        None, "boden")

    def _raster_mm(self):
        try:
            return float(self.app._zahl(self.app.raster_mm, 5.0)) or 5.0
        except Exception:
            return 5.0

    def _boden(self, cx, cy):
        k = self.kamera
        schritt = self._raster_mm()
        radius = max(self.breite, self.hoehe) / k.skala / 2.0 * 1.3
        while radius / schritt > 40:
            schritt *= 2
        gx, gy = k.ziel[0], k.ziel[1]
        farbe = "#2a2140"
        i0, i1 = int(math.floor((gx - radius) / schritt)), int(math.ceil((gx + radius) / schritt))
        j0, j1 = int(math.floor((gy - radius) / schritt)), int(math.ceil((gy + radius) / schritt))
        if self._punktiert():
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    self._punkt((i * schritt, j * schritt, 0.0), "#5b4a8a", "boden")
        else:
            for i in range(i0, i1 + 1):
                self._linie((i * schritt, j0 * schritt, 0.0), (i * schritt, j1 * schritt, 0.0),
                            farbe, 1, None, "boden")
            for j in range(j0, j1 + 1):
                self._linie((i0 * schritt, j * schritt, 0.0), (i1 * schritt, j * schritt, 0.0),
                            farbe, 1, None, "boden")
        self._achsenkreuz()

    def _ebene_zeichnen(self):
        """Active work plane (a picked face): outline, local axes and grid."""
        pl = self.zustand.get("plane")
        if not pl:
            return
        e, pts = pl["ebene"], pl["pts"]
        gelb = FARBEN["gelb"]
        self._polylinie(pts, gelb, 2, None, "ebene", True)
        lok = [G.ebene_lokal(e, p) for p in pts]
        xs = [p[0] for p in lok]; ys = [p[1] for p in lok]
        if self.raster_var.get():
            r = self._raster_mm()
            while (max(xs) - min(xs)) / r > 40 or (max(ys) - min(ys)) / r > 40:
                r *= 2
            i0, i1 = int(math.floor(min(xs) / r)), int(math.ceil(max(xs) / r))
            j0, j1 = int(math.floor(min(ys) / r)), int(math.ceil(max(ys) / r))
            if self._punktiert():
                for i in range(i0, i1 + 1):
                    for j in range(j0, j1 + 1):
                        self._punkt(G.ebene_punkt(e, i * r, j * r), "#a8923a", "ebene")
            else:
                for i in range(i0, i1 + 1):
                    self._linie(G.ebene_punkt(e, i * r, j0 * r), G.ebene_punkt(e, i * r, j1 * r),
                                "#6b5a1f", 1, (2, 3), "ebene")
                for j in range(j0, j1 + 1):
                    self._linie(G.ebene_punkt(e, i0 * r, j * r), G.ebene_punkt(e, i1 * r, j * r),
                                "#6b5a1f", 1, (2, 3), "ebene")
        L = 14.0 / self.kamera.skala
        o = tuple(e[:3])
        self._linie(o, G.ebene_punkt(e, L, 0), ACHSEN_FARBE["x"], 2, None, "ebene")
        self._linie(o, G.ebene_punkt(e, 0, L), ACHSEN_FARBE["y"], 2, None, "ebene")

    def _auswahl_zeichnen(self):
        farbe = FARBEN["cyan"]
        gewaehlt = []
        for el in self.app.auswahl:                  # a selected reference: all its 3D copies
            gewaehlt.extend((el.welt3d() or [el]) if isinstance(el, BlockReferenz) else [el])
        for el in gewaehlt:
            if S.hat_netze(el):
                if self._gpu_jetzt:                        # drawn by the GPU layer (cyan, thick)
                    continue
                erg = self._verdeckt_aktuell
                sichtbar = [id(t) for t in S.farb_traeger(el) if id(t) in erg] if erg is not None else []
                if sichtbar:                               # only the visible edges
                    for i in sichtbar:
                        for pl in erg[i][0]:
                            self._zug_px(pl, farbe, 3, "auswahl")
                    continue
                for nz in S.netze_von(el):
                    for (i, j) in nz.kanten:
                        self._linie(nz.punkte[i], nz.punkte[j], farbe, 3, None, "auswahl")
            else:
                for zug, geschlossen in S.zuege3(el):
                    self._polylinie(zug, farbe, 3, None, "auswahl", geschlossen)

    # ---- view cube ------------------------------------------------------
    def _wuerfel_mitte(self):
        return self.breite - WUERFEL_MITTE[0], WUERFEL_MITTE[1]

    def _wuerfel_zeichnen(self):
        mx, my = self._wuerfel_mitte()
        c = self.canvas
        self._wuerfel_flaechen_zeichnen(c, self.kamera, mx, my, WUERFEL_GROESSE, "wuerfel", 8)
        self._ringe_zeichnen(c, mx, my, WUERFEL_GROESSE, "wuerfel",
                             getattr(self, "_drag", None) and self._drag.get("ring"))

    @staticmethod
    def _wuerfel_flaechen_zeichnen(c, kamera, mx, my, groesse, tag, schriftgroesse):
        """The faces of the cube: rounded corners and the names printed on them (turned and
        foreshortened with the face)."""
        for name, pts, mitte, q in G.wuerfel_zeichnung(kamera, mx, my, groesse):
            cx, cy = mitte
            innen = [(cx + (x - cx) * 0.94, cy + (y - cy) * 0.94) for x, y in pts]
            flat = [v for p in G.abgerundet(innen, 0.22) for v in p]
            c.create_polygon(*flat, fill=FARBEN["bg_hell"], outline=FARBEN["cyan"], width=1,
                             tags=tag)
            if q <= 0.25:
                continue
            text = tr("d3.ansicht." + name)
            striche = G.wuerfel_schrift(kamera, name, text, mx, my, groesse)
            if striche is None:
                if q > 0.35:
                    c.create_text(cx, cy, text=text, fill=FARBEN["text"],
                                  font=(UI_SCHRIFT, schriftgroesse, "bold"), tags=tag)
                continue
            for zug in striche:
                c.create_line(*[v for p in zug for v in p], fill=FARBEN["text"], width=1,
                              capstyle="round", joinstyle="round", tags=tag)

    @staticmethod
    def _ringe_zeichnen(c, mx, my, groesse, tag, aktiv=None):
        """The two rings around the cube: thin and dashed, the near half in the signal colour, the
        far half dim (active ring thicker). Colours follow the colour scheme."""
        for name, ring in G.wuerfel_ringe(mx, my, groesse).items():
            pts = G.ring_punkte(ring)
            lauf = [pts[0]]
            for p in pts[1:] + [None]:
                if p is None or p[2] != lauf[0][2]:
                    if p is not None:
                        lauf.append(p)               # the runs touch each other
                    if len(lauf) > 1:
                        nah = lauf[0][2]
                        c.create_line(*[v for q in lauf for v in q[:2]],
                                      width=2 if name == aktiv else 1, dash=(4, 3),
                                      fill=FARBEN["orange"] if nah else FARBEN["text_dim"],
                                      tags=tag)
                    lauf = [p] if p is not None else []
                else:
                    lauf.append(p)
        for name, (kx, ky) in G.wuerfel_kugeln(mx, my, groesse).items():      # click = this view
            c.create_oval(kx - G.KUGEL_R, ky - G.KUGEL_R, kx + G.KUGEL_R, ky + G.KUGEL_R,
                          fill=FARBEN["orange"], outline=FARBEN["bg_dunkel"], width=1, tags=tag)

    def _auf_wuerfel(self, x, y):
        """True when (x, y) is on the view cube (faces, balls, rings)."""
        if not self.wuerfel_var.get():
            return False
        mx, my = self._wuerfel_mitte()
        return math.hypot(x - mx, y - my) <= WUERFEL_GROESSE * G.RING_FAKTOR + G.KUGEL_R + 3

    def _wuerfel_menue(self, e):
        """Right click on the cube: all standard views and the 45 degree views in one menu."""
        stil = dict(tearoff=0, bg=FARBEN["bg_mittel"], fg=FARBEN["cyan"],
                    activebackground=FARBEN["cyan"], activeforeground=FARBEN["bg_dunkel"])
        m = tk.Menu(self, **stil)
        for nm in G.MENUE_ANSICHTEN:
            if nm == "-":
                m.add_separator()
            else:
                m.add_command(label=tr("d3.vp." + nm), command=lambda n=nm: self.ansicht(n))
        self.app._menue_zeigen(m, e.x_root, e.y_root)

    def _ring_treffer(self, x, y):
        mx, my = self._wuerfel_mitte()
        return G.ring_treffer(mx, my, WUERFEL_GROESSE, x, y)

    def _pfeil_ausfuehren(self, key):
        k = self.kamera
        if key == "rechts":
            k.yaw = (round(k.yaw / 90.0) * 90.0 + 90.0) % 360.0
        elif key == "links":
            k.yaw = (round(k.yaw / 90.0) * 90.0 - 90.0) % 360.0
        elif key == "oben":
            k.pitch = min(90.0, k.pitch + 45.0)
        elif key == "unten":
            k.pitch = max(-90.0, k.pitch - 45.0)
        self.zeichne()

    # ---- manipulator ------------------------------------------------------
    def _manip_infos(self):
        if not self.app.auswahl:
            return {}
        z = self._manip_zentrum3()
        if z is None:
            return {}
        return S.achsen_info(self.kamera, z, *self._mitte())

    def _manip_zentrum3(self):
        """Manipulator origin: centre of the selection plus the user's offset (if any)."""
        z = S.auswahl_zentrum3(self.app.auswahl)
        if z is None:
            return None
        key = tuple(id(x) for x in self.app.auswahl)
        if key != self._manip_key:
            self._manip_key = key
            self._manip_off = (0.0, 0.0, 0.0)
        o = self._manip_off
        return (z[0] + o[0], z[1] + o[1], z[2] + o[2])

    def pivot_zuruecksetzen(self):
        self._manip_off = (0.0, 0.0, 0.0)
        self.info_var.set(tr("d3.msg.pivot_zentriert"))
        self.zeichne()

    def _manip_zeichnen(self):
        c = self.canvas
        infos = self._manip_infos()
        for name, i in infos.items():
            farbe = ACHSEN_FARBE[name]
            breit = 4 if name == self._achse else 2
            c.create_line(i["von"][0], i["von"][1], i["bis"][0], i["bis"][1], fill=farbe,
                          width=breit, tags="manip")
            ux, uy = i["dir"]
            bx, by = i["bis"]
            c.create_polygon(bx, by, bx - ux * 12 - uy * 5, by - uy * 12 + ux * 5,
                             bx - ux * 12 + uy * 5, by - uy * 12 - ux * 5, fill=farbe,
                             outline=farbe, tags="manip")
            c.create_text(bx + ux * 12, by + uy * 12, text=name.upper(), fill=farbe,
                          font=(UI_SCHRIFT, 9, "bold"), tags="manip")
        if infos:
            p = next(iter(infos.values()))["von"]
            hx, hy = p[0] + 18, p[1] + 18                  # pivot handle: click, then click the new origin
            c.create_oval(hx - 6, hy - 6, hx + 6, hy + 6, outline=FARBEN["orange"], width=2, tags="manip")
            c.create_line(hx - 3, hy, hx + 3, hy, fill=FARBEN["orange"], tags="manip")
            c.create_line(hx, hy - 3, hx, hy + 3, fill=FARBEN["orange"], tags="manip")
            c.create_rectangle(p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5, fill=FARBEN["gelb"],
                               outline=FARBEN["bg_dunkel"], tags="manip")

    # ------------------------------------------------------------------
    # modes: face, sketch, dimension
    # ------------------------------------------------------------------
    def _ebene(self):
        pl = self.zustand.get("plane")
        return pl["ebene"] if pl else G.BODEN_EBENE

    def modus_setzen(self, modus):
        if modus != "messen":
            self._messungen = []
        if modus not in BAU_PUNKTE and modus != "treppe":
            self.app.aktuelle_polylinie = []
            self.app.letzter_punkt = None
        elif modus == "treppe":
            self.app.letzter_punkt = None
        self._skiz = None
        self._platz = None
        self._modus = modus
        self.canvas.configure(cursor="tcross")
        self.info_var.set(tr("d3.modus." + modus))
        self.zeichne()

    def punkt_verschieben(self, kopie=False):
        """Moves (or copies) the selection from a base point to a target point; both points
        snap to corners, midpoints and centres (F3)."""
        if not [x for x in self.app.auswahl if hasattr(x, "verschieben")]:
            self.info_var.set(tr("d3.msg.verschieben_leer"))
            return
        self._verschiebe_kopie = bool(kopie)
        self._kopie_n = 0
        self._kopie_letzte = []                    # copies of the multiple copy (kept until ESC)
        self.modus_setzen("verschieben")
        self.info_var.set(tr("d3.modus.kopieren" if kopie else "d3.modus.verschieben"))

    def punkt_drehen(self):
        """ROTATE in 3D like in 2D: base point (snaps), then the angle with the mouse (direction
        base point -> mouse, seen from above) or typed in the input line; about the vertical
        axis through the base point."""
        if not [x for x in self.app.auswahl if hasattr(x, "drehen3") or hasattr(x, "drehen")]:
            self.info_var.set(tr("d3.msg.nichts_drehbar"))
            return
        self.modus_setzen("drehen")

    def _dreh_winkel(self, p0, q):
        """Angle in degrees (counter-clockwise seen from +Z) of the direction p0 -> q in the
        XY plane; with ORTHO in steps of 90 degrees. None if q lies above / below p0."""
        dx, dy = q[0] - p0[0], q[1] - p0[1]
        if math.hypot(dx, dy) < 1e-9:
            return None
        w = math.degrees(math.atan2(dy, dx))
        if self.app.ortho.get():
            w = round(w / 90.0) * 90.0
        return w

    def _drehen_fertig(self, p0, winkel):
        self.app._snapshot()
        n = S.drehen3d(self.app.auswahl, p0, S.ACHSEN["z"], winkel)
        self._skiz = None
        self._modus_ende()
        self.app.redraw()
        self.zeichne()
        if n:
            self.info_var.set(tr("d3.msg.gedreht", n=n, achse="Z", winkel="%g" % round(winkel, 2)))
        else:
            self.info_var.set(tr("d3.msg.nichts_drehbar"))

    def punkt_strecken(self):
        """STRETCH in 3D: base point, then the target point (or a typed distance). The axis
        is the dominant direction of the movement; the face of the selection on the side of
        the base point moves, large parts change their size (see szene3d.strecken)."""
        if not [x for x in self.app.auswahl if S.ist_raum(x)]:
            self.info_var.set(tr("d3.msg.strecken_leer"))
            return
        self.modus_setzen("strecken")

    def _strecken_parameter(self, p0, q):
        """(axis, side, distance) of a stretch from base point p0 towards q."""
        d = G.v_sub(q, p0)
        i = max(range(3), key=lambda k: abs(d[k]))
        bb = S.auswahl_bbox3([x for x in self.app.auswahl if S.ist_raum(x)])
        mitte = (bb[i] + bb[i + 3]) / 2.0 if bb else 0.0
        seite = 1 if p0[i] >= mitte else -1
        return i, seite, d[i]

    def _strecken_fertig(self, i, seite, delta):
        ziele = [x for x in self.app.auswahl if S.ist_raum(x)]
        self.app._snapshot()
        n_dehn, n_bew, n_fest = S.strecken(ziele, i, seite, delta)
        self._skiz = None
        self._modus_ende()
        self.app.redraw()
        self.zeichne()
        f = self.app._einh_faktor()
        if not (n_dehn or n_bew):
            self.info_var.set(tr("d3.msg.strecken_nichts"))
            return
        self.info_var.set(tr("d3.msg.gestreckt", achse="XYZ"[i], wert=f"{delta / f:.2f}",
                             einheit=self.app.einheit.get(), n=n_dehn, m=n_bew, k=n_fest))

    def _flaeche_umschalten(self):
        """Button "Pick face (work plane)": on = pick a face, the work plane stays until the button
        is pressed again (ESC and other tools do not end it); off = back to the ground plane."""
        if self.flaeche_var.get():
            self.modus_setzen("flaeche")
        else:
            if self._modus == "flaeche":
                self._modus_ende()
            self.ebene_zuruecksetzen()

    def ebene_zuruecksetzen(self):
        self.zustand["plane"] = None
        self.zustand["auto"] = False
        self.info_var.set(tr("d3.msg.ebene_boden"))
        self.zeichne()

    def _modus_ende(self):
        self._messungen = []
        if self._modus in BAU_PUNKTE or self._modus == "treppe":
            self.app.aktuelle_polylinie = []
            self.app.letzter_punkt = None
        self._modus = None
        self._skiz = None
        self.canvas.configure(cursor="crosshair")
        try:                                  # the basic tool of the toolbar falls back to "Selection"
            if self.app.aktives_werkzeug.get() in WERKZEUG_3D:
                self.app.aktives_werkzeug.set("auswahl")
        except Exception:
            pass

    def _raster_fang(self):
        try:
            if self.app.grid_snap.get():
                return float(self.app._zahl(self.app.fang_mm, 5.0)) or None
        except Exception:
            pass
        return None

    def _sichtbare(self):
        """Everything that is drawn / snapped: the elements plus the 3D content of visible references."""
        return self._eigene_sichtbar() + self._xref_kopien()

    def _eigene_sichtbar(self):
        return [x for x in self.app.elemente if self._sichtbar(x)]

    def _xref_kopien(self):
        aus = []
        for x in self.app.elemente:
            if isinstance(x, BlockReferenz) and self._sichtbar(x):
                aus.extend(x.welt3d())
        return aus

    def _waehlbar(self):
        """What can be clicked / framed: the elements and the (read-only) copies of references."""
        return self._sichtbare()

    def _echt_oder_none(self, el):
        return None if el is None else self._echt(el)

    @staticmethod
    def _echt(el):
        """A copy from a reference stands for the reference element itself."""
        return getattr(el, "xref_von", None) or el

    def _echte(self, liste):
        aus = []
        for el in liste:
            el = self._echt(el)
            if el not in aus:
                aus.append(el)
        return aus

    def _flaeche_unter(self, e):
        """Face of a body under the mouse -> (ebene, pts) or None."""
        r = S.flaeche_pick(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y)
        return (r[1], r[2]) if r else None

    def _fang_ebene(self, e, ebene, ausser=None):
        """Snap in the plane `ebene` -> ((x, y), kind, 3D point) or None. `ausser`: elements
        that are not snapped to (the ones being dragged)."""
        mx, my = self._mitte()
        elemente = [x for x in self._sichtbare() if not ausser or x not in ausser]

        def in_ebene(p):
            return abs(G.ebene_lokal(ebene, p)[2]) < 1e-3

        fp = (S.fang_suche(elemente, self.kamera, mx, my, e.x, e.y, 12.0, in_ebene, ebene)
              if self.app.osnap.get() else None)             # F3 / "OFANG" also applies in 3D
        if fp is not None:
            l = G.ebene_lokal(ebene, fp[0])
            return (l[0], l[1]), fp[1], fp[0]
        if self.app.osnap.get():
            # nothing lies IN the plane: snap to a point anywhere (e.g. a corner of a duct that is 40 mm
            # above the plate, or the plate edge while the plane is the duct top); the sketch point is
            # its projection onto the plane
            fp = S.fang_suche(elemente, self.kamera, mx, my, e.x, e.y, 12.0, None, ebene)
            if fp is not None:
                l = G.ebene_lokal(ebene, fp[0])
                return (l[0], l[1]), fp[1], G.ebene_punkt(ebene, l[0], l[1])
        p = S.punkt_auf_ebene(self.kamera, mx, my, e.x, e.y, ebene, self._raster_fang())
        if p is None:
            return None
        return p, "raster", G.ebene_punkt(ebene, p[0], p[1])

    def _fang_raum(self, e):
        """(3D point, kind) for dimensions: object snap anywhere, else the face under the
        mouse, else the work plane."""
        mx, my = self._mitte()
        fp = S.fang_suche(self._sichtbare(), self.kamera, mx, my, e.x, e.y) \
            if self.app.osnap.get() else None
        if fp is not None:
            return fp
        fl = self._flaeche_unter(e) if self.zustand.get("auto", True) else None
        ebene = fl[0] if fl else self._ebene()
        r = self._fang_ebene(e, ebene)
        return (r[2], r[1]) if r else None

    def _lokal_punkt(self, e, ebene=None):
        """Local point on the work plane under the mouse (object snap, then grid).
        With ORTHO (F8) lines, polylines and cable ducts are restricted to the local X or Y
        direction."""
        r = self._fang_skizze(e, ebene or self._ebene())
        return self._ortho_punkt(r[0]) if r else None

    def _fang_skizze(self, e, ebene):
        """_fang_ebene for the drawing tools; cable ducts snap to the centre line of other ducts."""
        return (self._kanal_fang(e, ebene) if self._modus == "kanal" else None) or self._fang_ebene(e, ebene)

    def _ortho_punkt(self, p):
        """Local point `p`, with ORTHO moved onto the local X or Y direction from the last point."""
        sk = self._skiz
        if (sk and self.app.ortho.get() and sk.get("pts")
                and sk["form"] in ("linie", "poly", "spline", "kanal")):
            q = sk["pts"][-1]
            if abs(p[0] - q[0]) >= abs(p[1] - q[1]):
                return (p[0], q[1])
            return (q[0], p[1])
        return p

    # ---- building tools (wall, room, door, window, opening, join walls) ----
    def _bau_punkt(self, e):
        """Corner point on the floor (Z = 0): object snap, then grid; ORTHO relative to the
        last point. -> ((x, y), kind, 3D point) or None."""
        pl = self.app.aktuelle_polylinie
        r = None
        if self.app.osnap.get() and pl:                 # points of the chain being drawn (close the room)
            mx, my = self._mitte()
            best = None
            for q in pl:
                s = self.kamera.proj((q[0], q[1], 0.0), mx, my)
                if s is not None:
                    d = math.hypot(s[0] - e.x, s[1] - e.y)
                    if d <= 12.0 and (best is None or d < best[0]):
                        best = (d, q)
            if best is not None:
                r = ((best[1][0], best[1][1]), "end", (best[1][0], best[1][1], 0.0))
        if r is None and self.app.osnap.get():
            # snap to ANY visible point (also wall tops, slab corners): only its plan position
            # (x, y) counts, like the corner you would pick in 2D
            fp = S.fang_suche(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y, 14.0)
            if fp is not None:
                r = ((fp[0][0], fp[0][1]), fp[1], fp[0])
        if r is None:
            r = self._fang_ebene(e, G.BODEN_EBENE)
        if r is None:
            return None
        p, art, p3 = r
        if self.app.ortho.get() and pl and art == "raster":
            q = pl[-1]
            p = (p[0], q[1]) if abs(p[0] - q[0]) >= abs(p[1] - q[1]) else (q[0], p[1])
            p3 = (p[0], p[1], 0.0)
        return p, art, p3

    def _bau_klick(self, e):
        m = self._modus
        app = self.app
        if m in BAU_PUNKTE or m == "treppe":
            r = self._bau_punkt(e)
            if r is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            app._zeichnen_werkzeug_anwenden(r[0][0], r[0][1])
            if m == "treppe":
                self.info_var.set(tr("msg.treppe.start" if app.letzter_punkt is None else "msg.treppe.richtung"))
                self.app.redraw()
            else:
                self.info_var.set(tr({"raum": "msg.raum.hinweis", "decke": "msg.decke.hinweis", "dach": "msg.dach.hinweis"}.get(m, "msg.wand.klick")))
            self.zeichne()
            return
        treffer = S.wand_treffer(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y)
        if treffer is None:
            self.info_var.set(tr("msg.wand.keine"))
            return
        wand, (x, y, _z) = treffer
        r = wand.naechstes_segment(x, y)
        i, j = wand._segmente()[r[1]]
        ax, ay = wand.punkte[i]
        bx, by = wand.punkte[j]
        pt = (ax + (bx - ax) * r[2], ay + (by - ay) * r[2])      # on the centre line
        if m == "wandverb":
            app._wand_verbinden_klick(pt)
        else:
            app._wand_oeffnung_klick(pt, m, wand)
        self.info_var.set(app.status.get())
        self.zeichne()

    def _bau_abschliessen(self):
        """Enter: ends the wall / closes the room (like Enter in 2D)."""
        if self._modus in BAU_PUNKTE and self.app.aktuelle_polylinie:
            self.app._polylinie_abschliessen()
            self.app.redraw()
            self.zeichne()
            return True
        return False

    def _treppe_vorschau(self):
        lp = self.app.letzter_punkt
        r = self._bau_punkt(self._maus) if self._maus else None
        if lp is None or r is None or math.hypot(r[0][0] - lp[0], r[0][1] - lp[1]) < 1e-6:
            return
        t = Treppe(lp[0], lp[1], math.degrees(math.atan2(r[0][1] - lp[1], r[0][0] - lp[0])),
                   **self.app._treppe_vorgabe())
        t._zbasis = etage_basis(self.app._ctx_liste(), self.app._etage) or 0.0
        gelb = FARBEN["gelb"]
        for nz in S.virtuelle_netze(t):
            for (i, j) in nz.kanten:
                self._linie(nz.punkte[i], nz.punkte[j], gelb, 1, (4, 3), "vorschau")

    def _bau_vorschau(self):
        pl = self.app.aktuelle_polylinie
        if not pl or not self._maus:
            return
        gelb = FARBEN["gelb"]
        r = self._bau_punkt(self._maus)
        pts = list(pl) + ([r[0]] if r else [])
        zb = etage_basis(self.app._ctx_liste(), self.app._etage) or 0.0     # floor level of the storey
        if self._modus == "wand" and len(pts) >= 2:
            try:
                w = Wand(pts, dicke=self.app._wand_dicke, ausrichtung=self.app._wand_ausrichtung,
                         hoehe=self.app._wand_hoehe, etage=self.app._etage)
                w._zbasis = zb
                for nz in S.virtuelle_netze(w):
                    for (i, j) in nz.kanten:
                        self._linie(nz.punkte[i], nz.punkte[j], gelb, 1, (4, 3), "vorschau")
            except Exception:
                pass
        z = zb
        if self._modus == "decke":
            z = zb + self.app._decke_hoehe
        if self._modus == "dach":
            z = zb + self.app._dach_vorgabe()["traufe"]
        self._polylinie([(x, y, z) for x, y in pts], gelb, 1, (4, 3), "vorschau",
                        self._modus in ("raum", "decke", "dach") and len(pts) >= 3)
        if self._modus == "dach" and len(pts) >= 3:
            try:
                dv = self.app._dach_vorgabe()
                dd = Dach(pts, neigung=dv["neigung"], spitz=dv["spitz"], firsthoehe=dv["firsthoehe"],
                          traufe=dv["traufe"], giebel=dv["giebel"], etage=self.app._etage)
                dd._zbasis = zb
                for nz in S.virtuelle_netze(dd):
                    for (i, j) in nz.kanten:
                        self._linie(nz.punkte[i], nz.punkte[j], gelb, 1, (4, 3), "vorschau")
            except Exception:
                pass
        if self._modus == "decke" and len(pts) >= 3:
            try:
                d = Decke(pts, art=self.app._decke_art, dicke=self.app._decke_dicke,
                          hoehe=self.app._decke_hoehe, etage=self.app._etage)
                d._zbasis = zb
                for nz in S.virtuelle_netze(d):
                    for (i, j) in nz.kanten:
                        self._linie(nz.punkte[i], nz.punkte[j], gelb, 1, (4, 3), "vorschau")
            except Exception:
                pass
        if r and len(pts) >= 2:
            a = pts[-2]
            f = self.app._einh_faktor()
            self._text3(((a[0] + r[0][0]) / 2, (a[1] + r[0][1]) / 2, 0.0),
                        f"{math.hypot(r[0][0] - a[0], r[0][1] - a[1]) / f:.2f} {self.app.einheit.get()}",
                        gelb, "vorschau")

    def _bau_eingabe(self, text):
        """Typed input for wall / room: 'x,y', '@dx,dy', 'length<angle' or a length in the
        direction of the mouse. -> True if used."""
        app = self.app
        f = app._einh_faktor()
        t = text.strip().lower()
        pl = app.aktuelle_polylinie
        try:
            if "<" in t and pl:
                l, w = t.split("<", 1)
                L, W = float(l.replace(",", ".")) * f, math.radians(float(w.replace(",", ".")))
                q = pl[-1]
                p = (q[0] + L * math.cos(W), q[1] + L * math.sin(W))
            else:
                rel = t.startswith("@")
                a = [v for v in re.split(r"[,;]\s*|\s+", t.lstrip("@")) if v]
                if len(a) == 1 and pl and self._maus:          # length in the mouse direction
                    r = self._bau_punkt(self._maus)
                    q = pl[-1]
                    dx, dy = (r[0][0] - q[0], r[0][1] - q[1]) if r else (1.0, 0.0)
                    d = math.hypot(dx, dy) or 1.0
                    L = float(a[0].replace(",", ".")) * f
                    p = (q[0] + dx / d * L, q[1] + dy / d * L)
                elif len(a) == 2:
                    x, y = float(a[0].replace(",", ".")) * f, float(a[1].replace(",", ".")) * f
                    if rel and pl:
                        x, y = pl[-1][0] + x, pl[-1][1] + y
                    p = (x, y)
                else:
                    raise ValueError
        except ValueError:
            self.info_var.set(tr("d3.msg.zahl"))
            return True
        app._zeichnen_werkzeug_anwenden(p[0], p[1])
        self.zeichne()
        return True

    def _raum_punkt(self, e):
        r = self._fang_raum(e)
        p = r[0] if r else None
        sk = self._skiz
        if (p is not None and sk and self.app.ortho.get() and len(sk.get("pts", ())) == 1
                and sk["form"] in ("bem", "messen", "verschieben", "strecken")):
            # ORTHO: only along the dominant coordinate axis from the first point
            q = sk["pts"][0]
            d = G.v_sub(p, q)
            i = max(range(3), key=lambda k: abs(d[k]))
            p = tuple(q[k] + (d[k] if k == i else 0.0) for k in range(3))
        return p

    def _hover_berechnen(self):
        """Face highlight + snap marker under the mouse (drawing modes only)."""
        e, m = self._maus, self._modus
        self._hover = None
        if e is None or m not in self.MODI:
            return
        h = {"fang": None, "flaeche": None}
        if m in BAU_OEFFNUNG or m == "wandverb":
            self._hover = h
            return
        if m in BAU_PUNKTE or m == "treppe":
            r = self._bau_punkt(e)
            if r:
                h["fang"] = (r[2], r[1])
            self._hover = h
            return
        erste = self._skiz is None
        if m in ("bem", "pivot", "messen", "verschieben", "strecken", "drehen"):
            h["fang"] = self._fang_raum(e)
            fl = self._flaeche_unter(e) if self.zustand.get("auto", True) else None
            h["flaeche"] = fl[1] if fl else None
        elif m == "flaeche":
            fl = self._flaeche_unter(e)
            h["flaeche"] = fl[1] if fl else None
        else:
            ebene = self._ebene()
            if erste and self.zustand.get("auto", True):
                fl = self._flaeche_unter(e)
                if fl:
                    ebene = fl[0]
                    h["flaeche"] = fl[1]
            r = self._fang_skizze(e, ebene)
            if r:
                h["fang"] = (r[2], r[1])
        self._hover = h

    @staticmethod
    def _ecken_von(elemente):
        """The 8 corners and 12 edge midpoints of the bounding box of each object
        (fixture points of a block)."""
        out = []
        for el in elemente:
            b = None
            if isinstance(el, Gruppe3D) and el.anker:     # block with an insertion point: that point first
                out.append(tuple(el.anker))
            if isinstance(el, Gruppe3D):          # block: ignore thin parts (door, handle, plate)
                if any(getattr(t, "bez", None) == "Gestell" for t in el.teile):   # cabinet: the outer shell
                    bs = [t.bbox3() for t in el.teile if getattr(t, "bez", None) in SCHR.HUELLE and t.bbox3()]
                else:
                    bs = [t.bbox3() for t in el.teile if t.bbox3()]
                    dick = [q for q in bs if min(q[3] - q[0], q[4] - q[1], q[5] - q[2]) >= 20.0]
                    bs = dick or bs
                if bs:
                    b = (min(q[0] for q in bs), min(q[1] for q in bs), min(q[2] for q in bs),
                         max(q[3] for q in bs), max(q[4] for q in bs), max(q[5] for q in bs))
            elif hasattr(el, "bbox3"):
                b = el.bbox3()
            if not b:
                continue
            for x in (b[0], b[3]):
                for y in (b[1], b[4]):
                    for z in (b[2], b[5]):
                        out.append((x, y, z))
            # midpoints of the 12 box edges (move / place: edge midpoint onto a snap point)
            mx, my, mz = (b[0] + b[3]) / 2.0, (b[1] + b[4]) / 2.0, (b[2] + b[5]) / 2.0
            for y in (b[1], b[4]):
                for z in (b[2], b[5]):
                    out.append((mx, y, z))
            for x in (b[0], b[3]):
                for z in (b[2], b[5]):
                    out.append((x, my, z))
            for x in (b[0], b[3]):
                for y in (b[1], b[4]):
                    out.append((x, y, mz))
        return out

    def _fang_marke(self, punkte):
        """Yellow snap marker(s) [(3D point, kind)] on the preview layer."""
        c = self.canvas
        for p, art in punkte:
            q = self.kamera.proj(p, *self._mitte())
            if q is None:
                continue
            x, y = q[0], q[1]
            f = FARBEN["gelb"]
            c.create_rectangle(x - 6, y - 6, x + 6, y + 6, outline=f, width=2, tags="vorschau")
            c.create_text(x + 10, y - 12, text=tr("d3.fang." + art), fill=f, anchor="w",
                          font=(UI_SCHRIFT, 8), tags="vorschau")

    def _achse_fang(self, d, mm):
        """OSNAP while moving along an axis: a corner/edge/centre of the selection snaps to the
        coordinate of a snap point of another object. -> (mm, [(point, kind)])"""
        if not self.app.osnap.get():
            return mm, []
        i = "xyz".index(d["achse"])
        auswahl = [x for x in self.app.auswahl if S.ist_raum(x)]
        if not auswahl:
            return mm, []
        rest = [x for x in self._sichtbare() if self._echt(x) not in self.app.auswahl]
        eigene = [(c, "end") for c in self._ecken_von([x for x in auswahl if S.ist_3d(x)])]
        andere = S.fang_kandidaten(rest)
        tol = 12.0 / max(self.kamera.skala, 1e-6)
        best, bd = None, tol
        for q, _a in eigene:
            q0 = q[i] - d.get("angewandt", 0.0)
            for pt, art in andere:
                cand = pt[i] - q0
                dd = abs(cand - mm)
                if dd < bd - 1e-9:
                    best, bd = (cand, pt, art), dd
        if best is None:
            return mm, []
        return best[0], [(best[1], best[2])]

    def _hover_zeichnen(self):
        c = self.canvas
        c.delete("hover")
        self._hover_berechnen()
        h = self._hover
        if not h:
            return
        if h["flaeche"]:
            self._polylinie(h["flaeche"], FARBEN["cyan"], 3, None, "hover", True)
        if h["fang"]:
            p, art = h["fang"]
            if art == "raster" and self._skiz and self.app.ortho.get():     # marker where the click lands
                eb = self._ebene()
                l = G.ebene_lokal(eb, p)
                p = G.ebene_punkt(eb, *self._ortho_punkt((l[0], l[1])), l[2])
            q = self.kamera.proj(p, *self._mitte())
            if q is None:
                return
            x, y = q[0], q[1]
            f = FARBEN["gelb"]
            if art in ("end", "achse"):
                c.create_rectangle(x - 5, y - 5, x + 5, y + 5, outline=f, width=2, tags="hover")
            elif art == "schnitt":
                c.create_line(x - 6, y - 6, x + 6, y + 6, fill=f, width=2, tags="hover")
                c.create_line(x - 6, y + 6, x + 6, y - 6, fill=f, width=2, tags="hover")
            elif art == "mitte":
                c.create_polygon(x, y - 6, x - 6, y + 5, x + 6, y + 5, outline=f, fill="",
                                 width=2, tags="hover")
            elif art == "zentrum":
                c.create_oval(x - 6, y - 6, x + 6, y + 6, outline=f, width=2, tags="hover")
                c.create_line(x - 9, y, x + 9, y, fill=f, tags="hover")
                c.create_line(x, y - 9, x, y + 9, fill=f, tags="hover")
            else:
                f = FARBEN["cyan"]
                c.create_line(x - 5, y, x + 5, y, fill=f, width=2, tags="hover")
                c.create_line(x, y - 5, x, y + 5, fill=f, width=2, tags="hover")
            c.create_text(x + 10, y - 12, text=tr("d3.fang." + art), fill=f, anchor="w",
                          font=(UI_SCHRIFT, 8), tags="hover")

    def _stil(self):
        try:
            kw = self.app._layer_daten()
            kw["staerke"] = None              # colour: as in the toolbar (default "By layer")
            return kw
        except Exception:
            return {}

    def _modus_klick(self, e):
        m = self._modus
        if m in BAU_MODI:
            self._bau_klick(e)
            return
        if m == "flaeche":
            r = S.flaeche_pick(self._sichtbare(), self.kamera,
                               *self._mitte(), e.x, e.y)
            if r is None:
                self.info_var.set(tr("d3.msg.keine_flaeche"))
                return
            _k, ebene, pts = r
            self.zustand["plane"] = {"ebene": ebene, "pts": pts}
            self.zustand["auto"] = not self.flaeche_var.get()      # button on: the picked plane is fixed
            self._modus_ende()
            self.info_var.set(tr("d3.msg.ebene_gesetzt"))
            self.zeichne()
        elif m == "kanal":
            self._kanal_klick(e)
        elif m == "kanalverb":
            self._kanal_verb_klick(e)
        elif m == "hutschiene":
            self._hutschiene_klick(e)
        elif m in self.SKIZZEN:
            sk = self._skiz
            if sk is None and self.zustand.get("auto", True):
                fl = self._flaeche_unter(e)           # draw directly on the face under the mouse
                if fl:
                    self.zustand["plane"] = {"ebene": fl[0], "pts": fl[1]}
            p = self._lokal_punkt(e)
            if p is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            if sk is None:
                self._skiz = {"form": m, "pts": [p], "maus": p}
                self.info_var.set(tr("d3.msg.skizze_" + m))
            elif m == "kreis":
                r = math.hypot(p[0] - sk["pts"][0][0], p[1] - sk["pts"][0][1])
                if r > 1e-6:
                    self._skizze_fertig("kreis", [sk["pts"][0][0], sk["pts"][0][1], r])
            elif m in ("bogen", "ellipse", "spline"):
                self._skizze_punkt(m, sk, p)
            elif m in ("rechteck", "linie"):
                q = sk["pts"][0]
                if m == "linie" and math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6:
                    self._skizze_fertig("linie", [q[0], q[1], p[0], p[1]])
                elif m == "rechteck" and abs(p[0] - q[0]) > 1e-6 and abs(p[1] - q[1]) > 1e-6:
                    self._skizze_fertig("rechteck", [q[0], q[1], p[0], p[1]])
            else:
                sk["pts"].append(p)
            self.zeichne()
        elif m == "pivot":
            p = self._raum_punkt(e)
            z = S.auswahl_zentrum3(self.app.auswahl)
            if p is None or z is None:
                self.info_var.set(tr("d3.msg.nichts_drehbar") if z is None else tr("d3.msg.keine_ebene"))
                return
            self._manip_key = tuple(id(x) for x in self.app.auswahl)
            self._manip_off = (p[0] - z[0], p[1] - z[1], p[2] - z[2])
            self._modus_ende()
            self.info_var.set(tr("d3.msg.pivot_ok"))
            self.zeichne()
        elif m == "text":
            if self.zustand.get("auto", True):
                fl = self._flaeche_unter(e)           # text lies on the face under the mouse
                if fl:
                    self.zustand["plane"] = {"ebene": fl[0], "pts": fl[1]}
            lp = self._lokal_punkt(e)
            if lp is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            self._text_setzen(lp)
        elif m == "messen":
            p = self._raum_punkt(e)
            if p is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            sk = self._skiz
            if sk is None:
                self._skiz = {"form": "messen", "pts": [p]}
                self.info_var.set(tr("d3.msg.mess_p2"))
            elif G.v_len(G.v_sub(p, sk["pts"][0])) > 1e-9:
                self._mess_fertig(sk["pts"][0], p)
        elif m == "verschieben":
            p = self._raum_punkt(e)
            if p is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            sk = self._skiz
            if sk is None:
                self._skiz = {"form": "verschieben", "pts": [p]}
                self.info_var.set(tr("d3.msg.verschieben_p2"))
            elif G.v_len(G.v_sub(p, sk["pts"][0])) > 1e-9:
                self._punkt_verschieben_fertig(G.v_sub(p, sk["pts"][0]))
            self.zeichne()
        elif m == "drehen":
            p = self._raum_punkt(e)
            if p is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            sk = self._skiz
            if sk is None:
                self._skiz = {"form": "drehen", "pts": [p]}
                self.info_var.set(tr("d3.msg.drehen_p2"))
            else:
                w = self._dreh_winkel(sk["pts"][0], p)
                if w is not None:
                    self._drehen_fertig(sk["pts"][0], w)
            self.zeichne()
        elif m == "strecken":
            p = self._raum_punkt(e)
            if p is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            sk = self._skiz
            if sk is None:
                self._skiz = {"form": "strecken", "pts": [p]}
                self.info_var.set(tr("d3.msg.strecken_p2"))
            elif G.v_len(G.v_sub(p, sk["pts"][0])) > 1e-9:
                self._strecken_fertig(*self._strecken_parameter(sk["pts"][0], p))
            self.zeichne()
        elif m == "bem":
            p = self._raum_punkt(e)
            if p is None:
                self.info_var.set(tr("d3.msg.keine_ebene"))
                return
            sk = self._skiz
            if sk is None:
                self._skiz = {"form": "bem", "pts": [p]}
                self.info_var.set(tr("d3.msg.bem_p2"))
            elif len(sk["pts"]) == 1:
                if G.v_len(G.v_sub(p, sk["pts"][0])) > 1e-6:
                    sk["pts"].append(p)
                    self.info_var.set(tr("d3.msg.bem_pos"))
            else:
                self._bem_fertig(self._bem_versatz(e, sk["pts"]))
            self.zeichne()

    def _punkt_verschieben_fertig(self, d):
        """Applies the move / copy by the vector d = (dx, dy, dz)."""
        ziele = [x for x in self.app.auswahl if hasattr(x, "verschieben")]
        self.app._snapshot()
        mehrfach = getattr(self, "_verschiebe_kopie", False)
        if mehrfach:                               # multiple copy: the originals stay selected
            neu = [deepcopy(x) for x in ziele]
            self.app.elemente.extend(neu)
            ziele = neu
            self._kopie_letzte = list(neu)
        for el in ziele:
            if S.ist_raum(el):
                el.verschieben(d[0], d[1], d[2])
            else:
                el.verschieben(d[0], d[1])
        if mehrfach:                               # base point stays: next click = next copy
            self._kopie_n = getattr(self, "_kopie_n", 0) + 1
            self.app.redraw()
            self.info_var.set(tr("d3.msg.kopie_mehrfach", n=self._kopie_n))
            return
        self._skiz = None
        self._modus_ende()
        self.app.redraw()
        f = self.app._einh_faktor()
        self.info_var.set(tr("d3.msg.verschoben_pkt", dx=f"{d[0] / f:.2f}", dy=f"{d[1] / f:.2f}",
                             dz=f"{d[2] / f:.2f}", einheit=self.app.einheit.get()))

    def _text_hoehe_vorgabe(self):
        h = self.zustand.get("text_h")
        if h:
            return h
        roh = 16.0 / max(self.kamera.skala, 1e-6)       # about 16 pixels high
        zehner = 10 ** math.floor(math.log10(roh))
        return min((1, 2, 5, 10), key=lambda m: abs(m * zehner - roh)) * zehner

    def _text_setzen(self, lp):
        """Text on the current work plane at the local point lp = (x, y)."""
        f = self.app._einh_faktor()
        dlg = TextDialog3D(self.app.root, "", self._text_hoehe_vorgabe(), 0.0, f,
                           self.app.einheit.get())
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return
        t, h, w = dlg.result
        self.zustand["text_h"] = h
        e = self._ebene()
        el = Text3D(G.ebene_punkt(e, lp[0], lp[1]), t, h, ebene=e, winkel=w, **self._stil())
        self.app._snapshot()
        self.app.elemente.append(el)
        self.app.auswahl = [el]
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.text_fertig"))

    def text_bearbeiten(self, el):
        f = self.app._einh_faktor()
        dlg = TextDialog3D(self.app.root, el.inhalt, el.hoehe, el.winkel, f, self.app.einheit.get())
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return
        self.app._snapshot()
        el.inhalt, el.hoehe, el.winkel = dlg.result
        self.app.redraw()
        self.zeichne()

    def _mess_text3(self, p1, p2):
        f = self.app._einh_faktor()
        d = G.v_sub(p2, p1)
        def z(v):
            t = f"{abs(v) / f:.3f}"
            return t.replace(".", ",") if self.app.dezimalkomma.get() else t
        return (z(G.v_len(d)), z(d[0]), z(d[1]), z(d[2]))

    def _mess_fertig(self, p1, p2):
        a, dx, dy, dz = self._mess_text3(p1, p2)
        self._messungen.append((p1, p2, a))
        self._skiz = None
        self.info_var.set(tr("d3.msg.mess_ok", a=a, dx=dx, dy=dy, dz=dz,
                             einheit=self.app.einheit.get()))
        try:
            self.app.status.set(self.info_var.get())
        except Exception:
            pass
        self.zeichne()

    def _bem_versatz(self, e, pts):
        """Offset vector of a dimension: mouse point in the plane through p1 that faces the camera."""
        p1, p2 = pts[0], pts[1]
        o, d = self.kamera.strahl(e.x, e.y, *self._mitte())
        f = self.kamera.basis()[2]
        nenner = G.v_dot(d, f)
        if abs(nenner) < 1e-9:
            return (0.0, 0.0, 0.0)
        t = G.v_dot(G.v_sub(p1, o), f) / nenner
        q = G.v_add(o, G.v_mul(d, t))
        off = G.v_sub(q, p1)
        ax = G.v_norm(G.v_sub(p2, p1))
        off = G.v_sub(off, G.v_mul(ax, G.v_dot(off, ax)))
        return off

    def _bem_fertig(self, versatz):
        p1, p2 = self._skiz["pts"][0], self._skiz["pts"][1]
        self.app._snapshot()
        b = Bemassung3D(p1, p2, versatz, faktor=self.app._einh_faktor(), **self._stil())
        self.app.elemente.append(b)
        self.app.auswahl = [b]
        self._skiz = None
        self.app.redraw()
        self.info_var.set(tr("d3.msg.bem_fertig", wert=b.wert_text(), einheit=self.app.einheit.get()))

    # ---- cable ducts (3D prisms on the work plane) ------------------------
    def _kanal_masse(self):
        b, h = self.zustand.get("kanal") or (self.app._kanal_breite, self.app._kanal_hoehe)
        return b, h

    def _kanal_koerper(self, ebene, punkte, art, breite, hoehe, schraffur=None):
        daten = self.app._kanal_layer_daten()
        kanal = {"art": art, "breite": breite}
        if (self.app._kanal_schraffur if schraffur is None else schraffur) == "zart":
            kanal["schraffur"] = "zart"              # the only hatch of 3D ducts
        return Koerper3D("prisma", profil=punkte, z0=0.0, hoehe=hoehe, ebene=ebene,
                         bez=tr("kanal.bez." + art), kanal=kanal, **daten)

    def _kanal_gerade(self, ebene, ausser=()):
        """Straight ducts lying in the work plane, in its coordinates: [(p1, p2, width)]."""
        out = []
        for el in self._sichtbare():
            if not S.ist_3d(el) or any(el is x for x in ausser):
                continue
            for k in el.koerper():
                r = kanal_aus_koerper(k)
                if r is None:
                    continue
                e = k.ebene or (0.0, 0.0, k.z0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
                a, b = (G.ebene_lokal(ebene, G.ebene_punkt(e, *p)) for p in r[:2])
                if abs(a[2]) < 1e-3 and abs(b[2]) < 1e-3:
                    out.append(((a[0], a[1]), (b[0], b[1]), r[2]))
        return out

    def _kanal_kette(self, punkte, geschlossen=False):
        """Pieces [(a, b)] of the chain, like in 2D: tool "Cable duct (cabinet)" without overlap (also
        with the ducts already there), tool "Cable duct" with overlapping corners."""
        b = self._kanal_masse()[0]
        mitte = kanal_versatz(punkte, self.zustand.get("kanal_ausr", "mitte"), b, geschlossen)
        if self.app.aktives_werkzeug.get() == "kanal_sk":
            eigene = (self._skiz or {}).get("koerper", [])
            ebene = self._ebene()
            # horizontal direction in the coordinates of the plane (floor / roof: world X)
            u, v, n = G.ebene_basis(ebene)
            wr = (1.0, 0.0, 0.0) if abs(n[2]) > 0.999 else G.v_norm(G.v_cross((0.0, 0.0, 1.0), n))
            return kanal_kette_schrank(mitte, b, geschlossen, self._kanal_gerade(ebene, eigene),
                                       (G.v_dot(wr, u), G.v_dot(wr, v)))
        return kanal_kette(mitte, b, geschlossen)

    def _kanal_fang(self, e, ebene):
        """Object snap (mode "Midpoint") on the centre line of other ducts in the plane and on the
        start of the chain being drawn, same rules as in 2D -> like _fang_ebene, or None."""
        modi = self.app.osnap_modi
        if not (self.app.osnap.get() and modi["mittelpunkt"].get()):
            return None
        maus = S.punkt_auf_ebene(self.kamera, *self._mitte(), e.x, e.y, ebene)
        if maus is None:
            return None
        sk = self._skiz or {}
        zug, eigene = sk.get("pts", []), sk.get("koerper", [])
        b, rand = self._kanal_masse()[0], 12.0 / self.kamera.skala
        kand = []
        if len(zug) >= 3:
            kand.append(kanal_fang_anfang(zug, self._kanal_kette(zug)[0], b, maus, rand))
        if self.zustand.get("kanal_ausr", "mitte") == "mitte":
            for p1, p2, w in self._kanal_gerade(ebene, eigene):
                r = kanal_fang(p1, p2, w, maus, zug[-1] if zug else None, rand)
                if r is not None and (r[2] != "lot" or modi["lot"].get()):
                    kand.append(r)
        kand = [k for k in kand if k is not None]
        if not kand:
            return None
        kanaele = [x for x in self._sichtbare() if getattr(x, "kanal", None)]
        andere = self._fang_ebene(e, ebene, kanaele)           # points of other objects win
        if andere is not None and andere[1] != "raster":
            return andere
        x, y, art = min(kand, key=lambda k: math.hypot(k[0] - maus[0], k[1] - maus[1]))
        return (x, y), {"mittelpunkt": "mitte"}.get(art, art), G.ebene_punkt(ebene, x, y)

    def _kanal_schliesst(self, p):
        """The point closes the duct chain being drawn."""
        return bool(self.app.osnap.get() and self.app.osnap_modi["mittelpunkt"].get()
                    and kanal_schluss(self._skiz["pts"], self._kanal_masse()[0], p))

    def _kanal_klick(self, e):
        """Each click after the first creates one straight duct piece (chain)."""
        sk = self._skiz
        if sk is None and self.zustand.get("auto", True):
            r = S.flaeche_pick(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y)
            if r:
                if getattr(r[0], "kanal", None) and r[0].ebene:
                    # clicked on another duct: the new duct lies in the SAME plane as that one (next to it,
                    # on the plate) and not on its top face 40 mm above the plate
                    self.zustand["plane"] = {"ebene": tuple(r[0].ebene), "pts": r[2]}
                else:
                    self.zustand["plane"] = {"ebene": r[1], "pts": r[2]}
        p = self._lokal_punkt(e)
        if p is None:
            self.info_var.set(tr("d3.msg.keine_ebene"))
            return
        if sk is None:
            self.app._kanal_layer_sicherstellen()
            self._skiz = {"form": "kanal", "pts": [p], "maus": p, "koerper": []}
            self.info_var.set(tr("d3.msg.kanal_weiter"))
        else:
            q = sk["pts"][-1]
            if math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6:
                b, h = self._kanal_masse()
                self.app._snapshot()
                zu = self._kanal_schliesst(p)
                if zu:
                    sk["pts"][0] = p                       # start moves along its own line: flush corner
                else:
                    sk["pts"].append(p)
                kette = self._kanal_kette(sk["pts"], zu)
                for alt in sk.get("koerper", []):          # chain is rebuilt: corners butt-joined
                    if alt in self.app.elemente:
                        self.app.elemente.remove(alt)
                neu = [self._kanal_koerper(self._ebene(), kanal_rechteck(a, c, b), "gerade", b, h)
                       for a, c in kette]
                self.app.elemente.extend(neu)
                sk["koerper"] = neu
                self.app.auswahl = [neu[-1]]
                if zu:
                    self._skiz = None                      # frame closed: next click starts a new chain
                self.app.redraw()
        self.zeichne()

    def _kanal_verb_klick(self, e):
        """Connect two duct bodies: click duct 1, then duct 2 -> fitting body."""
        k = S.pick([x for x in self.app.elemente if self._sichtbar(x)], self.kamera,
                   *self._mitte(), e.x, e.y)
        if k is None or kanal_aus_koerper(k) is None:
            self.info_var.set(tr("msg.kanal.keiner"))
            return
        sk = self._skiz
        if sk is None:
            self._skiz = {"form": "kanalverb", "pts": [], "el": k}
            self.app.auswahl = [k]
            self.info_var.set(tr("msg.kanal.verb_zweite"))
            self.app.redraw()
            self.zeichne()
            return
        a = sk["el"]
        if k is a:
            self.info_var.set(tr("msg.kanal.verb_andere"))
            return
        self._skiz = None
        if not k.ebene or not a.ebene or any(abs(x - y) > 1e-6 for x, y in zip(a.ebene, k.ebene)):
            self.info_var.set(tr("msg.kanal.andere_ebene"))
            self.zeichne()
            return
        ka, kb = kanal_aus_koerper(a), kanal_aus_koerper(k)
        r = kanal_formstueck(ka, kb)
        if r is None:
            self.info_var.set(tr("msg.kanal.kein_formstueck"))
            self.zeichne()
            return
        neu = self._kanal_koerper(a.ebene, r["punkte"], r["art"], r["breite"], max(a.hoehe, k.hoehe),
                                  a.kanal.get("schraffur", ""))
        self.app._snapshot()
        self.app.elemente.append(neu)
        self.app.auswahl = [neu]
        self.app.redraw()
        self.info_var.set(tr("msg.kanal.formstueck_" + r["art"]))
        self.zeichne()

    def xref_starten(self):
        """Attach a drawing (e.g. a cabinet sheet of the project) as an external reference: choose the
        file, then click the insertion point on the floor (snaps like a placed body); the reference
        hangs on the mouse as a preview."""
        if not self.app.xref_datei_waehlen():
            return
        self._xref_platzieren()

    def _xref_platzieren(self):
        """Starts placing the reference whose file the app has remembered (`_xref_neu_pfad`)."""
        pfad = self.app._xref_neu_pfad
        vor = XrefElement(0.0, 0.0, pfad, pfad_abs=os.path.abspath(pfad))
        vor._laden(erzwingen=True)
        self._modus_ende()
        self._platz = {"art": "xref", "par": None, "z": 0.0, "maus": self._maus,
                       "xref": vor}
        self.info_var.set(tr("d3.modus.xref"))
        self.zeichne()

    def _xref_vorschau(self, pl, p):
        off = (p[0], p[1], 0.0)
        for _el, nz in S.koerper_netze(pl["xref"].welt3d()):
            for (i, j) in nz.kanten:
                self._linie(G.v_add(nz.punkte[i], off), G.v_add(nz.punkte[j], off),
                            FARBEN["gelb"], 1, (4, 3), "vorschau")

    def block_platzieren(self):
        """The 3D block chosen in the block browser hangs on the mouse and is put down with a click:
        on a face, a top-hat rail (next to the blocks already there) or the floor. Blocks without 3D
        content are placed in the 2D view."""
        d = self.app._wartender_block()
        if d is None:
            return
        rein = S.ist_3d_block(d)
        teile = [S.block_gruppe(d)] if rein else [deepcopy(x) for x in d.elemente if S.ist_raum(x)]
        if not teile:
            return
        self._modus_ende()
        bs = [b for b in (x.bbox3() for x in teile if S.ist_3d(x)) if b]
        self._platz = {"art": "block", "par": None, "z": 0.0, "maus": self._maus, "rein": rein,
                       "kopie": teile, "ref": (0.0, 0.0, 0.0), "lage": None, "gedreht": teile,
                       "breite": (min(b[0] for b in bs), max(b[3] for b in bs)) if bs else (0.0, 0.0),
                       "hoehe": S.schienen_hoehe(teile[0]) if rein else None, "merker": {},
                       "reihe": teile[0].bbox3()[1::3] if rein and S.reihen_geraet(teile[0]) else None}
        self.info_var.set(tr("d3.modus.block"))
        self.zeichne()

    def _block_pos(self, e, pl):
        """Position of the block being placed; turns the preview to match the face / rail under the
        mouse. -> (point or None, on a rail, snap marks)"""
        r = None
        if pl["rein"] and self.zustand.get("auto", True):
            if pl["reihe"] and self.app.osnap.get():              # tall devices: flush side by side
                r = S.nachbar_ablage(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y, pl["breite"],
                                     pl["reihe"], self.app.block_bibliothek.get, pl["merker"])
            r = r or S.block_ablage(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y, pl["breite"],
                                    self._raster_fang(), 12.0 if self.app.osnap.get() else 0.0, pl["hoehe"])
        if r is None:
            p, u, v, schiene, marke = self._bodenpunkt(e), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), False, None
        else:
            p, u, v, schiene, marke = r
        if pl["lage"] != (u, v):
            pl["lage"] = (u, v)
            achse, w = G.drehung_aus_basis(u, v)
            pl["gedreht"] = pl["kopie"]
            if w:
                pl["gedreht"] = [deepcopy(x) for x in pl["kopie"]]
                for x in pl["gedreht"]:
                    x.drehen3((0.0, 0.0, 0.0), achse, w)
        return p, schiene, [(marke, "end")] if marke else []

    def _hutschiene_klick(self, e):
        """Top-hat rail: click the upper duct, then the lower one (parallel ducts on the same plate)
        -> rail centred in the gap, as long as the ducts."""
        vis = self._sichtbare()
        r = S.flaeche_pick(vis, self.kamera, *self._mitte(), e.x, e.y)      # face (also the inside of a duct)
        k = r[0] if r else None
        if not (isinstance(k, Koerper3D) and k.kanal and k.ebene):
            k = S.pick(vis, self.kamera, *self._mitte(), e.x, e.y)           # else: nearest edge
        if not (isinstance(k, Koerper3D) and k.kanal and k.ebene):
            self.info_var.set(tr("msg.hutschiene.kein_kanal"))
            return
        sk = self._skiz
        if sk is None:
            self._skiz = {"form": "hutschiene", "pts": [], "el": k}
            self.app.auswahl = [k]
            self.info_var.set(tr("msg.hutschiene.zweiter"))
            self.app.redraw()
            self.zeichne()
            return
        if k is sk["el"]:
            self.info_var.set(tr("msg.hutschiene.kein_kanal"))
            return
        self._skiz = None
        res = HUT.hutschiene_parameter(sk["el"], k)
        if isinstance(res, str):
            self.app.auswahl = []
            self.app.redraw()
            self.info_var.set(tr("msg.hutschiene." + res))
            self.zeichne()
            return
        koerper = Koerper3D("prisma", HUT.PROFIL, 0.0, res["laenge"], bez=HUT.BEZ,
                            glatt=HUT.GLATT, ebene=res["ebene"], **self._stil())
        self.app._snapshot()
        self.app.elemente.append(koerper)
        self.app.auswahl = [koerper]
        self.app.redraw()
        self.info_var.set(tr("msg.hutschiene.erzeugt"))
        self.zeichne()

    def _skizze_fertig(self, form, daten):
        self.app._snapshot()
        sk = Skizze3D({"poly": "polylinie"}.get(form, form), self._ebene(), daten, **self._stil())
        self.app.elemente.append(sk)
        self.app.auswahl = [sk]
        self._skiz = None
        self.app.redraw()
        self.info_var.set(tr("d3.msg.skizze_fertig"))

    def _skizze_punkt(self, m, sk, p):
        """Next point of an arc (start, point on the arc, end), an ellipse (centre, end of the
        first axis, point fixing the second axis) or a spline (any number of points, Enter ends)."""
        pts = sk["pts"]
        if m == "spline":
            if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-6:
                pts.append(p)
            return
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) <= 1e-6:
            return
        pts.append(p)
        if m == "bogen":
            if len(pts) < 3:
                self.info_var.set(tr("d3.msg.skizze_bogen_p3"))
                return
            if G.bogen_3punkt_profil(pts[0], pts[1], pts[2]):
                self._skizze_fertig("bogen", [v for q in pts[:3] for v in (q[0], q[1])])
            else:
                del pts[2]
                self.info_var.set(tr("d3.msg.skizze_kollinear"))
            return
        if len(pts) < 3:                                           # ellipse
            self.info_var.set(tr("d3.msg.skizze_ellipse_p3"))
            return
        c, p1, p2 = pts[0], pts[1], pts[2]
        a = math.hypot(p1[0] - c[0], p1[1] - c[1])
        ux, uy = (p1[0] - c[0]) / a, (p1[1] - c[1]) / a
        b = abs(-(p2[0] - c[0]) * uy + (p2[1] - c[1]) * ux)
        if b < 1e-6:
            del pts[2]
            self.info_var.set(tr("d3.msg.skizze_kollinear"))
            return
        self._skizze_fertig("ellipse", [c[0], c[1], a, b, math.degrees(math.atan2(uy, ux)) % 360.0])

    def _skizze_abschliessen(self):
        """Enter: closes a polyline sketch / ends a spline."""
        sk = self._skiz
        if self._platz is not None and self._platz.get("phase") == "mass":
            self._masse_eingabe("")                      # Enter without sizes: the dialog
            return
        if self._bau_abschliessen():
            return
        if sk and sk["form"] == "spline" and len(sk["pts"]) >= 2:
            self._skizze_fertig("spline", [list(p) for p in sk["pts"]])
            self.zeichne()
            return
        if sk and sk["form"] == "poly" and len(sk["pts"]) >= 3:
            self._skizze_fertig("poly", [list(p) for p in sk["pts"]])
            self.zeichne()
        elif sk is None and self.wert_var.get().strip():
            self.wert_anwenden()

    def _vorschau_zeichnen(self):
        sk, m = self._skiz, self._modus
        gelb = FARBEN["gelb"]
        if m in BAU_PUNKTE:
            self._bau_vorschau()
            return
        if m == "treppe":
            self._treppe_vorschau()
            return
        if self._platz is not None and self._platz.get("maus"):
            pl = self._platz
            p, fang = self._platz_pos(pl["maus"], pl)
            if p is not None:
                self._fang_marke(fang)
                if pl["art"] == "xref":
                    self._xref_vorschau(pl, p)
                    koerper = []
                elif pl.get("kopie"):
                    koerper = [b for b in self._kopie_bilden(pl, p) if hasattr(b, "netz") or hasattr(b, "netze")]
                elif pl["par"] is None:                 # cabinet / plate / busbar: only the point
                    koerper = []
                else:
                    koerper = [koerper_bauen(pl["art"], pl["par"], p[0], p[1], p[2])]
                if pl.get("neu") and pl["par"] is None:                  # insertion point = mouse: mark it clearly
                    for d in ((60, 0, 0), (0, 60, 0), (0, 0, 60)):
                        self._linie(G.v_sub(p, d), G.v_add(p, d), FARBEN["orange"], 2, None, "vorschau")
                for body in koerper:
                    for nz in (body.netze() if hasattr(body, "netze") else [body.netz()]):
                        for (i, j) in nz.kanten:
                            self._linie(nz.punkte[i], nz.punkte[j], gelb, 1, (4, 3), "vorschau")
        if not sk or not self._maus or sk["form"] == "kanalverb":
            return
        if sk["form"] == "verschieben":
            q = self._raum_punkt(self._maus)
            if q:
                d = G.v_sub(q, sk["pts"][0])
                self._linie(sk["pts"][0], q, gelb, 1, (4, 3), "vorschau")
                for el in self.app.auswahl:
                    if S.ist_3d(el):
                        for nz in el.netze():
                            for (i, j) in nz.kanten:
                                self._linie(G.v_add(nz.punkte[i], d), G.v_add(nz.punkte[j], d),
                                            gelb, 1, (4, 3), "vorschau")
                self._text3(G.v_mul(G.v_add(sk["pts"][0], q), 0.5),
                            f"{G.v_len(d) / self.app._einh_faktor():.2f} {self.app.einheit.get()}",
                            gelb, "vorschau")
            return
        if sk["form"] == "drehen":
            q = self._raum_punkt(self._maus)
            if q:
                p0 = sk["pts"][0]
                self._linie(p0, q, gelb, 1, (4, 3), "vorschau")
                w = self._dreh_winkel(p0, q)
                if w is not None:
                    for el in self.app.auswahl:
                        if not (hasattr(el, "drehen3") or hasattr(el, "drehen")):
                            continue
                        k = deepcopy(el)
                        if hasattr(k, "drehen3"):
                            k.drehen3(p0, S.ACHSEN["z"], w)
                        else:
                            k.drehen(p0[0], p0[1], w)
                        if S.ist_3d(k):
                            for nz in k.netze():
                                for (i, j) in nz.kanten:
                                    self._linie(nz.punkte[i], nz.punkte[j], gelb, 1, (4, 3), "vorschau")
                        else:
                            for zug, geschl in S.zuege3(k):
                                self._polylinie(zug, gelb, 1, (4, 3), "vorschau", geschl)
                    self._text3(q, f"{w:.2f}°", gelb, "vorschau")
            return
        if sk["form"] == "strecken":
            q = self._raum_punkt(self._maus)
            if q:
                i, seite, delta = self._strecken_parameter(sk["pts"][0], q)
                kopien = [deepcopy(x) for x in self.app.auswahl if S.ist_raum(x)]
                S.strecken(kopien, i, seite, delta)
                self._linie(sk["pts"][0], q, gelb, 1, (4, 3), "vorschau")
                for el in kopien:
                    for nz in (el.netze() if S.ist_3d(el) else []):
                        for (a, b) in nz.kanten:
                            self._linie(nz.punkte[a], nz.punkte[b], gelb, 1, (4, 3), "vorschau")
                self._text3(G.v_mul(G.v_add(sk["pts"][0], q), 0.5),
                            f"{'XYZ'[i]}: {delta / self.app._einh_faktor():+.2f} {self.app.einheit.get()}",
                            gelb, "vorschau")
            return
        if sk["form"] == "messen":
            q = self._raum_punkt(self._maus)
            if q:
                self._linie(sk["pts"][0], q, gelb, 1, (4, 3), "vorschau")
                self._text3(G.v_mul(G.v_add(sk["pts"][0], q), 0.5),
                            self._mess_text3(sk["pts"][0], q)[0], gelb, "vorschau")
            return
        if sk["form"] == "bem":
            pts = sk["pts"]
            if len(pts) == 1:
                q = self._raum_punkt(self._maus)
                if q:
                    self._linie(pts[0], q, gelb, 1, (4, 3), "vorschau")
            elif len(pts) == 2:
                v = self._bem_versatz(self._maus, pts)
                b = Bemassung3D(pts[0], pts[1], v, faktor=self.app._einh_faktor())
                for zug in b.zuege3():
                    self._polylinie(zug, gelb, 1, (4, 3), "vorschau")
                self._text3(b.text_pos3(), b.wert_text(), gelb, "vorschau")
            return
        p = self._lokal_punkt(self._maus)
        if p is None:
            return
        e = self._ebene()
        q0 = sk["pts"][0]
        if sk["form"] == "kanal":
            q = sk["pts"][-1]
            if math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6:
                b, h = self._kanal_masse()
                zu = self._kanal_schliesst(p)
                kette = self._kanal_kette([p] + sk["pts"][1:] if zu else sk["pts"] + [p], zu)
                prof = kanal_rechteck(kette[-1][0], kette[-1][1], b)
                self._polylinie([G.ebene_punkt(e, x, y) for x, y in prof], gelb, 1, (4, 3), "vorschau", True)
                self._polylinie([G.ebene_punkt(e, x, y, h) for x, y in prof], gelb, 1, (4, 3), "vorschau", True)
            return
        if sk["form"] == "kreis":
            r = math.hypot(p[0] - q0[0], p[1] - q0[1])
            prof = G.kreis_profil(q0[0], q0[1], r, 32)
            self._polylinie([G.ebene_punkt(e, x, y) for x, y in prof], gelb, 1, (4, 3), "vorschau", True)
        elif sk["form"] == "linie":
            self._linie(G.ebene_punkt(e, q0[0], q0[1]), G.ebene_punkt(e, p[0], p[1]), gelb, 1,
                        (4, 3), "vorschau")
        elif sk["form"] == "rechteck":
            prof = G.rechteck_profil(q0[0], q0[1], p[0], p[1])
            self._polylinie([G.ebene_punkt(e, x, y) for x, y in prof], gelb, 1, (4, 3), "vorschau", True)
        elif sk["form"] == "bogen":
            prof = G.bogen_3punkt_profil(q0, sk["pts"][1], p) if len(sk["pts"]) >= 2 else []
            if not prof:
                prof = [q0, p] if len(sk["pts"]) < 2 else [q0, sk["pts"][1], p]
            self._polylinie([G.ebene_punkt(e, x, y) for x, y in prof], gelb, 1, (4, 3), "vorschau")
        elif sk["form"] == "ellipse":
            a = math.hypot(sk["pts"][-1][0] - q0[0], sk["pts"][-1][1] - q0[1]) if len(sk["pts"]) >= 2 else 0
            if len(sk["pts"]) < 2 or a < 1e-6:
                self._linie(G.ebene_punkt(e, q0[0], q0[1]), G.ebene_punkt(e, p[0], p[1]), gelb, 1,
                            (4, 3), "vorschau")
            else:
                p1 = sk["pts"][1]
                ux, uy = (p1[0] - q0[0]) / a, (p1[1] - q0[1]) / a
                b = abs(-(p[0] - q0[0]) * uy + (p[1] - q0[1]) * ux)
                if b > 1e-6:
                    sk_el = Skizze3D("ellipse", e, [q0[0], q0[1], a, b, math.degrees(math.atan2(uy, ux))])
                    self._polylinie([G.ebene_punkt(e, x, y) for x, y in sk_el.profil()], gelb, 1,
                                    (4, 3), "vorschau", True)
        elif sk["form"] == "spline":
            pts = sk["pts"] + [p]
            prof = Skizze3D("spline", e, [list(q) for q in pts]).profil() or pts
            self._polylinie([G.ebene_punkt(e, x, y) for x, y in prof], gelb, 1, (4, 3), "vorschau")
        else:
            pts = [G.ebene_punkt(e, x, y) for x, y in sk["pts"] + [p]]
            self._polylinie(pts, gelb, 1, (4, 3), "vorschau")

    # ------------------------------------------------------------------
    # mouse: selection, cube, manipulator
    # ------------------------------------------------------------------
    def _bodenpunkt(self, e, z=0.0):
        p = self.kamera.auf_ebene(e.x, e.y, *self._mitte(), z)
        if p is None:
            return None
        r = self._raster_fang()
        if r:
            p = (round(p[0] / r) * r, round(p[1] / r) * r, p[2])
        return p

    def _wartendes_platzieren(self):
        """Reference or 3D block chosen elsewhere (dialog, block browser, 2D view): place it here."""
        if self._platz is not None or self._modus:
            return
        if (getattr(self.app, "_xref_neu_pfad", None)
                and getattr(self.app, "_block_einfuege_name", None) == "__xref__"):
            self._xref_platzieren()
        else:
            self.block_platzieren()

    def on_klick(self, e):
        self.canvas.focus_set()
        self._wartendes_platzieren()
        if self._platz is not None:
            self._platz_klick(e)
            return
        if self.wuerfel_var.get():
            mx, my = self._wuerfel_mitte()
            name = (G.kugel_treffer(mx, my, WUERFEL_GROESSE, e.x, e.y)         # balls, then faces
                    or G.wuerfel_treffer(self.kamera, mx, my, WUERFEL_GROESSE, e.x, e.y))
            ring = None if name else self._ring_treffer(e.x, e.y)   # faces first, rings outside
            if ring:
                r = G.wuerfel_ringe(mx, my, WUERFEL_GROESSE)[ring]
                self._drag = {"art": "wuerfel", "x": e.x, "y": e.y, "bewegt": False,
                              "name": None, "ring": ring, "r": r,
                              "w": G.ring_winkel(r, e.x, e.y),
                              "schritt": G.ring_schritt(r, e.x, e.y, ring)}
                self.zeichne()
                return
            if name or math.hypot(e.x - mx, e.y - my) <= WUERFEL_GROESSE * 1.3:
                self._drag = {"art": "wuerfel", "x": e.x, "y": e.y, "bewegt": False,
                              "name": name, "ring": None}
                return
        if self._modus:
            self._modus_klick(e)
            return
        infos = self._manip_infos()
        if infos:
            o = next(iter(infos.values()))["von"]
            if abs(e.x - (o[0] + 18)) <= 8 and abs(e.y - (o[1] + 18)) <= 8:
                self.modus_setzen("pivot")
                return
        achse = S.manip_treffer(infos, e.x, e.y)
        if achse:
            self._drag = {"art": "manip", "achse": achse, "x": e.x, "y": e.y, "info": infos[achse],
                          "mm": 0.0, "bewegt": False}
            self._achse = achse
            return
        el = self._echt_oder_none(S.pick(self._waehlbar(), self.kamera,
                    *self._mitte(), e.x, e.y))
        if el is None:
            # empty space: drag = selection window (like 2D), plain click = deselect
            self._drag = {"art": "rahmen", "x": e.x, "y": e.y, "bewegt": False,
                          "add": bool(e.state & 0x5)}
            return
        elif bool(e.state & 0x5):                 # Shift / Ctrl: toggle
            if el in self.app.auswahl:
                self.app.auswahl.remove(el)
            else:
                self.app.auswahl.append(el)
        else:
            einzeln = None
            if el in self.app.auswahl and len(self.app.auswahl) > 1:
                einzeln = el                        # a click without dragging narrows it down to this one
            else:
                self.app.auswahl = [el]
            ebene = self._ebene()
            r = self._fang_ebene(e, ebene, self.app.auswahl)
            if r is not None:                       # drag the object itself on the work plane
                self._drag = {"art": "objekt", "x": e.x, "y": e.y, "bewegt": False, "einzeln": einzeln,
                              "ebene": ebene, "start": r[2], "angewandt": (0.0, 0.0, 0.0)}
        self._achse = None
        self.app.redraw()
        self.zeichne()

    def on_doppel(self, e):
        if self._platz is None and self.wuerfel_var.get():
            mx, my = self._wuerfel_mitte()
            if (G.kugel_treffer(mx, my, WUERFEL_GROESSE, e.x, e.y)
                    or G.wuerfel_treffer(self.kamera, mx, my, WUERFEL_GROESSE, e.x, e.y)
                    or self._ring_treffer(e.x, e.y)):
                self.on_klick(e)                    # a fast second click on the cube is a click
                return
        if self._modus or self._platz is not None:
            # Tk reports a fast second click as <Double-Button-1> and would not call
            # on_klick: in drawing modes it must still count as an ordinary click.
            self.on_klick(e)
            return
        el = self._echt_oder_none(S.pick(self._waehlbar(), self.kamera,
                    *self._mitte(), e.x, e.y))
        if el is None:
            return
        self.app.auswahl = [el]
        if isinstance(el, Text3D):
            self.text_bearbeiten(el)
            return
        if SCHR.params_ermitteln(el) is not None:
            self.schrank_bearbeiten(el)
        elif MON.sammelschiene_params(el) is not None:
            self.schiene_bearbeiten(el)
        elif MON.platte_params(el) is not None:
            self.platte_bearbeiten(el)
        elif S.parameter(el):
            self.massdialog()
        else:
            self.app._element_bearbeiten(el)
            self.app.redraw()
            self.zeichne()

    def on_zug(self, e):
        d = self._drag
        if not d:
            return
        if d["art"] == "wuerfel":
            if not d["bewegt"] and abs(e.x - d["x"]) + abs(e.y - d["y"]) < 8:
                return                      # a slightly wobbling click is still a click
            d["bewegt"] = True
            if d.get("ring"):
                w = G.ring_winkel(d["r"], e.x, e.y)
                self.kamera.yaw, self.kamera.pitch = G.ring_drehen(
                    d["ring"], self.kamera.yaw, self.kamera.pitch, d["w"], w)
                d["w"] = w
            else:
                self.kamera.orbit(e.x - d["x"], e.y - d["y"])
            d["x"], d["y"] = e.x, e.y
            self.zeichne()
        elif d["art"] == "rahmen":
            if abs(e.x - d["x"]) + abs(e.y - d["y"]) < 4 and not d["bewegt"]:
                return
            d["bewegt"] = True
            self._rahmen_zeichnen(d, e)
        elif d["art"] == "objekt":
            if abs(e.x - d["x"]) + abs(e.y - d["y"]) < 4 and not d["bewegt"]:
                return
            r = self._fang_ebene(e, d["ebene"], self.app.auswahl)
            if self._schiene_ziehen(d, e):                        # blocks lock onto a rail nearby
                return
            if r is None:
                return
            delta = G.v_sub(r[2], d["start"])
            if max(abs(c) for c in delta) > 1e6:                  # plane almost edge-on to the view
                return
            if not d["bewegt"]:
                d["bewegt"] = True
                self.app._snapshot()
            alt = d["angewandt"]
            S.verschieben_vektor(self.app.auswahl, delta[0] - alt[0], delta[1] - alt[1], delta[2] - alt[2])
            d["angewandt"] = tuple(delta)
            self.zeichne()
            if r[1] != "raster":
                self._fang_marke([(r[2], r[1])])
        elif d["art"] == "manip":
            if abs(e.x - d["x"]) + abs(e.y - d["y"]) < 3 and not d["bewegt"]:
                return
            if not d["bewegt"]:
                d["bewegt"] = True
                self._manip_beginn(d)
            if d.get("tipp"):                    # a value is being typed: the mouse is ignored
                return
            mm = S.verschiebung_mm(d["info"], e.x - d["x"], e.y - d["y"], self._raster_fang())
            self._achsfang = []
            if d.get("modus") == "verschieben":
                mm, self._achsfang = self._achse_fang(d, mm)
            self._manip_setzen(d, mm)
            self.zeichne()
            self._fang_marke(self._achsfang)

    def _schiene_ziehen(self, d, e):
        """Dragging blocks (terminals, PLC modules ...): a DIN rail nearby attracts them; they turn
        upright and stand next to the blocks already there; tall devices (NH fuse strips) do so beside
        each other. Without object snap (F3) they are moved freely. -> True if they are locked now."""
        sel = self.app.auswahl
        if "satz" not in d:
            d["satz"] = (S.schienen_satz(sel, self.app.block_bibliothek.get)
                         if any(S.ist_3d(x) for x in self.app.elemente) else None)
            if d["satz"]:
                d["quelle"] = [deepcopy(x) for x in sel]
        satz = d["satz"]
        if not satz:
            return False

        def zurueck():                                        # as they were before the drag
            for x, q in zip(sel, d["quelle"]):
                k = deepcopy(q)
                x.teile, x.anker = k.teile, k.anker
        mx, my = self._mitte()
        r = None
        m = self.kamera.proj(satz["anker"], mx, my)
        if m is not None and self.app.osnap.get():
            andere = [x for x in self._sichtbare() if x not in sel]
            sx, sy = m[0] + e.x - d["x"], m[1] + e.y - d["y"]
            if satz["reihe"]:
                r = S.nachbar_ablage(andere, self.kamera, mx, my, sx, sy, satz["breite"], satz["hoehe"],
                                     self.app.block_bibliothek.get, d.setdefault("merker", {}))
            else:
                r = S.block_ablage(andere, self.kamera, mx, my, sx, sy, satz["breite"], self._raster_fang(),
                                   12.0, satz["hoehe"], 0.0)
        if r is None or not r[3]:
            if d.get("rastet"):                               # pulled off the rail again
                d["rastet"] = False
                zurueck()
                d["angewandt"], d["ziel"] = (0.0, 0.0, 0.0), None
            return False
        if d.get("ziel") == r[:3]:                            # still the same place
            return True
        if not d["bewegt"]:
            d["bewegt"] = True
            self.app._snapshot()
        zurueck()
        for x in sel:
            S.lage_setzen(x, satz, (r[1], r[2]), r[0])
        d["ziel"], d["rastet"], d["angewandt"] = r[:3], True, G.v_sub(r[0], satz["anker"])
        self.zeichne()
        if r[4]:
            self._fang_marke([(r[4], "end")])
        return True

    def _rahmen_zeichnen(self, d, e):
        """Selection window: cyan (left to right) = fully inside, green = touching."""
        c = self.canvas
        c.delete("rahmen")
        kreuz = e.x < d["x"]
        farbe = FARBEN["gruen"] if kreuz else FARBEN["cyan"]
        c.create_rectangle(d["x"], d["y"], e.x, e.y, outline=farbe, width=2, dash=(5, 3),
                           tags="rahmen")
        r = (min(d["x"], e.x), min(d["y"], e.y), max(d["x"], e.x), max(d["y"], e.y))
        for el in S.auswahl_im_rahmen(self._waehlbar(),
                                      self.kamera, *self._mitte(), r, kreuz):
            for nz in S.netze_von(el):
                for (i, j) in nz.kanten:
                    self._linie(nz.punkte[i], nz.punkte[j], FARBEN["magenta"], 2, None, "rahmen")
            for zug, geschl in ([] if S.hat_netze(el) else S.zuege3(el)):
                self._polylinie(zug, FARBEN["magenta"], 2, None, "rahmen", geschl)

    def on_los(self, e):
        d, self._drag = self._drag, None
        self._achsfang = []
        if not d:
            return
        if d["art"] == "rahmen":
            self.canvas.delete("rahmen")
            if not d["bewegt"]:
                if not d["add"]:
                    self.app.auswahl = []
            else:
                r = (min(d["x"], e.x), min(d["y"], e.y), max(d["x"], e.x), max(d["y"], e.y))
                treffer = self._echte(S.auswahl_im_rahmen(self._waehlbar(),
                                              self.kamera, *self._mitte(), r, e.x < d["x"]))
                neu = list(self.app.auswahl) if d["add"] else []
                for t in treffer:
                    if t not in neu:
                        neu.append(t)
                self.app.auswahl = neu
                self.info_var.set(tr("d3.msg.markiert", n=len(neu)))
            self._achse = None
            self.app.redraw()
            self.zeichne()
            return
        if d["art"] == "wuerfel":
            if not d["bewegt"]:
                if d.get("ring"):
                    self._pfeil_ausfuehren(d["schritt"])
                elif d["name"]:
                    self.ansicht(d["name"])
            elif d.get("ring"):
                self.zeichne()
        elif d["art"] == "objekt":
            if d["bewegt"]:
                f = self.app._einh_faktor()
                dx, dy, dz = (v / f for v in d["angewandt"])
                self.info_var.set(tr("d3.msg.gezogen", dx=f"{dx:.2f}", dy=f"{dy:.2f}", dz=f"{dz:.2f}",
                                     einheit=self.app.einheit.get()))
            elif d.get("einzeln") is not None:
                self.app.auswahl = [d["einzeln"]]
            self.app.redraw()
            self.zeichne()
        elif d["art"] == "manip":
            if d["bewegt"]:
                if d.get("modus") == "extrudieren":
                    self._extrusion_abschliessen(d["ziel"])
                self.app.redraw()
                self.zeichne()
                self.info_var.set(tr("d3.msg.verschoben", achse=d["achse"].upper(),
                                     wert=f"{d['mm'] / self.app._einh_faktor():.2f}",
                                     einheit=self.app.einheit.get()))
            else:
                self.zeichne()
                self.info_var.set(tr("d3.msg.achse", achse=d["achse"].upper()))
                self.wert_var.set("")

    @staticmethod
    def _zahl_tippen(text):
        """'300', '-12,5' -> float or None."""
        try:
            return float(text.strip().replace(",", "."))
        except ValueError:
            return None

    def on_taste(self, e):
        """Typing digits while an axis drag is running sets the distance exactly
        (Enter applies it, BackSpace deletes); with an axis chosen (click without drag)
        the digits go into the value field, Enter applies."""
        d = self._drag
        ch = e.char or ""
        if d and d["art"] == "manip" and d.get("bewegt"):
            puffer = d.get("tipp", "")
            if e.keysym in ("Return", "KP_Enter"):
                zahl = self._zahl_tippen(puffer)
                if zahl is None:
                    return "break"
                self._manip_setzen(d, zahl * self.app._einh_faktor())
                self._drag = d
                self.on_los(e)                      # finish like a mouse release
                return "break"
            if e.keysym == "BackSpace":
                puffer = puffer[:-1]
            elif ch and ch in "0123456789.,-":
                puffer += ch
            else:
                return None
            d["tipp"] = puffer
            zahl = self._zahl_tippen(puffer)
            if zahl is not None:
                self._manip_setzen(d, zahl * self.app._einh_faktor())
                self.zeichne()
            self.info_var.set(tr("d3.msg.tippen", wert=puffer or "0",
                                 einheit=self.app.einheit.get()))
            return "break"
        if (self._achse and self.app.auswahl and self._skiz is None
                and self._platz is None):
            if ch and ch in "0123456789.,-":
                self.wert_var.set(self.wert_var.get() + ch)
                self.info_var.set(tr("d3.msg.tippen", wert=self.wert_var.get(),
                                     einheit=self.app.einheit.get()))
                return "break"
            if e.keysym == "BackSpace":
                self.wert_var.set(self.wert_var.get()[:-1])
                return "break"
        return None

    def on_bewegt(self, e):
        self._maus = e
        self._wartendes_platzieren()                  # file chosen in the XREF dialog / block browser / 2D
        if self._platz is not None:
            self._platz["maus"] = e
            self.zeichne()
        elif (self._skiz is not None or (self._modus in BAU_PUNKTE and self.app.aktuelle_polylinie)
              or (self._modus == "treppe" and self.app.letzter_punkt is not None)):
            self.zeichne()
        elif self._modus in self.MODI:
            self._hover_zeichnen()

    def _extrusion_abschliessen(self, koerper):
        """Bodies pulled downwards into the body below become pockets."""
        gefallen = [k for k in koerper if S.extrusion_abschliessen(self.app.elemente, k)]
        if gefallen:
            self.app.auswahl = [x for x in self.app.auswahl if x not in gefallen]
            self.info_var.set(tr("d3.msg.tasche"))

    # ---- manipulator actions ---------------------------------------------
    def _extrudierbare(self):
        out = []
        for x in self.app.auswahl:
            if not S.extrudierbar(x):
                continue
            if isinstance(x, Skizze3D) and abs(G.ebene_basis(x.ebene)[2][2]) < 0.9:
                continue
            out.append(x)
        return out

    def _hoehen_koerper(self):
        return [x for x in self.app.auswahl
                if isinstance(x, Koerper3D) and x.art in ("prisma", "pyramide") and _vorzeichen(x)]

    def _manip_beginn(self, d):
        """First movement of a drag: prepares extrusion / height change."""
        self.app._snapshot()
        d["modus"] = "verschieben"
        if d["achse"] == "z":
            ext = self._extrudierbare()
            if ext:
                neu = S.extrudieren(self.app.elemente, ext, 0.0)
                self.app.auswahl = [x for x in self.app.auswahl if x not in ext] + neu
                d["modus"] = "extrudieren"
                d["ziel"] = neu
            elif self.hoehe_var.get() and self._hoehen_koerper():
                d["modus"] = "hoehe"
                d["ziel"] = self._hoehen_koerper()
                d["h0"] = [x.hoehe for x in d["ziel"]]
        d["angewandt"] = 0.0

    def _manip_setzen(self, d, mm):
        modus = d.get("modus", "verschieben")
        if modus == "extrudieren":
            for k in d["ziel"]:
                k.hoehe_setzen(mm * (_vorzeichen(k) or 1.0))
        elif modus == "hoehe":
            for k, h0 in zip(d["ziel"], d["h0"]):
                k.hoehe_setzen(h0 + mm * _vorzeichen(k))
        else:
            S.verschieben_achse(self.app.auswahl, d["achse"], mm - d["angewandt"])
            d["angewandt"] = mm
        d["mm"] = mm

    def wert_anwenden(self):
        """Typed value: sketch size while drawing, else distance along the chosen axis."""
        text = self.wert_var.get().strip()
        if not text:
            return
        sk = self._skiz
        if sk and sk["form"] in ("kreis", "rechteck", "linie"):
            self._skizze_wert(text, sk)
            return
        try:
            mm = float(text.replace(",", ".")) * self.app._einh_faktor()
        except ValueError:
            self.info_var.set(tr("d3.msg.zahl"))
            return
        if not self.app.auswahl:
            self.info_var.set(tr("d3.msg.keine_auswahl"))
            return
        achse = self._achse or "z"
        d = {"achse": achse, "mm": 0.0}
        self._manip_beginn(d)
        self._manip_setzen(d, mm)
        if d.get("modus") == "extrudieren":
            self._extrusion_abschliessen(d["ziel"])
        self.wert_var.set("")
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.verschoben", achse=achse.upper(),
                             wert=f"{mm / self.app._einh_faktor():.2f}",
                             einheit=self.app.einheit.get()))

    def eingabe_3d(self, text):
        """Input line of the main window while drawing in 3D (like in 2D). First point as
        'x,y' on the work plane; then circle: radius, rectangle: 'width,height' (or 'width x
        height'), line: 'length' or 'length<angle', polyline: 'x,y' or '@dx,dy'. -> True if used."""
        m = self._modus
        if self._platz is not None and self._platz.get("phase") == "mass":
            return self._masse_eingabe(text)
        if m in BAU_PUNKTE:
            return self._bau_eingabe(text)
        if m == "drehen":
            sk = self._skiz
            zahl = self._zahl_tippen(text)
            if sk is not None and zahl is not None:            # typed angle (degrees, CCW)
                self.wert_var.set("")
                self._drehen_fertig(sk["pts"][0], zahl)
                return True
            if sk is None:                                     # typed base point "x,y[,z]"
                try:
                    f = self.app._einh_faktor()
                    a = [float(v.replace(",", ".")) * f for v in re.split(r"[;\s]+", text.strip()) if v]
                    if len(a) in (2, 3):
                        self._skiz = {"form": "drehen", "pts": [tuple(a) + ((0.0,) if len(a) == 2 else ())]}
                        self.info_var.set(tr("d3.msg.drehen_p2"))
                        self.zeichne()
                        return True
                except ValueError:
                    pass
            self.info_var.set(tr("d3.msg.zahl"))
            return True
        if (m == "strecken" and self._skiz and self._skiz.get("form") == "strecken"
                and self._zahl_tippen(text) is not None):
            # typed stretch distance along the axis of the current mouse direction (default Z)
            p0 = self._skiz["pts"][0]
            q = self._raum_punkt(self._maus) if self._maus else None
            i = max(range(3), key=lambda k: abs(G.v_sub(q, p0)[k])) if q else 2
            _i, seite, _d = self._strecken_parameter(p0, q) if q else (2, 1, 0.0)
            wert = self._zahl_tippen(text) * self.app._einh_faktor()
            if q and abs(_d) > 1e-9:
                # like the direct distance entry in 2D: the value is the amount, the mouse
                # direction gives the sign (a leading minus reverses the direction)
                wert = abs(wert) * (1 if _d > 0 else -1) * (-1 if text.strip().startswith("-") else 1)
            self._strecken_fertig(i, seite, wert)
            return True
        if m not in self.SKIZZEN:
            # a plain number moves the selection exactly along the chosen axis
            if (self._skiz is None and self._platz is None and self.app.auswahl
                    and self._zahl_tippen(text) is not None):
                self.wert_var.set(text.strip())
                self.wert_anwenden()
                return True
            return False
        f = self.app._einh_faktor()
        sk = self._skiz

        def zahl(t):
            return float(t.strip().replace(",", ".")) * f
        try:
            t = text.strip().lower()
            if sk is None:
                a = [v for v in re.split(r"[,;]\s*|\s+", t) if v]
                if len(a) != 2:
                    raise ValueError
                p = (float(a[0].replace(",", ".")) * f, float(a[1].replace(",", ".")) * f)
                self._skiz = {"form": m, "pts": [p], "maus": p}
                self.info_var.set(tr("d3.msg.skizze_" + m))
            elif m == "poly" and re.fullmatch(r"-?[\d.,]+(\s*<\s*-?[\d.,]+)?", t):
                # typed length (and angle) of the next segment, like a single line in 2D / 3D:
                # the direction is that of the mouse from the last point (or the angle)
                q = sk["pts"][-1]
                if "<" in t:
                    l, w = t.split("<", 1)
                    L, W = zahl(l), math.radians(float(w.strip().replace(",", ".")))
                    dx, dy = math.cos(W), math.sin(W)
                else:
                    L = zahl(t)
                    mp = (self._lokal_punkt(self._maus) if self._maus is not None else None) or (q[0] + 1, q[1])
                    dx, dy = mp[0] - q[0], mp[1] - q[1]
                    n = math.hypot(dx, dy)
                    if n < 1e-9:
                        dx, dy, n = 1.0, 0.0, 1.0
                    dx, dy = dx / n, dy / n
                    if self.app.ortho.get():
                        if abs(dx) >= abs(dy):
                            dx, dy = (1.0 if dx >= 0 else -1.0), 0.0
                        else:
                            dx, dy = 0.0, (1.0 if dy >= 0 else -1.0)
                if abs(L) < 1e-9:
                    raise ValueError
                sk["pts"].append((q[0] + dx * L, q[1] + dy * L))
            elif m in ("poly", "spline", "bogen", "ellipse"):
                rel = t.startswith("@")
                a = [v for v in re.split(r"[,;]\s*|\s+", t.lstrip("@")) if v]
                if len(a) != 2:
                    raise ValueError
                x, y = float(a[0].replace(",", ".")) * f, float(a[1].replace(",", ".")) * f
                if rel:
                    x, y = sk["pts"][-1][0] + x, sk["pts"][-1][1] + y
                if m == "poly":
                    sk["pts"].append((x, y))
                else:
                    self._skizze_punkt(m, sk, (x, y))
            elif m == "linie" and "<" in t:
                l, w = t.split("<", 1)
                L, W = zahl(l), math.radians(float(w.strip().replace(",", ".")))
                q = sk["pts"][0]
                self._skizze_fertig("linie", [q[0], q[1], q[0] + L * math.cos(W), q[1] + L * math.sin(W)])
            else:
                self._skizze_wert(t, sk)
                return True
        except ValueError:
            self.info_var.set(tr("d3.msg.zahl"))
            return True
        self.zeichne()
        return True

    def _skizze_wert(self, text, sk):
        """Typed size while drawing: circle = radius, rectangle = width [x height]."""
        f = self.app._einh_faktor()
        try:
            trenner = r"[x;, ]+" if sk["form"] == "rechteck" else r"[x; ]+"   # "500,1000" like in 2D
            teile = [t for t in re.split(trenner, text.strip().lower()) if t]
            zahlen = [float(t.replace(",", ".")) * f for t in teile]
        except ValueError:
            zahlen = []
        if not zahlen or any(z <= 0 for z in zahlen):
            self.info_var.set(tr("d3.msg.zahl"))
            return
        q = sk["pts"][0]
        self.wert_var.set("")
        if sk["form"] == "kreis":
            self._skizze_fertig("kreis", [q[0], q[1], zahlen[0]])
        elif sk["form"] == "linie":
            m = (self._lokal_punkt(self._maus) if self._maus is not None else None) or (q[0] + 1, q[1])
            dx, dy = m[0] - q[0], m[1] - q[1]
            n = math.hypot(dx, dy) or 1.0
            if n < 1e-9:
                dx, dy, n = 1.0, 0.0, 1.0
            self._skizze_fertig("linie", [q[0], q[1], q[0] + dx / n * zahlen[0], q[1] + dy / n * zahlen[0]])
        else:
            w = zahlen[0]
            h = zahlen[1] if len(zahlen) > 1 else zahlen[0]
            self._skizze_fertig("rechteck", [q[0], q[1], q[0] + w, q[1] + h])
        self.zeichne()

    # ------------------------------------------------------------------
    # creating bodies
    # ------------------------------------------------------------------
    def neuer_koerper(self, art):
        """New body: like in 2D the FACE is clicked first (the horizontal face under the mouse,
        else the ground plane). Then the sizes are typed in the input line of the main window
        (box: length,width,height; cone: radius,height ...) -> Enter creates the body. Enter
        without sizes or a wrong entry opens the dialog (position already filled in)."""
        self._modus_ende()
        par = None
        if art in PARAMETER:
            f = self.app._einh_faktor()
            par = {k: (VORGABE[k] if k == "ecken" else VORGABE[k] * f) for k in PARAMETER[art]}
        self._platz = {"art": art, "par": par, "z": 0.0, "maus": None,
                       "neu": True, "phase": "klick", "pos": None}
        self.info_var.set(tr("d3.msg.flaeche_klick"))
        self.zeichne()

    def _neu_basis(self, e):
        """Base point of a new body: on the horizontal face under the mouse, else on the ground
        plane (z = 0). -> (x, y, z) or None"""
        z = 0.0
        fl = self._flaeche_unter(e) if self.zustand.get("auto", True) else None
        if fl:
            o = fl[0]
            n = G.ebene_basis(o)[2]
            ln = math.sqrt(sum(c * c for c in n)) or 1.0
            if abs(n[2]) / ln > 0.999:
                z = o[2]
        return self._bodenpunkt(e, z)

    def _masse_lesen(self, art, text):
        """Typed sizes 'a,b,c' / 'a;b;c' / 'a b c' / 'axbxc' (decimal point, or comma if the
        values are separated otherwise) -> parameter dict in mm, or None if wrong."""
        keys = PARAMETER[art]
        t = re.sub(r"\s*,\s*", ",", text.strip().lower())
        if not t:
            return None
        if re.search(r"[;x\s]", t):
            teile = [v.replace(",", ".") for v in re.split(r"[;x\s]+", t) if v]
        else:
            teile = [v for v in t.split(",") if v]
            if len(teile) != len(keys) and len(keys) == 1:
                teile = [t.replace(",", ".")]
        if len(teile) != len(keys):
            return None
        f = self.app._einh_faktor()
        par = {}
        try:
            for k, v in zip(keys, teile):
                z = float(v)
                if not math.isfinite(z):
                    return None
                par[k] = z if k == "ecken" else z * f
        except ValueError:
            return None
        if "ecken" in par:
            par["ecken"] = max(3, min(12, int(par["ecken"])))
        for k in ("breite", "tiefe", "hoehe", "radius"):
            if k in par and (par[k] == 0 or (k != "hoehe" and par[k] < 0)):
                return None
        return par

    def _masse_eingabe(self, text):
        """Input line while a new body waits for its sizes. -> True (always used)."""
        pl = self._platz
        art, pos = pl["art"], pl["pos"]
        par = self._masse_lesen(art, text) if text.strip() else None
        if par is not None:
            self._platz = None
            self._erzeuge(art, par, pos)
            return True
        self._koerper_dialog(art, pos)
        return True

    def _koerper_dialog(self, art, pos):
        """The known dialog of the body, position of the clicked face filled in."""
        f, einh = self.app._einh_faktor(), self.app.einheit.get()
        klasse = {"schrank": SchrankDialog, "montageplatte": MontageplatteDialog,
                  "sammelschiene": SammelschienenDialog}.get(art)
        if klasse:
            dlg = klasse(self.app.root, f, einh, pos)
        else:
            dlg = Koerper3DDialog(self.app.root, art, f, einh, pos)
        self.app.root.wait_window(dlg)
        if not dlg.result:                       # cancelled: stay in the "enter sizes" state
            self.info_var.set(tr("d3.msg.masse"))
            self.zeichne()
            return
        par, p = dlg.result
        self._platz = None
        self._erzeuge(art, par, p)

    def _erzeuge(self, art, par, pos):
        body = koerper_bauen(art, par, pos[0], pos[1], pos[2])
        for key, v in self._stil().items():
            setattr(body, key, v)
            for t in getattr(body, "teile", ()):                 # cabinet = block of several bodies
                setattr(t, key, v)
        self.app._snapshot()
        self.app.elemente.append(body)
        self.app.auswahl = [body]
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.erzeugt", art=tr("d3.neu." + art)))

    def _platz_pos(self, e, pl, wahl=False):
        """Base point of a body being placed: grid, then OSNAP: a corner/centre of the new body
        snaps onto a snap point of an existing object (to line bodies up or join them).
        -> (position or None, [(snap point, kind)])"""
        if pl.get("phase") == "mass" and not wahl:
            return pl["pos"], []                     # position already clicked
        if pl["art"] == "block":
            p, schiene, marken = self._block_pos(e, pl)
            if schiene:
                return p, marken
        elif pl.get("satz") and self._kopie_auf_schiene(e, pl):
            return pl["ref"], pl["marken"]               # pasted blocks: already turned and moved
        else:
            p = self._neu_basis(e) if pl.get("neu") else self._bodenpunkt(e, pl["z"])
        if p is None:
            return None, []
        if not self.app.osnap.get():
            return p, []
        mx, my = self._mitte()
        if pl["art"] == "block":
            eigene = [p]                       # the insertion point of the block
        elif pl.get("kopie"):
            eigene = self._ecken_von(self._kopie_bilden(pl, p))
        elif pl["art"] in ("montageplatte", "sammelschiene", "xref") or pl["par"] is None:
            eigene = [p]                       # defined insertion point (not corners / centres)
        else:
            eigene = self._ecken_von([koerper_bauen(pl["art"], pl["par"], p[0], p[1], p[2])])
        andere = S.fang_kandidaten(self._sichtbare())
        best, bd = None, 16.0
        for c in eigene:
            qc = self.kamera.proj(c, mx, my)
            if qc is None:
                continue
            for pt, art in andere:
                qe = self.kamera.proj(pt, mx, my)
                if qe is None:
                    continue
                d = math.hypot(qe[0] - qc[0], qe[1] - qc[1])
                if d < bd:
                    best, bd = (G.v_sub(pt, c), pt, art), d
        if best is None:
            return p, []
        dv, pt, art = best
        return (p[0] + dv[0], p[1] + dv[1], p[2] + dv[2]), [(pt, art)]

    def _platz_klick(self, e):
        pl = self._platz
        pos, _f = self._platz_pos(e, pl, wahl=True)
        if pos is None:
            self.info_var.set(tr("d3.msg.keine_ebene"))
            return
        if pl.get("neu"):
            pl["pos"] = pos
            if pl["art"] not in PARAMETER:           # cabinet / plate / busbar: dialog right away
                self._koerper_dialog(pl["art"], pos)
                return
            pl["phase"] = "mass"
            self.info_var.set(tr("d3.msg.masse_" + pl["art"]))
            try:
                self.app.entry_eingabe.focus_set()
            except Exception:
                pass
            self.zeichne()
            return
        self._platz = None
        if pl["art"] == "xref":
            self.app._xref_einfuegen_an(pos[0], pos[1])
            self.zeichne()
            return
        if pl["art"] == "block":
            if pl["rein"]:
                self.app._block_3d_absetzen(self._kopie_bilden(pl, pos)[0])
            else:
                self.app._block_einfuegen_an(pos[0], pos[1])
            self.zeichne()
            return
        if pl.get("kopie"):
            neu = self._kopie_bilden(pl, pos)
            self.app._snapshot()
            self.app.elemente.extend(neu)
            self.app.auswahl = list(neu)
            self.app.redraw()
            self.zeichne()
            self.info_var.set(tr("d3.msg.kopiert", n=len(neu)))
            return
        self._erzeuge(pl["art"], pl["par"], pos)

    def abbrechen(self):
        """ESC (called by the main window, also when the input line has the focus): discards what
        is being drawn and ALWAYS leaves the tool -> back to Selection with ONE press."""
        if self._modus == "treppe" and self.app.letzter_punkt is not None:
            self.app.letzter_punkt = None
            self._modus_ende()
            self.zeichne()
        elif self._modus in BAU_PUNKTE and self.app.aktuelle_polylinie:
            self.app.aktuelle_polylinie = []
            self.app.letzter_punkt = None
            self._modus_ende()
            self.zeichne()
        elif self._modus == "verschieben" and getattr(self, "_verschiebe_kopie", False) \
                and getattr(self, "_kopie_n", 0) > 0:
            self.app.auswahl = list(self._kopie_letzte)        # end of the multiple copy
            self._kopie_n = 0
            self._skiz = None
            self._modus_ende()
            self.app.redraw()
            self.zeichne()
        elif self._skiz is not None and self._skiz.get("form") == "poly" and len(self._skiz["pts"]) >= 2:
            # like in 2D: ESC ends the polyline (what is drawn stays) and leaves the tool
            self._skizze_fertig("poly", [list(p) for p in self._skiz["pts"]])
            self._modus_ende()
            self.zeichne()
        elif self._skiz is not None:
            self._skiz = None
            self._modus_ende()
            self.zeichne()
        elif self._modus is not None:
            self._modus_ende()
            self.zeichne()
        elif self._platz is not None:
            if self._platz["art"] in ("xref", "block"):  # cancel the reference / block, too
                self.app._xref_neu_pfad = None
                self.app._block_einfuege_name = None
                self.app._warte_auf_blockpunkt = False
            self._platz = None
            self.zeichne()
        elif self.app.auswahl:
            self.app.auswahl = []
            self.app.redraw()
            self.zeichne()
        elif self.zustand.get("plane") and not self.flaeche_var.get():   # nothing else to cancel: leave the picked face (not with the button on)
            self.zustand["plane"] = None
            self.info_var.set(tr("d3.msg.ebene_boden"))
            self.zeichne()

    # ------------------------------------------------------------------
    # bore, extrude, size, block
    # ------------------------------------------------------------------
    def loch_dialog(self):
        """Bore / pocket from the selected sketches into the body they lie on."""
        sk = [x for x in self.app.auswahl if isinstance(x, Skizze3D)]
        if not sk:
            self.info_var.set(tr("d3.msg.kein_loch_ziel"))
            return
        u = self.app.einheit.get()
        t = frage_zahl(self.app.root, tr("d3.neu.loch"), tr("d3.dlg.tiefe_loch") + f" ({u})", "0")
        if t is None:
            return
        tiefe = abs(t) * self.app._einh_faktor()
        self.app._snapshot()
        n = 0
        for x in sk:
            if S.skizze_in_ausschnitt(self.app.elemente, x, tiefe if tiefe > 1e-9 else None):
                n += 1
        self.app.auswahl = [x for x in self.app.auswahl if x in self.app.elemente]
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.loch_erzeugt") if n else tr("d3.msg.loch_ausserhalb"))

    def drehen_dialog(self, nur_z=False):
        """Rotate the selection about X, Y or Z (nur_z: only Z) through the manipulator origin."""
        if not self.app.auswahl:
            self.info_var.set(tr("d3.msg.nichts_drehbar"))
            return
        dlg = DrehDialog(self.app.root, nur_z=nur_z)
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return
        achse, winkel = dlg.result
        richt = S.ACHSEN[achse]
        p0 = self._manip_zentrum3()
        self.app._snapshot()
        n = S.drehen3d(self.app.auswahl, p0, richt, winkel)
        if not n:
            self.info_var.set(tr("d3.msg.nichts_drehbar"))
        else:
            self.info_var.set(tr("d3.msg.gedreht", n=n, achse=achse.upper(), winkel="%g" % winkel))
        self.app.redraw()
        self.zeichne()

    def abrunden_dialog(self):
        """Round vertical edges and / or the top / bottom perimeter edges of the selected bodies."""
        ziele = [k for x in self.app.auswahl if S.ist_3d(x) for k in x.koerper() if k.art == "prisma"]
        if not ziele:
            self.info_var.set(tr("d3.msg.nichts_abrundbar"))
            return
        dlg = AbrundDialog(self.app.root, self.app.einheit.get())
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return
        r, senkrecht, oben, unten = dlg.result
        r *= self.app._einh_faktor()
        self.app._snapshot()
        n = 0
        for k in ziele:
            ok = False
            if senkrecht and not k.rund:
                ok = k.kanten_abrunden(r) or ok
            if oben or unten:
                ok = k.kanten_oben_unten(r, oben, unten) or ok
            n += 1 if ok else 0
        self.info_var.set(tr("d3.msg.abgerundet", n=n) if n else tr("d3.msg.nichts_abrundbar"))
        self.app.redraw()
        self.zeichne()

    def extrudieren_dialog(self):
        ziele = [x for x in self.app.auswahl if S.extrudierbar(x)]
        if not ziele:
            self.info_var.set(tr("d3.msg.nichts_extrudierbar"))
            return
        u = self.app.einheit.get()
        h = frage_zahl(self.app.root, tr("d3.extrudieren"), tr("d3.msg.hoehe_frage", einheit=u),
                       "20")
        if h is None or abs(h) < 1e-9:
            return
        self.app._snapshot()
        neu = S.extrudieren(self.app.elemente, ziele, h * self.app._einh_faktor())
        self.app.auswahl = [x for x in self.app.auswahl if x not in ziele] + neu
        self._extrusion_abschliessen(neu)
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.extrudiert", n=len(neu)))

    def massdialog(self):
        """Change size (radius, width, depth, height ...) of the selected body / sketch."""
        ziele = [x for x in self.app.auswahl if S.parameter(x)]
        if len(ziele) != 1:
            self.info_var.set(tr("d3.msg.kein_mass"))
            return
        el = ziele[0]
        f, u = self.app._einh_faktor(), self.app.einheit.get()
        felder = []
        for key, wert in S.parameter(el):
            if key == "faktor":
                felder.append((key, tr("d3.dlg.faktor"), 100.0))
            else:
                felder.append((key, tr("d3.dlg." + key) + f" ({u})", wert / f))
        dlg = MassDialog(self.app.root, tr("d3.mass"), felder)
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return
        par = {k: (v if k == "faktor" else v * f) for k, v in dlg.result.items()}
        self.app._snapshot()
        if S.parameter_setzen(el, par):
            self.app.redraw()
            self.zeichne()
            self.info_var.set(tr("d3.msg.mass_geaendert"))

    def block_bilden(self):
        if len([x for x in self.app.auswahl if S.ist_3d(x)]) < 2:
            self.info_var.set(tr("d3.msg.block_min2"))
            return
        name = frage_text(self.app.root, tr("d3.block"), tr("d3.msg.block_name"), "3D-Block") \
            or "3D-Block"
        self.app._snapshot()
        g = S.gruppe_bilden(self.app.elemente, self.app.auswahl, name)
        self.app.auswahl = [g] if g else []
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.block_gebildet", name=name))

    def verschmelzen(self):
        """Union of the selected bodies to one body."""
        ziele = [x for x in self.app.auswahl if S.ist_3d(x)]
        if sum(len(x.koerper()) for x in ziele) < 2:
            self.info_var.set(tr("d3.msg.verschm_min2"))
            return
        try:
            n = S.verschmelzen(self.app.elemente, self.app.auswahl, self.app._snapshot)
        except ValueError as ex:
            self.info_var.set(tr("d3.msg.verschm_fehler", grund=str(ex)))
            return
        self.app.auswahl = [n] if n else []
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.verschmolzen"))

    def block_aufloesen(self):
        gr = [x for x in self.app.auswahl if isinstance(x, Gruppe3D)]
        if not gr:
            self.info_var.set(tr("d3.msg.kein_block"))
            return
        self.app._snapshot()
        frei = S.gruppe_aufloesen(self.app.elemente, gr)
        self.app.auswahl = frei
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.block_aufgeloest"))

    # ------------------------------------------------------------------
    # context menu
    # ------------------------------------------------------------------
    def kontextmenue(self, e):
        el = self._echt_oder_none(S.pick(self._waehlbar(), self.kamera,
                    *self._mitte(), e.x, e.y))
        if el is not None and el not in self.app.auswahl:
            self.app.auswahl = [el]
            self.app.redraw()
            self.zeichne()
        stil = dict(tearoff=0, bg=FARBEN["bg_mittel"], fg=FARBEN["cyan"],
                    activebackground=FARBEN["cyan"], activeforeground=FARBEN["bg_dunkel"])
        m = tk.Menu(self, **stil)
        if self.app.auswahl:
            m.add_command(label=tr("d3.ctx.eigenschaften"), command=self._ctx_eigenschaften)
            if len([x for x in self.app.auswahl if S.parameter(x)]) == 1:
                m.add_command(label=tr("d3.ctx.mass"), command=self.massdialog)
            m.add_command(label=tr("d3.ctx.verschieben_bp"),
                          command=lambda: self.punkt_verschieben(False))
            m.add_command(label=tr("d3.ctx.kopieren"), command=self._ctx_kopieren)
            m.add_command(label=tr("d3.ctx.kopieren_bp"),
                          command=lambda: self.punkt_verschieben(True))
            m.add_command(label=tr("d3.ctx.drehen"), command=self.punkt_drehen)
            m.add_command(label=tr("d3.ctx.drehen3d"), command=self.drehen_dialog)
            if len([x for x in self.app.auswahl if S.ist_3d(x)]) >= 2:
                m.add_command(label=tr("d3.ctx.verschmelzen"), command=self.verschmelzen)
            kanaele = self._ctx_kanaele()
            if kanaele:
                var = tk.BooleanVar(value=all(k.kanal.get("schraffur") == "zart" for k in kanaele))
                m.add_checkbutton(label=tr("d3.ctx.kanal_zart"), variable=var,
                                  command=lambda: self._ctx_kanal_zart(var.get()))
            if any(isinstance(x, Oeffnung) for x in self.app.auswahl):
                m.add_command(label=tr("menu.wand.spiegeln"),
                              command=lambda: self._ctx_oeffnung("spiegeln"))
                if any(isinstance(x, Oeffnung) and x.art == "tuer" for x in self.app.auswahl):
                    m.add_command(label=tr("menu.wand.umkehren"),
                                  command=lambda: self._ctx_oeffnung("umkehren"))
            m.add_command(label=tr("d3.ctx.layer_aus"), command=self._ctx_layer_aus)
            m.add_command(label=tr("d3.ctx.loeschen"), command=self._ctx_loeschen)
            m.add_separator()
        m.add_command(label=tr("d3.ctx.layer_ein"), command=self._ctx_layer_ein)
        m.add_command(label=tr("d3.ctx.layer_dialog"), command=self.app.layer_verwalten)
        self.app._menue_zeigen(m, e.x_root, e.y_root)    # Linux/X11: own handling (menu stays open)

    def _ctx_kanaele(self):
        """Cable duct bodies of the selection (also inside 3D blocks)."""
        return [k for x in self.app.auswahl if S.ist_3d(x) for k in x.koerper()
                if k.kanal and k.art == "prisma"]

    def _ctx_kanal_zart(self, an):
        """Translucent hatch of the selected ducts on / off."""
        self.app._snapshot()
        for k in self._ctx_kanaele():
            if an:
                k.kanal["schraffur"] = "zart"
            else:
                k.kanal.pop("schraffur", None)
        self.app.redraw()
        self.zeichne()

    def schrank_bearbeiten(self, g):
        """Change an existing cabinet (size, plate, rear wall, door, handle side, side panels, plinth,
        position): same dialog as when inserting, preset with the current values. -> True if changed."""
        erg = SCHR.params_ermitteln(g)
        if erg is None:
            self.info_var.set(tr("d3.msg.schrank_alt"))
            return False
        dlg = SchrankDialog(self.app.root, self.app._einh_faktor(), self.app.einheit.get(),
                            (0.0, 0.0), werte=erg)
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return False
        par, pos = dlg.result
        alt_par, alt_pos = erg
        # what is already there stays where it is: a plinth is added DOWNWARDS (floor level moves down), a
        # different depth keeps the REAR (mounting side, plate, built-in parts) and moves the front -
        # unless the position itself was changed in the dialog
        if abs(pos[2] - alt_pos[2]) < 0.01 and abs(par.get("sockel", 0.0) - alt_par["sockel"]) > 1e-9:
            pos = (pos[0], pos[1], alt_pos[2] - (par.get("sockel", 0.0) - alt_par["sockel"]))
        if abs(pos[1] - alt_pos[1]) < 0.01 and abs(par["tiefe"] - alt_par["tiefe"]) > 1e-9:
            pos = (pos[0], alt_pos[1] - (par["tiefe"] - alt_par["tiefe"]), pos[2])
        neu = SCHR.schrank_aus_params(par, pos, alt=g)
        for key in ("layer", "farbe", "linientyp", "eig_farbe", "staerke"):
            for t in [neu] + list(neu.teile):
                if hasattr(g, key):
                    setattr(t, key, getattr(g, key))
        self.app._snapshot()
        i = self.app.elemente.index(g)
        self.app.elemente[i] = neu
        self.app.auswahl = [neu]
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.schrank_geaendert"))
        return True

    def schiene_bearbeiten(self, g):
        """Change an existing busbar set (profile, bars per pole, length, poles, pitch, direction,
        profile position, supports, position): same dialog as when inserting, preset with the current
        values. -> True if changed."""
        erg = MON.sammelschiene_params(g)
        if erg is None:
            self.info_var.set(tr("d3.msg.schiene_alt"))
            return False
        dlg = SammelschienenDialog(self.app.root, self.app._einh_faktor(), self.app.einheit.get(),
                                   (0.0, 0.0), werte=erg)
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return False
        par, pos = dlg.result
        alt_par, alt_pos = erg
        if (not par["senkrecht"] and not alt_par["senkrecht"] and abs(pos[0] - alt_pos[0]) < 0.01
                and abs(par["laenge"] - alt_par["laenge"]) > 1e-9):
            # horizontal bars: like the cabinet the LEFT end (smaller X) stays where it is and a longer / shorter
            # set grows / shrinks towards +X. The insertion point is the middle of the length, so it moves by
            # half the difference. (The X field of the dialog is rounded to 3 decimals, hence the tolerance
            # of 0.01 mm; vertical bars start at the bottom and grow upwards anyway.)
            pos = (alt_pos[0] + (par["laenge"] - alt_par["laenge"]) / 2.0, pos[1], pos[2])
        neu = MON.sammelschiene_aus_params(par, pos)
        for key in ("layer", "farbe", "linientyp", "eig_farbe", "staerke"):
            if hasattr(g, key):
                for t in [neu] + list(neu.teile):
                    setattr(t, key, getattr(g, key))
        self.app._snapshot()
        i = self.app.elemente.index(g)
        self.app.elemente[i] = neu
        self.app.auswahl = [neu]
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.schiene_geaendert"))
        return True

    def platte_bearbeiten(self, g):
        """Change an existing stand-alone mounting plate (size, thickness, position): same dialog as
        when inserting, preset with the current values. -> True if changed."""
        dlg = MontageplatteDialog(self.app.root, self.app._einh_faktor(), self.app.einheit.get(),
                                  (0.0, 0.0), werte=MON.platte_params(g))
        self.app.root.wait_window(dlg)
        if not dlg.result:
            return False
        neu, weg = MON.platte_aendern(g, *dlg.result)
        self.app._snapshot()
        self.app.elemente[self.app.elemente.index(g)] = neu
        self.app.auswahl = [neu]
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.platte_geaendert") + (" " + tr("d3.msg.platte_bohrungen_weg", n=weg) if weg else ""))
        return True

    def _ctx_eigenschaften(self):
        if len(self.app.auswahl) == 1:
            self.app._element_bearbeiten(self.app.auswahl[0])
        else:
            self.app.eigenschaften_fenster()
        self.app.redraw()
        self.zeichne()

    def _ctx_oeffnung(self, was):
        self.app._oeffnung_umschalten(was)
        self.zeichne()

    def _ctx_layer_aus(self):
        names = {getattr(x, "layer", None) for x in self.app.auswahl}
        self.app._snapshot()
        for n in names:
            l = self.app.layers.get(n)
            if l:
                l.sichtbar = False
        self.app.auswahl = []
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.layer_aus", layer=", ".join(sorted(str(n) for n in names))))

    def _ctx_layer_ein(self):
        self.app._snapshot()
        for l in self.app.layers.values():
            l.sichtbar = True
        self.app.redraw()
        self.zeichne()
        self.info_var.set(tr("d3.msg.layer_ein"))

    def _ctx_loeschen(self):
        self.app.auswahl_loeschen()
        self.zeichne()

    def _ctx_kopieren(self):
        """Copy the selected 3D objects (cabinet, bodies ...): the copy hangs on the mouse
        (with object snap) and is put down with a click."""
        self._kopie_starten([x for x in self.app.auswahl if S.ist_raum(x)])

    def _kopie_starten(self, quellen):
        if not quellen:
            self.info_var.set(tr("d3.msg.kopie_nichts"))
            return
        self._modus_ende()
        vorlagen = [deepcopy(x) for x in quellen]
        bs = []
        for x in vorlagen:
            b = x.bbox3() if hasattr(x, "bbox3") else None
            if b:
                bs.append(b)
        if bs:
            ref = (min(b[0] for b in bs), min(b[1] for b in bs), min(b[2] for b in bs))
        else:
            ref = (0.0, 0.0, 0.0)
        self._platz = {"art": None, "par": None, "z": ref[2], "maus": None,
                       "kopie": vorlagen, "ref": ref,
                       "satz": S.schienen_satz(vorlagen, self.app.block_bibliothek.get)}
        self.info_var.set(tr("d3.msg.kopie_platzieren"))
        self.zeichne()

    def _kopie_auf_schiene(self, e, pl):
        """Pasted blocks near a DIN rail (tall devices: beside another one): puts their copies there
        (pl["gedreht"]). -> True if so."""
        satz, r = pl["satz"], None
        pl["gedreht"] = None
        if self.app.osnap.get() and satz["reihe"]:
            r = S.nachbar_ablage(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y, satz["breite"],
                                 satz["hoehe"], self.app.block_bibliothek.get, pl.setdefault("merker", {}))
        elif self.app.osnap.get():
            r = S.block_ablage(self._sichtbare(), self.kamera, *self._mitte(), e.x, e.y, satz["breite"],
                               self._raster_fang(), 12.0, satz["hoehe"])
        if r is None or not r[3]:
            return False
        pl["gedreht"] = [deepcopy(x) for x in pl["kopie"]]
        for x in pl["gedreht"]:
            S.lage_setzen(x, satz, (r[1], r[2]), r[0])
        pl["marken"] = [(r[4], "end")] if r[4] else []
        return True

    def _kopie_bilden(self, pl, pos):
        """Moved copies of the template objects, base corner at `pos`."""
        d = (pos[0] - pl["ref"][0], pos[1] - pl["ref"][1], pos[2] - pl["ref"][2])
        out = []
        for x in pl.get("gedreht") or pl["kopie"]:
            k = deepcopy(x)
            k.verschieben(*d)
            out.append(k)
        return out


def frage_text(parent, titel, text, vorgabe):
    dlg = _LayoutNameDialog(parent, titel, vorgabe, text)
    return dlg.result or None


class Ansicht3DMixin:
    """Methods of CadApp for the embedded 3D view."""

    _ansicht3d = None
    _3d_state = None

    def _3d_zustand(self):
        """State that survives switching back and forth (camera, toggles, work plane)."""
        if self._3d_state is None:
            self._3d_state = {"kamera": G.Kamera(), "wuerfel": tk.BooleanVar(value=True),
                              "persp": tk.BooleanVar(value=False),
                              "hoehe": tk.BooleanVar(value=False),
                              "verdeckt": tk.BooleanVar(value=False),
                              "raster": self.raster_sichtbar, "plane": None, "auto": True}
        return self._3d_state

    def _3d_var_holen(self):
        if getattr(self, "_3d_var", None) is None:
            self._3d_var = tk.BooleanVar(value=False)
        return self._3d_var

    def ansicht3d_aktiv(self):
        return self._ansicht3d is not None

    def ansicht3d_umschalten(self):
        self.ansicht3d_setzen(not self.ansicht3d_aktiv())

    def _vp_fuer_3d(self):
        """Viewport that the 3D switch affects in a layout: active, selected, or the only one."""
        if self._aktiver_viewport is not None:
            return self._aktiver_viewport
        vps = [x for x in self.layout_elemente if isinstance(x, Viewport)]
        sel = [x for x in vps if x in self.auswahl]
        if sel:
            return sel[0]
        return vps[0] if len(vps) == 1 else None

    def _ansicht3d_im_layout(self, an):
        """In a layout the 3D switch turns the chosen viewport 3D (iso view) or back to 2D."""
        vp = self._vp_fuer_3d()
        if vp is None:
            self.status.set(tr("d3.vp.waehlen"))
            self._3d_var_holen().set(bool(getattr(self._vp_fuer_3d(), "ansicht3d", None)))
            return
        self._snapshot()
        if an and not vp.ansicht3d:
            S.vp_ansicht_setzen(vp, self.elemente, -45.0, 35.264, False)
            if not vp.aktiv and vp not in self.auswahl:
                self.auswahl = [vp]                  # shows the view cube of the viewport
            self.status.set(tr("d3.vp.an"))
        elif not an:
            vp.ansicht3d = None
        self._3d_var_holen().set(bool(vp.ansicht3d))
        self.redraw()

    def ansicht3d_setzen(self, an):
        an = bool(an)
        if self._ist_layout():
            if self._ansicht3d is not None:
                self._ansicht3d_aus_fenster()
            self._ansicht3d_im_layout(an)
            self.werkzeuge_fuer_3d()
            return
        w = self._ansicht3d
        melden = getattr(self, "_kachel_3d_gemeldet", None)     # tiles (ui/kacheln.py)
        if an and w is None:
            # in the drawing area's place (in a tile: in that tile only)
            w = Ansicht3D(self, self.canvas.master)
            self._ansicht3d = w
            w.pack(fill=tk.BOTH, expand=True, before=self.canvas)
            self.canvas.pack_forget()
            if melden:
                melden(w)
            w.after(60, w.einpassen)
            self.ansicht3d_werkzeug(beim_oeffnen=True)
        elif not an and w is not None:
            self._ansicht3d = None
            try:
                self.canvas.pack(fill=tk.BOTH, expand=True, before=w)
                if melden:
                    melden(None)
                w.destroy()
            except Exception:
                import traceback
                traceback.print_exc()
            try:
                self.redraw()
            except Exception:
                import traceback
                traceback.print_exc()
        self._3d_var_holen().set(an)
        # the 2D-only tool buttons must come back even if closing the 3D view had a problem
        self.werkzeuge_fuer_3d()
        self.root.after_idle(self.werkzeuge_fuer_3d)

    def _ansicht3d_aus_fenster(self):
        w = self._ansicht3d
        if w is not None:
            self.canvas.pack(fill=tk.BOTH, expand=True, before=w)
            self._ansicht3d = None
            w.destroy()

    def ansicht3d_werkzeug(self, beim_oeffnen=False):
        """Called when the tool changes (and when 3D opens): in 3D the basic tools Line,
        Polyline, Circle, Rectangle and Dimension work on the work plane / as 3D
        dimension; other 2D tools switch back to the 2D view."""
        w = self._ansicht3d
        if w is None or self._ist_layout():
            return
        wz = self.aktives_werkzeug.get()
        if wz in WERKZEUG_3D:
            w.modus_setzen(WERKZEUG_3D[wz])
        elif wz == "auswahl":
            if w._modus in WERKZEUG_3D.values():
                w._modus_ende()
                w.zeichne()
        else:                                      # 2D-only tool: stays in 3D, just not available
            self.aktives_werkzeug.set("auswahl")
            self._werkzeug_gewechselt_2d()
            if not beim_oeffnen:
                self.status.set(tr("d3.msg.nur_2d"))

    def werkzeuge_fuer_3d(self):
        """Greys out the toolbar buttons that only work in 2D while the 3D view is shown."""
        an = self.ansicht3d_aktiv() and not self._ist_layout()
        for key, b in getattr(self, "_wz_knoepfe", {}).items():
            if key in WERKZEUG_3D or key == "auswahl":
                continue
            if key.startswith("cmd:") and key != "cmd:laenge":
                continue
            try:
                b.state(["disabled"] if an else ["!disabled"])
            except Exception:
                pass

    def ansicht3d_oeffnen(self):
        self.ansicht3d_setzen(True)
        return self._ansicht3d

    def ansicht3d_aktualisieren(self):
        w = self._ansicht3d
        if w is None:
            return
        try:
            w.aktualisieren()
        except Exception:
            pass

    def ansicht3d_befehl(self, cmd):
        """cmd: 'neu:<art>', 'extrudieren', 'loch', 'block', 'aufloesen', 'mass'."""
        if cmd in ("pivot", "pivot_zentrum") and not self.ansicht3d_aktiv():
            # in the 2D view the same commands move / centre the 2D manipulator
            (self.manipulator_versetzen if cmd == "pivot" else self.manipulator_zentrieren)()
            return
        w = self.ansicht3d_oeffnen()
        if cmd.startswith("neu:"):
            w.neuer_koerper(cmd.split(":", 1)[1])
        elif cmd == "extrudieren":
            w.extrudieren_dialog()
        elif cmd == "loch":
            w.loch_dialog()
        elif cmd == "block":
            w.block_bilden()
        elif cmd == "aufloesen":
            w.block_aufloesen()
        elif cmd == "verschmelzen":
            w.verschmelzen()
        elif cmd == "mass":
            w.massdialog()
        elif cmd == "drehen":
            w.drehen_dialog()
        elif cmd == "abrunden":
            w.abrunden_dialog()
        elif cmd == "hutschiene":
            w.modus_setzen("hutschiene")
        elif cmd == "xref":
            w.xref_starten()
        elif cmd == "pivot":
            w.modus_setzen("pivot")
        elif cmd == "pivot_zentrum":
            w.pivot_zuruecksetzen()
