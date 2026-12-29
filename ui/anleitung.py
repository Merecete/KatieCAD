# -*- coding: utf-8 -*-
"""
katiecad/ui/anleitung.py - Window "User guide" (Help menu).

Shows the quick guide of the program (docs/ANLEITUNG.md, USER_GUIDE.md, USER_GUIDE.fr.md,
USER_GUIDE.es.md) in the program: a list of the chapters on the left, the text on the right,
a search over the whole guide, and a choice of the language of the guide.

The data part (`datei_fuer`, `lesen`, `abschnitte`) needs no Tk. The markdown is turned into
plain text (the text widget of the Kivy layer shows no styles): headings as lines, tables as one
line per row, list points with a bullet.
"""

import os
import re
import sys

import tkinter as tk
from tkinter import ttk

from katiecad.common.i18n import tr, SPRACHE

DATEIEN = {"de": "ANLEITUNG.md", "en": "USER_GUIDE.md",
           "fr": "USER_GUIDE.fr.md", "es": "USER_GUIDE.es.md"}
NAMEN = (("de", "Deutsch"), ("en", "English"), ("es", "Español"), ("fr", "Français"))

_WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def docs_ordner():
    """Folder `docs` next to the program (source tree, PyInstaller data folder or exe folder)."""
    for b in (_WURZEL, getattr(sys, "_MEIPASS", ""), os.path.dirname(sys.executable)):
        if b and os.path.isdir(os.path.join(b, "docs")):
            return os.path.join(b, "docs")
    return os.path.join(_WURZEL, "docs")


def datei_fuer(sprache):
    """Path of the guide in the language (English if the language has none)."""
    d = docs_ordner()
    p = os.path.join(d, DATEIEN.get(sprache, DATEIEN["en"]))
    return p if os.path.isfile(p) else os.path.join(d, DATEIEN["en"])


