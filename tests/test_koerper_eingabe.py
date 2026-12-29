# -*- coding: utf-8 -*-
"""3D bodies: click the face first, sizes typed in the input line (parsing + creation logic)."""
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.common.i18n as I
from katiecad.ui import ansicht3d as A

I.SPRACHE["aktuell"] = "de"
ok = 0


def check(b, msg):
    global ok
    if not b:
        print("FEHLER:", msg)
        sys.exit(1)
    ok += 1


def selbst(faktor=1.0):
    return types.SimpleNamespace(app=types.SimpleNamespace(_einh_faktor=lambda: faktor))


def lesen(art, text, faktor=1.0):
    return A.Ansicht3D._masse_lesen(selbst(faktor), art, text)


check(lesen("quader", "600,400,200") == {"breite": 600, "tiefe": 400, "hoehe": 200}, "Quader mit Komma")
check(lesen("quader", "600;400;200") == lesen("quader", "600 400 200") == lesen("quader", "600x400x200"),
      "Trenner ; Leerzeichen x")
check(lesen("quader", "600, 400, 200") == lesen("quader", "600,400,200"), "Komma mit Leerzeichen")
check(lesen("quader", "1,5 2 3") == {"breite": 1.5, "tiefe": 2, "hoehe": 3}, "Dezimalkomma bei Leerzeichen-Trenner")
check(lesen("quader", "1.5,2,3")["breite"] == 1.5, "Dezimalpunkt")
check(lesen("quader", "10,20,30", 25.4)["tiefe"] == 20 * 25.4, "Einheitenfaktor")
check(lesen("quader", "600,400") is None and lesen("quader", "1,2,3,4") is None, "falsche Anzahl")
check(lesen("quader", "") is None and lesen("quader", "abc") is None and lesen("quader", "1,x,3") is None,
      "leer / Text / Unsinn")
check(lesen("quader", "0,5,5") is None and lesen("quader", "-5,5,5") is None, "Breite 0 / negativ")
check(lesen("quader", "5,5,-3")["hoehe"] == -3 and lesen("quader", "5,5,0") is None, "Hoehe negativ ok, 0 nicht")
check(lesen("quader", "nan,1,1") is None and lesen("quader", "inf,1,1") is None, "nan/inf")
check(lesen("zylinder", "50,200") == {"radius": 50, "hoehe": 200}, "Zylinder Radius,Hoehe")
check(lesen("kegel", "50;200") == {"radius": 50, "hoehe": 200}, "Kegel Radius,Hoehe")
check(lesen("kugel", "100") == {"radius": 100} and lesen("kugel", "2,5") == {"radius": 2.5}, "Kugel, Dezimalkomma")
check(lesen("kugel", "1,2,3") is None and lesen("kugel", "100 200") is None, "Kugel nur ein Wert")
check(lesen("pyramide", "5 300 300 200") == {"ecken": 5, "breite": 300, "tiefe": 300, "hoehe": 200}, "Pyramide")
check(lesen("pyramide", "40,300,300,200")["ecken"] == 12 and lesen("pyramide", "2,3,3,2")["ecken"] == 3,
      "Ecken 3..12")

# creation logic: typed sizes create, empty / wrong input opens the dialog
rec = {"erzeugt": [], "dialog": []}
s = selbst()
s._platz = {"art": "quader", "par": {}, "pos": (1.0, 2.0, 3.0), "phase": "mass", "neu": True}
s._masse_lesen = lambda art, t: A.Ansicht3D._masse_lesen(s, art, t)
s._erzeuge = lambda art, par, pos: rec["erzeugt"].append((art, par, pos))
s._koerper_dialog = lambda art, pos: rec["dialog"].append((art, pos))
check(A.Ansicht3D._masse_eingabe(s, "60,40,20") and s._platz is None, "Eingabe verbraucht, Zustand beendet")
check(rec["erzeugt"] == [("quader", {"breite": 60, "tiefe": 40, "hoehe": 20}, (1.0, 2.0, 3.0))] and not rec["dialog"],
      "Maße -> Körper an der angeklickten Position")
for text in ("", "abc", "60,40"):
    s._platz = {"art": "quader", "par": {}, "pos": (1.0, 2.0, 3.0), "phase": "mass", "neu": True}
    A.Ansicht3D._masse_eingabe(s, text)
    check(rec["dialog"][-1] == ("quader", (1.0, 2.0, 3.0)) and s._platz is not None, f"'{text}' -> Fenster")
check(len(rec["erzeugt"]) == 1, "nichts Falsches erzeugt")

# texts exist in all languages
keys = ["d3.msg.flaeche_klick", "d3.msg.masse"] + ["d3.msg.masse_" + a for a in A.PARAMETER]
for sp in ("de", "en", "es", "fr"):
    for k in keys:
        check(k in I.TEXTE[sp] and I.TEXTE[sp][k], f"i18n {sp} {k}")
print(f"test_koerper_eingabe OK ({ok} Pruefungen)")
