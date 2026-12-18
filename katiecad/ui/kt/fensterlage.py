# -*- coding: utf-8 -*-
"""
katiecad/ui/kt/fensterlage.py - remembers size, position and "maximised" of the main window.

At the start the window gets what it had when the program was closed last time (the saved
rectangle is only taken if it is still on a monitor). On the very first start (nothing saved yet)
Windows and Linux open the window maximised.
"""

import os
import sys

KEY = "fenster"
MIN_B, MIN_H = 700, 450
_zustand = {"normal": None, "max": False, "wunsch_max": False}


def _config():
    from katiecad.common import config as CFG
    return CFG


def _gueltig(d):
    try:
        b, h = int(d["b"]), int(d["h"])
        x, y = int(d["x"]), int(d["y"])
    except (KeyError, TypeError, ValueError):
        return None
    if b < MIN_B or h < MIN_H or b > 10000 or h > 6000:
        return None
    return x, y, b, h


def _auf_monitor(x, y, b, h):
    """The rectangle overlaps a monitor by at least 200 x 100 pixels (unknown monitors: True)."""
    from katiecad.ui.kt import titelleiste
    mons = titelleiste.monitore()
    if not mons:
        return True
    for m in mons:
        if min(x + b, m[2]) - max(x, m[0]) >= 200 and min(y + h, m[3]) - max(y, m[1]) >= 100:
            return True
    return False


def vorbereiten(Config):
    """Before the window exists: size, position (Kivy Config) and the wish to be maximised."""
    versteckt_starten(Config)
    try:
        d = _config().lade_konfiguration().get(KEY)
    except Exception:
        d = None
    if isinstance(d, dict):
        r = _gueltig(d)
        if r is not None:
            x, y, b, h = r
            Config.set("graphics", "width", str(b))
            Config.set("graphics", "height", str(h))
            # (the monitor check follows in starten(): importing the title bar module here
            # would create the Kivy window before its settings are complete)
            Config.set("graphics", "position", "custom")
            Config.set("graphics", "left", str(x))
            Config.set("graphics", "top", str(y))
            _zustand["normal"] = r
        _zustand["wunsch_max"] = bool(d.get("max"))
    elif not sys.platform == "darwin":
        _zustand["wunsch_max"] = True            # first start: maximised instead of a small window


def versteckt_starten(Config):
    """Windows: the window is created hidden and shown by zeigen() once the own title bar and the
    first layout are ready - otherwise the system frame is visible for a long moment."""
    if (sys.platform.startswith("win") or os.environ.get("KATIECAD_FENSTER_VERSTECKT") == "1") and \
            os.environ.get("KATIECAD_FENSTER_SOFORT", "").strip() not in ("1", "true"):
        Config.set("graphics", "window_state", "hidden")
        _zustand["versteckt"] = True


def zeigen(Window):
    """Shows the hidden window (always scheduled, also without own title bar, so the window can
    never stay invisible)."""
    if not _zustand.get("versteckt"):
        return
    from kivy.clock import Clock

    def show(_dt=None):
        if not _zustand.get("versteckt"):
            return
        _zustand["versteckt"] = False
        try:
            Window.show()
            Window.raise_window()
        except Exception as e:
            print(f"[KatieCAD] Fenster zeigen: {e}")
    Clock.schedule_once(show, 0.3)
    Clock.schedule_once(show, 4.0)               # safety net


def starten(Window, leiste):
    """After the window and its title bar exist: maximise if wished and follow the changes."""
    from kivy.clock import Clock
    if _zustand["wunsch_max"]:
        def maximieren(_dt=None):
            try:
                if not leiste.maximiert and leiste.man_max is None:
                    leiste.max_umschalten()          # with the hand-made fallback
            except Exception:
                pass
        Clock.schedule_once(maximieren, 1.0)

    def merken_spaeter(*_a):
        Clock.unschedule(_merken)
        Clock.schedule_once(_merken, 0.5)

    def _merken(_dt=None):
        if leiste.maximiert or leiste.voll or leiste.gespannt or leiste.man_max is not None:
            return
        try:
            b, h = Window.size
            x, y = Window.left, Window.top
        except Exception:
            return
        if b >= MIN_B and h >= MIN_H:
            _zustand["normal"] = (int(x), int(y), int(b), int(h))

    n = _zustand["normal"]
    if n is not None and not _auf_monitor(*n):       # monitor gone: back to the main monitor
        try:
            from katiecad.ui.kt import titelleiste
            m = titelleiste.monitore()[0]
            n = (m[0] + 60, m[1] + 60, n[2], n[3])
            _zustand["normal"] = n
        except Exception:
            pass
    if n is not None:
        def lage(_dt=None):
            try:
                if not (leiste.maximiert or leiste.voll or leiste.gespannt) and \
                        (Window.left, Window.top) != (n[0], n[1]):
                    Window.left, Window.top = n[0], n[1]
            except Exception as e:
                print("LAGEFEHLER", e)
        for t in (0.1, 1.0, 3.0):                 # the system may move a new window once more
            Clock.schedule_once(lage, t)

    _zustand["leiste"] = leiste
    _merken()
    Window.bind(size=merken_spaeter, left=merken_spaeter, top=merken_spaeter)


def speichern():
    """At exit: writes the window state to the configuration (never raises)."""
    try:
        leiste = _zustand.get("leiste")
        if leiste is None:
            return
        n = _zustand["normal"]
        if n is None:
            return
        CFG = _config()
        d = CFG.lade_konfiguration()
        maximiert = bool(leiste.maximiert or leiste.man_max is not None)
        d[KEY] = {"x": n[0], "y": n[1], "b": n[2], "h": n[3], "max": maximiert}
        CFG.speichere_konfiguration(d)
    except Exception as e:
        print(f"[KatieCAD] Fensterlage nicht gespeichert: {e}")


def gespeicherte_groesse():
    """-> (b, h) of the saved window (already set in the Kivy config), else None."""
    n = _zustand["normal"]
    return None if n is None else (n[2], n[3])
