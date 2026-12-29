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
        "d3.neu.montageplatte", "d3.neu.sammelschiene", "d3.platte.dicke", "d3.einf.fest"] + [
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
ev = Ev(); ev.x, ev.y = qx + 3, qy + 2; ev.px, ev.py = 2.0, 1.0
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
from katiecad.model.core import quader as _quader
nz0 = _quader(0, 0, 800, 400, 0, 2000).netz()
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
                           info_var=types.SimpleNamespace(set=lambda t: None), zeichne=lambda: None,
                           flaeche_var=types.SimpleNamespace(get=lambda: False))
A.Ansicht3D.abbrechen(fk)
check(fk.zustand["plane"] is None and fk.zustand["auto"] is True, "Esc: gewählte Fläche wieder abgewählt")
fk.zustand["plane"] = {"ebene": (0, 0, 1, 0), "pts": []}
fk.flaeche_var = types.SimpleNamespace(get=lambda: True)
A.Ansicht3D.abbrechen(fk)
check(fk.zustand["plane"] is not None, "Esc: Arbeitsebene bleibt bei eingeschaltetem Flaechen-Symbol")
fk.app.auswahl = [1]; fk.app.redraw = lambda: None; fk.zustand["plane"] = {"ebene": eb, "pts": []}
A.Ansicht3D.abbrechen(fk)
check(fk.app.auswahl == [] and fk.zustand["plane"] is not None, "Esc: erst Auswahl, dann Fläche")

# --- drag the object itself on the work plane -----------------------------------------------------------------
sc2 = SC.schrank_bauen(800, 2000, 400, 0, 0, 0, (699, 1896), 0, False, False, False, False)
z0_ = sc2.zentrum3()
S3.verschieben_vektor([sc2], 10.0, 20.0, 30.0)
z1_ = sc2.zentrum3()
check(all(abs((z1_[i] - z0_[i]) - w) < 1e-6 for i, w in enumerate((10, 20, 30))), "verschieben_vektor bewegt Block um den Vektor")
log = []
fk = types.SimpleNamespace(
    app=types.SimpleNamespace(auswahl=[sc2], elemente=[sc2], _snapshot=lambda: log.append("snap"), redraw=lambda: None,
                              _einh_faktor=lambda: 1.0, einheit=types.SimpleNamespace(get=lambda: "mm")),
    info_var=types.SimpleNamespace(set=lambda t: log.append(t)), zeichne=lambda: None,
    _fang_marke=lambda pts: None, _achse=None)
ziel = [(100.0, 50.0, 0.0)]
fk._fang_ebene = lambda e, eb, ausser=None: ((0, 0), "raster", ziel[0])
fk._drag = {"art": "objekt", "x": 0, "y": 0, "bewegt": False, "einzeln": None, "ebene": eb, "start": (0.0, 0.0, 0.0),
            "angewandt": (0.0, 0.0, 0.0)}
za = sc2.zentrum3()
fk._schiene_ziehen = lambda d, e: False
A.Ansicht3D.on_zug(fk, types.SimpleNamespace(x=2, y=1, state=0))
check(fk._drag["bewegt"] is False and sc2.zentrum3() == za, "unter 4 px Bewegung: nichts verschoben")
A.Ansicht3D.on_zug(fk, types.SimpleNamespace(x=60, y=40, state=0))
zb = sc2.zentrum3()
check(abs(zb[0] - za[0] - 100) < 1e-6 and abs(zb[1] - za[1] - 50) < 1e-6 and abs(zb[2] - za[2]) < 1e-6, "Ziehen: Block folgt dem Mauspunkt in der Ebene")
ziel[0] = (150.0, 50.0, 0.0)
A.Ansicht3D.on_zug(fk, types.SimpleNamespace(x=90, y=40, state=0))
zc = sc2.zentrum3()
check(abs(zc[0] - za[0] - 150) < 1e-6 and log.count("snap") == 1, "weiter ziehen: inkrementell, nur ein Undo-Schritt")
A.Ansicht3D.on_los(fk, types.SimpleNamespace(x=90, y=40, state=0))
check(fk._drag is None and "150.00" in log[-1], "Loslassen meldet die Verschiebung")
# click without dragging inside a multi-selection narrows it down
fk.app.auswahl = [sc2, "x"]
fk._drag = {"art": "objekt", "x": 0, "y": 0, "bewegt": False, "einzeln": sc2, "ebene": eb, "start": (0, 0, 0), "angewandt": (0, 0, 0)}
A.Ansicht3D.on_los(fk, types.SimpleNamespace(x=0, y=0, state=0))
check(fk.app.auswahl == [sc2], "Klick ohne Ziehen in Mehrfachauswahl: nur dieses Objekt")
import inspect
check("wert_var, width" not in inspect.getsource(A.Ansicht3D._baue_leiste), "Wertfeld aus der Leiste entfernt")

