"""Title block: choose / remove the logo in the attribute dialog (sheet without project)."""
import os, sys
from unittest.mock import MagicMock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.ui.app as A
from katiecad.model import titleblock as TB
from katiecad.model.core import LogoFeld, Rechteck

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

el = TB.default_elements("de") + [LogoFeld(-180, 40, -100, 60)]
blk = TB.make_block("t", el, 180, 60)
check(len(TB.logo_felder(blk)) == 1, "Logofeld gefunden")
check(TB.logo_felder(TB.make_block("u", [Rechteck(0, 0, 5, 5)], 10, 10)) == [], "ohne Logofeld")
bild = {"daten": "AAAA", "format": "png", "pw": 10, "ph": 5}

class Dlg:
    def __init__(self, neu):
        self.result = {}; self.variante = None; self.ausgeblendet = set()
        self.rolle = self.einpolig = self.pole = self.spiegel = None
        self.logo_neu = neu

def lauf(projekt, neu):
    a = A.CadApp.__new__(A.CadApp)
    a.root = MagicMock(); a.projekt = projekt; a.auswahl = []
    a._varianten_abgleichen = lambda r: None
    a._attr_ausschluss = lambda r: set()
    a._snapshot = lambda: None
    a._geraete_aktualisieren = lambda: None
    a.redraw = lambda: None
    a.status = MagicMock()
    gesehen = {}
    def fake(root, ref, ausschliessen=(), logo=None):
        gesehen["logo"] = logo
        return Dlg(neu)
    A.BlockAttributeDialog = fake
    a.attribute_bearbeiten(blk)
    return gesehen["logo"]

check(lauf(None, bild)["projekt"] is False, "ohne Projekt: Logozeile mit Auswahl")
check(TB.logo_felder(blk)[0].bild == bild, "Logo gesetzt")
lauf(None, False)
check(TB.logo_felder(blk)[0].bild is None, "Logo entfernt")
lauf(None, bild)
lauf(None, None)
check(TB.logo_felder(blk)[0].bild == bild, "unveraendert bleibt")
check(lauf(object(), False)["projekt"] is True, "mit Projekt: nur Hinweis")
check(TB.logo_felder(blk)[0].bild == bild, "mit Projekt wird nichts ueberschrieben")
print(f"test_logo_dialog - OK ({ok} Pruefungen)")
