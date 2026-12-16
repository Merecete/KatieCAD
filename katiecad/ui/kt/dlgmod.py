# -*- coding: utf-8 -*-
"""
katiecad/ui/kt/dlgmod.py - filedialog, colorchooser, messagebox and simpledialog for the
Kivy layer (BSD-3-Clause).

File and colour dialogs stay the native ones of the system: they are opened through the
real tkinter (an invisible Tk root), exactly the dialogs the Tk version showed. The Kivy
window simply waits meanwhile, as it did under Tk. simpledialog is rebuilt with the layer's
own widgets, looking like Tk's plain dialog.
"""

import sys
import types

from katiecad.ui.kt import tkmod as T

ECHT = {}          # the real tkinter modules (filled by kt.installieren)
_echte_wurzel = [None]


def _wurzel():
    """The invisible root window of the real tkinter for the native dialogs (created once, hidden,
    always on top, with the KatieCAD icon).
    """
    r = _echte_wurzel[0]
    tk = ECHT["tkinter"]
    if r is None:
        r = tk.Tk()
        r.withdraw()
        try:                                  # KatieCAD symbol instead of the Tk feather
            from katiecad.ui.app import _symbol_datei
            ico = _symbol_datei("KatieCAD.ico")
            if ico and sys.platform.startswith("win"):
                r.iconbitmap(default=ico)
        except Exception:
            pass
        try:
            r.attributes("-topmost", True)
        except Exception:
            pass
        _echte_wurzel[0] = r
    return r


def _nativ(modul, funktion, kw):
    """Opens a native dialog of the real tkinter (e.g. filedialog.askopenfilename) and returns its
    result. The button release that closed the native dialog never reaches the Kivy window, so
    the pressed buttons and the mouse target of the layer are cleared afterwards.
    """
    kw.pop("parent", None)
    r = _wurzel()
    try:
        r.lift()
        erg = getattr(ECHT[modul], funktion)(parent=r, **kw)
    finally:
        try:
            r.update()
        except Exception:
            pass
    root = T._base.ROOT[0]
    if root is not None:
        root._kt_knoepfe.clear()           # the button release went to the native dialog
        root._kt_maus_ziel = None
    return erg


def _modul(name, **funktionen):
    m = types.ModuleType(name)
    for k, v in funktionen.items():
        setattr(m, k, v)
    return m


# ------------------------------------------------------------ macOS: system dialogs without Tk
# Tk 9 cannot be started inside the SDL / Kivy process on the Mac (it asks the application object
# for macOSVersion, which SDLApplication does not have -> the whole program is terminated). So the
# file and colour dialogs are the system ones, opened through osascript (a separate process).
def _as_text(t):
    return '"' + str(t).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _mac_endungen(filetypes):
    """File name extensions of the Tk filetypes list (wildcard-only entries are ignored)."""
    liste = []
    try:
        for eintrag in filetypes or []:
            muster = eintrag[1]
            muster = muster.split() if isinstance(muster, str) else list(muster)
            for m in muster:
                m = str(m).strip()
                if m.startswith("*.") and len(m) > 2 and not any(c in m[2:] for c in "*?[]"):
                    e = m[2:].lower().lstrip(".")
                    if e and e not in liste:
                        liste.append(e)
    except (TypeError, IndexError):
        return []
    return liste


def _osascript(zeilen):
    """Runs an AppleScript; returns the text it prints, or None when cancelled or on error."""
    import subprocess
    try:
        r = subprocess.run(["osascript", "-e", "tell current application to activate"]
                           + [x for z in zeilen for x in ("-e", z)],
                           capture_output=True, text=True, timeout=None)
    except (OSError, ValueError):
        return None
    if r.returncode != 0:
        return None                      # cancelled (error -128) or not possible
    return r.stdout.rstrip("\n")


