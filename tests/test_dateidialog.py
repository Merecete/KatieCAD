# -*- coding: utf-8 -*-
"""KatieCAD's own file dialog: file types, extensions, patterns (without a window)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from katiecad.ui import dateidialog as D
from katiecad.common import i18n

ok = 0


def check(b, msg):
    global ok
    if not b:
        print("FEHLER:", msg)
        sys.exit(1)
    ok += 1


ft = [("KatieCAD", "*.kdraw *.cadjson"), ("DXF", "*.dxf"), ("DWG", ("*.dwg",)), ("Alle", "*.*")]
g = D.typ_gruppen(ft)
check(len(g) == 4, "vier Gruppen")
check(g[0][2] == ["kdraw", "cadjson"] and g[1][2] == ["dxf"] and g[2][2] == ["dwg"], "Endungen")
check(g[3][2] == [] and "(" not in g[3][0], "Alle Dateien ohne Endungen und ohne Muster im Text")
check(g[1][0] == "DXF (*.dxf)", "Text mit Muster")
check(D.typ_gruppen(None) == [] and D.typ_gruppen([("x", "")]) == [], "leer")
check(D.passt("PLAN.DXF", ["*.dxf"]) and not D.passt("plan.dwg", ["*.dxf"]), "Muster ohne Gross-/Kleinschreibung")
alle = ["kdraw", "cadjson", "dxf", "dwg"]
check(D.endung_anpassen("plan", ["dxf"], alle) == "plan.dxf", "Endung angehaengt")
check(D.endung_anpassen("plan.dwg", ["dxf"], alle) == "plan.dwg", "getippte bekannte Endung bleibt")
check(D.endung_anpassen("plan.v2", ["dxf"], alle) == "plan.v2.dxf", "unbekannte Endung -> Typ anhaengen")
check(D.endung_anpassen("plan", [], [], ".kdraw") == "plan.kdraw", "Vorgabe-Endung")
check(D.endung_anpassen("plan", [], [], "") == "plan", "keine Endung bekannt")
for sp in ("de", "en", "es", "fr"):
    for k in ("dlg.fd.titel_oeffnen", "dlg.fd.titel_speichern", "dlg.fd.titel_ordner", "dlg.fd.dateiname",
              "dlg.fd.spalte_name", "dlg.fd.spalte_datum", "dlg.fd.spalte_groesse", "dlg.fd.ordner_neu",
              "dlg.fd.ordner_name", "dlg.fd.ordner_ungueltig", "dlg.fd.speichern", "dlg.fd.oeffnen",
              "dlg.fd.waehlen", "dlg.fd.computer", "dlg.fd.fehler_ordner", "dlg.fd.fehlt",
              "dlg.dateityp", "dlg.ersetzen"):
        check(i18n.TEXTE[sp].get(k), f"i18n {sp} {k}")
print(f"test_dateidialog OK ({ok} Pruefungen)")
