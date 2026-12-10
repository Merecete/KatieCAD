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

# --- mounting plate: insertion point = bottom, rear face, centred ---------------------------------
g = M.montageplatte_bauen(500, 1496, 1000, 20, 30)
check(isinstance(g, Gruppe3D) and len(g.teile) == 1 and g.teile[0].bez == "Montageplatte", "Platte: ein Teil")
check(g.bbox3() == (750, 17, 30, 1250, 20, 1526), f"Platte: unten, hinten, mittig {g.bbox3()}")
check(g.anker == (1000, 20, 30), "Platte: Einfügepunkt")
check(M.montageplatte_bauen(300, 400, dicke=5).bbox3()[1] == -5, "Platte: Dicke frei (nach vorn)")
check(len(M.PLATTEN) >= 8 and all(p[0] > 0 and p[1] > 0 for p in M.PLATTEN), "Plattenliste")

# --- busbars: insertion point = bottom, very back, centred ------------------------------------
g = M.sammelschienen_bauen(30, 10, 600, pole=3, abstand=60, x=1000, y=500, z=200, traeger_tiefe=40)
t = bb(g)
check({"Sammelschiene L1", "Sammelschiene L2", "Sammelschiene L3", "Schienenträger"} <= set(t), "Schiene: Teile")
check(g.anker == (1000, 500, 200), "Einfügepunkt gespeichert")
b = g.bbox3()
check(b[2] == 200, "Einfügepunkt: UNTEN (Unterkante des untersten Pols)")
check(b[4] == 500, "Einfügepunkt: GANZ HINTEN (Rückseite der Träger)")
check(abs((b[0] + b[3]) / 2 - 1000) < 1e-9 and b[0] == 700 and b[3] == 1300, "Einfügepunkt: MITTIG in der Schienenlänge")
check(t["Sammelschiene L1"] == (700, 450, 320, 1300, 460, 350), f"L1 oben, vor den Trägern {t['Sammelschiene L1']}")
check(t["Sammelschiene L3"][2] == 200 and t["Sammelschiene L2"][5] == 290, "L3 unten, Pole 60 mm Abstand")
tr_ = [x for x in g.teile if x.bez == "Schienenträger"]
check(len(tr_) == 2 and all(x.bbox3()[1] == 460 and x.bbox3()[4] == 500 for x in tr_), "Träger: 40 mm zwischen Schiene und Rückseite")
check(all(x.bbox3()[2] == 200 and x.bbox3()[5] == 350 for x in tr_), "Träger überspannen alle Pole")
check(len(M.sammelschienen_bauen(30, 10, 2000, traeger=True).teile) == 3 + len(M.traeger_positionen(2000)), "Trägerzahl")
check(len(M.traeger_positionen(2000)) == 5 and len(M.traeger_positionen(100)) == 2, "Trägerraster")
check(len(M.sammelschienen_bauen(30, 10, 600, traeger=False).teile) == 3, "ohne Träger")
check(len(M.sammelschienen_bauen(30, 10, 600, traeger=True, traeger_tiefe=0).teile) == 3, "Träger mit Tiefe 0 entfallen")

s = M.sammelschienen_bauen(30, 10, 600, pole=4, abstand=60, senkrecht=True, traeger=False, traeger_tiefe=0, x=1000, y=0, z=0)
sb = bb(s); sbb = s.bbox3()
check(sb["Sammelschiene L1"][2] == 0 and sb["Sammelschiene L1"][5] == 600, "senkrecht: unten am Einfügepunkt, Länge nach oben")
check(abs((sbb[0] + sbb[3]) / 2 - 1000) < 1e-9 and sb["Sammelschiene L1"][0] < sb["Sammelschiene N"][0], "senkrecht: mittig über die Pole, L1 links, N rechts")
check(sbb[4] == 0, "senkrecht: ganz hinten")
h = bb(M.sammelschienen_bauen(30, 10, 600, pole=2, abstand=60, flach=False, traeger=False, traeger_tiefe=0, z=0))
check(h["Sammelschiene L1"][1] == -30 and h["Sammelschiene L1"][4] == 0 and h["Sammelschiene L1"][5] == 70, "hochkant: Breite in Y (bis ganz hinten), Dicke in Z")
check(h["Sammelschiene L2"][2] == 0, "hochkant: unterster Pol auf Einfügehöhe")
check(len(M.sammelschienen_bauen(20, 5, 300, pole=1, traeger=False).teile) == 1, "einpolig")
check(len([x for x in M.sammelschienen_bauen(20, 5, 300, pole=9, traeger=False).teile]) == 5, "höchstens 5 Pole")

