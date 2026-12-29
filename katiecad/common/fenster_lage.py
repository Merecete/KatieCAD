# -*- coding: utf-8 -*-
"""
katiecad/common/fenster_lage.py - merkt sich die Fensterlage des Hauptfensters (BSD-3-Clause).

Das Hauptfenster wird beim Beenden gespeichert (Lage, Groesse, maximiert) und oeffnet sich
beim naechsten Start genau so wieder. Unter Windows liefert GetWindowPlacement auch die
Wiederherstellungsgeometrie eines maximierten Fensters; physikalische Pixel (das Programm ist
pro-Monitor-DPI-bewusst). Der Kivy-layer bekommt die Geometrie ueber die Kivy-Konfiguration
bevor das Fenster existiert - das Fenster wird also direkt mit der gemerkten Lage gebaut,
kein sichtbares Nachziehen. Anderswo (und fuer das echte Tk) wird ueber die
Fensterattribute zurueckgespeichert / angewendet.

Die Datei <Konfig-Ordner>/fensterlage.json ist austauschbar; mehrere Fenster teilen sie
(das zuletzt beendete gewinnt).
"""

import json
import os
import sys

DATEI = "fensterlage.json"

_cache = [False, None]


def _ordner():
    from katiecad.common.config import konfig_ordner
    return konfig_ordner()


# ------------------------------------------------------------ laden / speichern
def lage_laden():
    """-> dict (x, y, w, h, maximiert) oder None (fehlend / ungueltig). Die Geometrie wird
    auf den virtuellen Bildschirm zurueckgeschnitten (anderer Monitor, andere Aufloesung)."""
    if _cache[0]:
        return _cache[1]
    pfad = os.path.join(_ordner(), DATEI)
    try:
        with open(pfad, "r", encoding="utf-8-sig") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = None
    dat = None
    if isinstance(d, dict):
        try:
            dat = {"x": int(d["x"]), "y": int(d["y"]), "w": int(d["w"]), "h": int(d["h"]),
                   "maximiert": bool(d.get("maximiert", False))}
        except (KeyError, TypeError, ValueError):
            dat = None
        if dat is not None and (dat["w"] < 200 or dat["h"] < 150):
            dat = None
    dat = _zurueckschneiden(dat)
    _cache[0], _cache[1] = True, dat
    return dat


def lage_speichern(dat):
    """Schreibt die Geometrie atomar."""
    try:
        os.makedirs(_ordner(), exist_ok=True)
        pfad = os.path.join(_ordner(), DATEI)
        tmp = pfad + f".{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dat, f)
        os.replace(tmp, pfad)
    except OSError:
        pass


def _zurueckschneiden(dat):
    """Die gemerkte Lage kann off-screen sein (Monitor abhaengt, Aufloesung geaendert): die
    Lage kommt auf den virtuellen Bildschirm zurueck, die Groesse wird begrenzt."""
    if dat is None or not sys.platform.startswith("win"):
        return dat
    try:
        import ctypes
        u32 = ctypes.WinDLL("user32")
        vx = int(u32.GetSystemMetrics(76))       # SM_XVIRTUALSCREEN
        vy = int(u32.GetSystemMetrics(77))
        vw = int(u32.GetSystemMetrics(78))       # SM_CXVIRTUALSCREEN
        vh = int(u32.GetSystemMetrics(79))
    except Exception:
        return dat
    if vw <= 0 or vh <= 0:
        return dat
    dat["w"] = min(dat["w"], vw)
    dat["h"] = min(dat["h"], vh)
    # so verschieben, dass das ganze Fenster auf den virtuellen Bildschirm passt
    # (sonst ragt es beim oeffnen teils ausserhalb, z. B. zwischen zwei Monitoren)
    dat["x"] = max(vx, min(dat["x"], vx + vw - dat["w"]))
    dat["y"] = max(vy, min(dat["y"], vy + vh - dat["h"]))
    return dat


# ------------------------------------------------------------ lesen (Windows)
def _hwnd_kivy():
    """Fenstergriff des Kivy-Hauptfensters unter Windows, sonst None."""
    if not sys.platform.startswith("win"):
        return None
    try:
        from kivy.core.window import Window
        info = Window._win.get_window_info()
        return info.window if info is not None else None
    except Exception:
        return None


def _hwnd_tk(root):
    """Fenstergriff des Tk-Hauptfensters (echtes Tk) unter Windows, sonst None."""
    if not sys.platform.startswith("win") or root is None:
        return None
    try:
        import ctypes
        from ctypes import wintypes
        u32 = ctypes.WinDLL("user32")
        u32.GetAncestor.restype = wintypes.HWND
        return u32.GetAncestor(int(root.winfo_id()), 2) or None    # GA_ROOT
    except Exception:
        return None


