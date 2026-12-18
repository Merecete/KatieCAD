# -*- coding: utf-8 -*-
"""
katiecad/ui/kt/fensterlage.py - remembers size and "maximised" of the main window.

Deliberately simple: only the size of the normal window and the maximised flag are saved (no
position - the system places the window), and the window is created maximised from the start
(Kivy window_state), so it does not jump around. First start: maximised on Windows and Linux.
"""

import sys

KEY = "fensterlage"
MIN_B, MIN_H = 900, 600
_zustand = {"normal": None, "wunsch_max": False, "leiste": None}


def _config():
    from katiecad.common import config as CFG
    return CFG


def _gueltig(d):
    try:
        b, h = int(d["b"]), int(d["h"])
    except (KeyError, TypeError, ValueError):
        return None
    if b < MIN_B or h < MIN_H or b > 10000 or h > 6000:
        return None
    return b, h


def vorbereiten(Config):
    """Before the window exists: size (Kivy config) and the wish to be maximised."""
    try:
        d = _config().lade_konfiguration().get(KEY)
    except Exception:
        d = None
    if isinstance(d, dict):
        r = _gueltig(d)
        if r is not None:
            Config.set("graphics", "width", str(r[0]))
            Config.set("graphics", "height", str(r[1]))
            _zustand["normal"] = r
        _zustand["wunsch_max"] = bool(d.get("max"))
    elif sys.platform != "darwin":
        _zustand["wunsch_max"] = True            # first start: maximised instead of a small window
    if _zustand["wunsch_max"]:
        Config.set("graphics", "window_state", "maximized")


def groesse_ist_gesetzt():
    """True when size / state come from the saved state (the program then does not set 1500x950)."""
    return _zustand["normal"] is not None or _zustand["wunsch_max"]


def starten(Window, leiste):
    """After the window and its title bar exist: take over the state and follow size changes."""
    from kivy.clock import Clock
    _zustand["leiste"] = leiste
    if _zustand["wunsch_max"]:
        def pruefen(_dt=None):
            try:
                if leiste.maximiert or leiste.man_max is not None:
                    return
                zu = None
                if sys.platform.startswith("win"):
                    from katiecad.ui.kt import titelleiste
                    zu = titelleiste._win_zustand()
                if zu is not None and zu[2]:             # the system maximised it already
                    leiste.maximiert = True
                    leiste.root_tk._kt_rand_setzen(True)
                    leiste.zeichnen()
                else:
                    leiste.max_umschalten()              # with the hand-made fallback
            except Exception as e:
                print(f"[KatieCAD] Maximieren beim Start: {e}")
        Clock.schedule_once(pruefen, 0.8)

    def merken_spaeter(*_a):
        Clock.unschedule(_merken)
        Clock.schedule_once(_merken, 0.6)

    def _merken(_dt=None):
        if leiste.maximiert or leiste.voll or leiste.gespannt or leiste.man_max is not None \
                or leiste.versteckt:
            return
        try:
            b, h = (int(v) for v in Window.size)
        except Exception:
            return
        if b >= MIN_B and h >= MIN_H:
            _zustand["normal"] = (b, h)
    Window.bind(size=merken_spaeter)


def speichern():
    """At exit: writes the window state to the configuration (never raises)."""
    try:
        leiste = _zustand.get("leiste")
        if leiste is None:
            return
        CFG = _config()
        d = CFG.lade_konfiguration()
        d.pop("fenster", None)                           # older, discarded format
        n = _zustand["normal"] or (1500, 950)
        d[KEY] = {"b": n[0], "h": n[1],
                  "max": bool(leiste.maximiert or leiste.man_max is not None)}
        CFG.speichere_konfiguration(d)
    except Exception as e:
        print(f"[KatieCAD] Fensterlage nicht gespeichert: {e}")