# --- large profiles, double bars, NH pole pitches -------------------------------------
for pr in ((50, 10), (80, 10), (100, 10), (150, 10), (200, 10)):
    check(pr in M.PROFILE, f"Profil {pr} in der Liste")
check(M.POL_ABSTAENDE == (60, 100, 185), "Polabstände 60/100/185")
d = M.sammelschienen_bauen(200, 10, 1000, pole=3, abstand=185, flach=False, anzahl=2, traeger=True,
                           traeger_tiefe=40, x=0, y=0, z=0)
dt = bb(d)
check({"Sammelschiene L1", "Sammelschiene L1 (2)", "Sammelschiene L3 (2)"} <= set(dt), "doppelt: Teile je Pol")
check(dt["Sammelschiene L3 (2)"][2] == 0 and dt["Sammelschiene L3"][2] == 10, "doppelt hochkant: 2 x 10 = 20 mm übereinander, unterster Pol unten")
check(dt["Sammelschiene L1"][1] == -240 and dt["Sammelschiene L1"][4] == -40, "hochkant 200 mm tief, 40 mm vor der Rückseite")
check(dt["Sammelschiene L1"][5] - dt["Sammelschiene L2"][5] == 185, "Polabstand 185 mm")
df = bb(M.sammelschienen_bauen(100, 10, 500, pole=1, anzahl=2, flach=True, traeger=False, traeger_tiefe=0))
check(abs(df["Sammelschiene L1"][1] - df["Sammelschiene L1 (2)"][4]) < 1e-9 or abs((df["Sammelschiene L1 (2)"][4] - df["Sammelschiene L1"][1]) - 20) < 1e-9, "doppelt flach: 2 x 10 in der Tiefe = 20")
try:
    M.sammelschienen_bauen(200, 10, 1000, pole=3, abstand=185, flach=True)
    check(False, "200 breit flach bei 185 Abstand muss abgelehnt werden")
except ValueError:
    check(True, "Abstand zu klein")
check(len(M.PROFILE) >= 15 and all(p[0] > p[1] for p in M.PROFILE), "Profilliste")
check(M.profil_name((200, 10), 2).startswith("2 x 200 x 10"), "Listenname doppelt")

# --- UI glue --------------------------------------------------------------------------
from katiecad.ui import ansicht3d as A
k = A.koerper_bauen("montageplatte", {"breite": 500, "hoehe": 800, "dicke": 3, "ab": 300}, 1, 2, 1000)
check(isinstance(k, Gruppe3D) and k.bbox3()[2] == 700 and k.anker == (1, 2, 700), "Platte: Absenken um 300")
k = A.koerper_bauen("sammelschiene", {"breite": 30, "dicke": 10, "laenge": 500, "pole": 3, "abstand": 60,
                                       "senkrecht": 0, "flach": 1, "traeger": 1, "ab": 250, "vorn": 15, "seit": 70,
                                       "anzahl": 1, "traeger_tiefe": 40}, 100, 200, 1700)
check(k.anker == (170, 185, 1450) and k.bbox3()[2] == 1450 and k.bbox3()[4] == 185, "Sammelschiene: 250 unter, 70 seitlich, 15 nach vorn")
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
        "d3.neu.montageplatte", "d3.neu.sammelschiene", "d3.platte.dicke", "d3.einf.punkt", "d3.lage.titel", "d3.lage.hinweis", "d3.lage.tief", "d3.lage.hoehe", "d3.msg.platz_lage", "d3.einf.fest"] + [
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
       "traeger": 1, "ab": 300, "vorn": 0, "anzahl": 1, "traeger_tiefe": 40}
