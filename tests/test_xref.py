"""External references (XREF): placed like a block, read-only, only the path is saved."""
import os, sys, json, tempfile, time
from unittest.mock import MagicMock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.ui.app as A
import katiecad.model.core as C
from katiecad.model.core import (XrefElement, BlockReferenz, ZUSAMMENGESETZT, Linie, Text, Wand,
                                 Oeffnung, Polylinie, Layer)
from katiecad.common import i18n

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

tmp = tempfile.mkdtemp()

# ---- core: placing, transform, read-only, save ---------------------------------------
datei = os.path.join(tmp, "grundriss.cadjson")
open(datei, "w").write("{}")
inhalt = [[Linie(0, 0, 100, 0)]]
C.XREF_LADER = lambda p: list(inhalt[0])
C.XREF_BASIS = lambda: tmp
C.XREF_PRUEFSEKUNDEN = 0.0

r = XrefElement(1000, 500, "grundriss.cadjson")
check(isinstance(r, BlockReferenz) and isinstance(r, ZUSAMMENGESETZT), "wie ein Block")
check(r.typ == "xref" and r.xname == "grundriss", "Typ/Name")
k = r.aufgeloest()
check(len(k) == 1 and abs(k[0].x1 - 1000) < 1e-6 and abs(k[0].x2 - 1100) < 1e-6, "Position")
r.winkel = 90
r._cache = None
k = r.aufgeloest()
check(abs(k[0].x2 - 1000) < 1e-6 and abs(k[0].y2 - 600) < 1e-6, "Drehung")
r.winkel = 0; r.skalierung = 2.0; r._cache = None
check(abs(r.aufgeloest()[0].x2 - 1200) < 1e-6, "Massstab")
r.skalierung = 1.0; r._cache = None
b = r.bbox()
check(abs(b[0] - 1000) < 1e-6 and abs(b[2] - 1100) < 1e-6, "bbox")
check(r.attribut_definitionen() == [] and r.geraet_maske() is None, "nicht elektrisch")
check(r.griffe() == [("p", 1000, 500)], "nur ein Griff (Position)")

d = r.to_dict()
check(set(d) >= {"typ", "pfad", "x", "y", "winkel", "skalierung", "sichtbar"}, "to_dict")
check("elemente" not in d, "Inhalt wird nicht gespeichert")
r2 = XrefElement(**{k_: v for k_, v in d.items() if k_ != "typ"})
check(r2.x == 1000 and r2.pfad == "grundriss.cadjson" and r2.sichtbar, "Rundlauf")

# ---- on / off ------------------------------------------------------------------------
r.sichtbar = False
check(r.aufgeloest() == [], "ausgeschaltet: nichts gezeichnet")
bb = r.bbox()
check(bb[0] == bb[2] == 1000, "ausgeschaltet: bbox ist ein Punkt")
r.sichtbar = True

# ---- file changes are picked up, missing file -----------------------------------------
inhalt[0] = [Linie(0, 0, 100, 0), Linie(0, 0, 0, 100)]
os.utime(datei, (time.time() + 5, time.time() + 5))
check(len(r.aufgeloest()) == 2, "geaenderte Datei wird neu gelesen")
inhalt[0] = [Linie(0, 0, 5, 0)]
r.neu_laden()
check(len(r.aufgeloest()) == 1, "Aktualisieren")
fehlt = XrefElement(0, 0, "gibt_es_nicht.cadjson")
check(fehlt.aufgeloest() == [] and fehlt.fehler == "fehlt", "fehlende Datei")
check(r.fehler == "", "kein Fehler")

# ---- relative path + stored absolute path as fallback -----------------------------------
check(r.abs_pfad() == os.path.normpath(datei), "relativer Pfad")
C.XREF_BASIS = lambda: os.path.join(tmp, "woanders")
alt = XrefElement(0, 0, "grundriss.cadjson", pfad_abs=datei)
check(alt.abs_pfad() == os.path.normpath(datei), "absoluter Pfad als Ersatz")
C.XREF_BASIS = lambda: tmp

# ---- loader of the app: hidden layers, colours, walls, blocks ---------------------------
a = A.CadApp.__new__(A.CadApp)
a.dezimalkomma = MagicMock(); a.dezimalkomma.get.return_value = False
a._einh_faktor = lambda: 1.0
a.projekt = None
a._datei_pfad = None
layers = [Layer("0").to_dict(), Layer("Waende", "#ff8800", 0.5).to_dict(),
          Layer("Hilfe", "#00ff00", 0.25, False).to_dict()]