# --- cabinet frame: 45 mm profiles, panels directly behind it, plate fixed to the frame, rear wall optional -----
from katiecad.model.core import quader as _qd
from katiecad.model import geom3d as _G
def _bbs(g, name):
    return [t.bbox3() for t in g.teile if t.bez == name]
def _ueberlappt(a, b):
    return all(min(a[k + 3], b[k + 3]) - max(a[k], b[k]) > 1e-6 for k in range(3))
for rw in (True, False):
    fg = SC.schrank_bauen(600, 1600, 400, 0, 0, 0, (499, 1496), 0, True, True, True, False, rw)
    gest = _bbs(fg, "Gestell")
    check(len(gest) == 12, "Gestell: 4 Pfosten + 8 Querstreben")
    check(all(abs(min(b[3] - b[0], b[4] - b[1], b[5] - b[2]) - 45.0) < 1e-9 for b in gest), "Gestell: Profile 45 mm")
    check(len(_bbs(fg, "Rückwand")) == (1 if rw else 0), f"Rückwand optional ({rw})")
    alle = [t.bbox3() for t in fg.teile if t.bez in SC.HUELLE]
    check(abs(min(b[0] for b in alle)) < 1e-9 and abs(max(b[3] for b in alle) - 600) < 1e-9 and abs(max(b[4] for b in alle) - 400) < 1e-9
          and abs(max(b[5] for b in alle) - 1600) < 1e-9 and abs(min(b[2] for b in alle)) < 1e-9, "Außenmaße bleiben wie eingegeben")
    check(max(b[5] for b in gest) <= _bbs(fg, "Dach")[0][2] + 1e-9 and min(b[2] for b in gest) >= _bbs(fg, "Boden")[0][5] - 1e-9,
          "Dach und Boden liegen außen am Gestell, nicht auf einer Ebene")
    if rw:
        check(max(b[4] for b in gest) <= _bbs(fg, "Rückwand")[0][1] + 1e-9, "Rückwand liegt direkt hinter dem Gestell")
    else:
        check(abs(max(b[4] for b in gest) - 400) < 1e-9, "ohne Rückwand reicht das Gestell bis hinten")
    teile_ = [t for t in fg.teile if t.bez != "Türgriff" and t.bez != "Schloss"]
    bad = [(a.bez, b.bez) for i, a in enumerate(teile_) for b in teile_[i + 1:] if _ueberlappt(a.bbox3(), b.bbox3())]
    check(not bad, f"keine Teile überschneiden sich {bad[:3]}")
    mp = _bbs(fg, "Montageplatte")[0]
    hinten = [b for b in gest if b[4] >= max(c[4] for c in gest) - 1e-9]
    check(all(abs(mp[4] - min(b[1] for b in hinten)) < 1e-9 for b in hinten[:1]), "Montageplatte liegt an den hinteren Gestellteilen")
    check(abs((mp[0] + mp[3]) / 2 - 300) < 1e-9 and abs((mp[2] + mp[5]) / 2 - 800) < 1e-9, "Montageplatte mittig im Gestell")
check(all(SC.rahmen_profil(s[1], s[0], s[2], (s[3], s[4])) <= 45.0 for s in SC.SCHRAENKE)
      and all((s[1] - s[3]) / 2 >= SC.rahmen_profil(s[1], s[0], s[2], (s[3], s[4])) - 1e-9 for s in SC.SCHRAENKE), "Profil passt sich jedem Schranktyp an")
check(SC.rahmen_profil(600, 1600, 400, (499, 1496)) == 45.0 and SC.rahmen_profil(300, 300, 210, (250, 275)) < 45.0, "Rahmen 45 mm, kompakt kleiner")
for s_ in SC.SCHRAENKE:
    g_ = SC.schrank_bauen(s_[1], s_[0], s_[2], 0, 0, 0, (s_[3], s_[4]), 0)
    mpb = _bbs(g_, "Montageplatte")[0]
    check(mpb[1] > 0 and mpb[4] < s_[2], f"Platte liegt im Schrank {s_}")
