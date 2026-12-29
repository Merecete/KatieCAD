"""Blocks with 3D content: inserted from the block browser as real 3D blocks (Gruppe3D) that keep the
colours of their parts, placed on faces and top-hat rails; mixed blocks are visible in 3D."""
import copy, json, math, os, sys, tempfile
from unittest.mock import MagicMock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.ui.app as A
import katiecad.model.core as C
from katiecad.model import blocks as B, geom3d as G, szene3d as S, hutschiene as H
from katiecad.model.core import (BlockDefinition, BlockReferenz, Gruppe3D, Koerper3D, Kreis, Linie,
                                 Layer)
from katiecad.model.core import quader as _quader

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

def nah(a, b, tol=1e-6):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))

def quader(x, y, z, l, b, h):
    return _quader(x, y, x + l, y + b, z, h)

def klemme(b=5.0):
    """Block of two colours: housing b x 60 x 40, on top a small red push button."""
    g1 = Gruppe3D([quader(0, -30, 0, b, 60, 40)], "Gehäuse", farbe="#888888", eig_farbe=True)
    g2 = Gruppe3D([quader(1, 0, 40, b - 2, 5, 2)], "Drücker", farbe="#ff0000", eig_farbe=True)
    return BlockDefinition("Klemme", (0, 0), [g1, g2])

# ---- turning onto a face ---------------------------------------------------------------
for u, v in (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, 1)), ((0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1)),
             ((-1, 0, 0), (0, -1, 0)), ((0, 0, -1), (1, 0, 0)), ((1, 0, 0), (0, -1, 0)), ((0.6, 0.8, 0), (0, 0, 1))):
    ax, w = G.drehung_aus_basis(u, v)
    check(nah(G.v_rotieren((1, 0, 0), ax, w), u) and nah(G.v_rotieren((0, 1, 0), ax, w), v), f"Drehung {u} {v}")

# ---- definition -> 3D block ------------------------------------------------------------
d = klemme()
check(S.ist_3d_block(d), "nur Körper: 3D-Block")
check(not S.ist_3d_block(BlockDefinition("x", (0, 0), [Linie(0, 0, 1, 0)])), "2D-Block")
check(not S.ist_3d_block(BlockDefinition("x", (0, 0), [])), "leerer Block")
check(not S.ist_3d_block(BlockDefinition("x", (0, 0), d.elemente + [Kreis(0, 0, 1)])), "gemischter Block")
g = S.block_gruppe(d, "L1")
check(isinstance(g, Gruppe3D) and g.name == "Klemme" and g.anker == (0, 0, 0) and g.layer == "L1", "Gruppe")
check(g.teile[0] is not d.elemente[0], "Definition bleibt unberührt")
check([t.farbe for t, _n in S.farb_netze(g)] == ["#888888", "#ff0000"], "Teilfarben")
check([t.farbe for t, _n in S.koerper_netze_offen([g])[0]] == ["#888888", "#ff0000"], "Teilfarben in 3D")
kam = G.Kamera()
for verdeckt in (False, True):
    lin, _t = S.szene_segmente([g], kam, 0, 0, None, verdeckt=verdeckt)
    check({e.farbe for e, _s in lin} == {"#888888", "#ff0000"}, f"Teilfarben im Ansichtsfenster {verdeckt}")
g.eig_farbe, g.farbe = True, "#00ff00"
check({t.farbe for t, _n in S.farb_netze(g)} == {"#00ff00"}, "eigene Farbe des Blocks geht vor")
g.eig_farbe = False
g2 = Gruppe3D(**{k: v for k, v in json.loads(json.dumps(g.to_dict())).items() if k != "typ"})
check(g2.teilfarben and nah(g2.bbox3(), g.bbox3()) and g2.name == "Klemme", "Speichern / Laden")
alt = Gruppe3D([quader(0, 0, 0, 1, 1, 1)])
check("teilfarben" not in alt.to_dict(), "gewöhnliche Gruppen werden gespeichert wie bisher")
bunt = Gruppe3D(d.elemente, farbe="#123456")
check({t.farbe for t, _n in S.koerper_netze_offen([bunt])[0]} == {"#123456"}, "gewöhnliche Gruppe: eine Farbe")
schrank = Gruppe3D([quader(0, 0, 0, 10, 10, 10)], "alt", farbe="#aabbcc", eig_farbe=True)
g3 = S.block_gruppe(BlockDefinition("Schrank", (0, 0), [schrank]))
check(len(g3.teile) == 1 and isinstance(g3.teile[0], Koerper3D) and g3.farbe == "#aabbcc", "eine Gruppe bleibt sie selbst")