wand = Wand([(0, 0), (4000, 0)], dicke=240, layer="Waende")
tuer = Oeffnung("tuer", x=2000, y=0, layer="Waende")
elems = [Linie(0, 0, 10, 0, layer="Waende").to_dict(),
         Linie(0, 0, 10, 10, layer="Hilfe").to_dict(),
         Text(5, 5, "Raum", layer="0").to_dict(),
         wand.to_dict(), tuer.to_dict()]
quelle = os.path.join(tmp, "plan.cadjson")
json.dump({"layers": layers, "elemente": elems}, open(quelle, "w"))
out = a._xref_datei_laden(quelle)
check(out, "Loader liefert Elemente")
check(not any(e.layer == "Hilfe" for e in out), "ausgeblendeter Layer bleibt draussen")
check(all(e.eig_farbe for e in out), "Farben sind aufgeloest")
li = [e for e in out if type(e) is Linie]
check(li and li[0].farbe == "#ff8800" and abs(li[0].staerke - 0.5) < 1e-9, "Layerfarbe/-staerke uebernommen")
check(any(isinstance(e, Polylinie) for e in out), "Wand/Tuer als Geometrie")
check(any(type(e) is Text and e.inhalt == "Raum" for e in out), "Text")
# a gap for the door: the wall outline needs more segments than without the door
out_ohne = a._xref_backen([Wand([(0, 0), (4000, 0)], dicke=240, layer="Waende")], {"Waende": Layer("Waende")})
out_mit = a._xref_backen([Wand([(0, 0), (4000, 0)], dicke=240, layer="Waende"),
                          Oeffnung("tuer", x=2000, y=0, layer="Waende")], {"Waende": Layer("Waende")})
check(len(out_mit) > len(out_ohne), "Tuer schneidet Luecke in die Wand")

# ---- paths in the app -------------------------------------------------------------------
a._datei_pfad = os.path.join(tmp, "haupt.cadjson")
check(a._xref_basis() == tmp, "Basis = Ordner der Datei")
check(a._xref_pfad_speichern(quelle) == "plan.cadjson", "relativ gespeichert")
a._datei_pfad = None
check(os.path.isabs(a._xref_pfad_speichern(quelle)), "ohne Basis absolut")

# ---- a reference cannot be exploded by the app (guarded) ---------------------------------
src = open(A.__file__, encoding="utf-8").read()
check("not isinstance(e, XrefElement)" in src, "Sprengen ausgeschlossen")

# ---- command, i18n -------------------------------------------------------------------------
check(C.BEFEHLE.get("XREF") == "xref:verwalten", "Befehl XREF")
keys = ["menu.bloecke.xref", "menu.bloecke.xref_hinzu", "dlg.xref.titel", "dlg.xref.hinweis",
        "dlg.xref.name", "dlg.xref.sichtbar", "dlg.xref.status", "dlg.xref.datei", "dlg.xref.leer",
        "dlg.xref.hinzufuegen", "dlg.xref.umschalten", "dlg.xref.aktualisieren", "dlg.xref.pfad",
        "dlg.xref.entfernen", "dlg.xref.status.ok", "dlg.xref.status.aus", "dlg.xref.status.fehlt",
        "dlg.xref.status.fehler", "dlg.xref.status.zutief", "dlg.xref.status.blockiert", "dlg.xref.dateityp",
        "msg.xref.einfuegepunkt", "msg.xref.eingefuegt", "msg.xref.entfernt", "msg.xref.selbst",
        "msg.xref.layout", "msg.xref.nicht_sprengen", "msg.xref.lesefehler"]
for lang in ("de", "en", "es"):
    for k_ in keys:
        check(k_ in i18n.TEXTE[lang], f"i18n {lang} {k_}")
# ---- security: network paths are never opened -----------------------------------------------
check(C.xref_netzpfad("\\\\server\\share\\a.cadjson") and C.xref_netzpfad("//server/share/a.cadjson"), "UNC erkannt")
check(not C.xref_netzpfad("C:\\Plaene\\a.cadjson") and not C.xref_netzpfad("plaene/a.cadjson"), "normale Pfade ok")
netz = XrefElement(0, 0, "\\\\server\\share\\a.cadjson")
check(netz.aufgeloest() == [] and netz.fehler == "blockiert", "Netzwerkpfad wird nicht geoeffnet")
netz2 = XrefElement(0, 0, "a.cadjson", pfad_abs="//server/share/a.cadjson")
check(netz2.aufgeloest() == [] and netz2.fehler == "blockiert", "Netzwerkpfad als Ersatzpfad")

