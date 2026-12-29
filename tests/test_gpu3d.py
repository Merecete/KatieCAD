"""GPU 3D layer: vertex builders, index layout, fallback when no GL is available (headless)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import numpy as np
from katiecad.ui import gpu3d as G

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

a = np.array([[0, 0, 0], [1, 1, 1]], float)
b = np.array([[1, 0, 0], [2, 1, 1]], float)
v = G.kanten_vertices(a, b, [[1, 0, 0, 1]] * 2, [1.0, 3.0])
check(v.shape == (8, G._FLOATS), "4 vertices per edge")
check(np.allclose(v[0:4, 9], 1.0) and np.allclose(v[4:8, 9], 3.0), "width per edge")
check(sorted(v[0:4, 8].tolist()) == [-1, -1, 1, 1], "both sides")
t = G.dreiecke_vertices(np.zeros((3, 3, 3)), (0, 0, 0, 1))
check(t.shape == (9, G._FLOATS) and np.all(t[:, 6] == 1.0), "triangles = kind 1")
p = G.punkte_vertices(a, (1, 1, 1, 1), 3.0)
check(p.shape == (8, G._FLOATS) and np.all(p[:, 6] == 2.0) and np.all(p[:, 9] == 3.0), "dots = kind 2")
idx = G._quad_indizes(2)
check(len(idx) == 12 and max(idx) == 7, "6 indices per quad")
check(G.hex_rgba("#ff0000") == (1.0, 0.0, 0.0, 1.0), "hex_rgba")
check(G.hex_rgba("kaputt", (0.1, 0.2, 0.3, 1.0)) == (0.1, 0.2, 0.3, 1.0), "hex_rgba default")
print(f"test_gpu3d: {ok} Pruefungen OK")