# ---- block reference with 3D content ---------------------------------------------------
r = BlockReferenz(100, 50, "K", d.elemente + [Linie(0, 0, 10, 0)], winkel=90, skalierung=2.0)
w = r.welt3d()
check(len(w) == 2 and all(k.xref_von is r for k in w), "3D-Inhalt der Referenz")
check(nah(w[0].bbox3(), (40, 50, 0, 160, 60, 80)), f"Lage, Drehung, Maßstab {w[0].bbox3()}")
check(r.welt3d() is w, "zwischengespeichert")
l = r.aufgeloest()[2]
check(nah((l.x2, l.y2), (100, 70)), "2D-Teil dreht gleich herum")
r.verschieben(10, 0)
check(nah(r.welt3d()[0].bbox3()[:3], (50, 50, 0)), "folgt der Referenz")
s = r.sprengen()
check(nah(s[0].bbox3()[:3], (50, 50, 0)) and not hasattr(s[0], "xref_von"), "aufgelöst an der richtigen Stelle")
check("_c3" not in r.to_dict() and json.dumps(r.to_dict()), "Speichern ohne Laufzeitdaten")
check(BlockReferenz(0, 0, "x", [Linie(0, 0, 1, 0)]).welt3d() == [], "2D-Block ohne 3D-Inhalt")
check(len(S.flache_zuege(r)) == 1, "nur die Linie liegt flach auf dem Boden")
k = copy.deepcopy(r)
check(k.welt3d()[0].xref_von is k, "Kopie verweist auf sich selbst")

# ---- putting down: face, rail, neighbours ----------------------------------------------
def kamera(yaw, pitch):
    return G.Kamera(yaw=yaw, pitch=pitch, ziel=(0, 0, 0), abstand=5000.0, skala=2.0)

platte = quader(-300, 0, -300, 600, 3, 600)                       # upright plate, front face y = 0
vorn = kamera(0, 0)
if vorn.basis()[2][1] < 0:                                        # look along +Y
    vorn = kamera(180, 0)
sx, sy = vorn.proj((52, 0, 101), 0, 0)[:2]
p, u, v, schiene, _m = S.block_ablage([platte], vorn, 0, 0, sx, sy, (0, 5), 5.0)
check(nah(p, (50, 0, 100)) and not schiene, f"Punkt auf der Platte im Raster {p}")
check(nah(u, (1, 0, 0)) and nah(v, (0, 0, 1)), "aufrecht auf der Platte")
check(S.block_ablage([], vorn, 0, 0, sx, sy) is None, "nichts getroffen")
oben = kamera(0, 90)
tisch = quader(-100, -100, 0, 200, 200, 50)
sx, sy = oben.proj((21, 32, 50), 0, 0)[:2]
p, u, v, _s, _m = S.block_ablage([tisch], oben, 0, 0, sx, sy, (0, 5), 5.0)
check(nah(p, (20, 30, 50)) and nah(u, (1, 0, 0)) and nah(v, (0, 1, 0)), f"liegende Fläche {p}")

def hutschiene(d_, laenge=200.0):
    """Rail on the plate in direction d_, starting at the origin."""
    n = (0.0, -1.0, 0.0)
    q = G.v_cross(n, d_)
    org = G.v_mul(q, -H.BREITE / 2)
    return Koerper3D("prisma", H.PROFIL, 0.0, laenge, bez=H.BEZ, glatt=H.GLATT, ebene=org + q + n)