# open cabinet: hidden-line view sees the plate through the open front / sides without special treatment
og = SC.schrank_bauen(600, 1800, 300, 0, 0, 0, (499, 1696), 0)
check(S3.koerper_netze_offen([og])[1] == {}, "neuer Schrank braucht keine Sonderbehandlung (Gestell ist offen)")
kv = _G.Kamera(yaw=0.0, pitch=0.0, skala=0.3)
vis = _G.sichtbare_linien_je([(t.bez + str(i), t.netze()) for i, t in enumerate(og.teile)], kv, 300, 300)
pn = [k for k in vis if k.startswith("Montageplatte")][0]
check(len(vis[pn][0]) > 0, "ohne Tür: Montageplatte von vorn sichtbar")
tg = SC.schrank_bauen(600, 1800, 300, 0, 0, 0, (499, 1696), 0, True)
vis = _G.sichtbare_linien_je([(t.bez + str(i), t.netze()) for i, t in enumerate(tg.teile)], kv, 300, 300)
pn = [k for k in vis if k.startswith("Montageplatte")][0]
check(len(vis[pn][0]) == 0, "mit Tür: Montageplatte verdeckt")
# snap points of a cabinet: its outer corners
ec = Ansicht3D._ecken_von([SC.schrank_bauen(800, 2000, 400, 10, 20, 0, (699, 1896), 0, True)])
check((10.0, 20.0, 0.0) in ec and (810.0, 420.0, 2000.0) in ec, "Fangpunkte des Schranks = Außenecken")
# stretch: the frame stays closed (rails follow the posts)
sg = SC.schrank_bauen(600, 1800, 300, 0, 0, 0, None, 0)
S3.strecken([sg], 0, +1, 100)
gx = _bbs(sg, "Gestell")
check(any(abs(b[3] - 655.0) < 1e-6 for b in gx if b[3] - b[0] > 100) and not [1 for a in gx for b in gx if _ueberlappt(a, b) and a is not b],
      "Strecken: Querstreben wandern mit den Pfosten")
# legacy cabinet (solid carcass, saved in old files): face pick still reaches the plate
from katiecad.model.core import Gruppe3D as _Grp
_lk = _qd(0, 0, 800, 400, 0, 2000); _lk.bez = "Schaltschrank"
_lp = _qd(50, 380, 750, 383, 50, 1896); _lp.bez = "Montageplatte"
_lg = _Grp([_lk, _lp], name="alt")
_kc = _G.Kamera(yaw=-30, pitch=15, ziel=(400, 200, 1000), skala=0.25)
_zc = _lp.zentrum3(); _mx, _my = _kc.proj((_zc[0], _zc[1] - 5, _zc[2]), 300, 300)[:2]
_rp = S3.flaeche_pick([_lg], _kc, 300, 300, _mx, _my)
check(_rp and _rp[0].bez == "Montageplatte", "alter Schrank (massiver Korpus): Platte anwählbar")
# multiple copy with base point
log = []
mk = types.SimpleNamespace(
    app=types.SimpleNamespace(auswahl=[], elemente=[], _snapshot=lambda: log.append("snap"), redraw=lambda: None,
                              _einh_faktor=lambda: 1.0, einheit=types.SimpleNamespace(get=lambda: "mm")),
    info_var=types.SimpleNamespace(set=lambda t: log.append(t)), zeichne=lambda: None, _skiz={"form": "verschieben", "pts": [(0, 0, 0)]},
    _verschiebe_kopie=True, _kopie_n=0, _kopie_letzte=[], _modus="verschieben")
q0 = _qd(0, 0, 10, 10, 0, 10); mk.app.auswahl = [q0]; mk.app.elemente = [q0]
mk._modus_ende = lambda: setattr(mk, "_modus", None)
A.Ansicht3D._punkt_verschieben_fertig(mk, (100.0, 0.0, 0.0))
A.Ansicht3D._punkt_verschieben_fertig(mk, (200.0, 0.0, 0.0))
check(len(mk.app.elemente) == 3 and mk._modus == "verschieben" and mk._skiz is not None, "Mehrfach-Kopie: bleibt aktiv, Basispunkt bleibt")
check(sorted(round(e.bbox3()[0]) for e in mk.app.elemente) == [0, 100, 200] and mk.app.auswahl == [q0], "Mehrfach-Kopie: Kopien bei +100 und +200, Original bleibt gewählt")
A.Ansicht3D.abbrechen(mk)
check(mk._modus is None and mk.app.auswahl == mk._kopie_letzte and len(mk.app.auswahl) == 1, "ESC beendet die Mehrfach-Kopie")
for lang in ("de", "en", "es", "fr"):
    for key in ("d3.schrank.rueckwand", "d3.msg.kopie_mehrfach"):
        check(I.TEXTE[lang].get(key), f"i18n {lang} {key}")
check("mehrfach" in I.TEXTE["de"]["d3.ctx.kopieren_bp"].lower(), "Menü: Kopieren mit Basispunkt (mehrfach)")

