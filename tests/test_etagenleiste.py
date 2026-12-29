"""Storey bar (docked): content follows model / viewport, clicks set the storey, i18n."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.common.i18n as I; I.SPRACHE["aktuell"] = "de"
from katiecad.ui import etagenleiste as E
from katiecad.model.core import Viewport

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

class Bar:
    def __init__(s): s.stand = None
    def winfo_ismapped(s): return True
    def aktualisieren(s, etagen, n, hinweis="", dach_aus=False): s.stand = (list(etagen), n, hinweis)

class Status:
    def set(s, t): s.t = t

class App(E.EtagenleisteMixin):
    def __init__(s):
        s.layout = False
        s._aktiver_viewport = None
        s.auswahl = []
        s._etage_filter = None
        s._dach_ausblenden = False
        s.status = Status()
        s._etagenleiste = Bar()
        s.log = []
    def _ist_layout(s): return s.layout
    def _etagen_vorhanden(s): return [0, 1]
    def _etagen_im_modell(s): return [0, 1, 2]
    def etage_ansicht_setzen(s, n): s._etage_filter = n; s.log.append(("modell", n))
    def _vp_etage_setzen(s, vp, n): vp.etage = n; s.log.append(("vp", n))

a = App()
check(a._etagenleiste_ziel() == ([0, 1], None, ""), "Modell: alle Etagen")
a._etage_filter = 5
check(a._etagenleiste_ziel() == ([0, 1, 5], 5, ""), "Modell: gewaehlte Etage bleibt in der Liste")
a._etage_filter = None
a.etagenleiste_waehlen("1")
check(a.log[-1] == ("modell", 1) and a._etagenleiste.stand == ([0, 1], 1, ""), "Klick: nur Etage 1")
a.etagenleiste_waehlen("gesamt")
check(a.log[-1] == ("modell", None) and a._etagenleiste.stand[1] is None, "Klick: Gesamt")

# layout: without a viewport a hint, with one the storey of the viewport
a.layout = True
et, n, h = a._etagenleiste_ziel()
check(et == [0, 1, 2] and n is None and h == I.tr("msg.vp.etage_waehlen"), "Layout ohne Viewport: Hinweis")
a.etagenleiste_waehlen("2")
check(a.log[-1] == ("modell", None) and a.status.t == I.tr("msg.vp.etage_waehlen"), "Layout ohne Viewport: keine Aenderung")
vp = Viewport.__new__(Viewport); vp.etage = None
a._aktiver_viewport = vp
a.etagenleiste_waehlen("2")
check(vp.etage == 2 and a._etagenleiste.stand == ([0, 1, 2], 2, ""), "Layout: Etage des Viewports")
vp.etage = 7
check(a._etagenleiste_ziel() == ([0, 1, 2, 7], 7, ""), "Layout: Etage des Viewports in der Liste")

# helpers / limits
check(E.SEITEN == ("links", "rechts") and E.BREITE_MIN < E.BREITE_STANDARD < E.BREITE_MAX, "Konstanten")
for sp in ("de", "en", "es", "fr"):
    check(I.TEXTE[sp].get("dlg.bb.andocken") and I.TEXTE[sp].get("menu.ansicht.etage_gesamt"), f"i18n {sp}")
# "Dock" button of the storey window: bar on the saved side, default right
a.layout = False
a._blockleiste_konfig = lambda: {}
seiten = []
a.etagenleiste_setzen = lambda s: seiten.append(s)
a._etagenleiste_andocken()
check(seiten == ["rechts"], "Andocken: Standard rechts")
a._blockleiste_konfig = lambda: {"etagenleiste_seite": "links"}
a._etagenleiste_andocken()
check(seiten[-1] == "links", "Andocken: gemerkte Seite")
print("test_etagenleiste OK", ok)