for richtung in ((1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)):
    h = hutschiene(richtung)
    x = 100 * richtung[0]
    sx, sy = vorn.proj((x + 0.4, -7.5, 9), 0, 0)[:2]
    p, u, v, schiene, _m = S.block_ablage([platte, h], vorn, 0, 0, sx, sy, (0, 5), None, 12.0)
    check(schiene and nah(p, (x + 0.4, 0, 0), 1e-3), f"auf der Mittellinie der Schiene {p}")
    check(nah(u, (1, 0, 0)) and nah(v, (0, 0, 1)), "aufrecht, egal wie die Schiene gezeichnet ist")
h = hutschiene((0.0, 0.0, 1.0))
sx, sy = vorn.proj((9, -7.5, 100), 0, 0)[:2]
_p, u, v, schiene, _m = S.block_ablage([h], vorn, 0, 0, sx, sy, (0, 5))
check(schiene and nah(u, (0, 0, -1)), "senkrechte Schiene: von oben nach unten")

h = hutschiene((1.0, 0.0, 0.0))
def setzen(x, elemente):
    sx, sy = vorn.proj((x, -7.5, 9), 0, 0)[:2]
    p, u, v, _s, m = S.block_ablage(elemente, vorn, 0, 0, sx, sy, (0, 5), 5.0, 12.0)
    n = S.block_gruppe(d)
    n.drehen3((0, 0, 0), *G.drehung_aus_basis(u, v))
    n.verschieben(*p)
    return n, m
a, m = setzen(2, [h])
check(nah(a.bbox3(), (0, -42, -30, 5, 0, 30)) and m is not None, f"am Schienenanfang eingerastet {a.bbox3()}")
b, m = setzen(6.5, [h, a])
check(nah(b.bbox3()[:1] + b.bbox3()[3:4], (5, 10)) and nah(m, (5, 0, 0)), f"schließt an die Klemme an {b.bbox3()}")
c, _m = setzen(3, [h, a, b])                                       # mouse over a block on the rail
check(nah(c.anker, (10, 0, 0)), f"über einer Klemme: nächster freier Platz {c.anker}")
c, _m = setzen(103, [h, a, b])
check(nah(c.anker, (105, 0, 0)), f"frei auf der Schiene: Raster {c.anker}")

# ---- a rail nearby attracts blocks ------------------------------------------------------
hoch = S.schienen_hoehe(S.block_gruppe(d))
check(hoch == (-30, 30), f"Klemme passt auf die Schiene {hoch}")
def ablegen(x, z, elemente, breite=(0, 5), fang=12.0, hoehe=hoch, kam=None, h_=H.HOEHE):
    kam = kam or vorn
    sx, sy = kam.proj((x, 0, z), 0, 0)[:2]
    return S.block_ablage(elemente, kam, 0, 0, sx, sy, breite, 5.0, fang, hoehe, h_)
for z in (0, 25, 28, -25):
    r = ablegen(100, z, [platte, h])
    check(r[3] and nah(r[0], (100, 0, 0)), f"{z} mm neben der Mitte: rastet ein {r[0]}")
