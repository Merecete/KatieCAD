# -*- coding: utf-8 -*-
"""
katiecad/ui/kt/_base.py - shared state of the Kivy layer (BSD-3-Clause).
"""

ROOT = [None]            # the tk.Tk instance
_skal = [None]
_ui = [None]

UI_SKALA_STUFEN = (1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0)


def ui_skala_lesen():
    """Wished zoom of the whole interface: KATIECAD_UI_SKALA (e.g. 1.5 or 150 %) or the saved
    setting `ui_skala` of the configuration file; 1.0 = off. Limited to 1 ... 3."""
    import os
    roh = os.environ.get("KATIECAD_UI_SKALA", "").strip()
    if not roh:
        try:
            from katiecad.common import config
            roh = str(config.lade_konfiguration().get("ui_skala", "") or "")
        except Exception:
            roh = ""
    try:
        v = float(roh.replace("%", "").replace(",", ".")) if roh else 1.0
    except ValueError:
        return 1.0
    if v >= 10:                                  # "150" = 150 %
        v /= 100.0
    return min(3.0, max(1.0, round(v * 100) / 100.0))


def titelleiste_gewuenscht():
    """Own KatieCAD window frame (title bar)? On by default; the system frame with
    KATIECAD_TITELLEISTE=system or the setting `eigene_titelleiste` = false of the configuration
    file (Settings menu, applies after a restart)."""
    import os
    roh = os.environ.get("KATIECAD_TITELLEISTE", "").strip().lower()
    if roh:
        return roh != "system"
    try:
        from katiecad.common import config
        return bool(config.lade_konfiguration().get("eigene_titelleiste", True))
    except Exception:
        return True


_ret = [None]


def retina_gewuenscht():
    """macOS: sharp (high-dpi) drawing wished? On by default; off with KATIECAD_RETINA=0 or
    the setting `retina` of the configuration file (Settings menu)."""
    import os
    import sys
    if sys.platform != "darwin":
        return False
    roh = os.environ.get("KATIECAD_RETINA", "").strip().lower()
    if roh:
        return roh not in ("0", "false", "nein", "no")
    try:
        from katiecad.common import config
        return bool(config.lade_konfiguration().get("retina", True))     # on unless switched off
    except Exception:
        return True


def retina_dichte():
    """Pixels per point of the Retina display while the high-dpi mode is on (2.0), else 1.0."""
    if _ret[0] is None:
        d = 1.0
        if retina_gewuenscht():
            try:
                from kivy.metrics import Metrics
                d = min(4.0, max(1.0, float(Metrics.density)))
            except Exception:
                d = 1.0
        _ret[0] = d
    return _ret[0]


def ui_skala():
    """Zoom factor of the interface (1.0 = unchanged). All sizes of the program stay in "logical
    pixels", the Kivy window is drawn and read with this factor on top (tkmod). With the macOS
    Retina mode the pixel density is part of it (Kivy then counts in real pixels)."""
    if _ui[0] is None:
        _ui[0] = min(6.0, ui_skala_lesen() * retina_dichte())
    return _ui[0]


def punkt_faktor():
    """Factor from logical pixels to the window positions / sizes of the SDL window (points on
    macOS): the zoom chosen by the user without the Retina density."""
    return ui_skala() / retina_dichte()


def logisch(v):
    """Device pixels -> logical pixels (unchanged without zoom)."""
    f = ui_skala()
    return v if f == 1.0 else v / f


def geraet(v):
    """Logical pixels -> device pixels (unchanged without zoom)."""
    f = ui_skala()
    return v if f == 1.0 else v * f


def skalierung():
    """Pixels per point, like Tk's "tk scaling" (96 dpi -> 1.333)."""
    if _skal[0] is None:
        dpi = 96.0
        try:
            from kivy.core.window import Window
            dpi = float(Window.dpi) or 96.0
        except Exception:
            pass
        dpi = max(dpi, 96.0)         # macOS reports 72 dpi (points): text would be 25 % too small
        if ui_skala() != 1.0:
            dpi = 96.0               # zoom set: logical pixels (the zoom is applied on top)
        faktor = 1.0
        try:                       # manual correction, e.g. KATIECAD_SKALIERUNG=1.25 (0.5 ... 3)
            import os
            faktor = min(3.0, max(0.5, float(os.environ.get("KATIECAD_SKALIERUNG", "1") or 1)))
        except ValueError:
            pass
        _skal[0] = dpi / 72.0 * faktor
    return _skal[0]


_bildschirm = [None]
_schirm = [None]
_vschirm = [None]


def _schirm_lesen():
    """Logical screen sizes: primary screen (w, h) and the whole virtual desktop
    (x, y, w, h). Windows via GetSystemMetrics (a dedicated user32 instance, so the argtypes
    that other modules set on the shared windll.user32 are not disturbed, see KIVY_SCHICHT.md);
    elsewhere the Kivy window size (best available). Cached - the screen does not change while
    the program runs.
    """
    if _schirm[0] is not None:
        return _schirm[0], _vschirm[0]
    import sys
    erg = None
    verg = None
    if sys.platform.startswith("win"):
        try:
            import ctypes
            u32 = ctypes.WinDLL("user32")
            w = int(u32.GetSystemMetrics(0))      # SM_CXSCREEN
            h = int(u32.GetSystemMetrics(1))      # SM_CYSCREEN
            vx = int(u32.GetSystemMetrics(76))    # SM_XVIRTUALSCREEN
            vy = int(u32.GetSystemMetrics(77))    # SM_YVIRTUALSCREEN
            vw = int(u32.GetSystemMetrics(78))    # SM_CXVIRTUALSCREEN
            vh = int(u32.GetSystemMetrics(79))    # SM_CYVIRTUALSCREEN
            if w > 0 and h > 0:
                erg = (w, h)
            if vw > 0 and vh > 0:
                verg = (vx, vy, vw, vh)
        except Exception:
            erg = verg = None
    if erg is None:
        try:
            from kivy.core.window import Window
            erg = (int(Window.width), int(Window.height))
        except Exception:
            erg = (0, 0)
    if verg is None:
        verg = (0, 0, erg[0], erg[1])
    _schirm[0], _vschirm[0] = erg, verg
    return erg, verg