# --- snapping while the work plane is not the plane of the snapped object (duct on the plate) --------------------
from katiecad.model.core import Koerper3D as _K3
_pg = SC.schrank_bauen(600, 1600, 400, 0, 0, 0, (499, 1496), 0)
_mp = [t for t in _pg.teile if t.bez == "Montageplatte"][0].bbox3()
_pe = (_mp[0], _mp[1], _mp[2], 1, 0, 0, 0, 0, 1)                 # front face of the plate (normal -Y)
_duct = _K3("prisma", profil=[(10, 100), (400, 100), (400, 150), (10, 150)], z0=0.0, hoehe=40.0, ebene=_pe, bez="Kabelkanal")
_cam = _G.Kamera(yaw=0, pitch=0, ziel=(300, 200, 800), skala=0.5)
_fk = types.SimpleNamespace(kamera=_cam, app=types.SimpleNamespace(osnap=types.SimpleNamespace(get=lambda: True)),
                            _mitte=lambda: (600, 400), _sichtbare=lambda: [_pg, _duct], _raster_fang=lambda: 0)
_top = (_mp[0], _mp[1] - 40.0, _mp[2], 1, 0, 0, 0, 0, 1)         # plane = top face of the duct (40 mm in front)
for _tgt in ((_mp[0], _mp[1], _mp[2]), (_mp[3], _mp[1], _mp[5])):  # lower left / upper right corner of the PLATE
    _q = _cam.proj(_tgt, 600, 400)[:2]
    _ev = types.SimpleNamespace(x=_q[0] + 2, y=_q[1] + 2)
    _r = A.Ansicht3D._fang_ebene(_fk, _ev, _top)
    check(_r[1] != "raster" and abs(_r[2][0] - _tgt[0]) < 1e-6 and abs(_r[2][2] - _tgt[2]) < 1e-6 and abs(_r[2][1] - (_mp[1] - 40.0)) < 1e-6,
          f"Fang auf Plattenecke, obwohl die Arbeitsebene die Kanaloberseite ist {_r[1]}")
_q = _cam.proj((_mp[0] + 10, _mp[1], _mp[2] + 100), 600, 400)[:2]       # corner of the duct (in the plane of the plate)
_r = A.Ansicht3D._fang_ebene(_fk, types.SimpleNamespace(x=_q[0] + 2, y=_q[1] + 2), _pe)
check(_r[1] == "end" and abs(_r[2][0] - (_mp[0] + 10)) < 1e-6 and abs(_r[2][2] - (_mp[2] + 100)) < 1e-6, "Fang auf Kanalecke in der Plattenebene")
# --- Schrank nachträglich bearbeiten ---
import copy as _cp
from katiecad.model import schrank as _SC
_sg = _SC.schrank_bauen(600, 1600, 400, 100, 200, 0, (499, 1496), 0, True, True, False, True, True)
_par, _pos = _SC.params_ermitteln(_sg)
check(_par["breite"] == 600 and _par["hoehe"] == 1600 and _par["tiefe"] == 400 and _par["platte"] == 1
      and _par["pb"] == 499 and _par["ph"] == 1496 and _par["tuer"] == 1 and _par["seite_l"] == 1
      and _par["seite_r"] == 0 and _par["griff_links"] == 1 and _par["rueckwand"] == 1 and _pos == (100.0, 200.0, 0.0),
      f"Schrank-Parameter ermitteln {_par} {_pos}")
_sg.verschieben(50, 0, 0)                                        # moved cabinet: the position follows
check(_SC.params_ermitteln(_sg)[1] == (150.0, 200.0, 0.0), "Position nach Verschieben")
_n = _SC.schrank_aus_params(dict(_par, tuer=0, platte=0, griff_links=0, seite_l=0, breite=800), (5, 6, 7), alt=_sg)
_p2, _q2 = _SC.params_ermitteln(_n)
check(_p2["breite"] == 800 and _p2["tuer"] == 0 and _p2["platte"] == 0 and _p2["seite_l"] == 0 and _q2 == (5.0, 6.0, 7.0),
      "Schrank ändern: Tür/Platte/Seitenwand weg, breiter, neue Position")
_n = _SC.schrank_aus_params(dict(_par, rueckwand=0, tuer=0), (0, 0, 0))
check(not [t for t in _n.teile if t.bez in ("Rückwand", "Tür", "Türgriff")], "Rückwand und Tür abgewählt")
_n = _SC.schrank_aus_params(dict(_par, hoehe=1800), _pos, alt=_sg)
_pl = [t for t in _n.teile if t.bez == "Montageplatte"][0]
check(len(_pl.ausschnitte) == 8, "Montageplatte mit Bohrungen bleibt erhalten")
check(_SC.params_ermitteln(_alt_schrank_k) is None if "_alt_schrank_k" in globals() else True, "-")
check(_SC.params_ermitteln(_pl) is None, "Körper ist kein Schrank")
from katiecad.model import szene3d as _SZ
# --- Kabelkanäle, die aneinanderstoßen: Verdeckt-Berechnung bis ins Kantenende genau ---
_ka = _K3("prisma", profil=[(0, 100), (0, 1500), (50, 1500), (50, 100)], z0=0.0, hoehe=40.0, ebene=_pe, bez="Kabelkanal")
_kb = [_K3("prisma", profil=[(50, y), (650, y), (650, y + 50), (50, y + 50)], z0=0.0, hoehe=40.0, ebene=_pe, bez="Kabelkanal")
       for y in (300, 600, 900)]
