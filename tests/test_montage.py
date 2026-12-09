"""Stand-alone mounting plate and busbar sets as separate 3D blocks."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.common.i18n as I; I.SPRACHE["aktuell"] = "de"
from katiecad.model import core, montage as M
from katiecad.model.core import Gruppe3D

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

def bb(g):
    return {t.bez: t.bbox3() for t in g.teile}

# --- mounting plate -------------------------------------------------------------------
g = M.montageplatte_bauen(499, 1496, 10, 20, 30)
check(isinstance(g, Gruppe3D) and len(g.teile) == 1 and g.teile[0].bez == "Montageplatte", "Platte: ein Teil")
check(g.bbox3() == (10, 20, 30, 509, 23, 1526), "Platte: Maße/Position (Ecke unten links)")
check(M.montageplatte_bauen(500, 800, 1000, 0, 2000, ecke="or").bbox3() == (500, 0, 1200, 1000, 3, 2000), "Platte: Einfügeecke oben rechts")
check(M.montageplatte_bauen(500, 800, 1000, 0, 2000, ecke="ol").bbox3()[:3:2] == (1000, 1200), "Platte: oben links")
check(M.montageplatte_bauen(300, 400, dicke=5).bbox3()[4] == 5, "Platte: Dicke frei")
check(len(M.PLATTEN) >= 8 and all(p[0] > 0 and p[1] > 0 for p in M.PLATTEN), "Plattenliste")

# --- busbars: insertion point = start, upper edge of L1, mounting side ----------------
g = M.sammelschienen_bauen(30, 10, 600, pole=3, abstand=60, x=100, y=50, z=1500, traeger_tiefe=40)
t = bb(g)
check({"Sammelschiene L1", "Sammelschiene L2", "Sammelschiene L3", "Schienenträger"} <= set(t), "Schiene: Teile")
check(t["Sammelschiene L1"] == (100, 0, 1470, 700, 10, 1500), "L1: Anfang links, Oberkante am Einfügepunkt, vor den Trägern")
check(t["Sammelschiene L2"][5] == 1440 and t["Sammelschiene L3"][5] == 1380, "L1 oben, Pole nach unten, 60 mm Abstand")
tr_ = [x for x in g.teile if x.bez == "Schienenträger"]
check(len(tr_) == 2 and all(x.bbox3()[1] == 10 and x.bbox3()[4] == 50 for x in tr_), "Träger: 40 mm zwischen Schiene und Befestigungsseite (y=50)")
check(all(x.bbox3()[2] == 1350 and x.bbox3()[5] == 1500 for x in tr_), "Träger überspannen alle Pole")
check(g.bbox3()[4] == 50, "Einfügepunkt liegt auf der Befestigungsseite")
v = M.sammelschienen_bauen(30, 10, 600, pole=1, x=0, y=0, z=0, hinten=False, traeger=True, traeger_tiefe=25)
check(v.bbox3()[1] == 0 and v.bbox3()[4] == 35, "Einfügepunkt vorn: Schienen ab y, Träger dahinter")
e = M.sammelschienen_bauen(30, 10, 600, pole=1, x=1000, y=0, z=0, ende=True, traeger=False)
check(e.bbox3()[0] == 400 and e.bbox3()[3] == 1000, "Ende: Einfügepunkt rechts, Satz nach links")
check(len(M.sammelschienen_bauen(30, 10, 2000, traeger=True).teile) == 3 + len(M.traeger_positionen(2000)), "Trägerzahl")
check(len(M.traeger_positionen(2000)) == 5 and len(M.traeger_positionen(100)) == 2, "Trägerraster")
check(len(M.sammelschienen_bauen(30, 10, 600, traeger=False).teile) == 3, "ohne Träger")
check(len(M.sammelschienen_bauen(30, 10, 600, traeger=True, traeger_tiefe=0).teile) == 3, "Träger mit Tiefe 0 entfallen")

s = bb(M.sammelschienen_bauen(30, 10, 600, pole=4, abstand=60, senkrecht=True, traeger=False, traeger_tiefe=0, x=0, y=0, z=1000))
check(s["Sammelschiene L1"] == (0, -10, 400, 30, 0, 1000), "senkrecht: Anfang oben, Länge nach unten")
check(s["Sammelschiene N"][0] == 180, "senkrecht: Pole in X nach rechts, vierter Pol N")
se = bb(M.sammelschienen_bauen(30, 10, 600, pole=1, senkrecht=True, traeger=False, traeger_tiefe=0, ende=True, z=1000))
check(se["Sammelschiene L1"][2] == 1000 and se["Sammelschiene L1"][5] == 1600, "senkrecht Ende: Satz nach oben")
h = bb(M.sammelschienen_bauen(30, 10, 600, pole=2, abstand=60, flach=False, traeger=False, traeger_tiefe=0, z=0))
check(h["Sammelschiene L1"] == (0, -30, -10, 600, 0, 0), "hochkant: Breite in Y, Dicke in Z")
check(h["Sammelschiene L2"][5] == -60, "hochkant: Polabstand")
check(len(M.sammelschienen_bauen(20, 5, 300, pole=1, traeger=False).teile) == 1, "einpolig")
check(len(M.sammelschienen_bauen(20, 5, 300, pole=9, traeger=False).teile) == 5, "höchstens 5 Pole")

# --- large profiles, double bars, NH pole pitches -------------------------------------
for pr in ((50, 10), (80, 10), (100, 10), (150, 10), (200, 10)):
    check(pr in M.PROFILE, f"Profil {pr} in der Liste")
check(M.POL_ABSTAENDE == (60, 100, 185), "Polabstände 60/100/185")
d = M.sammelschienen_bauen(200, 10, 1000, pole=3, abstand=185, flach=False, anzahl=2, traeger=True,
                           traeger_tiefe=40, x=0, y=0, z=1500)
dt = bb(d)
check({"Sammelschiene L1", "Sammelschiene L1 (2)", "Sammelschiene L3 (2)"} <= set(dt), "doppelt: Teile je Pol")
check(dt["Sammelschiene L1"][2:6:3] == (1490, 1500) and dt["Sammelschiene L1 (2)"][2:6:3] == (1480, 1490), "doppelt hochkant: 2 x 10 = 20 mm übereinander")
check(dt["Sammelschiene L1"][1] == -240 and dt["Sammelschiene L1"][4] == -40, "hochkant 200 mm tief, 40 mm vor der Befestigungsseite")
check(dt["Sammelschiene L2"][5] == 1500 - 185, "Polabstand 185 mm")
df = bb(M.sammelschienen_bauen(100, 10, 500, pole=1, anzahl=2, flach=True, traeger=False, traeger_tiefe=0))
check(abs((df["Sammelschiene L1 (2)"][4] - df["Sammelschiene L1"][1]) - 20) < 1e-9, "doppelt flach: 2 x 10 in der Tiefe = 20")
try:
    M.sammelschienen_bauen(200, 10, 1000, pole=3, abstand=185, flach=True)
    check(False, "200 breit flach bei 185 Abstand muss abgelehnt werden")
except ValueError:
    check(True, "Abstand zu klein")
check(len(M.PROFILE) >= 15 and all(p[0] > p[1] for p in M.PROFILE), "Profilliste")
check(M.profil_name((200, 10), 2).startswith("2 x 200 x 10"), "Listenname doppelt")

# --- UI glue --------------------------------------------------------------------------
from katiecad.ui import ansicht3d as A
k = A.koerper_bauen("montageplatte", {"breite": 500, "hoehe": 800, "dicke": 3, "ab": 300, "ecke": "ol"}, 1, 2, 1000)
check(isinstance(k, Gruppe3D) and k.bbox3()[5] == 700 and k.bbox3()[2] == -100, "Platte: Absenken um 300, Einfügeecke oben links")
k = A.koerper_bauen("sammelschiene", {"breite": 30, "dicke": 10, "laenge": 500, "pole": 3, "abstand": 60,
                                       "senkrecht": 0, "flach": 1, "traeger": 1, "ab": 250, "vorn": 15, "seit": 70,
                                       "anzahl": 1, "traeger_tiefe": 40, "ende": 0, "hinten": 1}, 100, 200, 1700)
l1 = [t for t in k.teile if t.bez == "Sammelschiene L1"][0].bbox3()
check(l1[5] == 1450 and l1[0] == 170, "Sammelschiene: 250 unter dem Fangpunkt, 70 seitlich")
check(max(t.bbox3()[4] for t in k.teile) == 185, "Sammelschiene: 15 mm nach vorn versetzt (Rückseite y=185)")
check(core.BEFEHLE.get("MONTAGEPLATTE") == "3d:neu:montageplatte" and core.BEFEHLE.get("SAMMELSCHIENE") == "3d:neu:sammelschiene", "Befehle")

# save / load as a block
d = k.to_dict() if hasattr(k, "to_dict") else None
check(d is not None, "to_dict")
k2 = core.Gruppe3D(**{kk: v for kk, v in d.items() if kk in ("teile", "name")})
check(len(k2.teile) == len(k.teile) and k2.bbox3() == k.bbox3(), "speichern/laden")

# 3D scene: bodies produce meshes
check(len(k.netze()) == len(k.teile), "Netze je Teil")

# --- i18n parity ----------------------------------------------------------------------
keys = ["tb.wz.k_montageplatte", "tb.wz.k_sammelschiene", "menu.3d.montageplatte", "menu.3d.sammelschiene",
        "d3.neu.montageplatte", "d3.neu.sammelschiene", "d3.platte.dicke", "d3.einf.punkt", "d3.lage.titel", "d3.lage.hinweis", "d3.lage.seit", "d3.lage.tief", "d3.lage.hoehe", "d3.msg.platz_lage", "d3.platte.ul", "d3.platte.ol", "d3.platte.ur", "d3.platte.or"] + [
        "d3.schiene." + n for n in ("profil", "breite", "dicke", "laenge", "pole", "abstand", "richtung",
                                    "waagerecht", "senkrecht", "lage", "flach", "hochkant", "traeger",
                                    "anzahl", "anz1", "anz2", "system", "tiefe", "anker_anfang", "anker_ende",
                                    "anker_tiefe", "tiefe_hinten", "tiefe_vorn", "vorn", "abstand_zu_klein")]
for lang in ("de", "en", "es", "fr"):
    for key in keys:
        check(I.TEXTE[lang].get(key), f"i18n {lang} {key}")
from katiecad.ui import icons
check("k_montageplatte" in icons.NAMEN and "k_sammelschiene" in icons.NAMEN, "Icons registriert")

# --- placement: the insertion point snaps onto a cabinet corner, then 'Absenken' applies ----------
import types
from katiecad.model import geom3d as G3, schrank as SC
from katiecad.ui.ansicht3d import Ansicht3D
schrank = SC.schrank_bauen(800, 2000, 400, 0, 0, 0, None, 0)
cam = G3.Kamera(ziel=(400, 200, 1000), skala=0.5)
fake = types.SimpleNamespace(
    kamera=cam, app=types.SimpleNamespace(osnap=types.SimpleNamespace(get=lambda: True)),
    _mitte=lambda: (400, 300), _sichtbare=lambda: [schrank], _raster_fang=lambda: 0,
    _bodenpunkt=lambda e, z=0.0: (e.px, e.py, z), _ecken_von=Ansicht3D._ecken_von,
    _kopie_bilden=None)
ecke = (0.0, 0.0, 2000.0)                                      # upper front left corner of the cabinet
qx, qy = cam.proj(ecke, 400, 300)[:2]
class Ev: pass
ev = Ev(); ev.x, ev.y = qx + 3, qy + 2; ev.px, ev.py = 12.0, 9.0
par = {"breite": 30, "dicke": 10, "laenge": 500, "pole": 3, "abstand": 60, "senkrecht": 0, "flach": 1,
       "traeger": 1, "ab": 300, "vorn": 0, "anzahl": 1, "traeger_tiefe": 40, "ende": 0, "hinten": 1}
pos, fang = Ansicht3D._platz_pos(fake, ev, {"art": "sammelschiene", "par": par, "z": 2000.0})
check(fang and all(abs(a - b) < 1e-6 for a, b in zip(pos, ecke)), f"Einfügepunkt rastet genau auf der Schrankecke ein {pos}")
blk = A.koerper_bauen("sammelschiene", par, *pos)
l1 = [t for t in blk.teile if t.bez == "Sammelschiene L1"][0].bbox3()
check(l1[0] == 0 and l1[5] == 1700, "Oberkante L1 = Fangpunkt minus 300 (1700)")

# --- insertion point = origin of the manipulator, follows move / rotate / save ----------------------
from katiecad.model import szene3d as SZ
blk = M.sammelschienen_bauen(30, 10, 600, pole=3, abstand=60, x=100, y=50, z=1500, traeger_tiefe=40)
check(blk.anker == (100, 50, 1500), "Block hat den Einfügepunkt")
check(SZ.auswahl_zentrum3([blk]) == (100, 50, 1500), "Manipulator sitzt im Einfügepunkt, nicht in der Mitte")
c = blk.bbox3(); check(abs(SZ.auswahl_zentrum3([blk])[0] - (c[0] + c[3]) / 2) > 100, "nicht Mitte der Box")
blk.verschieben(10, 20, -30)
check(blk.anker == (110, 70, 1470), "Einfügepunkt folgt dem Verschieben")
blk.drehen(0, 0, 90)
_l1 = [t for t in blk.teile if t.bez == "Sammelschiene L1"][0]
_ex = core.punkte_drehen(110, 70, 0, 0, 90)
check(abs(blk.anker[0] - _ex[0]) < 1e-9 and abs(blk.anker[1] - _ex[1]) < 1e-9 and blk.anker[2] == 1470, f"Einfügepunkt folgt dem Drehen {blk.anker}")
_b = blk.bbox3()
check(all(_b[i] - 1e-6 <= blk.anker[i] <= _b[i + 3] + 1e-6 for i in range(3)) and abs(_b[5] - blk.anker[2]) < 1e-6,
      "Einfügepunkt liegt an der Oberkante des Blocks, nicht in der Mitte")
d = blk.to_dict(); check(d["anker"] is not None, "Einfügepunkt wird gespeichert")
b2 = Gruppe3D(**{k: v for k, v in d.items() if k in ("teile", "name", "anker")})
check(b2.anker == blk.anker, "Einfügepunkt nach dem Laden")
check(SZ.auswahl_zentrum3([b2, blk]) != blk.anker, "Mehrfachauswahl: weiter Mitte")
check(A.Ansicht3D._ecken_von([b2])[0] == blk.anker, "Fangpunkt-Liste beginnt mit dem Einfügepunkt")
check(SC.schrank_bauen(600, 1800, 300).anker is None, "Schrank ohne Einfügepunkt unverändert")

# --- two-step placing: click (insertion point under the mouse), then the position as numbers ----------
rec = {}
class _LD:
    def __init__(self, parent, faktor, einheit, vorgabe=(0, 0, 0)): self.result = (50.0, 20.0, 300.0)
_alt = A.LageDialog; A.LageDialog = _LD
f2 = types.SimpleNamespace(_platz={"art": "sammelschiene", "par": dict(par, ab=0), "z": 0, "lage": True},
    _platz_pos=lambda e, pl: ((0.0, 400.0, 2000.0), []), info_var=types.SimpleNamespace(set=lambda x: None),
    app=types.SimpleNamespace(root=types.SimpleNamespace(wait_window=lambda d: None), _einh_faktor=lambda: 1.0,
                              einheit=types.SimpleNamespace(get=lambda: "mm")),
    _erzeuge=lambda art, pr, pos: rec.update(art=art, par=pr, pos=pos), zeichne=lambda: None)
Ansicht3D._platz_klick(f2, None)
A.LageDialog = _alt
check(rec["pos"] == (0.0, 400.0, 2000.0) and rec["par"]["seit"] == 50 and rec["par"]["ab"] == 300 and rec["par"]["vorn"] == -20,
      "Zwei Schritte: Klickpunkt + Lage (rechts 50, nach hinten 20, nach unten 300)")
blk = A.koerper_bauen(rec["art"], rec["par"], *rec["pos"])
check(blk.anker == (50.0, 420.0, 1700.0), f"Einfügepunkt = Klickpunkt + Lage {blk.anker}")
rec.clear(); A.LageDialog = type("X", (), {"__init__": lambda s, *a, **k: setattr(s, "result", None)})
f2._platz = {"art": "sammelschiene", "par": par, "z": 0, "lage": True}
Ansicht3D._platz_klick(f2, None); A.LageDialog = _alt
check(not rec, "Abbrechen im zweiten Schritt erzeugt nichts")
print(f"test_montage: {ok} Pruefungen OK")