check(not ablegen(100, 60, [platte, h])[3], "weit weg: steht auf der Platte")
check(not ablegen(100, 25, [platte, h], fang=0.0)[3], "ohne Objektfang: nur genau auf der Schiene")
check(ablegen(100, 25, [h])[3], "auch ohne Platte dahinter")
check(ablegen(100, 25, [platte, h, quader(-300, -60, 20, 600, 60, 40)])[3], "Kabelkanal neben der Schiene stört nicht")
tuer = quader(-300, -202, -300, 600, 2, 600)
check(not ablegen(100, 25, [platte, h, tuer])[3], "durch eine geschlossene Tür hindurch nicht")
r = ablegen(198, 25, [platte, h], fang=1e-6)
check(nah(r[0], (195, 0, 0)), f"ragt nicht über das Schienenende {r[0]}")
r = ablegen(3, 25, [platte, h, a, b])
check(nah(r[0], (10, 0, 0)), f"neben den vorhandenen Klemmen {r[0]}")
eng = S.block_gruppe(d); eng.drehen3((0, 0, 0), *G.drehung_aus_basis((1, 0, 0), (0, 0, 1))); eng.verschieben(103, 0, 0)
r = ablegen(100, 25, [platte, h, eng], fang=1e-6)
check(nah(r[0], (98, 0, 0)), f"kein Platz: schließt an statt zu überlappen {r[0]}")
h2 = hutschiene((1.0, 0.0, 0.0)); h2.verschieben(0, 0, 50)
check(nah(ablegen(100, 28, [platte, h, h2])[0], (100, 0, 50)), "die nähere von zwei Schienen")
hinten = kamera(180, 0) if vorn.yaw == 0 else kamera(0, 0)
check(not (ablegen(100, 25, [h], kam=hinten) or (0, 0, 0, False))[3], "von hinten nicht")
taster = Gruppe3D([quader(-15, -15, -45, 30, 30, 55)], anker=(0, 0, 0))
check(S.schienen_hoehe(taster) is None, "Taster für die Tür gehört nicht auf die Schiene")
check(S.schienen_hoehe(Gruppe3D([H and hutschiene((1.0, 0.0, 0.0))], anker=(0, 0, 0))) is None, "eine Schiene auch nicht")

# ---- moving blocks that are already in the drawing ------------------------------------
achsen = (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, 1)), ((0, 0, -1), (1, 0, 0)), ((-1, 0, 0), (0, 0, 1)))
for uv in achsen:
    x = S.block_gruppe(d)
    x.drehen3((0, 0, 0), *G.drehung_aus_basis(*uv)); x.verschieben(7, 8, 9)
    lage = S.gruppen_achsen(x, d)
    check(lage and nah(lage[0], uv[0]) and nah(lage[1], uv[1]), f"Lage erkannt {uv} {lage}")
    satz = S.schienen_satz([x], {"Klemme": d}.get)
    for ziel in achsen:
        y = copy.deepcopy(x)
        S.lage_setzen(y, satz, ziel, (50, 0, 0))
        l2 = S.gruppen_achsen(y, d)
        check(nah(y.anker, (50, 0, 0)) and nah(l2[0] + l2[1], ziel[0] + ziel[1]), f"umgesetzt {uv} -> {ziel} {l2}")
x.skalieren(0, 0, 2)
check(S.gruppen_achsen(x, d) is None and S.schienen_satz([x], {"Klemme": d}.get) is None, "veränderter Block: keine Automatik")
check(S.schienen_satz([a], {}.get) is None and S.schienen_satz([h], {}.get) is None, "ohne Blockdefinition nicht")
reihe = S.schienen_satz([a, b], {"Klemme": d}.get)
check(nah(reihe["breite"], (0, 10)) and nah(reihe["anker"], (0, 0, 0)), f"Reihe aus zwei Klemmen {reihe}")

# ---- tall devices (NH fuse strips) stand flush side by side ----------------------------
def leiste(name, b_, t_):
    return BlockDefinition(name, (0.0, 0.0), [quader(0, -450, 0, b_, 738, 60), quader(0, -280, 60, b_, 568, t_ - 60)])
nd = {x.name: x for x in (leiste("NH00", 49, 127), leiste("NH1", 99, 189), d)}
check(S.reihen_geraet(S.block_gruppe(nd["NH1"])) and not S.reihen_geraet(S.block_gruppe(d)), "NH-Leiste ja, Klemme nein")
check(not S.reihen_geraet(Gruppe3D([quader(0, 0, 0, 600, 800, 200)], anker=(0, 0, 0))), "Schrank nicht")
check(not S.reihen_geraet(Gruppe3D([quader(-300, -400, 0, 600, 800, 3)], anker=(0, 0, 0))), "Platte nicht")
def stelle(name, x, y=0.0, z=0.0, uv=((1.0, 0.0, 0.0), (0.0, 0.0, 1.0))):
    g_ = S.block_gruppe(nd[name]); g_.drehen3((0, 0, 0), *G.drehung_aus_basis(*uv)); g_.verschieben(x, y, z); return g_