def bildschirm_groesse():
    """Logical width and height of the primary screen, like Tk's winfo_screenwidth/height."""
    return _schirm_lesen()[0]


def virtueller_bildschirm():
    """Logical (x, y, width, height) of the whole virtual desktop (all monitors)."""
    return _schirm_lesen()[1]


def auf_bildschirm(w, h):
    """Limits a wished window size to the screen so the program is never cut off. A window
    larger than the screen is shrunk by the system, but Kivy does not notice, so the top of
    the program would be cut off. macOS: menu bar, Dock and window frame are left out. Windows:
    a small margin for the task bar. Elsewhere / if the size is unknown: unchanged.
    `w`, `h` are in device pixels.
    """
    import sys
    if sys.platform == "darwin":
        if _bildschirm[0] is None:
            _bildschirm[0] = (0, 0)
            try:
                import subprocess
                erg = subprocess.run(
                    ["osascript", "-e",
                     'tell application "Finder" to get bounds of window of desktop'],
                    capture_output=True, text=True, timeout=5).stdout
                z = [int(t) for t in erg.replace(",", " ").split()]
                if len(z) == 4:
                    _bildschirm[0] = (z[2] - z[0], z[3] - z[1])
            except Exception:
                pass
        sw, sh = _bildschirm[0]
        if sw <= 0 or sh <= 0:
            return w, h
        return min(w, sw - 40), min(h, sh - 200)
    if sys.platform.startswith("win"):
        try:
            sw, sh = bildschirm_groesse()
            if sw > 0 and sh > 0:
                # leave room for the task bar (below) and the window frame
                return min(w, max(1, sw - 16)), min(h, max(1, sh - 60))
        except Exception:
            pass
    return w, h


def alles_neu():
    """Something global changed (a named font): measure and draw every widget again."""
    r = ROOT[0]
    if r is not None:
        r._kt_alles_ungueltig()


def farbe(name, standard=(0, 0, 0, 1)):
    """Tk colour ("#rgb", "#rrggbb", "#rrrrggggbbbb", names) -> (r, g, b, a) or None for ""."""
    if name is None or name == "":
        return None
    if isinstance(name, tuple):
        return name
    try:
        return _farb_cache[name]
    except KeyError:
        pass
    s = str(name).strip()
    erg = None
    if s.startswith("#"):
        h = s[1:]
        n = len(h) // 3
        if n and len(h) == 3 * n:
            try:
                m = 16 ** n - 1
                erg = (int(h[:n], 16) / m, int(h[n:2 * n], 16) / m, int(h[2 * n:], 16) / m, 1.0)
            except ValueError:
                erg = None
    else:
        rgb = FARB_NAMEN.get(s.lower().replace(" ", ""))
        if rgb is not None:
            erg = (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, 1.0)
    if erg is None:
        from katiecad.ui.kt.tkmod import TclError
        raise TclError(f'unknown color name "{name}"')
    _farb_cache[name] = erg
    return erg


_farb_cache = {}

FARB_NAMEN = {
    "black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0), "green": (0, 128, 0),
    "lime": (0, 255, 0), "blue": (0, 0, 255), "yellow": (255, 255, 0), "cyan": (0, 255, 255),
    "magenta": (255, 0, 255), "gray": (190, 190, 190), "grey": (190, 190, 190),
    "darkgray": (169, 169, 169), "darkgrey": (169, 169, 169), "lightgray": (211, 211, 211),
    "lightgrey": (211, 211, 211), "orange": (255, 165, 0), "purple": (160, 32, 240),
    "brown": (165, 42, 42), "pink": (255, 192, 203), "navy": (0, 0, 128),
    "darkblue": (0, 0, 139), "darkred": (139, 0, 0), "darkgreen": (0, 100, 0),
    "gold": (255, 215, 0), "silver": (192, 192, 192), "maroon": (176, 48, 96),
    "olive": (128, 128, 0), "teal": (0, 128, 128), "violet": (238, 130, 238),
    "gray50": (127, 127, 127), "grey50": (127, 127, 127), "gray25": (64, 64, 64),
    "gray75": (191, 191, 191), "systembuttonface": (240, 240, 240),
    "systemwindow": (255, 255, 255), "systembuttontext": (0, 0, 0),
    "systemwindowtext": (0, 0, 0), "systemhighlight": (0, 120, 215),
    "systemhighlighttext": (255, 255, 255), "systemdisabledtext": (109, 109, 109),
    "lightblue": (173, 216, 230), "lightyellow": (255, 255, 224), "darkorange": (255, 140, 0),
    "steelblue": (70, 130, 180), "skyblue": (135, 206, 235), "crimson": (220, 20, 60),
    "khaki": (240, 230, 140), "salmon": (250, 128, 114), "coral": (255, 127, 80),
    "tomato": (255, 99, 71), "turquoise": (64, 224, 208), "indigo": (75, 0, 130),
    "beige": (245, 245, 220), "ivory": (255, 255, 240), "wheat": (245, 222, 179),
}
