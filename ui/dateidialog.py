# -*- coding: utf-8 -*-
"""
katiecad/ui/dateidialog.py - KatieCAD's own file dialog (open, save, choose folder), the same on
every system and in the design of the program (BSD-3-Clause).

Used by filedialog (ui/kt/dlgmod.py): askopenfilename, askopenfilenames, asksaveasfilename and
askdirectory open this dialog instead of the system dialogs. It has a list of places, the folder
list, a path line, a file name field, a file type list (as in Windows / Linux) and "New folder".
"""

import fnmatch
import os
import sys
import time
import tkinter as tk
from tkinter import ttk

from katiecad.common.i18n import tr
from katiecad.model.core import FARBEN
from katiecad.ui import meldung as messagebox
from katiecad.ui.dialogs import _modal, _zentrieren

_LETZTER_ORDNER = [None]          # the folder of the last dialog (start folder without initialdir)


def _muster(pattern):
    if isinstance(pattern, str):
        return pattern.split()
    return [str(x) for x in pattern]


def typ_gruppen(filetypes):
    """[(label shown, [patterns], [extensions without dot])] of the Tk filetypes list.
    An entry with '*' / '*.*' has no extensions (shows everything)."""
    gruppen = []
    try:
        for eintrag in filetypes or []:
            muster = [m for m in _muster(eintrag[1]) if m]
            if not muster:
                continue
            endungen = []
            for m in muster:
                if m.startswith("*.") and not any(c in m[2:] for c in "*?[]") and len(m) > 2:
                    e = m[2:].lower()
                    if e not in endungen:
                        endungen.append(e)
            alle = any(m in ("*", "*.*") for m in muster)
            text = str(eintrag[0])
            if not alle:
                text += " (%s)" % ", ".join(muster)
            gruppen.append((text, muster, [] if alle else endungen))
    except (TypeError, IndexError):
        return []
    return gruppen


def passt(name, muster):
    n = name.lower()
    return any(fnmatch.fnmatch(n, m.lower()) for m in muster)


def endung_anpassen(name, gruppe_endungen, alle_endungen, vorgabe=""):
    """File name for saving: a typed known extension stays, otherwise the one of the chosen type
    (or the default extension) is appended."""
    if not name:
        return name
    e = os.path.splitext(name)[1].lower().lstrip(".")
    if e and e in alle_endungen:
        return name
    ziel = (gruppe_endungen[0] if gruppe_endungen else vorgabe.lstrip(".")).strip()
    if not ziel:
        return name
    if e and e == ziel.lower():
        return name
    return name + "." + ziel


def _orte():
    """[(label, folder)] - home folder, its usual subfolders, drives / root."""
    liste = []
    heim = os.path.expanduser("~")
    if os.path.isdir(heim):
        liste.append((os.path.basename(heim.rstrip("/\\")) or heim, heim))
    for n in ("Desktop", "Documents", "Dokumente", "Downloads", "Pictures", "Bilder", "Schreibtisch"):
        p = os.path.join(heim, n)
        if os.path.isdir(p) and p not in [o[1] for o in liste]:
            liste.append((n, p))
    if sys.platform.startswith("win"):
        import string
        for b in string.ascii_uppercase:
            if os.path.isdir(b + ":\\"):
                liste.append((b + ":", b + ":\\"))
    else:
        liste.append((tr("dlg.fd.computer"), "/"))
        if sys.platform == "darwin" and os.path.isdir("/Volumes"):
            liste.append(("Volumes", "/Volumes"))
    return liste


def _groesse(n):
    for einheit in ("B", "KB", "MB", "GB"):
        if n < 1024 or einheit == "GB":
            return ("%d %s" % (n, einheit)) if einheit == "B" else ("%.1f %s" % (n, einheit))
        n /= 1024.0