_kc = _G.Kamera(yaw=-30, pitch=25, ziel=(_mp[0] + 300, _mp[1], _mp[2] + 600), skala=0.9)
_grp = [(i, _SZ.netze_von(t)) for i, t in enumerate([_ka] + _kb)]
def _laenge(r):
    import math as _m
    return sum(_m.hypot(b[0] - a[0], b[1] - a[1]) for i in r for pl in r[i][0] for a, b in zip(pl, pl[1:]))
_l1 = _laenge(_G.sichtbare_linien_je(_grp, _kc, 600, 450))
_l2 = _laenge(_G.sichtbare_linien_je(_grp, _kc, 600, 450, proben=120, min_px=1.0))
check(abs(_l1 - _l2) / _l2 < 0.01, f"Kanäle untereinander: sichtbare Linien stimmen mit feiner Abtastung überein {_l1:.0f} {_l2:.0f}")
# --- Hutschiene zwischen zwei Kanälen + Fangpunkte von Körpern mit gerundetem Profil ---
from katiecad.model import hutschiene as _HU
_ke = (830.5, 415.0, 52.0, 1, 0, 0, 0, 0, 1)
_mkk = lambda z: _K3("prisma", profil=[(0, z), (500, z), (500, z + 50), (0, z + 50)], z0=0.0, hoehe=40.0, ebene=_ke,
                     kanal={"art": "gerade", "breite": 50}, bez="Kabelkanal")
_k1, _k2 = _mkk(0), _mkk(300)
_r = _HU.hutschiene_parameter(_k1, _k2)
check(isinstance(_r, dict) and abs(_r["laenge"] - 500) < 1e-6, "Hutschiene: Länge = Länge der Kanäle")
_hs = _K3("prisma", _HU.PROFIL, 0.0, _r["laenge"], bez=_HU.BEZ, glatt=_HU.GLATT, ebene=_r["ebene"])
_b = _hs.bbox3()
check(abs(_b[0] - 830.5) < 1e-6 and abs(_b[3] - 1330.5) < 1e-6, "Hutschiene: Länge/Lage in X")
check(abs((_b[2] + _b[5]) / 2 - 227.0) < 1e-6 and abs(_b[5] - _b[2] - 35) < 1e-6, "Hutschiene: mittig zwischen den Kanälen, 35 mm breit")
check(abs(_b[4] - 415.0) < 1e-6 and abs(_b[4] - _b[1] - 7.5) < 1e-6, "Hutschiene: liegt auf der Montageplatte, 7,5 mm hoch")
_fk = _SZ.fang_kandidaten([_hs])
check(any(abs(p[0] - 1080.5) < 1e-6 and abs(p[1] - 415) < 1e-6 and abs(p[2] - 227) < 1e-6 for p, a in _fk),
      "Hutschiene: unterer Mittelpunkt fangbar")
check(any(a == "end" and abs(p[0] - 830.5) < 1e-6 for p, a in _fk) and any(a == "mitte" for p, a in _fk),
      "Hutschiene: Endpunkte und Mitten fangbar")
check(_HU.hutschiene_parameter(_k1, _k1) == "kein_kanal", "Hutschiene: gleicher Kanal zweimal -> Fehler")
_kq = _K3("prisma", profil=[(0, 0), (50, 0), (50, 500), (0, 500)], z0=0.0, hoehe=40.0, ebene=_ke,
          kanal={"art": "gerade", "breite": 50}, bez="Kabelkanal")
check(_HU.hutschiene_parameter(_k1, _mkk(60)) == "beruehren", "Hutschiene: Kanäle zu dicht -> Fehler")
check(_HU.hutschiene_parameter(_k1, _kq) == "nicht_parallel", "Hutschiene: nicht parallele Kanäle -> Fehler")
_zy = _K3("prisma", profil=[(30 * __import__("math").cos(i / 20 * 6.2831853), 30 * __import__("math").sin(i / 20 * 6.2831853)) for i in range(40)],
          z0=0.0, hoehe=100.0, rund=True)