def _mac_dateidialog(funktion, kw):
    import os
    titel = kw.get("title")
    prompt = (" with prompt " + _as_text(titel)) if titel else ""
    ordner = kw.get("initialdir")
    ort = ""
    if ordner and os.path.isdir(str(ordner)):
        ort = " default location (POSIX file %s)" % _as_text(os.path.abspath(str(ordner)))
    if funktion in ("askopenfilename", "askopenfilenames", "askopenfile", "askopenfiles"):
        endungen = _mac_endungen(kw.get("filetypes"))
        typen = (" of type {%s}" % ", ".join(_as_text(e) for e in endungen)) if endungen else ""
        mehrere = funktion in ("askopenfilenames", "askopenfiles")
        if mehrere:
            z = ["set r to choose file%s%s%s with multiple selections allowed" % (prompt, typen, ort),
                 "set o to \"\"", "repeat with f in r", "set o to o & POSIX path of f & linefeed",
                 "end repeat", "o"]
        else:
            z = ["POSIX path of (choose file%s%s%s)" % (prompt, typen, ort)]
        erg = _osascript(z)
        if mehrere:
            return tuple(x for x in (erg or "").split("\n") if x)
        return erg or ""
    if funktion == "askdirectory":
        return _osascript(["POSIX path of (choose folder%s%s)" % (prompt, ort)]) or ""
    # asksaveasfilename
    name = kw.get("initialfile") or ""
    ende = kw.get("defaultextension") or ""
    ende = ("." + ende.lstrip(".")).lower() if ende else ""
    gruppen = _mac_gruppen(kw.get("filetypes"))
    if len(gruppen) >= 2:
        erg = _mac_speichern_mit_typ(kw, gruppen, ende, name, ordner)
        if erg is not None:
            return erg
    vorgabe = (" default name " + _as_text(name)) if name else ""
    erg = _osascript(["POSIX path of (choose file name%s%s%s)" % (prompt, vorgabe, ort)]) or ""
    if erg and ende and not os.path.splitext(erg)[1]:
        erg += ende
    return erg


# The save panel of the system with a file type list (accessory view), as in Windows / Linux. The
# panel is opened by a JavaScript for Automation script (AppKit through osascript, no Tk needed).
_MAC_SPEICHERN_JS = r"""
function run(argv) {
  ObjC.import('AppKit');
  var a = JSON.parse(argv[0]);
  var app = $.NSApplication.sharedApplication;
  app.setActivationPolicy($.NSApplicationActivationPolicyAccessory);
  app.activateIgnoringOtherApps(true);
  var p = $.NSSavePanel.savePanel;
  p.canCreateDirectories = true;
  if (a.titel) { p.message = $(a.titel); }
  p.nameFieldStringValue = $(a.name);
  if (a.ordner) { p.directoryURL = $.NSURL.fileURLWithPath($(a.ordner)); }
  var pop = $.NSPopUpButton.alloc.initWithFramePullsDown($.NSMakeRect(90, 8, 320, 26), false);
  for (var i = 0; i < a.typen.length; i++) { pop.addItemWithTitle($(a.typen[i])); }
  pop.selectItemAtIndex(a.vorwahl);
  var lab = $.NSTextField.labelWithString($(a.beschriftung));
  lab.frame = $.NSMakeRect(10, 12, 78, 20);
  var v = $.NSView.alloc.initWithFrame($.NSMakeRect(0, 0, 420, 42));
  v.addSubview(lab);
  v.addSubview(pop);
  p.accessoryView = v;
  if (p.runModal() == 1) {
    return "KC_OK\t" + String(pop.indexOfSelectedItem) + "\t" + ObjC.unwrap(p.URL.path);
  }
  return "KC_ABBRUCH";
}
"""


