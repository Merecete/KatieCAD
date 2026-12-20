# -*- coding: utf-8 -*-
"""
katiecad/ui/kt - a Tkinter-compatible layer on Kivy (BSD-3-Clause).

KatieCAD's user interface is written against the tkinter API. `installieren()` puts this
layer in place of tkinter (sys.modules), so the same program code runs with Kivy/OpenGL
drawing. The environment variable KATIECAD_UI=tk keeps the original Tk interface.

    python main.py                 -> Kivy
    KATIECAD_UI=tk python main.py  -> Tk (as before)
"""

import os
import sys

_installiert = [False]


def gewuenscht():
    """Which interface: "kivy" (default) or "tk"."""
    return "tk" if os.environ.get("KATIECAD_UI", "").strip().lower() in ("tk", "tkinter") else "kivy"


def _windows_dpi_aware():
    """Windows: declare the process DPI-aware before any window is created. Without this,
    Windows renders the window at 96 dpi and then bitmap-stretches it on every screen whose
    scale is not 100 % (4K at 150 % etc.), so text and lines look blurry. Per-Monitor V2 also
    keeps the window sharp when two monitors have different scales; then GetMonitorInfoW /
    SetWindowPos (titelleiste.py) report physical pixels, which the layer already expects.
    The Tk fallback (KATIECAD_UI=tk) is covered as well, because this runs before either
    interface is imported.
    """
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes
        u32 = ctypes.WinDLL("user32")          # own instance, see KIVY_SCHICHT.md
        fn = u32.SetProcessDpiAwarenessContext
        fn.restype = ctypes.c_bool
        fn.argtypes = [ctypes.c_void_p]
        if fn(ctypes.c_void_p(-4)):            # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
            return
    except Exception:
        pass
    try:
        import ctypes
        sh = ctypes.WinDLL("shcore")
        sh.SetProcessDpiAwareness.restype = ctypes.c_long   # HRESULT: S_OK == 0
        if sh.SetProcessDpiAwareness(2) == 0:              # PROCESS_PER_MONITOR_DPI_AWARE
            return
    except Exception:
        pass
    try:
        import ctypes
        ctypes.WinDLL("user32").SetProcessDPIAware()       # system-aware fallback
    except Exception:
        pass


def oberflaeche_waehlen():
    """Called by the start scripts before the user interface is imported. Without a usable
    Kivy (not installed, no OpenGL window) KatieCAD falls back to the Tk interface."""
    _windows_dpi_aware()                 # before any window (Kivy or Tk) is created
    if gewuenscht() == "kivy":
        try:
            installieren()
        except BaseException as e:            # also SystemExit from Kivy's window search
            print(f"[KatieCAD] Kivy nicht verfuegbar ({e!r}) - Tk-Oberflaeche wird verwendet.")


def _kivy_create_window_quelle():
    """Source of Kivy's WindowSDL.create_window - only for exactly Kivy 2.3.2 and only for the
    known version (exactly one "*self.system_size," in the method). Reads the file: importing
    kivy.core.window would already create the window, before the patch is in place. None if
    the version is unknown."""
    try:
        import kivy
        if kivy.__version__ != "2.3.2":
            return None
        # no find_spec here: importing the parent kivy.core.window would create the window
        # before Config.custom_titlebar is set
        pfad = os.path.join(os.path.dirname(kivy.__file__), "core", "window", "window_sdl2.py")
        if not os.path.isfile(pfad):
            return None
        with open(pfad, "r", encoding="utf-8") as f:
            text = f.read()
        i = text.find("\n    def create_window(self, *largs):")
        if i < 0:
            return None
        j = text.find("\n    def ", i + 10)
        if j < 0:
            j = len(text)
        quelle = text[i + 1:j]
        if quelle.count("*self.system_size,") != 1 or "w, h = self.system_size" not in quelle:
            return None
        if quelle.count("*self._win.get_window_pos(),") != 1:
            return None
        return quelle
    except Exception:
        return None