class DateiDialog(tk.Toplevel):
    """modus: 'open', 'openmultiple', 'save' or 'folder'. result: path, tuple of paths ('' / () when
    cancelled)."""

    def __init__(self, parent, modus, titel=None, filetypes=None, initialdir=None,
                 initialfile=None, defaultextension=None, mustexist=False):
        super().__init__(parent)
        self.modus = modus
        self.result = () if modus == "openmultiple" else ""
        self._gruppen = typ_gruppen(filetypes) if modus != "folder" else []
        self._alle_endungen = [e for g in self._gruppen for e in g[2]]
        self._vorgabe_endung = (defaultextension or "").lstrip(".").lower()
        self._eintraege = {}
        self._ordner = None
        self.title(titel or tr({"open": "dlg.fd.titel_oeffnen", "openmultiple": "dlg.fd.titel_oeffnen",
                                "save": "dlg.fd.titel_speichern",
                                "folder": "dlg.fd.titel_ordner"}[modus]))
        self.transient(parent)
        _modal(self)
        self.configure(bg=FARBEN["bg_mittel"])
        self.geometry("860x520")
        self.minsize(640, 400)

        # ---- top: up, path
        kopf = ttk.Frame(self, padding=(10, 10, 10, 4))
        kopf.pack(fill=tk.X)
        ttk.Button(kopf, text="↑", width=3, command=self._hoch).pack(side=tk.LEFT)
        self._pfad_var = tk.StringVar()
        self._pfad = ttk.Entry(kopf, textvariable=self._pfad_var)
        self._pfad.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 0))
        self._pfad.bind("<Return>", lambda e: self._pfad_gehe())

        # ---- middle: places | list
        mitte = ttk.Frame(self, padding=(10, 4))
        mitte.pack(fill=tk.BOTH, expand=True)
        links = ttk.Frame(mitte)
        links.pack(side=tk.LEFT, fill=tk.Y)
        self._orte = _orte()
        self._ortbaum = ttk.Treeview(links, columns=("n",), show="", height=10, selectmode="browse")
        self._ortbaum.column("n", width=150, anchor=tk.W)
        for i, (name, _p) in enumerate(self._orte):
            self._ortbaum.insert("", tk.END, iid="o%d" % i, values=[name])
        self._ortbaum.pack(fill=tk.Y, expand=True)
        self._ortbaum.bind("<<TreeviewSelect>>", self._ort_gewaehlt)

        rechts = ttk.Frame(mitte)
        rechts.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0))
        sel = "extended" if modus == "openmultiple" else "browse"
        self.baum = ttk.Treeview(rechts, columns=("name", "datum", "groesse"), show="headings",
                                 selectmode=sel)
        self.baum.heading("name", text=tr("dlg.fd.spalte_name"))
        self.baum.heading("datum", text=tr("dlg.fd.spalte_datum"))
        self.baum.heading("groesse", text=tr("dlg.fd.spalte_groesse"))
        self.baum.column("name", width=380, anchor=tk.W)
        self.baum.column("datum", width=140, anchor=tk.W)
        self.baum.column("groesse", width=80, anchor=tk.E)
        sb = ttk.Scrollbar(rechts, orient=tk.VERTICAL, command=self.baum.yview)
        self.baum.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.baum.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.baum.bind("<<TreeviewSelect>>", self._auswahl_geaendert)
        self.baum.bind("<Double-1>", self._doppelklick)

        # ---- bottom: file name, type, buttons
        fuss = ttk.Frame(self, padding=(10, 4, 10, 10))
        fuss.pack(fill=tk.X)
        fuss.columnconfigure(1, weight=1)
        self._name_var = tk.StringVar(value=initialfile or "")
        if modus != "folder":
            ttk.Label(fuss, text=tr("dlg.fd.dateiname")).grid(row=0, column=0, sticky=tk.W, pady=3)
            self._name = ttk.Entry(fuss, textvariable=self._name_var)
            self._name.grid(row=0, column=1, sticky=tk.EW, padx=(8, 0), pady=3)
            self._name.bind("<Return>", lambda e: self._ok())
        else:
            self._name = None
        self._typ_var = tk.StringVar()
        self._typ = None
        if len(self._gruppen) >= 1 and modus != "folder":
            ttk.Label(fuss, text=tr("dlg.dateityp")).grid(row=1, column=0, sticky=tk.W, pady=3)
            self._typ = ttk.Combobox(fuss, textvariable=self._typ_var, state="readonly",
                                     values=[g[0] for g in self._gruppen])
            self._typ.grid(row=1, column=1, sticky=tk.EW, padx=(8, 0), pady=3)
            vor = 0
            if self._vorgabe_endung:
                vor = next((i for i, g in enumerate(self._gruppen)
                            if self._vorgabe_endung in g[2]), 0)
            self._typ.current(vor)
            self._typ.bind("<<ComboboxSelected>>", self._typ_geaendert)
            if modus == "save" and initialfile:
                self._name_var.set(endung_anpassen(initialfile, self._gruppen[vor][2],
                                                   self._alle_endungen, self._vorgabe_endung))
        bf = ttk.Frame(fuss)
        bf.grid(row=2, column=0, columnspan=2, sticky=tk.EW, pady=(8, 0))
        if modus in ("save", "folder"):
            ttk.Button(bf, text=tr("dlg.fd.ordner_neu"), command=self._ordner_neu).pack(side=tk.LEFT)
        ttk.Button(bf, text=tr("dlg.abbrechen"), command=self.destroy).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(bf, text=tr({"save": "dlg.fd.speichern", "folder": "dlg.fd.waehlen"}.get(
            modus, "dlg.fd.oeffnen")), command=self._ok).pack(side=tk.RIGHT)
        self.bind("<Escape>", lambda e: self.destroy())

        start = initialdir if initialdir and os.path.isdir(str(initialdir)) else None
        if start is None and initialfile and os.path.isabs(str(initialfile)):
            start = os.path.dirname(str(initialfile))
        if start is None and _LETZTER_ORDNER[0] and os.path.isdir(_LETZTER_ORDNER[0]):
            start = _LETZTER_ORDNER[0]
        if start is None or not os.path.isdir(start):
            start = os.path.expanduser("~")
        if modus != "folder" and initialfile and os.path.isabs(str(initialfile)):
            self._name_var.set(os.path.basename(str(initialfile)))
        self._gehe_zu(os.path.abspath(str(start)))
        _zentrieren(self, parent)
        try:
            (self._name or self.baum).focus_set()
        except Exception:
            pass
        self.wait_window(self)

    # ---------------------------------------------------------------- navigation
    def _gruppe(self):
        if self._typ is None:
            return None
        try:
            return self._gruppen[self._typ.current()]
        except (IndexError, tk.TclError):
            return self._gruppen[0] if self._gruppen else None

    def _gehe_zu(self, ordner):
        try:
            namen = sorted(os.listdir(ordner), key=lambda s: s.lower())
        except OSError as e:
            messagebox.showerror(self.title(), tr("dlg.fd.fehler_ordner", ordner=ordner, fehler=e),
                                 parent=self)
            return False
        self._ordner = ordner
        self._pfad_var.set(ordner)
        g = self._gruppe()
        ordner_liste, datei_liste = [], []
        for n in namen:
            if n.startswith("."):
                continue
            p = os.path.join(ordner, n)
            try:
                if os.path.isdir(p):
                    ordner_liste.append((n, p))
                elif self.modus != "folder" and (g is None or passt(n, g[1])):
                    datei_liste.append((n, p))
            except OSError:
                continue
        self._eintraege = {}
        for i in self.baum.get_children():
            self.baum.delete(i)
        for art, liste in (("d", ordner_liste), ("f", datei_liste)):
            for n, p in liste:
                try:
                    st = os.stat(p)
                    datum = time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))
                    gr = "" if art == "d" else _groesse(st.st_size)
                except OSError:
                    datum, gr = "", ""
                iid = "e%d" % len(self._eintraege)
                self._eintraege[iid] = (art, n, p)
                self.baum.insert("", tk.END, iid=iid, values=[(n + "/") if art == "d" else n, datum, gr])
        try:
            self.baum.yview_moveto(0)
        except Exception:
            pass
        return True

    def _hoch(self):
        eltern = os.path.dirname(self._ordner.rstrip("/\\")) if self._ordner else None
        if eltern and eltern != self._ordner:
            self._gehe_zu(eltern)

    def _pfad_gehe(self):
        p = os.path.expanduser(self._pfad_var.get().strip())
        if os.path.isdir(p):
            self._gehe_zu(os.path.abspath(p))
        else:
            messagebox.showerror(self.title(), tr("dlg.fd.fehler_ordner", ordner=p, fehler="-"),
                                 parent=self)
            self._pfad_var.set(self._ordner or "")

    def _ort_gewaehlt(self, _e=None):
        s = self._ortbaum.selection()
        if s:
            try:
                self._gehe_zu(self._orte[int(s[0][1:])][1])
            except (ValueError, IndexError):
                pass

    def _auswahl_geaendert(self, _e=None):
        sel = [self._eintraege[i] for i in self.baum.selection() if i in self._eintraege]
        dateien = [e for e in sel if e[0] == "f"]
        if self._name is not None and dateien:
            if len(dateien) == 1:
                self._name_var.set(dateien[0][1])
            else:
                self._name_var.set(" ".join('"%s"' % d[1] for d in dateien))

    def _doppelklick(self, _e=None):
        s = self.baum.selection()
        if not s or s[0] not in self._eintraege:
            return
        art, _n, p = self._eintraege[s[0]]
        if art == "d":
            self._gehe_zu(p)
        else:
            self._ok()

    def _typ_geaendert(self, _e=None):
        g = self._gruppe()
        if self.modus == "save" and g is not None:
            name = self._name_var.get().strip()
            e = os.path.splitext(name)[1].lower().lstrip(".")
            if name and (e in self._alle_endungen) and g[2]:
                self._name_var.set(os.path.splitext(name)[0] + "." + g[2][0])
        self._gehe_zu(self._ordner)

    # ---------------------------------------------------------------- actions
    def _ordner_neu(self):
        from katiecad.ui.kt.dlgmod import simpledialog
        name = simpledialog.askstring(tr("dlg.fd.ordner_neu"), tr("dlg.fd.ordner_name"), parent=self)
        if not name or not name.strip():
            return
        name = name.strip()
        if any(c in name for c in '/\\:*?"<>|'):
            messagebox.showerror(self.title(), tr("dlg.fd.ordner_ungueltig"), parent=self)
            return
        ziel = os.path.join(self._ordner, name)
        try:
            os.makedirs(ziel, exist_ok=True)
        except OSError as e:
            messagebox.showerror(self.title(), str(e), parent=self)
            return
        self._gehe_zu(ziel)

    def _fertig(self, ergebnis):
        self.result = ergebnis
        pfade = ergebnis if isinstance(ergebnis, tuple) else (ergebnis,)
        if pfade and pfade[0]:
            _LETZTER_ORDNER[0] = os.path.dirname(pfade[0]) if self.modus != "folder" else pfade[0]
        self.destroy()

    def _ok(self):
        if self.modus == "folder":
            s = self.baum.selection()
            ziel = self._ordner
            if s and s[0] in self._eintraege and self._eintraege[s[0]][0] == "d":
                ziel = self._eintraege[s[0]][2]
            if ziel and os.path.isdir(ziel):
                self._fertig(ziel)
            return
        text = self._name_var.get().strip()
        if not text:
            return
        if self.modus == "openmultiple" and text.startswith('"'):
            namen = [t for t in text.split('"') if t.strip()]
            pfade = tuple(os.path.join(self._ordner, n) for n in namen)
            if all(os.path.isfile(p) for p in pfade) and pfade:
                self._fertig(pfade)
            else:
                messagebox.showerror(self.title(), tr("dlg.fd.fehlt"), parent=self)
            return
        pfad = text if os.path.isabs(os.path.expanduser(text)) else os.path.join(self._ordner, text)
        pfad = os.path.expanduser(pfad)
        if os.path.isdir(pfad):                       # a folder typed / selected: go there
            self._gehe_zu(os.path.abspath(pfad))
            self._name_var.set("")
            return
        if self.modus == "save":
            g = self._gruppe()
            pfad = os.path.join(os.path.dirname(pfad), endung_anpassen(
                os.path.basename(pfad), g[2] if g else [], self._alle_endungen, self._vorgabe_endung))
            if not os.path.isdir(os.path.dirname(pfad)):
                messagebox.showerror(self.title(), tr("dlg.fd.fehler_ordner",
                                                      ordner=os.path.dirname(pfad), fehler="-"), parent=self)
                return
            if os.path.exists(pfad) and not messagebox.askyesno(
                    self.title(), tr("dlg.ersetzen", n=os.path.basename(pfad)),
                    default=messagebox.NO, parent=self):
                return
            self._fertig(pfad)
            return
        if not os.path.isfile(pfad):
            messagebox.showerror(self.title(), tr("dlg.fd.fehlt"), parent=self)
            return
        self._fertig((pfad,) if self.modus == "openmultiple" else pfad)


def datei_dialog(parent, modus, **kw):
    kw.pop("multiple", None)
    erlaubt = ("title", "filetypes", "initialdir", "initialfile", "defaultextension", "mustexist")
    d = DateiDialog(parent, modus, titel=kw.get("title"),
                    **{k: v for k, v in kw.items() if k in erlaubt and k != "title"})
    return d.result
