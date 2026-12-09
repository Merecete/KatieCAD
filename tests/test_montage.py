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
b = g.bbox3()
check((b[0], b[1], b[2]) == (10, 20, 30) and (b[3], b[4], b[5]) == (509, 23, 1526), "Platte: Maße/Position")
check(M.montageplatte_bauen(300, 400, dicke=5).bbox3()[4] == 5, "Platte: Dicke frei")
check(len(M.PLATTEN) >= 8 and all(p[0] > 0 and p[1] > 0 for p in M.PLATTEN), "Plattenliste")

# --- busbars --------------------------------------------------------------------------
g = M.sammelschienen_bauen(30, 10, 600, pole=3, abstand=60, x=100, y=50, z=200)
t = bb(g)
check({"Sammelschiene L1", "Sammelschiene L2", "Sammelschiene L3", "Schienenträger"} <= set(t), "Schiene: Teile")
check(t["Sammelschiene L1"] == (100, 50, 200, 700, 60, 230), "Schiene L1 waagerecht flach")
check(t["Sammelschiene L2"][2] == 260 and t["Sammelschiene L3"][2] == 320, "Pole 60 mm Abstand (Z)")
tr_ = [x for x in g.teile if x.bez == "Schienenträger"]
check(len(tr_) == 2 and all(x.bbox3()[1] == 60 and x.bbox3()[4] == 85 for x in tr_), "Träger hinter den Schienen")
check(all(x.bbox3()[2] == 200 and x.bbox3()[5] == 320 + 30 for x in tr_), "Träger überspannen alle Pole")
check(len(M.sammelschienen_bauen(30, 10, 2000, traeger=True).teile) == 3 + len(M.traeger_positionen(2000)), "Trägerzahl")
check(len(M.traeger_positionen(2000)) == 5 and len(M.traeger_positionen(100)) == 2, "Trägerraster")
check(len([x for x in M.sammelschienen_bauen(30, 10, 600, traeger=False).teile]) == 3, "ohne Träger")

s = bb(M.sammelschienen_bauen(30, 10, 600, pole=4, abstand=60, senkrecht=True, traeger=False))
check(s["Sammelschiene L1"] == (0, 0, 0, 30, 10, 600), "senkrecht flach: Länge in Z")
check(s["Sammelschiene N"][0] == 180 and "Sammelschiene N" in s, "senkrecht: Pole in X, vierter Pol N")
h = bb(M.sammelschienen_bauen(30, 10, 600, pole=2, abstand=60, flach=False, traeger=False))
check(h["Sammelschiene L1"] == (0, 0, 0, 600, 30, 10), "hochkant: Breite in Y, Dicke in Z")
check(h["Sammelschiene L2"][2] == 60, "hochkant: Polabstand")
check(len(M.sammelschienen_bauen(20, 5, 300, pole=1, traeger=False).teile) == 1, "einpolig")
check(len([x for x in M.sammelschienen_bauen(20, 5, 300, pole=9, traeger=False).teile]) == 5, "höchstens 5 Pole")
try:
    M.sammelschienen_bauen(30, 10, 600, pole=3, abstand=20)
    check(False, "Abstand kleiner als Profil muss abgelehnt werden")
except ValueError:
    check(True, "Abstand zu klein")
check(len(M.PROFILE) >= 10 and all(p[0] > p[1] for p in M.PROFILE), "Profilliste")

# --- UI glue --------------------------------------------------------------------------
from katiecad.ui import ansicht3d as A
k = A.koerper_bauen("montageplatte", {"breite": 500, "hoehe": 800, "dicke": 3}, 1, 2, 3)
check(isinstance(k, Gruppe3D) and k.bbox3()[0] == 1, "koerper_bauen montageplatte")
k = A.koerper_bauen("sammelschiene", {"breite": 30, "dicke": 10, "laenge": 500, "pole": 3,
                                       "abstand": 60, "senkrecht": 0, "flach": 1, "traeger": 1}, 0, 0, 0)
check(isinstance(k, Gruppe3D) and len(k.teile) == 3 + len(M.traeger_positionen(500)), "koerper_bauen sammelschiene")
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
        "d3.neu.montageplatte", "d3.neu.sammelschiene", "d3.platte.dicke"] + [
        "d3.schiene." + n for n in ("profil", "breite", "dicke", "laenge", "pole", "abstand", "richtung",
                                    "waagerecht", "senkrecht", "lage", "flach", "hochkant", "traeger")]
for lang in ("de", "en", "es", "fr"):
    for key in keys:
        check(I.TEXTE[lang].get(key), f"i18n {lang} {key}")
from katiecad.ui import icons
check("k_montageplatte" in icons.NAMEN and "k_sammelschiene" in icons.NAMEN, "Icons registriert")
print(f"test_montage: {ok} Pruefungen OK")
