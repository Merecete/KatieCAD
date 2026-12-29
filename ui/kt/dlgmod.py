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
# the colour dialog is the system one, opened through osascript (a separate process).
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
# KatieCAD's own file dialog (ui/dateidialog.py), the same on every system.
def _fd(modus):
    def f(**kw):
        from katiecad.ui.dateidialog import datei_dialog
        eltern = kw.pop("parent", None) or T._base.ROOT[0]
        try:
            return datei_dialog(eltern, modus, **kw)
        finally:
            root = T._base.ROOT[0]
            if root is not None:
                root._kt_knoepfe.clear()
                root._kt_maus_ziel = None
    f.__name__ = modus
    return f


filedialog = _modul(
    "tkinter.filedialog",
    askopenfilename=_fd("open"), askopenfilenames=_fd("openmultiple"),
    asksaveasfilename=_fd("save"), askdirectory=_fd("folder"))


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