pos, fang = Ansicht3D._platz_pos(fake, ev, {"art": "sammelschiene", "par": par, "z": 2000.0})
check(fang and all(abs(a - b) < 1e-6 for a, b in zip(pos, ecke)), f"Einfügepunkt rastet genau auf der Schrankecke ein {pos}")
blk = A.koerper_bauen("sammelschiene", par, *pos)
check(blk.bbox3()[2] == 1700 and blk.anker == (0.0, 0.0, 1700.0), "Unterkante = Fangpunkt minus 300 (1700)")

# --- insertion point = origin of the manipulator, follows move / rotate / save ----------------------
from katiecad.model import szene3d as SZ
blk = M.sammelschienen_bauen(30, 10, 600, pole=3, abstand=60, x=100, y=50, z=1500, traeger_tiefe=40)
check(blk.anker == (100, 50, 1500), "Block hat den Einfügepunkt")
check(SZ.auswahl_zentrum3([blk]) == (100, 50, 1500), "Manipulator sitzt im Einfügepunkt, nicht in der Mitte")
c = blk.bbox3(); check(SZ.auswahl_zentrum3([blk])[2] == c[2] and SZ.auswahl_zentrum3([blk])[1] == c[4], "Manipulator: unten und ganz hinten, nicht in der Mitte der Box")
blk.verschieben(10, 20, -30)
check(blk.anker == (110, 70, 1470), "Einfügepunkt folgt dem Verschieben")
blk.drehen(0, 0, 90)
_l1 = [t for t in blk.teile if t.bez == "Sammelschiene L1"][0]
_ex = core.punkte_drehen(110, 70, 0, 0, 90)
check(abs(blk.anker[0] - _ex[0]) < 1e-9 and abs(blk.anker[1] - _ex[1]) < 1e-9 and blk.anker[2] == 1470, f"Einfügepunkt folgt dem Drehen {blk.anker}")
_b = blk.bbox3()
check(all(_b[i] - 1e-6 <= blk.anker[i] <= _b[i + 3] + 1e-6 for i in range(3)) and abs(_b[2] - blk.anker[2]) < 1e-6,
      "Einfügepunkt liegt an der Unterkante des Blocks, nicht in der Mitte")
d = blk.to_dict(); check(d["anker"] is not None, "Einfügepunkt wird gespeichert")
b2 = Gruppe3D(**{k: v for k, v in d.items() if k in ("teile", "name", "anker")})
check(b2.anker == blk.anker, "Einfügepunkt nach dem Laden")
check(SZ.auswahl_zentrum3([b2, blk]) != blk.anker, "Mehrfachauswahl: weiter Mitte")
check(A.Ansicht3D._ecken_von([b2])[0] == blk.anker, "Fangpunkt-Liste beginnt mit dem Einfügepunkt")
check(SC.schrank_bauen(600, 1800, 300).anker is None, "Schrank ohne Einfügepunkt unverändert")

# --- two-step placing: click (insertion point under the mouse), then the position as numbers ----------
rec = {}
class _LD:
    def __init__(self, parent, faktor, einheit, vorgabe=(0, 0, 0)): self.result = (20.0, 300.0)
_alt = A.LageDialog; A.LageDialog = _LD
f2 = types.SimpleNamespace(_platz={"art": "sammelschiene", "par": dict(par, ab=0), "z": 0, "lage": True},
    _platz_pos=lambda e, pl: ((0.0, 400.0, 2000.0), []), info_var=types.SimpleNamespace(set=lambda x: None),
    app=types.SimpleNamespace(root=types.SimpleNamespace(wait_window=lambda d: None), _einh_faktor=lambda: 1.0,
                              einheit=types.SimpleNamespace(get=lambda: "mm")),
    _erzeuge=lambda art, pr, pos: rec.update(art=art, par=pr, pos=pos), zeichne=lambda: None)
Ansicht3D._platz_klick(f2, None)
A.LageDialog = _alt
check(rec["pos"] == (0.0, 400.0, 2000.0) and rec["par"]["ab"] == -300 and rec["par"]["vorn"] == -20,
      "Zwei Schritte: Klickpunkt + Lage (nach hinten 20, Höhe 300 = nach OBEN)")
