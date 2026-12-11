"""Top-hat rail (DIN rail TH35) between two parallel cable ducts.

The cross-section is the user's prototype (35 x 7.5 mm, 1 mm sheet, rounded): x = across the rail
(0..35), y = height above the mounting plate (0 = flanges lie on the plate, 7.5 = top of the hat).
"""
import math

BREITE = 35.0
HOEHE = 7.5
PROFIL = [[0.0, 0.5], [0.017, 0.3706], [0.067, 0.25], [0.1464, 0.1464], [0.25, 0.067], [0.3706, 0.017], [0.5, 0.0], [4.5, 0.0], [4.6294, 0.017], [4.75, 0.067], [4.8536, 0.1464], [4.933, 0.25], [4.983, 0.3706], [5.0, 0.5], [5.0, 6.0], [5.017, 6.1294], [5.067, 6.25], [5.1464, 6.3536], [5.25, 6.433], [5.3706, 6.483], [5.5, 6.5], [29.5, 6.5], [29.6294, 6.483], [29.75, 6.433], [29.8536, 6.3536], [29.933, 6.25], [29.983, 6.1294], [30.0, 6.0], [30.0, 0.5], [30.017, 0.3706], [30.067, 0.25], [30.1464, 0.1464], [30.25, 0.067], [30.3706, 0.017], [30.5, 0.0], [34.5, 0.0], [34.6294, 0.017], [34.75, 0.067], [34.8536, 0.1464], [34.933, 0.25], [34.983, 0.3706], [35.0, 0.5], [35.0, 0.5], [34.983, 0.6294], [34.933, 0.75], [34.8536, 0.8536], [34.75, 0.933], [34.6294, 0.983], [34.5, 1.0], [31.5, 1.0], [31.3706, 1.017], [31.25, 1.067], [31.1464, 1.1464], [31.067, 1.25], [31.017, 1.3706], [31.0, 1.5], [31.0, 7.0], [30.983, 7.1294], [30.933, 7.25], [30.8536, 7.3536], [30.75, 7.433], [30.6294, 7.483], [30.5, 7.5], [4.5, 7.5], [4.3706, 7.483], [4.25, 7.433], [4.1464, 7.3536], [4.067, 7.25], [4.017, 7.1294], [4.0, 7.0], [4.0, 1.5], [3.983, 1.3706], [3.933, 1.25], [3.8536, 1.1464], [3.75, 1.067], [3.6294, 1.017], [3.5, 1.0], [0.5, 1.0], [0.3706, 0.983], [0.25, 0.933], [0.1464, 0.8536], [0.067, 0.75], [0.017, 0.6294], [0.0, 0.5]]
GLATT = [False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False, False, True, True, True, True, True, False]
BEZ = "Hutschiene"


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def kanal_achsen(k):
    """Duct body -> (n, d, (t0, t1), h): n = plate normal (out of the plate), d = unit vector of the
    duct's long direction, (t0, t1) = its extent along d, h = n . plate point; None if no straight duct."""
    e = getattr(k, "ebene", None)
    if not e or not getattr(k, "kanal", None) or not k.profil:
        return None
    o, u, v = tuple(e[0:3]), tuple(e[3:6]), tuple(e[6:9])
    n = _cross(u, v)
    xs = [p[0] for p in k.profil]
    ys = [p[1] for p in k.profil]
    bx, by = max(xs) - min(xs), max(ys) - min(ys)
    if abs(bx - by) < 1e-6:
        return None
    d = u if bx > by else v
    d = _unit(d)
    ts = []
    for p in k.profil:
        w = (o[0] + u[0] * p[0] + v[0] * p[1], o[1] + u[1] * p[0] + v[1] * p[1],
             o[2] + u[2] * p[0] + v[2] * p[1])
        ts.append(_dot(w, d))
    return _unit(n), d, (min(ts), max(ts)), _dot(n, o)


def hutschiene_parameter(k1, p1, k2, p2):
    """Two duct bodies (with a clicked point each) -> dict(ebene, laenge) of the rail, or an error code
    string: 'kein_kanal' | 'nicht_parallel' | 'andere_ebene' | 'kein_ueberlapp'."""
    a1, a2 = (kanal_achsen(k1) if k1 is not None else None), (kanal_achsen(k2) if k2 is not None else None)
    if a1 is None or a2 is None or k1 is k2:
        return "kein_kanal"
    n1, d1, (s0, s1), h1 = a1
    n2, d2, (r0, r1), h2 = a2
    if abs(_dot(d1, d2)) < 0.999:
        return "nicht_parallel"
    if _dot(n1, n2) < 0.999 or abs(h1 - h2) > 1.0:
        return "andere_ebene"
    t0, t1 = max(s0, r0 if _dot(d1, d2) > 0 else -r1), min(s1, r1 if _dot(d1, d2) > 0 else -r0)
    if t1 - t0 < 1.0:
        return "kein_ueberlapp"
    n, d = n1, d1
    u = _unit(_cross(n, d))                        
    c = (_dot(p1, u) + _dot(p2, u)) / 2.0           # centre between the two clicked points
    org = tuple(u[i] * (c - BREITE / 2.0) + n[i] * h1 + d[i] * t0 for i in range(3))
    return {"ebene": org + u + n, "laenge": t1 - t0}


def ist_hutschiene(k):
    return getattr(k, "bez", None) == BEZ and getattr(k, "ebene", None) is not None


def hutschiene_fangpunkte(k):
    """Snap points under the hat on the mounting plate: centre line (middle + both ends)."""
    if not ist_hutschiene(k) or getattr(k, "art", "") != "prisma":
        return []
    e = k.ebene
    o, u, v = tuple(e[0:3]), tuple(e[3:6]), tuple(e[6:9])
    w = _cross(u, v)
    out = []
    for t in (k.z0 + k.hoehe / 2.0, k.z0, k.z0 + k.hoehe):
        out.append(tuple(o[i] + u[i] * BREITE / 2.0 + w[i] * t for i in range(3)))
    return out