def _mac_speichern_mit_typ(kw, gruppen, ende, name, ordner):
    """-> chosen path, '' when cancelled, None when the panel cannot be opened (then the plain
    dialog is used)."""
    import json
    import os
    import subprocess
    vorwahl = next((i for i, g in enumerate(gruppen) if ende and ende[1:] in g[1]), 0)
    if name:
        name = os.path.splitext(name)[0] + "." + gruppen[vorwahl][1][0]
    daten = {"titel": kw.get("title") or "", "name": name,
             "ordner": os.path.abspath(str(ordner)) if ordner and os.path.isdir(str(ordner)) else "",
             "typen": [g[0] for g in gruppen], "vorwahl": vorwahl,
             "beschriftung": _mac_text("dlg.dateityp", "File type")}
    try:
        r = subprocess.run(["osascript", "-l", "JavaScript", "-e", _MAC_SPEICHERN_JS,
                            json.dumps(daten)], capture_output=True, text=True, timeout=None)
    except (OSError, ValueError):
        return None
    # osascript prints the result of a JavaScript script to stdout or stderr, depending on version
    ausgabe = (r.stdout or "") + "\n" + (r.stderr or "")
    if "KC_ABBRUCH" in ausgabe:
        return ""                                  # cancelled: no second dialog
    treffer = [z for z in ausgabe.split("\n") if z.startswith("KC_OK\t")]
    if not treffer:
        if r.returncode == 0 or not (r.stderr or "").strip():
            return ""                              # no answer and no error: treated as cancelled
        print("[KatieCAD] Speichern-Dialog mit Dateityp nicht moeglich:", r.stderr.strip()[:300])
        return None                                # real error: the plain dialog is used
    try:
        _, nr, pfad = treffer[0].split("\t", 2)
        gewaehlt = gruppen[int(nr)]
    except (ValueError, IndexError):
        return None
    alle = [x for g in gruppen for x in g[1]]
    e = os.path.splitext(pfad)[1].lower().lstrip(".")
    if e not in alle:                              # none typed: the extension of the chosen type
        pfad = pfad + "." + gewaehlt[1][0]
        if os.path.exists(pfad):                   # the panel did not ask about this name
            frage = _mac_text("dlg.ersetzen", "{n} already exists. Replace it?").replace(
                "{n}", os.path.basename(pfad))
            if _osascript(["display dialog %s buttons {%s, %s} default button 2 cancel button 1" % (
                    _as_text(frage), _as_text(_mac_text("dlg.abbrechen", "Cancel")),
                    _as_text(_mac_text("dlg.ersetzen.knopf", "Replace")))]) is None:
                return ""
    return pfad


def _mac_gruppen(filetypes):
    """[(label shown, [extensions])] of the Tk filetypes (entries without a fixed extension skipped)."""
    gruppen = []
    try:
        for eintrag in filetypes or []:
            e = _mac_endungen([eintrag])
            if e:
                text = "%s (%s)" % (eintrag[0], ", ".join("*." + x for x in e))
                if text not in [g[0] for g in gruppen]:
                    gruppen.append((text, e))
    except (TypeError, IndexError):
        return []
    return gruppen


def _mac_text(schluessel, vorgabe):
    try:
        from katiecad.common.i18n import tr
        t = tr(schluessel)
        return t if t and t != schluessel else vorgabe
    except Exception:
        return vorgabe


def _mac_farbe(kw):
    start = kw.get("initialcolor") or "#808080"
    try:
        h = str(start).lstrip("#")
        rgb = [int(h[i:i + 2], 16) * 257 for i in (0, 2, 4)]
    except (ValueError, IndexError):
        rgb = [32896, 32896, 32896]
    erg = _osascript(["choose color default color {%d, %d, %d}" % tuple(rgb)])
    try:
        r, g, b = [max(0, min(255, round(int(x) / 257))) for x in erg.replace(",", " ").split()]
    except (AttributeError, ValueError):
        return (None, None)
    return ((r, g, b), "#%02x%02x%02x" % (r, g, b))


def _mac_aufraeumen():
    root = T._base.ROOT[0]
    if root is not None:
        root._kt_knoepfe.clear()
        root._kt_maus_ziel = None


# ------------------------------------------------------------ filedialog
def _fd(funktion):
    def f(**kw):
        if sys.platform == "darwin":
            kw.pop("parent", None)
            try:
                return _mac_dateidialog(funktion, kw)
            finally:
                _mac_aufraeumen()
        erg = _nativ("tkinter.filedialog", funktion, kw)
        return erg
    f.__name__ = funktion
    return f


filedialog = _modul(
    "tkinter.filedialog",
    askopenfilename=_fd("askopenfilename"), askopenfilenames=_fd("askopenfilenames"),
    asksaveasfilename=_fd("asksaveasfilename"), askdirectory=_fd("askdirectory"),
    askopenfile=_fd("askopenfile"), asksaveasfile=_fd("asksaveasfile"),
    askopenfiles=_fd("askopenfiles"))