def _kivy_create_window_patch_anwenden():
    """Windows, Kivy 2.3.2: in create_window (branch else, own title bar) the SetWindowPos call
    passes system_size (density-independent units) where pixels are expected - with a scaled
    display the window shrinks on every size change (measured at 125 %: 1500 -> 1200 -> 960 ...).
    Replaces the method in memory by the same source with the pixel size. -> True if active."""
    quelle = _kivy_create_window_quelle()
    if quelle is None:
        return False
    try:
        import textwrap
        import kivy.core.window.window_sdl2 as ws
        from kivy.core.window import Window
        if type(Window) is not ws.WindowSDL:
            return False
        neu = quelle.replace(
            "*self.system_size,",
            "int(round(w * self._density)), int(round(h * self._density)),")
        # the position is density-independent too (measured: physical 100,50 reads 80,40):
        # with the old code the window walked 80 -> 64 -> 51 -> 2 each time create_window ran
        neu = neu.replace(
            "*self._win.get_window_pos(),",
            "*[int(round(_v * self._density)) for _v in self._win.get_window_pos()],")
        g = dict(ws.__dict__)
        g["__name__"] = ws.__name__
        exec(compile(textwrap.dedent(neu), "<KatieCAD: Kivy create_window>", "exec"), g)
        ws.WindowSDL.create_window = g["create_window"]
        return True
    except Exception:
        return False


def _kivy_vorbereiten():
    """Kivy settings that must be made before the Kivy window exists: no command line parsing and
    no log files of Kivy, plain mouse input (no touch emulation, no red dots on right click),
    Escape does not quit, the window size of the Tk version, at most 60 frames per second and -
    unless KATIECAD_TITELLEISTE=system - the own title bar.
    """
    os.environ.setdefault("KIVY_NO_ARGS", "1")            # the file argument is ours
    os.environ.setdefault("KIVY_NO_FILELOG", "1")
    # a window in the SDL full screen mode must not minimise itself when another window takes the
    # focus for a moment (SDL's default): the window would simply vanish (F11, issue #12)
    os.environ.setdefault("SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS", "0")
    from katiecad.ui.kt import _base
    if sys.platform == "darwin" and not _base.retina_gewuenscht():
        # Kivy counts in real pixels, the program in points (like Tk): on a Retina display
        # everything would be half as big. Without the high-dpi mode both agree (text a bit
        # softer). The high-dpi mode is on by default (off: KATIECAD_RETINA=0 / Settings > Sharp display); the
        # interface zoom (_base.ui_skala) then brings the points back.
        os.environ.setdefault("SDL_VIDEO_HIGHDPI_DISABLED", "1")
    os.environ.setdefault("KIVY_LOG_MODE", "PYTHON")
    if "KIVY_NO_CONSOLELOG" not in os.environ and not os.environ.get("KATIECAD_KIVY_LOG"):
        os.environ["KIVY_NO_CONSOLELOG"] = "1"
    from kivy.config import Config
    Config.set("input", "mouse", "mouse,disable_multitouch")   # right click: no red dots
    Config.set("kivy", "exit_on_escape", "0")
    Config.set("kivy", "desktop", "1")
    Config.set("graphics", "width", "1500")
    Config.set("graphics", "height", "950")
    Config.set("graphics", "resizable", "1")
    Config.set("graphics", "multisamples", "0")
    Config.set("graphics", "maxfps", "60")
    # own title bar (titelleiste.py) - must be set before the window exists, so the module
    # (which needs the window) is not imported here
    titel_system = os.environ.get("KATIECAD_TITELLEISTE", "").strip().lower() == "system"
    if not titel_system and sys.platform.startswith("win") and _kivy_create_window_quelle() is None:
        # Windows: the own title bar needs the in-memory create_window patch (below); only the
        # known Kivy 2.3.2 source can be patched. Unknown version -> the system title bar,
        # which needs no patch (measured correct).
        os.environ["KATIECAD_TITELLEISTE"] = "system"
        titel_system = True
        print("[KatieCAD] Eigene Titelleiste nicht moeglich (Kivy-Fassung unbekannt) - "
              "die System-Titelleiste wird verwendet.")
    if not titel_system:
        Config.set("graphics", "custom_titlebar", "1")
        # borderless=1 wurde versucht (Flickern beim Start vermeiden), kostet aber den
        # nativen Rahmen: ohne WS_THICKFRAME kann das Fenster an den Raendern nicht mehr
        # gezogen werden, Aero-Snap, Schatten und runde Ecken gehen ebenso verloren.
        # Kivy selbst will unter Windows bei custom_titlebar borderless=False haben
        # (kivy/core/window/window_sdl2.py: Aero-Snap + abgerundete Ecken).
    # gemerkte Fensterlage (fenster_lage.py): vor dem Fenster-Existieren eintragen, damit das
    # Fenster direkt mit Position / Groesse / maximiert gebaut wird
    try:
        from katiecad.common import fenster_lage
        fenster_lage.kivy_config_anwenden(Config)
    except Exception:
        pass
    Config.set("kivy", "keyboard_mode", "system")
    try:                                        # window / Dock icon: KatieCAD logo, not the Kivy one
        _basen = [getattr(sys, "_MEIPASS", ""), os.path.dirname(sys.executable),
                  os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
                      os.path.abspath(__file__)))))]
        for _b in _basen:
            _png = os.path.join(_b, "KatieCAD.png") if _b else ""
            if _png and os.path.isfile(_png):
                Config.set("kivy", "window_icon", _png)
                break
    except Exception:
        pass
    for k in list(Config.options("input")):
        if k != "mouse":
            Config.remove_option("input", k)                 # no touch providers (wm_touch ...)