_cz = [p for p, a in _SZ.fang_kandidaten([_zy]) if a == "zentrum"]
check(len(_cz) == 2, "Zylinder: weiter nur die beiden Deckel-Mitten")
# --- beschädigte / manipulierte Dateien: 3D-Elemente mit NaN / Unendlich / absurden Maßen werden beim Laden übersprungen ---
import io as _io, contextlib as _cl, copy as _cp
from katiecad.ui import app as _APP
class _Dummy:
    pass
_dm = _Dummy()
_dm._dict_zu_element = lambda d: _APP.CadApp._dict_zu_element(_dm, d)
_gut = _hs.to_dict()
def _lade(d):
    with _cl.redirect_stdout(_io.StringIO()):
        return _APP.CadApp._dict_zu_element(_dm, d)
check(_lade(_cp.deepcopy(_gut)) is not None, "3D-Element gültig wird geladen")
for _k, _v in (("hoehe", float("nan")), ("hoehe", 1e18), ("z0", float("inf"))):
    _bad = _cp.deepcopy(_gut); _bad[_k] = _v
    check(_lade(_bad) is None, f"3D-Element mit {_k}={_v} wird beim Laden übersprungen")
_bad = _cp.deepcopy(_gut); _bad["ebene"][5] = float("inf")
check(_lade(_bad) is None, "3D-Element mit unendlicher Ebene wird übersprungen")
check(_lade({"typ": [], "x": 1}) is None and _lade({"typ": {}}) is None, "unbrauchbarer Typ -> übersprungen, kein Absturz")
_ad = {"typ": "attdef", "tag": "X", "x": {"a": 1}, "y": 0.0}
check(_lade(_ad) is None, "beschädigte Attributdefinition wird übersprungen")
# --- Sammelschiene nachträglich bearbeiten: Parameter aus der Gruppe ermitteln und identisch neu bauen ---
for _kw in ({}, {"senkrecht": True}, {"flach": False, "anzahl": 2}, {"traeger": False, "pole": 1},
            {"pole": 5, "abstand": 100.0, "traeger_tiefe": 25.5}):
    _a = dict(breite=30.0, dicke=10.0, laenge=1000.0, x=503.171, y=3513.15, z=7.0)
    _a.update(_kw)
    _g = M.sammelschienen_bauen(**_a)
    _r = M.sammelschiene_params(_g)
    _g2 = M.sammelschiene_aus_params(*_r) if _r else None
    check(_g2 is not None and _g2.name == _g.name and len(_g2.teile) == len(_g.teile)
          and [t.bbox3() for t in _g2.teile] == [t.bbox3() for t in _g.teile],
          f"Sammelschiene {_kw}: Parameter ermitteln + neu bauen ergibt dieselbe Geometrie")
_r = M.sammelschiene_params(M.sammelschienen_bauen(30.0, 10.0, 1000.0))
check(_r[0]["pole"] == 3 and _r[0]["abstand"] == 60.0 and _r[0]["laenge"] == 1000.0, "Sammelschiene: Werte werden richtig gelesen")
_gx = M.sammelschienen_bauen(30.0, 10.0, 1000.0); _gx.name = "Meine Schienen"
check(M.sammelschiene_params(_gx) is None, "Sammelschiene mit geändertem Namen: nicht bearbeitbar (None)")
check(M.sammelschiene_params(M.montageplatte_bauen(500.0, 800.0)) is None, "Montageplatte ist keine Sammelschiene")
# --- Schrank bearbeiten: Montageplatte bleibt an ihrem Platz (links / hinten / Innenboden) ---
from katiecad.model import schrank as _SC
_sg = _SC.schrank_bauen(600, 1800, 300, 100, 200, 0, (499, 1696), 0, True)
_sp = lambda g: [x for x in g.teile if x.bez == "Montageplatte"][0].bbox3()
_par, _pos = _SC.params_ermitteln(_sg)
_p = dict(_par); _p["breite"] = 800
check(_sp(_SC.schrank_aus_params(_p, _pos, alt=_sg)) == _sp(_sg), "Schrank breiter: Montageplatte bleibt an ihrem Platz")
_p = dict(_par); _p["sockel"] = 100
_g3 = _SC.schrank_aus_params(_p, (_pos[0], _pos[1], _pos[2] - 100), alt=_sg)
check(_sp(_g3) == _sp(_sg), "Sockel nachträglich: Montageplatte bleibt, Sockel kommt nach unten")
check(min(x.bbox3()[2] for x in _g3.teile) == -100 and [x for x in _g3.teile if x.bez == "Boden"][0].bbox3()[2] == _sg.teile[[t.bez for t in _sg.teile].index("Boden")].bbox3()[2],
      "Sockel nachträglich: Boden bleibt, Unterkante 100 tiefer")
