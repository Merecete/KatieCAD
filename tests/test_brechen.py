# -*- coding: utf-8 -*-
"""Tests: BREAK (Brechen) of polylines, rectangles and arcs removes only the part between the two points."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from katiecad.model.core import brechen_polylinie, brechen_bogen

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def nah(a, b):
    return abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6


# open polyline, points exactly on it: two pieces, the middle part is gone
t = brechen_polylinie([(0, 0), (100, 0), (100, 50)], False, (30, 0), (100, 25))
check(len(t) == 2 and nah(t[0][0][-1], (30, 0)) and nah(t[1][0][0], (100, 25)), "offene Polylinie, exakt")
# points not exactly on the line (mouse clicks): must still break, not delete everything
t = brechen_polylinie([(0, 0), (100, 0), (100, 50)], False, (30, 1.5), (100.8, 25))
check(len(t) == 2 and nah(t[0][0][-1], (30, 0)) and nah(t[1][0][0], (100, 25)), "Punkte neben der Linie")
# click order does not matter
t2 = brechen_polylinie([(0, 0), (100, 0), (100, 50)], False, (100.8, 25), (30, 1.5))
check(t2 == t, "Reihenfolge der Punkte egal")
# corner between the points is removed
t = brechen_polylinie([(0, 0), (100, 0), (100, 50)], False, (50, 0), (100, 20))
check(not any(nah(p, (100, 0)) for tt, _c in t for p in tt), "Ecke zwischen den Punkten entfernt")
# closed (rectangle): one open polyline, the shorter way between the points is removed
t = brechen_polylinie([(0, 0), (100, 0), (100, 50), (0, 50)], True, (30, 0), (100, 25))
check(len(t) == 1 and not t[0][1] and nah(t[0][0][0], (100, 25)) and nah(t[0][0][-1], (30, 0)), "Rechteck")
check(len(t[0][0]) == 5, "Rechteck: restliche Ecken bleiben")
# same point twice: not possible (None), nothing is removed
check(brechen_polylinie([(0, 0), (100, 0)], False, (30, 0), (30, 0)) is None, "gleicher Punkt -> nicht moeglich")
# break at the very end leaves one piece
t = brechen_polylinie([(0, 0), (100, 0)], False, (60, 0), (100, 0))
check(len(t) == 1 and nah(t[0][0][-1], (60, 0)), "Bruch bis zum Ende")
# arcs
check(brechen_bogen(0, 0, 0, 180, (50, 0), (0, 50)) == [(90.0, 180.0)], "Bogen")
r = brechen_bogen(0, 0, 0, 180, (-50, 0), (0, 50))
check(r == [(0.0, 90.0)], "Bogen, Punkte vertauscht")
check(brechen_bogen(0, 0, 0, 180, (0, 50), (0, 50)) is None, "Bogen gleicher Punkt")
print(f"OK ({ok} Pruefungen)")