# Kivy versions the layer was written and tested for: (minimum, first version NOT tested).
KIVY_GETESTET = ((2, 3, 0), (3, 0, 0))


def _kivy_version_pruefen():
    """Warns in the log when the installed Kivy is outside the tested range. The layer replaces
    tkinter and relies on Kivy details, so a new major version may break it silently."""
    try:
        import kivy
        teile = []
        for t in kivy.__version__.replace("-", ".").split(".")[:3]:
            digits = "".join(c for c in t if c.isdigit())
            teile.append(int(digits) if digits else 0)
        v = tuple(teile + [0] * (3 - len(teile)))
        lo, hi = KIVY_GETESTET
        if not (lo <= v < hi):
            print(f"[KatieCAD] Warnung: Kivy {kivy.__version__} liegt ausserhalb des getesteten "
                  f"Bereichs {'.'.join(map(str, lo))} bis <{'.'.join(map(str, hi))}. "
                  f"Bei Problemen: KATIECAD_UI=tk startet die Tk-Oberflaeche.")
    except Exception as e:                      # never block the start because of this check
        print(f"[KatieCAD] Kivy-Version nicht pruefbar: {e!r}")



def installieren():
    """Puts the layer in place of tkinter: imports the real tkinter first (the native file and
    colour dialogs still need it, see dlgmod.py), opens the Kivy window (raises if that is not
    possible - the caller then stays with Tk) and replaces tkinter, tkinter.ttk, tkinter.font,
    the dialog modules and PIL.ImageTk in sys.modules by the modules of this layer. Runs once.
    """
    if _installiert[0]:
        return
    # the real tkinter is still needed for the native file and colour dialogs
    import tkinter as _tk                    # noqa: F401
    import tkinter.filedialog                # noqa: F401
    import tkinter.colorchooser              # noqa: F401
    import tkinter.messagebox                # noqa: F401
    echte = {k: v for k, v in sys.modules.items() if k == "tkinter" or k.startswith("tkinter.")}
    _kivy_vorbereiten()
    from kivy.core.window import Window      # raises/exits without a usable window provider
    if Window is None:
        raise RuntimeError("no Kivy window")
    if os.environ.get("KATIECAD_TITELLEISTE", "").strip().lower() != "system":
        if not _kivy_create_window_patch_anwenden():
            # the guard recognised the source but the patch did not apply: fall back to the
            # system title bar (it needs no patch), as the guard itself would have done
            print("[KatieCAD] Warnung: Kivy-Patch create_window nicht angewendet - "
                  "die System-Titelleiste wird verwendet.")
            os.environ["KATIECAD_TITELLEISTE"] = "system"
            try:
                Window.custom_titlebar = False
            except Exception:
                pass
    for k in echte:
        del sys.modules[k]
    from katiecad.ui.kt import tkmod, ttkmod, fontmod, dlgmod
    dlgmod.ECHT.update(echte)
    module = {"tkinter": tkmod, "tkinter.ttk": ttkmod, "tkinter.font": fontmod,
              "tkinter.filedialog": dlgmod.filedialog, "tkinter.colorchooser": dlgmod.colorchooser,
              "tkinter.messagebox": dlgmod.messagebox, "tkinter.simpledialog": dlgmod.simpledialog,
              "tkinter.constants": tkmod}
    for name, m in module.items():
        sys.modules[name] = m
        if "." in name:
            setattr(tkmod, name.split(".", 1)[1], m)
    # PIL.ImageTk -> PhotoImage of this layer
    try:
        import PIL
        import types
        it = types.ModuleType("PIL.ImageTk")
        it.PhotoImage = lambda image=None, size=None, **kw: tkmod.PhotoImage._kt_aus_pil(image)
        it.BitmapImage = it.PhotoImage
        sys.modules["PIL.ImageTk"] = it
        PIL.ImageTk = it
    except ImportError:
        pass
    _kivy_version_pruefen()
    _installiert[0] = True