def neben(x, z, elemente, name="NH1", kam=None):
    kam = kam or vorn
    sx, sy = kam.proj((x, 0, z), 0, 0)[:2]
    bb = S.block_gruppe(nd[name]).bbox3()
    return S.nachbar_ablage(elemente, kam, 0, 0, sx, sy, (bb[0], bb[3]), (bb[1], bb[4]), nd.get, {})
n1 = stelle("NH00", 0)
schraeg = kamera(-35, 20)
for kam in (vorn, schraeg):
    r = neben(55, 7, [platte, n1], kam=kam)
    check(r and nah(r[0], (49, 0, 0)) and nah(r[1] + r[2], (1, 0, 0, 0, 0, 1)) and nah(r[4], (49, 0, 0)), f"rechts bündig, gleiche Höhe und Tiefe {r}")
    r = neben(-90, -9, [platte, n1], kam=kam)
    check(r and nah(r[0], (-99, 0, 0)), f"links bündig {r}")
r = neben(20, 50, [platte, n1, stelle("NH1", 49)])
check(r and nah(r[0], (-99, 0, 0)), f"rechts besetzt: links {r}")
r = neben(100, 50, [platte, n1, stelle("NH1", 49)])
check(r and nah(r[0], (148, 0, 0)), f"über der letzten: dahinter {r}")
check(neben(300, 0, [platte, n1]) is None, "weit weg: frei")
check(neben(55, -900, [platte, n1]) is None, "darunter: frei")
check(neben(55, 0, [platte, a, h]) is None, "Klemmen ziehen keine NH-Leiste an")
check(neben(55, 0, [n1], kam=hinten) is None, "von hinten nicht")
liegt = stelle("NH00", 0, uv=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)))
satz = S.schienen_satz([liegt], nd.get)
check(satz["reihe"] and not S.schienen_satz([a], nd.get)["reihe"], "Satz erkennt NH-Leisten")
r = neben(55, 7, [platte, n1], "NH00")
S.lage_setzen(liegt, satz, (r[1], r[2]), r[0])
check(nah(liegt.anker, (49, 0, 0)) and nah(liegt.bbox3(), (49, -127, -450, 98, 0, 288)), f"liegende Leiste richtet sich auf {liegt.bbox3()}")
check(S.schienen_satz([a, n1], nd.get) is None, "Klemme und NH-Leiste zusammen: keine Automatik")

# ---- NH fuse strips on copper busbars (185 mm) -----------------------------------------
from katiecad.model import montage as M
def kupfer(abstand=185.0, **k_):
    return M.sammelschienen_bauen(30, 10, 1000, 3, abstand, x=0, y=0, z=-200, **k_)      # L2 at z = 0, front y = -tiefe - 10
def auf(x, z, elemente, name="NH1", kam=None):
    kam = kam or vorn
    sx, sy = kam.proj((x, vorn_y, z), 0, 0)[:2]
    bb = S.block_gruppe(nd[name]).bbox3()
    return S.reihen_ablage(elemente, kam, 0, 0, sx, sy, (bb[0], bb[3]), (bb[1], bb[4]), 5.0, nd.get, {})
cu = kupfer()
vorn_y = -M.TRAEGER_TIEFE - 10
for kam in (vorn, schraeg):
    for z in (0, 60, -140):
        r = auf(101, z, [platte, cu], kam=kam)
        check(r and r[3] and nah(r[0], (100, vorn_y, 0)) and nah(r[1] + r[2], (1, 0, 0, 0, 0, 1)), f"auf der Mitte von L2, vorn auf dem Kupfer {r}")