# ---- 3D content (e.g. cabinets of other sheets of the project) ---------------------------
from katiecad.model import schrank as SCHR
from katiecad.model.core import Koerper3D
C.XREF_LADER = a._xref_datei_laden
C.xref_cache_leeren()
sch = SCHR.schrank_bauen(600, 2000, 400, x=0, y=0, z=0)
sch.layer = "0"
verb = Koerper3D(profil=[(0, 0), (10, 0), (10, 10), (0, 10)], hoehe=5, layer="Hilfe")
s3 = os.path.join(tmp, "001_Schrank.cadjson")
json.dump({"layers": layers, "elemente": [sch.to_dict(), verb.to_dict(), Linie(0, 0, 10, 0).to_dict()]},
          open(s3, "w"))
x3 = XrefElement(1000, 500, "001_Schrank.cadjson")
w = x3.welt3d()
check(len(w) == 1 and w[0].xref_von is x3, "3D: nur der sichtbare Layer, Kopie verweist auf die Referenz")
b0 = sch.bbox3(); b1 = w[0].bbox3()
check(abs(b1[0] - (b0[0] + 1000)) < 1e-6 and abs(b1[1] - (b0[1] + 500)) < 1e-6 and abs(b1[2] - b0[2]) < 1e-6, "3D: um den Einfuegepunkt verschoben")
check(x3.welt3d() is w, "3D: Kopien werden zwischengespeichert")
check(sch.bbox3()[0] == b0[0], "3D: Original unveraendert")
xb = x3.bbox()
check(xb[0] <= b1[0] + 1e-6 and xb[2] >= b1[3] - 1e-6, "3D: bbox deckt den Schrank ab")
fr = [e for e in x3.aufgeloest() if isinstance(e, Polylinie)]
check(len(fr) == 1 and fr[0].geschlossen and abs(min(p[0] for p in fr[0].punkte) - b1[0]) < 1e-6, "2D: Rahmen als Fussabdruck des 3D-Inhalts")
from katiecad.model import szene3d as _S3
check(not any(sorted((round(q[0], 3), round(q[1], 3)) for q in z[0][:4]) == sorted((round(q[0], 3), round(q[1], 3)) for q in fr[0].punkte) for z in _S3.zuege3(x3)), "3D-Ansicht: Fussabdruck-Rahmen wird nicht als flache Linie gezeichnet")
x3.winkel = 90; x3._c3 = None
b2 = x3.welt3d()[0].bbox3()
check(abs((b2[3] - b2[0]) - (b0[4] - b0[1])) < 1e-3, "3D: Drehung um Z")
soll = [x3._welt_pts(x, y) for x in (b0[0], b0[3]) for y in (b0[1], b0[4])]
check(abs(b2[0] - min(p[0] for p in soll)) < 1e-3 and abs(b2[1] - min(p[1] for p in soll)) < 1e-3
      and abs(b2[3] - max(p[0] for p in soll)) < 1e-3 and abs(b2[4] - max(p[1] for p in soll)) < 1e-3,
      "3D: dreht in dieselbe Richtung wie der 2D-Inhalt")
x3.winkel = 0; x3.skalierung = 2.0; x3._c3 = None
b3 = x3.welt3d()[0].bbox3()
check(abs((b3[3] - b3[0]) - 2 * (b0[3] - b0[0])) < 1e-3 and abs(b3[5] - 2 * b0[5]) < 1e-3, "3D: Massstab")
x3.skalierung = 1.0; x3._c3 = None
x3.sichtbar = False
check(x3.welt3d() == [], "3D: ausgeschaltet -> nichts")
x3.sichtbar = True
# renamed file: the reference follows through the path that is rewritten
neu_pfad = os.path.join(tmp, "002_Schrank.cadjson")
os.replace(s3, neu_pfad)
check(x3.welt3d() == [] and x3.fehler == "fehlt", "3D: Datei weg -> leer, Fehler 'fehlt'")
x3.pfad = "002_Schrank.cadjson"; x3._geladen_mtime = None; x3._c3 = None
check(len(x3.welt3d()) == 1 and x3.fehler == "", "3D: neuer Pfad wird wieder geladen")
# nested: a reference to a sheet that itself references the cabinet sheet
json.dump({"elemente": [x3.to_dict()]}, open(os.path.join(tmp, "003_Gesamt.cadjson"), "w"))
xg = XrefElement(100, 0, "003_Gesamt.cadjson")
wg = xg.welt3d()
check(len(wg) == 1 and wg[0].xref_von is xg and abs(wg[0].bbox3()[0] - (b0[0] + 1100)) < 1e-6, "3D: verschachtelt")
print(f"test_xref - OK ({ok} Pruefungen)")