def lesen(sprache):
    """Text of the guide or None."""
    try:
        with open(datei_fuer(sprache), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


# ---------------------------------------------------------------------------
# markdown -> plain text
# ---------------------------------------------------------------------------
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def _inline(s):
    """Removes the inline markup: links, bold, italics; code in `backticks` becomes «code»."""
    s = _LINK.sub(r"\1", s)
    s = s.replace("**", "").replace("__", "")
    s = re.sub(r"`([^`\n]+)`", "\u00ab\\1\u00bb", s)       # code (commands, file names) in «guillemets»
    s = re.sub(r"(?<![\w*`])\*(?!\s)([^*`\n]+?)(?<!\s)\*(?![\w*])", r"\1", s)
    return s.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&")


def _tabelle(zeilen):
    """Table rows -> one line per row: 'cell - cell'. The header row is left out."""
    out = []
    if len(zeilen) > 1 and re.fullmatch(r"[\s|:\-]+", zeilen[1]):
        zeilen = zeilen[2:]             # header row (it only repeats the column names) and rule
    for z in zeilen:
        zellen = [c.strip() for c in z.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in zellen):
            continue
        zellen = [_inline(c) for c in zellen]
        if len(zellen) >= 2:
            out.append("• " + zellen[0] + "  -  " + "  |  ".join(c for c in zellen[1:] if c))
        else:
            out.append("• " + zellen[0])
    return out


def klartext(zeilen):
    """List of markdown lines -> list of plain text lines (paragraphs joined to one line, so
    the text widget wraps them)."""
    out, absatz, tab = [], [], []
    code = False

    def absatz_ende():
        if absatz:
            out.append(" ".join(absatz))
            del absatz[:]

    def tab_ende():
        if tab:
            out.extend(_tabelle(tab))
            del tab[:]

    for roh in zeilen:
        z = roh.rstrip()
        if z.lstrip().startswith("```"):
            absatz_ende()
            tab_ende()
            code = not code
            continue
        if code:
            out.append("    " + z)
            continue
        if z.lstrip().startswith("|"):
            absatz_ende()
            tab.append(z)
            continue
        tab_ende()
        if not z.strip() or re.fullmatch(r"-{3,}", z.strip()):
            absatz_ende()
            if out and out[-1] != "":
                out.append("")
            continue
        m = re.match(r"^(#{3,6})\s+(.*)$", z)
        if m:
            absatz_ende()
            if out and out[-1] != "":
                out.append("")
            out.append("▸ " + _inline(m.group(2)).upper())
            out.append("")
            continue
        m = re.match(r"^(\s*)([-*])\s+(.*)$", z)
        if m:
            absatz_ende()
            tief = len(m.group(1)) >= 2
            out.append(("      – " if tief else "• ") + _inline(m.group(3)))
            continue
        m = re.match(r"^(\s*)(\d+\.)\s+(.*)$", z)
        if m:
            absatz_ende()
            out.append(m.group(2) + " " + _inline(m.group(3)))
            continue
        if z.startswith(">"):
            z = z.lstrip("> ")
        if roh.startswith((" ", "\t")) and out and out[-1].startswith(("•", "      –")) and not absatz:
            out[-1] += " " + _inline(z.strip())         # continuation line of a list point
            continue
        if roh.startswith((" ", "\t")) and out and re.match(r"^\d+\. ", out[-1]) and not absatz:
            out[-1] += " " + _inline(z.strip())
            continue
        absatz.append(_inline(z.strip()))
    absatz_ende()
    tab_ende()
    while out and out[-1] == "":
        out.pop()
    # a list with long points gets a blank line between the points (a run of consecutive bullets)
    luftig, lauf = [], []

    def lauf_ende():
        if len(lauf) > 1 and any(len(z) > 140 for z in lauf):
            for k, z in enumerate(lauf):
                luftig.append(z)
                if k + 1 < len(lauf):
                    luftig.append("")
        else:
            luftig.extend(lauf)
        del lauf[:]

    for z in out:
        if z.startswith("\u2022 "):
            lauf.append(z)
        else:
            lauf_ende()
            luftig.append(z)
    lauf_ende()
    return luftig


def abschnitte(text):
    """[(title, [plain lines])] - one entry per `## ` chapter, the part before the first chapter
    (title and introduction) first. The table of contents of the file is left out (the list
    on the left is the table of contents)."""
    teile = re.split(r"^##\s+(.*)$", text, flags=re.M)
    kopf = teile[0].splitlines()
    titel = ""
    rest = []
    for z in kopf:
        if z.startswith("# ") and not titel:
            titel = _inline(z[2:].strip())
        elif not z.startswith(">") or "](" not in z:
            rest.append(z)             # (the quote with the link to the other language is dropped)
    out = []
    einleitung = klartext(rest)
    if einleitung:
        out.append((titel or "KatieCAD", einleitung))
    for i in range(1, len(teile), 2):
        name = _inline(teile[i].strip())
        zeilen = teile[i + 1].splitlines()
        if sum(1 for z in zeilen if re.match(r"^\s*\d+\.\s+\[", z)) >= 5:
            continue                    # table of contents
        out.append((name, klartext(zeilen)))
    return out


# ---------------------------------------------------------------------------
# window
# ---------------------------------------------------------------------------
def zeige(app):
    """Opens the window (only one at a time)."""
    alt = getattr(app, "_anleitung", None)
    try:
        if alt is not None and alt.winfo_exists():
            alt.deiconify()
            alt.lift()
            alt.focus_force()
            return
    except tk.TclError:
        pass
    from katiecad.model.core import FARBEN
    win = tk.Toplevel(app.root)
    app._anleitung = win
    win.title(tr("hilfe.anl.titel") + " - KatieCAD")
    win.transient(app.root)
    win.configure(bg=FARBEN["bg_mittel"])
    win.geometry("980x680")
    win.minsize(560, 360)

    sprache = SPRACHE["aktuell"] if SPRACHE["aktuell"] in DATEIEN else "en"
    zustand = {"sprache": sprache, "abschn": [], "zeigt": None, "treffer": [], "nr": -1,
               "suche": ""}

    kopf = ttk.Frame(win, padding=(10, 10, 10, 4))
    kopf.pack(fill=tk.X)
    ttk.Label(kopf, text=tr("hilfe.anl.sprache")).pack(side=tk.LEFT)
    sp_var = tk.StringVar(value=dict(NAMEN)[sprache])
    wahl = ttk.Combobox(kopf, textvariable=sp_var, values=[n for _k, n in NAMEN],
                        state="readonly", width=12)
    wahl.pack(side=tk.LEFT, padx=(6, 18))
    ttk.Label(kopf, text=tr("hilfe.tasten.suche")).pack(side=tk.LEFT)
    such_var = tk.StringVar()
    eingabe = ttk.Entry(kopf, textvariable=such_var)
    eingabe.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))
    zaehler = ttk.Label(kopf, text="", width=12)
    zaehler.pack(side=tk.LEFT, padx=(8, 0))

    mitte = ttk.Frame(win, padding=(10, 0, 10, 4))
    mitte.pack(fill=tk.BOTH, expand=True)
    links = ttk.Frame(mitte)
    links.pack(side=tk.LEFT, fill=tk.Y)
    baum = ttk.Treeview(links, columns=("t",), show="", selectmode="browse", height=20)
    baum.column("#0", width=0, stretch=False)
    baum.column("t", width=300, stretch=True)
    baum.pack(side=tk.LEFT, fill=tk.Y)
    rechts = ttk.Frame(mitte)
    rechts.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
    txt = tk.Text(rechts, wrap="word", bg=FARBEN["bg_dunkel"], fg=FARBEN["text"],
                  insertbackground=FARBEN["text"], selectbackground=FARBEN["cyan"],
                  selectforeground=FARBEN["bg_dunkel"], relief="flat", bd=0,
                  highlightthickness=0, font=("TkDefaultFont", 10), padx=14, pady=10)
    sb = ttk.Scrollbar(rechts, orient=tk.VERTICAL, command=txt.yview)
    txt.configure(yscrollcommand=sb.set)
    txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    sb.pack(side=tk.RIGHT, fill=tk.Y)

    ttk.Label(win, text=tr("hilfe.anl.hinweis"), style="Hint.TLabel", wraplength=900,
              justify=tk.LEFT, padding=(10, 0, 10, 8)).pack(fill=tk.X)

    def anzeigen(nr, markieren=None):
        """Chapter `nr` into the text widget; markieren = (start, ende) positions to select."""
        if not (0 <= nr < len(zustand["abschn"])):
            return
        titel, zeilen = zustand["abschn"][nr]
        if zustand["zeigt"] != nr:
            zustand["zeigt"] = nr
            txt.configure(state="normal")
            txt.delete("1.0", tk.END)
            txt.insert("1.0", titel.upper() + "\n\n" + "\n".join(zeilen))
            txt.configure(state="disabled")
            txt.see("1.0")
        if markieren is not None:
            a, b = markieren
            txt.tag_remove("sel", "1.0", tk.END)
            txt.tag_add("sel", "1.0+%dc" % a, "1.0+%dc" % b)
            txt.see("1.0+%dc" % a)

    def laden(sp):
        text = lesen(sp)
        zustand["sprache"] = sp
        zustand["zeigt"] = None
        if text is None:
            zustand["abschn"] = [(tr("hilfe.anl.titel"),
                                  [tr("hilfe.anl.fehlt", datei=DATEIEN.get(sp, "?"))])]
        else:
            zustand["abschn"] = abschnitte(text)
        liste_fuellen()

    def liste_fuellen(*_):
        such = such_var.get().strip().lower()
        zustand["suche"] = such
        baum.delete(*baum.get_children())
        treffer = []
        for i, (titel, zeilen) in enumerate(zustand["abschn"]):
            volltext = titel.upper() + "\n\n" + "\n".join(zeilen)
            if such:
                low = volltext.lower()
                p = low.find(such)
                if p < 0:
                    continue
                while p >= 0:
                    treffer.append((i, p, p + len(such)))
                    p = low.find(such, p + 1)
            baum.insert("", tk.END, iid="k%d" % i, values=(titel,))
        zustand["treffer"] = treffer
        zustand["nr"] = -1
        zaehler.configure(text=("%d" % len(treffer)) if such else "")
        kinder = baum.get_children()
        if kinder:
            baum.selection_set(kinder[0])
            zustand["zeigt"] = None
            anzeigen(int(kinder[0][1:]))
        else:
            txt.configure(state="normal")
            txt.delete("1.0", tk.END)
            txt.configure(state="disabled")

    def gewaehlt(*_):
        sel = baum.selection()
        if sel:
            anzeigen(int(sel[0][1:]))

    def naechster(*_):
        t = zustand["treffer"]
        if not t:
            return "break"
        zustand["nr"] = (zustand["nr"] + 1) % len(t)
        i, a, b = t[zustand["nr"]]
        try:
            baum.selection_set("k%d" % i)
        except tk.TclError:
            pass
        anzeigen(i, (a, b))
        zaehler.configure(text="%d / %d" % (zustand["nr"] + 1, len(t)))
        return "break"

    def sprache_gewechselt(*_):
        for k, n in NAMEN:
            if n == sp_var.get():
                laden(k)
                return

    such_var.trace_add("write", liste_fuellen)
    baum.bind("<<TreeviewSelect>>", gewaehlt)
    wahl.bind("<<ComboboxSelected>>", sprache_gewechselt)
    eingabe.bind("<Return>", naechster)
    win.bind("<Escape>", lambda e: win.destroy())
    laden(sprache)
    eingabe.focus_set()