_p = dict(_par); _p["tiefe"] = 400
_g4 = _SC.schrank_aus_params(_p, (_pos[0], _pos[1] - 100, _pos[2]), alt=_sg)
check(_sp(_g4) == _sp(_sg) and max(x.bbox3()[4] for x in _g4.teile) == max(x.bbox3()[4] for x in _sg.teile),
      "Schrank tiefer (Vorderseite nach vorn): Platte und Rückseite bleiben")
# --- edit a stand-alone mounting plate ---------------------------------------------------------
from katiecad.model import geom3d as _G
from katiecad.model.schrank import platte_loecher as _pl_l
from katiecad.model.core import kreis_profil as _kp
def _nah(a, b): return all(abs(x - y) < 1e-6 for x, y in zip(a, b))
def _aend(g, **kw):
    par, pos = M.platte_params(g)
    pos = [kw.pop(s, v) for s, v in zip("xyz", pos)]
    par.update(kw)
    return M.platte_aendern(g, par, pos)
g = M.montageplatte_bauen(500, 800, 1000, 20, 30)
g.layer = "MP"
par, pos = M.platte_params(g)
check(_nah((par["breite"], par["hoehe"], par["dicke"]), (500, 800, 3)) and _nah(pos, (1000, 20, 30)), "Platte: Werte auslesen")
n, weg = _aend(g, breite=700.0, hoehe=900.0, dicke=5.0)
check(_nah(n.bbox3(), (750, 15, 30, 1450, 20, 930)) and weg == 0, f"Platte größer: links, unten, hinten fest {n.bbox3()}")
check(n.name == "Montageplatte 700x900" and n.layer == "MP" and _nah(n.anker, (1100, 20, 30)), "Name, Layer, Einfügepunkt")
check(_nah(g.bbox3(), (750, 17, 30, 1250, 20, 830)), "Original unverändert (Rückgängig)")
soll = M.montageplatte_bauen(700, 900, 1100, 20, 30, 5)
def _mitten(k):
    return sorted(tuple(round(sum(c) / len(a["profil"]), 4) for c in zip(*[_G.ebene_punkt(a["ebene"], *p) for p in a["profil"]]))
                  for a in k.ausschnitte)