blk = A.koerper_bauen(rec["art"], rec["par"], *rec["pos"])
check(blk.anker == (0.0, 420.0, 2300.0) and blk.bbox3()[2] == 2300.0 and blk.bbox3()[4] == 420.0, f"Einfügepunkt = Klickpunkt + Lage {blk.anker}")
rec.clear(); A.LageDialog = type("X", (), {"__init__": lambda s, *a, **k: setattr(s, "result", None)})
f2._platz = {"art": "sammelschiene", "par": par, "z": 0, "lage": True}
Ansicht3D._platz_klick(f2, None); A.LageDialog = _alt
check(not rec, "Abbrechen im zweiten Schritt erzeugt nichts")

# --- fixing holes of the mounting plates: 4 corners x (hole 1: centre 17/17, dia 16 | hole 2: 87 from the side / 12 from top-bottom, dia 12.5) --------
pl = M.montageplatte_bauen(699, 699, 1000, 500, 0).teile[0]          # x 650.5 .. 1349.5, front face y = 497
check(len(pl.ausschnitte) == 8, "Platte: 8 Löcher (2 je Ecke)")
check(pl.bbox3() == (650.5, 497, 0, 1349.5, 500, 699), "Platte: Maße unverändert durch die Löcher")
def _lochmitten(k):
    r = []
    for a in k.ausschnitte:
        xs = [p[0] for p in a["profil"]]; ys = [p[1] for p in a["profil"]]
        e = a["ebene"]
        r.append((round(e[0] + (min(xs) + max(xs)) / 2, 3), round(e[2] + (min(ys) + max(ys)) / 2, 3),
                  round((max(xs) - min(xs)) / 2, 1)))
    return r
lm = _lochmitten(pl)
check(sum(1 for _x, _z, r in lm if abs(r - 8.0) < 0.2) == 4 and sum(1 for _x, _z, r in lm if abs(r - 6.25) < 0.2) == 4, "4 x Ø16 und 4 x Ø12,5")
check(all(x in (667.5, 1332.5) and z in (17, 682) for x, z, r in lm if abs(r - 8) < 0.2), "Loch 1: Mittelpunkt 17 mm von beiden Kanten")
check(all(x in (737.5, 1262.5) and z in (12, 687) for x, z, r in lm if abs(r - 6.25) < 0.2), "Loch 2: 87 mm von der Seite, 12 mm von oben/unten")
check(all(a["tiefe"] is None for a in pl.ausschnitte), "Löcher gehen durch die Platte")
check(all(min(x - 650.5, 1349.5 - x, z, 699 - z) >= r - 1e-9 for x, z, r in lm), "kein Loch ragt über die Plattenkante")
check(len(pl.netze()) == 1 + 8, "Löcher werden als Netze gezeichnet")
sch = SC.schrank_bauen(800, 2000, 400, 0, 0, 0, (699, 1896), 0, True, False, False, False)
mp = [t for t in sch.teile if t.bez == "Montageplatte"][0]
check(len(mp.ausschnitte) == 8, "Platte im Schrank hat die Löcher auch")
check(len(SC.platte_loecher(250, 275)) == 8 and len(SC.platte_loecher(60, 60)) == 4 and len(SC.platte_loecher(20, 20)) == 0, "kleine Platten: Löcher nur wo sie passen")
lb = Gruppe3D(**{k: v for k, v in M.montageplatte_bauen(500, 400).to_dict().items() if k in ("teile", "name", "anker")})
check(len(lb.teile[0].ausschnitte) == 8, "Löcher bleiben beim Speichern/Laden")
mp2 = M.montageplatte_bauen(500, 400, 0, 0, 0); mp2.drehen(0, 0, 90)
check(len(mp2.teile[0].ausschnitte) == 8 and len(mp2.teile[0].netze()) == 9, "Löcher drehen mit")

