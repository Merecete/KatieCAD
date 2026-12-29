"""Slabs with several holes: every hole stays open, whatever the order and position of the holes."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from katiecad.model.szene3d import platte_netz

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

def flaeche(q):
    return abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))) / 2

def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def kreis(x, y, r, n=8):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def stimmt(umriss, loecher):
    """Do the top and bottom faces have exactly the area of the outline less the holes?"""
    nz = platte_netz(umriss, loecher, 0.0, 3.0)
    soll = flaeche(umriss) - sum(map(flaeche, loecher))
    for z in (0.0, 3.0):
        ist = sum(flaeche([nz.punkte[i] for i in f]) for f in nz.flaechen
                  if all(nz.punkte[i][2] == z for i in f))
        if abs(ist - soll) > 1e-3:
            return False
    return True

platte = rechteck(0, 0, 295, 95)
check(stimmt(platte, []), "Platte ohne Loch")
check(stimmt(platte, [rechteck(27, 29, 137, 65)]), "ein Ausschnitt")
# two cut-outs and four corner holes: one of the cut-outs used to be filled again
check(stimmt(platte, [rechteck(27.5, 29.5, 137.5, 65.5), rechteck(157.5, 29.5, 267.5, 65.5)]
             + [kreis(x, y, 2.4) for x in (6, 289) for y in (6, 89)]), "zwei Ausschnitte und Ecklöcher")
# regular grid: many corners on one line
check(stimmt(platte, [rechteck(20 + 40 * i, 10 + 28 * j, 40 + 40 * i, 24 + 28 * j)
                      for i in range(6) for j in range(3)]), "Raster aus Rechtecken")
# L-shaped outline (concave corner)
check(stimmt([(0, 0), (200, 0), (200, 60), (80, 60), (80, 160), (0, 160)],
             [kreis(40, 130, 15), kreis(40, 80, 15), kreis(40, 30, 15), kreis(100, 30, 15), kreis(160, 30, 15)]),
      "L-förmige Platte")
z = random.Random(5)
for nr in range(150):
    loecher = []
    for i in range(5):
        for j in range(3):
            if z.random() < 0.7:
                x, y = 30 + 58 * i, 16 + 31 * j
                loecher.append(kreis(x, y, z.uniform(3, 12), z.choice([6, 8, 12])) if z.random() < 0.5 else
                               rechteck(x - z.uniform(4, 24), y - z.uniform(3, 13), x + z.uniform(4, 24), y + z.uniform(3, 13)))
    z.shuffle(loecher)
    check(stimmt(platte, loecher), f"zufällige Lochplatte {nr}")
print("OK", ok, "Prüfungen")
