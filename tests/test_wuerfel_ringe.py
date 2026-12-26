"""Rings around the view cube: geometry, hit test, rotation and step."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from katiecad.model import geom3d as G

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


mx, my, gr = 100.0, 100.0, 46.0
ringe = G.wuerfel_ringe(mx, my, gr)
wr, sr = ringe["wagerecht"], ringe["senkrecht"]
check(wr[2] > wr[3] and sr[3] > sr[2], "waagerecht breit, senkrecht hoch")
check(abs(wr[2] - sr[3]) < 1e-9, "beide Ringe gleich gross")

# hits: on the near arc, far from everything, inside the cube between the rings
check(G.ring_treffer(mx, my, gr, mx, my + wr[3]) == "wagerecht", "Treffer unten auf waagerechtem Ring")
check(G.ring_treffer(mx, my, gr, mx + sr[2], my) == "senkrecht", "Treffer rechts auf senkrechtem Ring")
check(G.ring_treffer(mx, my, gr, mx + 200, my + 200) is None, "weit weg: kein Treffer")
check(G.ring_treffer(mx, my, gr, mx - 3, my - 3) is None, "Mitte des Wuerfels: kein Treffer")

# one to one: the same movement of the pointer as in an ordinary orbit gives the same sign
w0 = G.ring_winkel(wr, mx, my + wr[3])
w1 = G.ring_winkel(wr, mx + 20, my + wr[3] * math.sqrt(max(0.0, 1 - (20 / wr[2]) ** 2)))
yaw, pitch = G.ring_drehen("wagerecht", 0.0, 30.0, w0, w1)
check(yaw > 180.0 and pitch == 30.0, "vorne nach rechts ziehen: Yaw sinkt wie bei Orbit (%.1f)" % yaw)
w0 = G.ring_winkel(sr, mx + sr[2], my)
w1 = G.ring_winkel(sr, mx + sr[2] * math.sqrt(1 - (20 / sr[3]) ** 2), my + 20)
yaw, pitch = G.ring_drehen("senkrecht", 45.0, 30.0, w0, w1)
check(yaw == 45.0 and pitch > 30.0, "rechts nach unten ziehen: Pitch steigt wie bei Orbit (%.1f)" % pitch)
check(G.ring_drehen("senkrecht", 0.0, 85.0, 0.0, 90.0)[1] == 90.0, "Pitch begrenzt")
check(G.ring_drehen("wagerecht", 10.0, 0.0, 179.0, -179.0)[0] == 12.0, "Sprung ueber 180 Grad")

# whole turn of the pointer on the ring = whole turn of the view
yaw = 0.0
alt = G.ring_winkel(wr, mx + wr[2], my)
for i in range(1, 37):
    t = 2 * math.pi * i / 36
    neu = G.ring_winkel(wr, mx + wr[2] * math.cos(t), my + wr[3] * math.sin(t))
    yaw, _p = G.ring_drehen("wagerecht", yaw, 0.0, alt, neu)
    alt = neu
check(abs(((yaw + 180) % 360) - 180) < 1e-6, "volle Umdrehung = 360 Grad")

# step for a plain click
check(G.ring_schritt(wr, mx + 30, my, "wagerecht") == "rechts", "Klick rechts")
check(G.ring_schritt(wr, mx - 30, my, "wagerecht") == "links", "Klick links")
check(G.ring_schritt(sr, mx, my - 30, "senkrecht") == "oben", "Klick oben")
check(G.ring_schritt(sr, mx, my + 30, "senkrecht") == "unten", "Klick unten")

# near / far halves
pts = G.ring_punkte(wr)
check(any(p[2] for p in pts) and any(not p[2] for p in pts), "nahe / ferne Haelfte")


# ---- cube: three faces always visible, rounded corners, text printed on the faces ----------
for name, (yaw, pitch) in G.ANSICHTEN.items():
    n = len(G.wuerfel_zeichnung(G.Kamera(yaw=yaw, pitch=pitch), mx, my, gr))
    check(n == 3, "Ansicht %s: drei Flaechen sichtbar und klickbar (%d)" % (name, n))
for yaw, pitch in ((0, 0), (90, 0), (0, 90), (0, -90), (-45, 35.264), (200, -40)):
    k = G.Kamera(yaw=yaw, pitch=pitch)
    flaechen = G.wuerfel_zeichnung(k, mx, my, gr)
    check(len(flaechen) == 3, "(%s, %s): drei Flaechen" % (yaw, pitch))
    check(G.wuerfel_treffer(k, mx, my, gr, *flaechen[-1][2]) == flaechen[-1][0], "Treffer auf vorderster Flaeche")
quad = [(0, 0), (10, 0), (10, 10), (0, 10)]
rund = G.abgerundet(quad, 0.2, 5)
check(len(rund) == 4 * 6, "abgerundet: Punkte")
check((0, 0) not in rund and all(0 <= x <= 10 and 0 <= y <= 10 for x, y in rund), "Ecken weg, Form innerhalb")
k = G.Kamera(yaw=0, pitch=0)
st = G.wuerfel_schrift(k, "vorne", "Vorne", mx, my, gr)
check(st and all(len(z) >= 2 for z in st), "Schrift: Striche")
fl = dict((n, p) for n, p, _c, _q in G.wuerfel_zeichnung(k, mx, my, gr))["vorne"]
xs = [x for x, _y in fl]; ys = [y for _x, y in fl]
check(all(min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys) for z in st for x, y in z), "Schrift liegt auf der Flaeche")
check(G.wuerfel_schrift(k, "vorne", "Ä", mx, my, gr) is not None, "Ä hat eine Glyphe")
check(G.wuerfel_schrift(k, "vorne", "@", mx, my, gr) is None, "Zeichen ohne Glyphe: None")
from katiecad.common import i18n
from katiecad.model import strichschrift
for lang in ("de", "en", "es", "fr"):
    for n in ("oben", "unten", "vorne", "hinten", "rechts", "links"):
        t = i18n.TEXTE[lang]["d3.ansicht." + n]
        check(strichschrift.hat_glyphen(t), "Glyphen fuer %s/%s" % (lang, n))


class Canvas:
    def __init__(self):
        self.linien = []

    def create_line(self, *a, **k):
        self.linien.append((a, k))

    def create_oval(self, *a, **k):
        self.ovale = getattr(self, "ovale", []) + [(a, k)]


from katiecad.ui.ansicht3d import Ansicht3D
from katiecad.model.core import FARBEN
c = Canvas()
Ansicht3D._ringe_zeichnen(c, mx, my, gr, "t", "wagerecht")
check(len(c.linien) >= 4, "je Ring eine nahe und eine ferne Linie (%d)" % len(c.linien))
check(all(k.get("dash") for _a, k in c.linien), "gestrichelt")
check({k["fill"] for _a, k in c.linien} == {FARBEN["orange"], FARBEN["text_dim"]}, "Farben aus dem Farbschema")
check(sorted({k["width"] for _a, k in c.linien}) == [1, 2], "duenn, aktiver Ring dicker")
check(sum(len(a) // 2 for a, _k in c.linien) >= 2 * 72, "Ringe geschlossen gezeichnet")
# every shown face is big enough to hit, in every standard view
for _n, (_y, _p) in G.ANSICHTEN.items():
    for _name, _pts, _c, _q in G.wuerfel_zeichnung(G.Kamera(yaw=_y, pitch=_p), 0, 0, 56):
        _fl = abs(sum(_pts[i][0] * _pts[(i + 1) % 4][1] - _pts[(i + 1) % 4][0] * _pts[i][1]
                      for i in range(4))) / 2
        check(_fl > 900, f"Flaeche {_name} in Ansicht {_n} gross genug ({_fl:.0f} px2)")
# balls on the rings: right / left / top / bottom, exact views
_k = G.wuerfel_kugeln(200, 100, 56)
check(set(_k) == {"rechts", "links", "oben", "unten"}, "vier Kugeln")
check(_k["rechts"][1] == 100 and _k["rechts"][0] > 200 and _k["links"][0] < 200, "Kugeln links/rechts auf dem waagerechten Ring")
check(_k["oben"][0] == 200 and _k["oben"][1] < 100 and _k["unten"][1] > 100, "Kugeln oben/unten auf dem senkrechten Ring")
for _n, (_x, _y) in _k.items():
    check(G.kugel_treffer(200, 100, 56, _x + 2, _y - 2) == _n, f"Kugel {_n} trifft")
    check(G.kugel_treffer(200, 100, 56, _x + 30, _y) is None, f"neben Kugel {_n} kein Treffer")
    check(G.ANSICHTEN[_n] in ((90.0, 0.0), (270.0, 0.0), (0.0, 90.0), (0.0, -90.0)), f"Kugel {_n} -> Standardansicht")
check(G.kugel_treffer(200, 100, 56, 200, 100) is None, "Würfelmitte ist keine Kugel")
# right-click menu: all six views + the 45 degree views, all known
_m = [n for n in G.MENUE_ANSICHTEN if n != "-"]
check(set(_m) >= {"oben", "unten", "rechts", "links", "vorne", "hinten"}, "Menue: alle sechs Ansichten")
check(sum(n.startswith("iso_") for n in _m) == 4, "Menue: vier 45-Grad-Ansichten")
check(all(n in G.ANSICHTEN for n in _m), "Menue: nur bekannte Ansichten")
from katiecad.common.i18n import TEXTE
for _l in ("de", "en", "es", "fr"):
    check(all("d3.vp." + n in TEXTE[_l] for n in _m), f"Menuetexte {_l}")
print(f"test_wuerfel_ringe - OK ({ok} Pruefungen)")