# --- face picking: the mounting plate inside an open cabinet can be picked (work plane on its face) ----------
from katiecad.model import szene3d as S3
cam = G3.Kamera(yaw=-30, pitch=15, ziel=(400, 200, 1000), skala=0.25)
def _pick(tuer, sl, sr, yaw=-30):
    sc = SC.schrank_bauen(800, 2000, 400, 0, 0, 0, (699, 1896), 0, tuer, sl, sr, False)
    pl_ = [t for t in sc.teile if t.bez == "Montageplatte"][0]
    zc = pl_.zentrum3()
    kam = G3.Kamera(yaw=yaw, pitch=15, ziel=(400, 200, 1000), skala=0.25)
    mx, my = kam.proj((zc[0], zc[1] - 5, zc[2]), 300, 300)[:2]
    r = S3.flaeche_pick([sc], kam, 300, 300, mx, my)
    return r, sc
r, sc = _pick(False, False, False)
check(r and r[0].bez == "Montageplatte" and abs(G3.ebene_basis(r[1])[2][1] + 1) < 1e-6, "offener Schrank: Montageplatte (Vorderseite) ist anwählbar")
r, sc = _pick(True, False, False)
check(r and r[0].bez == "Tür", "mit Tür: die Tür liegt davor")
r, sc = _pick(False, True, True)
check(r and r[0].bez == "Montageplatte", "ohne Tür mit Seitenwänden: Platte von vorn anwählbar")
check(len(S3._pick_netze(sc)) == len(sc.koerper()), "Pick-Netze je Körper")
nz0 = [t for t in sc.teile if t.bez == "Schaltschrank"][0].netz()
check(len(S3._netz_offen(nz0, [(0.0, -1.0, 0.0)]).flaechen) == len(nz0.flaechen) - 1, "offene Seite: genau eine Fläche des Korpus fällt weg")
check(S3._netz_offen(nz0, []) is nz0, "ohne offene Seiten bleibt das Netz unverändert")

# --- intersection snap in the work plane (line crossing the plate edge) ---------------------------------
sc = SC.schrank_bauen(800, 2000, 400, 0, 0, 0, (699, 1896), 0, False, False, False, False)
pl_ = [t for t in sc.teile if t.bez == "Montageplatte"][0]
eb = (0.0, 0.0, 0.0, 1, 0, 0, 0, 0, 1)
xs = [p_[0] for p_ in pl_.netz().punkte]; ys = [p_[1] for p_ in pl_.netz().punkte]; zs = [p_[2] for p_ in pl_.netz().punkte]
yv = min(ys); xr = max(xs); zq = min(zs) + 500
eb = (0.0, yv, 0.0, 1, 0, 0, 0, 0, 1)
from katiecad.model.core import Skizze3D
sk = Skizze3D("linie", eb, [xr - 300, zq, xr + 200, zq])
sn = S3.schnitt_kandidaten([sc, sk], eb)
check(any(abs(p_[0] - xr) < 1e-6 and abs(p_[2] - zq) < 1e-6 and abs(p_[1] - yv) < 1e-6 for p_, _a in sn), "Schnittpunkt Linie x Plattenkante rechts")
check(all(a_ == "schnitt" for _p, a_ in sn), "Art schnitt")

# --- Esc leaves a picked face (work plane) ------------------------------------------------------------------
import types
fk = types.SimpleNamespace(_modus=None, _skiz=None, _platz=None, app=types.SimpleNamespace(auswahl=[], aktuelle_polylinie=[], letzter_punkt=None),
                           zustand={"plane": {"ebene": eb, "pts": []}, "auto": True},
                           info_var=types.SimpleNamespace(set=lambda t: None), zeichne=lambda: None)
A.Ansicht3D.abbrechen(fk)
check(fk.zustand["plane"] is None and fk.zustand["auto"] is True, "Esc: gewählte Fläche wieder abgewählt")
fk.app.auswahl = [1]; fk.app.redraw = lambda: None; fk.zustand["plane"] = {"ebene": eb, "pts": []}
A.Ansicht3D.abbrechen(fk)
check(fk.app.auswahl == [] and fk.zustand["plane"] is not None, "Esc: erst Auswahl, dann Fläche")
print(f"test_montage: {ok} Pruefungen OK")