check(_mitten(n.teile[0]) == _mitten(soll.teile[0]) and len(n.teile[0].ausschnitte) == len(_pl_l(700, 900)), "Befestigungslöcher in den neuen Ecken")
n2, _w = _aend(g, breite=700.0, x=1000.0 + 50)
check(_nah(n2.bbox3(), (700, 17, 30, 1400, 20, 830)), "geänderte X-Position gilt für die Mitte")
n2, _w = _aend(g, z=130.0)
check(_nah(n2.bbox3(), (750, 17, 130, 1250, 20, 930)) and _mitten(n2.teile[0])[0][2] - _mitten(g.teile[0])[0][2] == 100, "nur verschieben: Löcher wandern mit")
# own bores: stay in place, dropped only outside
k = g.teile[0]
_e = (750.0, 17.0, 30.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
k.ausschnitt_hinzufuegen(_e, _kp(200, 300, 11, 24), None, True)
k.ausschnitt_hinzufuegen(_e, _kp(450, 300, 11, 24), None, True)
n, weg = _aend(g, breite=300.0, dicke=5.0)
eig = [m for m in _mitten(n.teile[0]) if m[0] == 950.0]
check(weg == 1 and eig == [(950.0, 15.0, 330.0)], f"eigene Bohrung bleibt, die außerhalb entfällt {weg} {eig}")
check(M.platte_params(n) is not None and len(n.netze()) == 2 + len(_pl_l(300, 800)), "wieder bearbeitbar")
# turned, moved, saved, dissolved
for dreh in (lambda q: q.drehen(0, 0, 90), lambda q: q.drehen3((0, 0, 0), (1, 0, 0), 90), lambda q: q.drehen3((5, 0, 0), (0, 0, 1), 30),
             lambda q: q.spiegeln(0, 0, 0, 1)):
    g = M.montageplatte_bauen(500, 800, 1000, 20, 30)
    dreh(g)
    d_ = g.to_dict(); d_.pop("typ")
    g = Gruppe3D(**d_)
    r0 = M._platte_rahmen(g.teile[0])
    n, weg = _aend(g, breite=600.0, hoehe=700.0)
    r1 = M._platte_rahmen(n.teile[0])
    check(all(_nah(a, b) for a, b in zip(r0[:4], r1[:4])) and _nah(r1[4:], (600, 700, 3)) and weg == 0, "gedrehte Platte: Lage bleibt")
    check(all(-1e-6 < _G.v_dot(_G.v_sub(m, r1[0]), r1[1]) < 600 and abs(_G.v_dot(_G.v_sub(m, r1[0]), r1[3]) - 3) < 1e-3
              for m in _mitten(n.teile[0])) and len(n.teile[0].ausschnitte) == len(_pl_l(600, 700)), "gedrehte Platte: Löcher auf der Vorderseite")
    check(_nah(M.platte_params(n)[1], n.anker), "Einfügepunkt passt")
g = M.montageplatte_bauen(500, 800)
check(M.platte_params(_aend(g.teile[0], breite=400.0)[0])[0]["breite"] == 400, "aufgelöster Block: Körper bearbeitbar")
check(M.platte_params(M.sammelschienen_bauen(30, 10, 600)) is None and M.platte_params(core.quader(0, 0, 9, 9, 0, 9)) is None, "andere Körper: keine Platte")
for _l in ("de", "en", "es", "fr"):
    check(all(s in I.TEXTE[_l] for s in ("d3.platte.bearbeiten", "d3.msg.platte_geaendert", "d3.msg.platte_bohrungen_weg")), "i18n " + _l)
# --- ORTHO for cable ducts in the 3D view -------------------------------------------------------
from types import SimpleNamespace as _NS
def _ortho(form, p, an=True):
    s = _NS(_skiz={"form": form, "pts": [(0.0, 0.0), (10.0, 20.0)]}, app=_NS(ortho=_NS(get=lambda: an)))
    return Ansicht3D._ortho_punkt(s, p)
check(_ortho("kanal", (110.0, 45.0)) == (110.0, 20.0) and _ortho("kanal", (15.0, 90.0)) == (10.0, 90.0), "Kanal: Ortho in 3D")
check(_ortho("kanal", (110.0, 45.0), False) == (110.0, 45.0) and _ortho("kreis", (110.0, 45.0)) == (110.0, 45.0), "Ortho aus / andere Formen")
# --- cable duct (cabinet) in the 3D view: no overlap, like in 2D --------------------------------
def _k3(wz, pts, zu=False, da=()):
    s = _NS(_skiz=None, zustand={}, app=_NS(aktives_werkzeug=_NS(get=lambda: wz)), _kanal_masse=lambda: (60.0, 40.0),
            _sichtbare=lambda: list(da), _ebene=lambda: _ek)
    s._kanal_gerade = lambda e, a=(): Ansicht3D._kanal_gerade(s, e, a)
    return [tuple(tuple(round(c, 6) + 0.0 for c in p) for p in st) for st in Ansicht3D._kanal_kette(s, pts, zu)]
def _flaeche_summe(kette):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) * 60 for a, b in kette)
import math
_ek = (0.0, -3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)              # front face of a plate
_eck = [(0, 0), (400, 0), (400, 1000), (0, 1000)]
_rahmen_fl = 460 * 1060 - 340 * 940
check(abs(_flaeche_summe(_k3("kanal_sk", _eck, True)) - _rahmen_fl) < 1e-6, "Schaltschrank-Kanal in 3D: Rahmen ohne Überlappung")
check(abs(_flaeche_summe(_k3("kanal", _eck, True)) - _rahmen_fl - 4 * 3600) < 1e-6, "Kabelkanal (Bau) in 3D: Ecken wie bisher")
_kr = _k3("kanal_sk", _eck, True)
check(_kr[0] == ((-30.0, 0.0), (430.0, 0.0)) and _kr[1] == ((400.0, 30.0), (400.0, 970.0)), "3D: waagerechte Kanäle laufen durch")
_ek = (0.0, -3.0, 0.0, 0.0, 0.0, 1.0, -1.0, 0.0, 0.0)             # same face, local x axis upright
_kr = _k3("kanal_sk", [(0, 0), (1000, 0), (1000, 400), (0, 400)], True)
check(_kr[0] == ((30.0, 0.0), (970.0, 0.0)) and _kr[1] == ((1000.0, -30.0), (1000.0, 430.0)), "3D: waagerecht zählt im Raum, nicht in der Fläche")
_ek = (0.0, -3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
_da = core.Koerper3D("prisma", profil=core.kanal_rechteck((0, 0), (0, 1000), 60), hoehe=40, ebene=_ek, kanal={"art": "gerade", "breite": 60})
check(_k3("kanal_sk", [(0, 500), (300, 500)], da=[_da]) == [((30.0, 500.0), (300.0, 500.0))], "3D: Abzweig endet an der Kante des vorhandenen Kanals")
_ed = (0.0, -50.0, 0.0) + _ek[3:]
_da2 = core.Koerper3D("prisma", profil=_da.profil, hoehe=40, ebene=_ed, kanal=dict(_da.kanal))
check(_k3("kanal_sk", [(0, 500), (300, 500)], da=[_da2]) == [((0.0, 500.0), (300.0, 500.0))], "3D: Kanal in anderer Ebene zählt nicht")
print(f"test_montage: {ok} Pruefungen OK")