def _lage_von_hwnd(hwnd):
    """Aktuelle Lage eines Kivy/SDL-Fensters. GetWindowRect ist hier die verlaessliche Quelle -
    rcNormalPosition bleibt bei SDL-Fenstern oft leer (0x0). Der Maximiert-Zustand wird ueber
    showCmd (SW_SHOWMAXIMIZED) und das WS_MAXIMIZE-Stilbit ermittelt. Physikalische Pixel."""
    try:
        import ctypes
        from ctypes import wintypes

        class POINT(ctypes.Structure):
            _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

        class RECT(ctypes.Structure):
            _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                        ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

        class WINDOWPLACEMENT(ctypes.Structure):
            _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT),
                        ("showCmd", wintypes.UINT), ("ptMinTrackSize", POINT),
                        ("ptMaxTrackSize", POINT), ("ptMinPosition", POINT),
                        ("ptMaxPosition", POINT), ("rcNormalPosition", RECT)]

        u32 = ctypes.WinDLL("user32")
        hwnd = wintypes.HWND(hwnd)
        r = RECT()
        if not u32.GetWindowRect(hwnd, ctypes.byref(r)):
            return None
        x, y = r.left, r.top
        w, h = r.right - r.left, r.bottom - r.top
        if w < 200 or h < 150:
            return None
        maximiert = False
        wp = WINDOWPLACEMENT()
        wp.length = ctypes.sizeof(wp)
        if u32.GetWindowPlacement(hwnd, ctypes.byref(wp)) and wp.showCmd == 3:
            maximiert = True                      # SW_SHOWMAXIMIZED
        if u32.GetWindowLongW(hwnd, -16) & 0x01000000:
            maximiert = True                      # WS_MAXIMIZE
        if maximiert:
            # rcNormalPosition ist in der Regel das normale Fensterrechteck von vor der
            # Maximierung - das ist die Lage, aus der das Fenster beim Wiederherstellen
            # zurueckkommen soll. SDL-Fenstern kann sie leer lassen (0x0): dann bleibt es
            # beim maximierten Rechteck (Fallback).
            rn = wp.rcNormalPosition
            nw, nh = rn.right - rn.left, rn.bottom - rn.top
            if 200 <= nw and 150 <= nh:
                return {"x": rn.left, "y": rn.top, "w": nw, "h": nh, "maximiert": True}
        return {"x": x, "y": y, "w": w, "h": h, "maximiert": maximiert}
    except Exception:
        return None


def _lage_von_tk(root):
    """Notnottuer fuer das echte Tk / ohne Fenstergriff."""
    try:
        maximiert = str(root.state()) == "zoomed"
        x, y = int(root.winfo_rootx()), int(root.winfo_rooty())
        w, h = int(root.winfo_width()), int(root.winfo_height())
        if w <= 1 or h <= 1:
            return None
        return {"x": x, "y": y, "w": w, "h": h, "maximiert": maximiert}
    except Exception:
        return None


def lage_lesen(root=None):
    """Die aktuelle Fensterlage -> dict oder None."""
    hwnd = _hwnd_kivy() or _hwnd_tk(root)
    if hwnd is not None:
        dat = _lage_von_hwnd(hwnd)
        if dat is not None:
            return dat
    if root is not None:
        return _lage_von_tk(root)
    try:
        from kivy.core.window import Window
        return {"x": int(Window.x), "y": int(Window.y), "w": int(Window.width),
                "h": int(Window.height),
                "maximiert": bool(getattr(Window, "_maximiert", False))}
    except Exception:
        return None


def aktuelle_lage_speichern(root=None):
    """Liest die aktuelle Lage des Hauptfensters und speichert sie (beim Beenden)."""
    dat = lage_lesen(root)
    if dat:
        lage_speichern(dat)


# ------------------------------------------------------------ anwenden (Kivy)
def _arbeitsbereich():
    """Groesse (Breite, Hoehe) des Arbeitsbereichs des Hauptmonitors (ohne Taskleiste),
    sonst None."""
    if not sys.platform.startswith("win"):
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class RECT(ctypes.Structure):
            _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                        ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

        u32 = ctypes.WinDLL("user32")
        r = RECT()
        if u32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0):   # SPI_GETWORKAREA
            return r.right - r.left, r.bottom - r.top
    except Exception:
        pass
    return None


def _wiederherstellungsgroesse(w, h):
    """Wuerde das Fenster beim Wiederherstellen aus dem maximierten Zustand mit der gemerkten
    Groesse gebaut, und waere diese fast so gross wie der ganze Monitor, ware sie das
    maximierte Rechteck von damals (rcNormalPosition war beim Speichern leer) - das Fenster
    ragte dann ueber den Bildschirm. Statt dessen eine vernuenftige Groesse."""
    arb = _arbeitsbereich()
    if arb is None:
        return w, h
    aw, ah = arb
    if w > aw * 0.95 and h > ah * 0.95:
        return min(aw, 1600), min(ah, 1000)
    return w, h


def kivy_config_anwenden(Config):
    """Trägt die gemerkte Geometrie in die Kivy-Konfiguration ein - MUSS vor dem Existieren
    des Fensters geschehen, dann wird das Fenster direkt mit der gemerkten Lage gebaut
    (keine sichtbare Veraenderung danach). -> True wenn etwas angewendet wurde."""
    dat = lage_laden()
    if not dat:
        return False
    if dat["maximiert"]:
        # Groesse für das Wiederherstellen: die gemerkte normale Lage - nicht das
        # maximierte Rechteck, sonst ragt das Fenster nach dem Wiederherstellen ueber
        # den Bildschirm.
        w, h = _wiederherstellungsgroesse(dat["w"], dat["h"])
        Config.set("graphics", "width", str(w))
        Config.set("graphics", "height", str(h))
        Config.set("graphics", "window_state", "maximized")
    else:
        Config.set("graphics", "width", str(dat["w"]))
        Config.set("graphics", "height", str(dat["h"]))
        Config.set("graphics", "position", "custom")
        Config.set("graphics", "left", str(dat["x"]))
        Config.set("graphics", "top", str(dat["y"]))
    return True