# ------------------------------------------------------------ colorchooser
def askcolor(color=None, **kw):
    if color is not None:
        kw["initialcolor"] = color
    if sys.platform == "darwin":
        try:
            return _mac_farbe(kw)
        finally:
            _mac_aufraeumen()
    return _nativ("tkinter.colorchooser", "askcolor", kw)


colorchooser = _modul("tkinter.colorchooser", askcolor=askcolor, Chooser=None)


# ------------------------------------------------------------ messagebox (native look of Tk)
def _mb(funktion):
    def f(title=None, message=None, **kw):
        if title is not None:
            kw["title"] = title
        if message is not None:
            kw["message"] = message
        return _nativ("tkinter.messagebox", funktion, kw)
    f.__name__ = funktion
    return f


messagebox = _modul(
    "tkinter.messagebox",
    showinfo=_mb("showinfo"), showwarning=_mb("showwarning"), showerror=_mb("showerror"),
    askquestion=_mb("askquestion"), askokcancel=_mb("askokcancel"), askyesno=_mb("askyesno"),
    askyesnocancel=_mb("askyesnocancel"), askretrycancel=_mb("askretrycancel"),
    INFO="info", WARNING="warning", ERROR="error", QUESTION="question", OK="ok",
    CANCEL="cancel", YES="yes", NO="no", ABORT="abort", RETRY="retry", IGNORE="ignore",
    OKCANCEL="okcancel", YESNO="yesno", YESNOCANCEL="yesnocancel", RETRYCANCEL="retrycancel")


# ------------------------------------------------------------ simpledialog
def _abfrage_pruefen(umwandeln, minvalue, maxvalue, fehlertext, text):
    """-> (value, None) or (None, error text) like Tk's simpledialog."""
    from katiecad.common.i18n import tr
    try:
        wert = umwandeln(text)
    except ValueError:
        return None, (fehlertext or tr("dlg.eingabe.ungueltig"))
    if minvalue is not None and wert < minvalue:
        return None, tr("dlg.eingabe.min", p0=minvalue)
    if maxvalue is not None and wert > maxvalue:
        return None, tr("dlg.eingabe.max", p0=maxvalue)
    return wert, None