check(nah(auf(480, 0, [cu])[0], (401, vorn_y, 0)), "ragt nicht über das Schienenende")
k1 = stelle("NH00", 100, vorn_y)
check(nah(auf(152, 20, [cu, k1])[0], (149, vorn_y, 0)), "neben der vorhandenen Leiste")
r = auf(110, 20, [cu, k1])[0][0]
check(r <= 1.01 or r >= 148.99, f"überlappt nicht {r}")
check(nah(auf(101, 0, [kupfer(anzahl=2)])[0], (100, vorn_y - 10, 0)), "doppelte Schienen: vorn auf der vorderen")
check(auf(101, 0, [kupfer(60.0)]) is None, "60-mm-System: passt nicht")
check(auf(101, 0, [kupfer(senkrecht=True)]) is None, "senkrechte Schienen nicht")
check(auf(101, 0, [cu], kam=hinten) is None, "Kupferschienen von hinten nicht")
check(auf(101, 0, [cu, quader(-600, -402, -600, 1200, 2, 1200)]) is None, "nicht durch eine geschlossene Tür")
gedreht = kupfer(); gedreht.drehen3((0, 0, 0), (0, 0, 1), 90)
ax = S._kupfer_achse(gedreht)
check(ax and nah(ax[1], (0, 1, 0)) and nah(ax[2], (1, 0, 0)) and nah(ax[0], (-vorn_y, -500, 0)), f"gedrehter Schienensatz {ax}")

# undo step = to_dict() before the change: moving a merged body must not change it
kn = Koerper3D("netz", netzdaten={"p": [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], "k": [[0, 1]], "f": [[0, 1, 2]]})
stand = Gruppe3D([kn], anker=(0, 0, 0)).to_dict()
vorher = json.dumps(stand)
kn.verschieben(5, 5, 5); kn.drehen3((0, 0, 0), (1, 0, 0), 90)
check(json.dumps(stand) == vorher, "Rückgängig-Stand bleibt beim Verschieben unverändert")

iso = kamera(-45, 35.264)
sx, sy = iso.proj((103, -7.5, 16), 0, 0)[:2]
p, _u, _v, schiene, _m = S.block_ablage([platte, h], iso, 0, 0, sx, sy, (0, 5))
check(schiene and nah(p, (103, 0, 0), 0.6), f"Schrägansicht: dort, wo die Maus auf die Schiene zeigt {p}")

# ---- program: from the block file to the drawing ----------------------------------------
tmp = tempfile.mkdtemp()
pf = os.path.join(tmp, "klemme.kdraw")
B.block_speichern(pf, d)
app = MagicMock()
app.elemente, app.auswahl, app.layers = [], [], {"0": Layer("0", "#ffffff", 0.35, True)}
app._ist_layout.return_value = False
app.ansicht3d_aktiv.return_value = False
app._ansicht3d = None
app._einh_faktor.return_value = 1.0
app.aktiver_layer.get.return_value = "0"
app._ziel_liste.side_effect = lambda: app.elemente
app._warte_auf_blockpunkt, app._block_einfuege_name = False, None
bib = {}
app.block_bibliothek.setze.side_effect = lambda x, persistieren=True: bib.__setitem__(x.name, x)
app.block_bibliothek.get.side_effect = bib.get
app._dict_zu_element.side_effect = lambda dd: Gruppe3D(**{k_: v_ for k_, v_ in dd.items() if k_ != "typ"})
for n in ("block_aus_datei_einfuegen", "_block_einfuegen_an", "_block_3d_absetzen", "_block_eingefuegt",
          "_wartender_block"):
    setattr(app, n, getattr(A.CadApp, n).__get__(app))
app.block_aus_datei_einfuegen(pf)
check(app._warte_auf_blockpunkt and app._wartender_block().name == "Klemme", "wartet auf den Einfügepunkt")
app._block_einfuegen_an(100.0, 20.0)
check(len(app.elemente) == 1 and isinstance(app.elemente[0], Gruppe3D), "als 3D-Block eingefügt")
e = app.elemente[0]
check(nah(e.bbox3(), (100, -10, 0, 105, 50, 42)) and nah(e.anker, (100, 20, 0)), f"am Klickpunkt {e.bbox3()}")
check(app.auswahl == [e] and not app._warte_auf_blockpunkt and app._block_einfuege_name is None, "Einfügen beendet")
app._snapshot.assert_called_once()
app._block_3d_absetzen(S.block_gruppe(d))
check(len(app.elemente) == 1, "ohne wartenden Block passiert nichts")
print(f"{ok} Checks bestanden")
