"""Light fill of cable ducts: 2D, plan view, 3D faces, hidden parts, PDF, DXF, i18n (stubs only)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from katiecad.common import i18n
from katiecad.fileio.dxf_projekt import DxfSeite
from katiecad.model import core, geom3d as G, kanalfuellung as KF, szene3d as S

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

def flaeche(polys):
    return sum(abs(KF._flaeche(p)) for p in polys)

# 2D
k = core.Kabelkanal([(0, 0), (1000, 0)], breite=60, schraffur="zart")
check(len(k.fuellflaechen()) == 1 and not k.flaechen() and len(k.prims()) == 1, "zart: nur die Fuellung")
d = k.to_dict(); d.pop("typ", None)
check(core.Kabelkanal(**d).schraffur == "zart", "Round-Trip")
for sch in ("", "schraeg", "kreuz", "voll"):
    check(not core.Kabelkanal([(0, 0), (9, 0)], schraffur=sch).fuellflaechen(), "keine Fuellung bei '%s'" % sch)
check(core.Kabelkanal([(0, 0), (9, 0)], fuellung=False).schraffur == "", "Datei der ersten 1.2.7 lesbar")
check(core.Wand([(0, 0), (9, 0)], schraffur="zart").schraffur == "", "nur fuer Kabelkanaele")

# 3D
def kanal(a, b, **kd):
    return core.Koerper3D("prisma", profil=core.kanal_rechteck(a, b, 60), hoehe=40,
                          kanal=dict({"art": "gerade", "breite": 60, "schraffur": "zart"}, **kd))
def quader(x, y, w, h, z, t):
    return core.Koerper3D("prisma", profil=[(x, y), (x + w, y), (x + w, y + h), (x, y + h)], z0=z, hoehe=t)
def lauf(els, kam, verdeckt):
    paare, offen = S.koerper_netze_offen(els)
    return KF.sichtbare_flaechen(paare, offen, kam, 0.0, 0.0, verdeckt)

oben = G.Kamera(0, 90, skala=1.0)
a = kanal((0, 0), (1000, 0))
check(abs(flaeche(KF.plan_flaechen(a)) - 60000) < 1, "Draufsicht")
check(abs(flaeche(KF.plan_flaechen(core.Gruppe3D([a]))) - 60000) < 1, "Draufsicht im 3D-Block")
for v in (False, True):
    check(abs(flaeche(lauf([a], oben, v)[0][1]) - 60000) < 1, "von oben: nur die Deckflaeche")
check(abs(flaeche(lauf([a], G.Kamera(0, -90, skala=1.0), True)[0][1]) - 60000) < 1, "von unten")
check(abs(flaeche(lauf([a], G.Kamera(0, 0, skala=1.0), True)[0][1]) - 40000) < 1, "von vorne")
check(len(lauf([a], G.Kamera(30, 25), True)[0][1]) == 3, "schraeg: drei Flaechen")
check(lauf([kanal((0, 0), (1000, 0), schraffur="")], oben, True) == [], "3D ohne Schraffur")
alt = core.Koerper3D("prisma", profil=core.kanal_rechteck((0, 0), (9, 0), 6), hoehe=4, kanal={"art": "gerade", "breite": 6})
check(lauf([alt], oben, True) == [], "vorhandene Kanaele bleiben unveraendert")
check(lauf([quader(0, 0, 9, 9, 0, 9)], oben, True) == [], "andere Koerper bleiben ungefuellt")
davor, dahinter = quader(100, -100, 200, 200, 50, 10), quader(100, -100, 200, 200, -50, 10)
check(abs(flaeche(lauf([a, davor], oben, True)[0][1]) - 48000) < 1, "Geraet davor verdeckt die Fuellung")
check(abs(flaeche(lauf([a, davor], oben, False)[0][1]) - 60000) < 1, "Drahtmodell: nichts verdeckt")
check(abs(flaeche(lauf([a, dahinter], oben, True)[0][1]) - 60000) < 1, "Koerper dahinter verdeckt nichts")
check(lauf([a, quader(-100, -100, 1200, 200, 50, 10)], oben, True) == [], "ganz verdeckt")
b = kanal((500, -30), (500, 500))
check(abs(sum(flaeche(p) for _e, p in lauf([a, b], oben, True)) - (60000 + 530 * 60 - 3600)) < 1, "Ueberlappung nur einmal gefuellt")
pk = G.Kamera(0, 90, ziel=(500, 0, 40), abstand=1000, skala=1.0, perspektive=True)
check(abs(flaeche(lauf([a], pk, True)[0][1]) - 60000) < 1, "Perspektive")
check(flaeche(lauf([a, davor], pk, True)[0][1]) < 50000, "Perspektive: verdeckt")
r = core.kanal_formstueck(((0, 0), (1000, 0), 60), ((500, 30), (500, 1000), 60))
t = core.Koerper3D("prisma", profil=r["punkte"], hoehe=40, kanal={"art": "t", "breite": 60, "schraffur": "zart"})
check(abs(flaeche(lauf([t], oben, True)[0][1]) - abs(KF._flaeche(r["punkte"]))) < 1, "T-Stueck")
cache = []
paare, offen = S.koerper_netze_offen([a])
r1 = KF.sichtbare_flaechen(paare, offen, oben, 0, 0, True, cache)
check(KF.sichtbare_flaechen(paare, offen, oben, 0, 0, True, cache) is r1, "Zwischenspeicher")
check(KF.sichtbare_flaechen(paare, offen, oben, 5, 0, True, cache) is not r1, "Zwischenspeicher: neue Ansicht")

# output
s = core.PdfSeite(100, 100)
s.fuellung([[(0, 0), (10, 0), (10, 10)]], "#ff0000", core.KANAL_DECKKRAFT)
check(b"/ExtGState" in s.to_bytes() and b"/ca 0.150" in s.to_bytes(), "PDF: Deckkraft")
check(b"/ExtGState" not in core.PdfSeite(100, 100).to_bytes(), "PDF ohne Kanal unveraendert")
x = DxfSeite(100, 100)
x.fuellung([[(0, 0), (10, 0), (10, 10)]], "#ff0000", 0.15)
check(x.ops == [], "DXF: keine deckende Flaeche")
for lang in ("de", "en", "es", "fr"):
    check(all(s in i18n.TEXTE[lang] for s in ("dlg.wand.schr.zart", "d3.ctx.kanal_zart", "dlg.kanal.schraffur")), "i18n " + lang)
print("test_kanal_fuellung - OK (%d Pruefungen)" % ok)