class _Abfrage:
    """Like tkinter.simpledialog: Label, Entry, OK / Cancel - in the colours of the program
    (built like the other dialogs: ttk widgets, background, fixed size) and in the language of the
    interface. If that should fail for any reason, the plain version is used (never no window)."""

    def __init__(self, title, prompt, initialvalue=None, parent=None, umwandeln=str,
                 minvalue=None, maxvalue=None, fehlertext=""):
        self.ergebnis = None
        args = (title, prompt, initialvalue, parent, umwandeln, minvalue, maxvalue, fehlertext)
        try:
            self._themed(*args)
        except Exception:
            import traceback
            traceback.print_exc()
            self._einfach(*args)

    def _themed(self, title, prompt, initialvalue, parent, umwandeln, minvalue, maxvalue, fehlertext):
        from katiecad.common.i18n import tr
        from katiecad.model.core import FARBEN
        from katiecad.ui.kt import ttkmod as TT
        root = T._base.ROOT[0]
        eltern = parent.winfo_toplevel() if parent is not None else root
        dlg = T.Toplevel(eltern)
        dlg.title(title or "")
        dlg.resizable(False, False)
        zeilen = 1 + len(str(prompt)) // 52 + str(prompt).count("\n")
        dlg.geometry(f"400x{100 + 18 * zeilen}")
        dlg.configure(bg=FARBEN["bg_mittel"])
        rahmen = TT.Frame(dlg, padding=12)
        rahmen.pack(fill=T.BOTH, expand=True)
        TT.Label(rahmen, text=prompt, wraplength=370).pack(anchor=T.W)
        var = T.StringVar(value="" if initialvalue is None else str(initialvalue))
        e = TT.Entry(rahmen, textvariable=var, width=40)
        e.pack(fill=T.X, pady=6)
        box = TT.Frame(rahmen)
        box.pack(pady=4)

        def schliessen():
            dlg.grab_release()
            dlg.destroy()

        def ok(_ev=None):
            wert, fehler = _abfrage_pruefen(umwandeln, minvalue, maxvalue, fehlertext, var.get())
            if fehler:
                messagebox.showwarning(tr("dlg.eingabe.titel"), fehler)
                e.focus_set()
                return "break"
            self.ergebnis = wert
            schliessen()
            return "break"

        def abbruch(_ev=None):
            schliessen()
            return "break"

        TT.Button(box, text=tr("dlg.ok"), command=ok).pack(side=T.LEFT, padx=4)
        TT.Button(box, text=tr("dlg.abbrechen"), command=abbruch).pack(side=T.LEFT, padx=4)
        dlg.bind("<Return>", ok)
        dlg.bind("<KP_Enter>", ok)
        dlg.bind("<Escape>", abbruch)
        dlg.protocol("WM_DELETE_WINDOW", abbruch)
        dlg.update_idletasks()
        if eltern is not None and eltern is not root:
            dlg.geometry(f"+{eltern.winfo_rootx() + 50}+{eltern.winfo_rooty() + 50}")
        e.focus_set()
        e.select_range(0, T.END)
        dlg.grab_set()
        dlg.wait_window()

    def _einfach(self, title, prompt, initialvalue, parent, umwandeln, minvalue, maxvalue, fehlertext):
        """Plain Tk look (white) - only the fallback."""
        root = T._base.ROOT[0]
        eltern = parent.winfo_toplevel() if parent is not None else root
        dlg = T.Toplevel(eltern)
        dlg.title(title or "")
        dlg.resizable(False, False)
        T.Label(dlg, text=prompt, justify=T.LEFT).grid(row=0, padx=5, sticky=T.W)
        e = T.Entry(dlg, name="entry")
        e.grid(row=1, padx=5, sticky=T.W + T.E)
        if initialvalue is not None:
            e.insert(0, str(initialvalue))
            e.select_range(0, T.END)
        box = T.Frame(dlg)

        def schliessen():
            dlg.grab_release()
            dlg.destroy()

        def ok(_ev=None):
            wert, fehler = _abfrage_pruefen(umwandeln, minvalue, maxvalue, fehlertext, e.get())
            if fehler:
                messagebox.showwarning("", fehler)
                e.focus_set()
                return "break"
            self.ergebnis = wert
            schliessen()
            return "break"

        def abbruch(_ev=None):
            schliessen()
            return "break"

        T.Button(box, text="OK", width=10, command=ok, default=T.ACTIVE).pack(side=T.LEFT, padx=5, pady=5)
        T.Button(box, text="Cancel", width=10, command=abbruch).pack(side=T.LEFT, padx=5, pady=5)
        box.grid(row=2)
        dlg.bind("<Return>", ok)
        dlg.bind("<Escape>", abbruch)
        dlg.protocol("WM_DELETE_WINDOW", abbruch)
        e.focus_set()
        dlg.grab_set()
        dlg.wait_window()


def tr_ganzzahl():
    from katiecad.common.i18n import tr
    return tr("dlg.eingabe.keine_ganzzahl")


def tr_zahl():
    from katiecad.common.i18n import tr
    return tr("dlg.eingabe.keine_zahl")


def askstring(title, prompt, **kw):
    return _Abfrage(title, prompt, kw.get("initialvalue"), kw.get("parent")).ergebnis


def askinteger(title, prompt, **kw):
    return _Abfrage(title, prompt, kw.get("initialvalue"), kw.get("parent"), int,
                    kw.get("minvalue"), kw.get("maxvalue"), tr_ganzzahl()).ergebnis


def askfloat(title, prompt, **kw):
    return _Abfrage(title, prompt, kw.get("initialvalue"), kw.get("parent"), float,
                    kw.get("minvalue"), kw.get("maxvalue"), tr_zahl()).ergebnis


class Dialog:
    def __init__(self, parent, title=None):
        pass


simpledialog = _modul("tkinter.simpledialog", askstring=askstring, askinteger=askinteger,
                      askfloat=askfloat, Dialog=Dialog)
