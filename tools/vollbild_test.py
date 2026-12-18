# -*- coding: utf-8 -*-
"""tools/vollbild_test.py - prueft den Vollbildmodus mit der echten KatieCAD-App.

Aufruf:  python tools/vollbild_test.py [maximiert|normal]

Alles laeuft ueber root.after, damit die Kivy-Uhr weiterlaeuft. Am Ende wird der
Vollbildmodus wieder beendet und die Rueckkehr geprueft.
"""
import ctypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

MODUS = sys.argv[1] if len(sys.argv) > 1 else "maximiert"


def _log(*a):
    print("[TEST]", *a, flush=True)


def _main():
    from katiecad.ui.kt import oberflaeche_waehlen
    oberflaeche_waehlen()
    from ctypes import wintypes
    from kivy.core.window import Window
    from katiecad.ui.app import CadApp, fenstersymbol_setzen
    from katiecad.ui.kt import titelleiste as tl
    import tkinter as tk

    root = tk.Tk()
    fenstersymbol_setzen(root)
    app = CadApp(root)

    u = ctypes.windll.user32
    u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    u.GetWindowRect.restype = wintypes.BOOL
    u.IsZoomed.argtypes = [wintypes.HWND]
    u.IsZoomed.restype = wintypes.BOOL
    H = [None]

    def hw():
        if H[0] is None:
            H[0] = wintypes.HWND(int(Window.get_window_info().window))
        return H[0]

    def rect():
        r = wintypes.RECT()
        u.GetWindowRect(hw(), ctypes.byref(r))
        return (r.left, r.top, r.right, r.bottom)

    erg = {"vorher": None}

    def ausgang(*_a):
        if MODUS == "maximiert":
            Window.maximize()
        else:
            Window.restore()
        root.after(700, los)

    def los(*_a):
        erg["vorher"] = rect()
        _log("Ausgang (%s): rect=%s maximiert=%s" % (MODUS, rect(), bool(u.IsZoomed(hw()))))
        app.vollbild_umschalten()
        root.after(1200, pruefe)

    def pruefe(*_a):
        soll = tl._monitor_voll()
        ist = rect()
        ok = ist == soll and not u.IsZoomed(hw())
        _log("VOLLBILD %s: rect=%s soll=%s maximiert=%s"
             % ("OK" if ok else "FEHLER", ist, soll, bool(u.IsZoomed(hw()))))
        erg["vollbild"] = ok
        app.vollbild_umschalten()
        root.after(1000, zurueck)

    def zurueck(*_a):
        vorher = erg["vorher"]
        ist = rect()
        ok = bool(u.IsZoomed(hw())) if MODUS == "maximiert" else ist == vorher
        _log("ZURUECK %s: rect=%s vorher=%s maximiert=%s"
             % ("OK" if ok else "FEHLER", ist, vorher, bool(u.IsZoomed(hw()))))
        _log("ERGEBNIS: vollbild=%s zurueck=%s" % (erg.get("vollbild"), ok))
        root.destroy()

    root.after(1500, ausgang)
    root.mainloop()


if __name__ == "__main__":
    _main()
