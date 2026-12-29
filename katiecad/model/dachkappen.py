# -*- coding: utf-8 -*-
"""
katiecad/model/dachkappen.py - roof planes as height field and cutting of wall pieces by the roof
(BSD-3-Clause).

The roof (katiecad.model.dach) is a set of planar faces. For walls under it the faces are
turned into "regions": convex plan polygons with a plane z = a*x + b*y + c (z above the floor of the
storey). Besides the faces themselves the regions contain a strip of width REICHWEITE outside the
outline, so that the body of a wall that stands ON the outline (half of it outside) is cut as well:
  - at an eaves edge the roof height is simply the height of the eaves (flat),
  - at a gable edge the height of the neighbouring roof face continues outwards (the gable).

kappen(quad, z0, z1, regionen) cuts a wall piece (plan quad, z from, z to) at the roof:
-> [(polygon, z0, top)] where top is a number (flat) or a plane (a, b, c); None when nothing is cut
(the piece is not under the roof or the roof is above it).
"""
import math

REICHWEITE = 600.0           # mm outside the outline where the wall bodies are still cut
STEIL = 100.0                # faces steeper than this (dz/dxy) are gable faces: not used as planes
MIN_FLAECHE = 1.0            # mm2, smaller parts are dropped


def flaeche(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
               for i in range(len(p))) / 2.0


def ccw(p):
    p = [tuple(map(float, q)) for q in p]
    return p if flaeche(p) >= 0 else p[::-1]


def bereinigen(p):
    """Drops repeated points; [] when the polygon is (nearly) empty."""
    out = []
    for q in p:
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 0.01:
            out.append(q)
    while len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= 0.01:
        out.pop()
    if len(out) < 3 or abs(flaeche(out)) < MIN_FLAECHE:
        return []
    return out


def halbebene(poly, a, b, c):
    """Part of the convex polygon where a*x + b*y + c >= 0."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp = a * p[0] + b * p[1] + c
        dq = a * q[0] + b * q[1] + c
        if dp >= 0:
            out.append(p)
        if (dp > 0 and dq < 0) or (dp < 0 and dq > 0):
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return bereinigen(out)


def schnitt_konvex(poly, clip):
    """Intersection of two convex counter-clockwise polygons ([] if empty)."""
    res = poly
    n = len(clip)
    for i in range(n):
        p, q = clip[i], clip[(i + 1) % n]
        dx, dy = q[0] - p[0], q[1] - p[1]
        res = halbebene(res, -dy, dx, dy * p[0] - dx * p[1])
        if len(res) < 3:
            return []
    return res


def _ebene(p1, p2, p3):
    """Plane (a, b, c) through three points (x, y, z) or None (vertical / degenerate)."""
    (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = p1, p2, p3
    det = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
    if abs(det) < 1e-9:
        return None
    a = ((z2 - z1) * (y3 - y1) - (z3 - z1) * (y2 - y1)) / det
    b = ((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) / det
    return a, b, z1 - a * x1 - b * y1


def _auf_strecke(p, a, b, tol=3.0):
    """Point p lies on the segment a-b (distance tol)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-9:
        return False
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (ln * ln)
    if t < -tol / ln or t > 1 + tol / ln:
        return False
    return abs(dx * (p[1] - a[1]) - dy * (p[0] - a[0])) / ln <= tol


def regionen(punkte, geo, traufe, triangulieren):
    """Regions [(convex polygon ccw, (a, b, c))] of a roof: the faces (triangulated), a strip along
    the outline and wedges at convex corners (see the module text). `geo` = Dach.geometrie()
    (z above the eaves), `traufe` = height of the eaves. `triangulieren(points3d)` -> index
    triples (geom3d.triangulieren)."""
    pts = [tuple(map(float, p)) for p in punkte]
    n = len(pts)
    if n < 3:
        return []
    tris = []                                           # (triangle ccw, plane)
    polys = [p for _e, p in geo.get("flaechen", []) if len(p) >= 3]
    polys += [p for p in (geo.get("plateau") or []) if len(p) >= 3]
    for poly in polys:
        p3 = [(float(x), float(y), float(z) + traufe) for x, y, z in poly]
        try:
            idx = triangulieren(p3)
        except Exception:
            idx = []
        for i, j, k in idx:
            a_, b_, c_ = p3[i], p3[j], p3[k]
            eb = _ebene(a_, b_, c_)
            if eb is None or math.hypot(eb[0], eb[1]) > STEIL:
                continue                                # gable face / sliver: no plane
            t = ccw([a_[:2], b_[:2], c_[:2]])
            if abs(flaeche(t)) >= MIN_FLAECHE:
                tris.append((t, eb))
    reg = list(tris)
    ori = 1.0 if flaeche(pts) >= 0 else -1.0
    normalen = []
    for i in range(n):
        a_, b_ = pts[i], pts[(i + 1) % n]
        ln = math.hypot(b_[0] - a_[0], b_[1] - a_[1]) or 1.0
        normalen.append((ori * (b_[1] - a_[1]) / ln, -ori * (b_[0] - a_[0]) / ln))   # outward
    r = REICHWEITE

    def hoehe_bei(x, y):
        for t, (a, b, c) in tris:
            if _im_dreieck((x, y), t, 1.5):
                return a * x + b * y + c
        return traufe

    # strip along every outline edge: the triangle edges that lie on it
    for e in range(n):
        pa, pb = pts[e], pts[(e + 1) % n]
        nx, ny = normalen[e]
        ln = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        if ln < 1e-6:
            continue
        ux, uy = (pb[0] - pa[0]) / ln, (pb[1] - pa[1]) / ln
        for t, (a, b, c) in tris:
            for i in range(3):
                p, q = t[i], t[(i + 1) % 3]
                if not (_auf_strecke(p, pa, pb) and _auf_strecke(q, pa, pb)):
                    continue
                if math.hypot(q[0] - p[0], q[1] - p[1]) < 1.0:
                    continue
                g = a * ux + b * uy                      # slope along the edge only
                a2, b2 = g * ux, g * uy
                zp = a * p[0] + b * p[1] + c
                c2 = zp - a2 * p[0] - b2 * p[1]
                quad = ccw([p, q, (q[0] + nx * r, q[1] + ny * r), (p[0] + nx * r, p[1] + ny * r)])
                reg.append((quad, (a2, b2, c2)))
    # wedges at convex corners
    for k in range(n):
        n1, n2 = normalen[k - 1], normalen[k]
        e1 = (pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1])
        e2 = (pts[(k + 1) % n][0] - pts[k][0], pts[(k + 1) % n][1] - pts[k][1])
        if ori * (e1[0] * e2[1] - e1[1] * e2[0]) <= 1e-9:
            continue                                     # reflex or straight
        v = pts[k]
        z = hoehe_bei(v[0], v[1])
        quad = ccw([v, (v[0] + n1[0] * r, v[1] + n1[1] * r),
                    (v[0] + (n1[0] + n2[0]) * r, v[1] + (n1[1] + n2[1]) * r),
                    (v[0] + n2[0] * r, v[1] + n2[1] * r)])
        reg.append((quad, (0.0, 0.0, z)))
    return reg


def _im_dreieck(p, t, tol=0.0):
    """Point p in the counter-clockwise triangle t (tolerance tol in mm)."""
    for i in range(3):
        a, b = t[i], t[(i + 1) % 3]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / ln < -tol:
            return False
    return True


def hoehe_an(reg, x, y):
    """Roof height (above the floor of the storey) at (x, y) or None (no region there)."""
    best = None
    for poly, (a, b, c) in reg:
        if _im_konvex((x, y), poly):
            z = a * x + b * y + c
            if best is None or z > best:
                best = z
    return best


def _im_konvex(p, poly, tol=1.0):
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / ln < -tol:
            return False
    return True


def verschoben(reg, dz):
    """The regions with all heights raised by dz (roof of another storey: its heights counted
    from the floor of the wall's storey)."""
    if not dz:
        return reg
    return [(poly, (a, b, c + dz)) for poly, (a, b, c) in reg]


def kappen(quad, z0, z1, reg):
    """Cuts the wall piece (plan polygon, z from z0 to z1) at the roof regions `reg`; z counts
    from the floor of the wall, so where the roof is lower than 0 the wall does not stand under
    it (it is above or beside the roof) and stays as it is.
    -> [(polygon ccw, z0, top)] (top: number or plane (a, b, c)) or None when nothing is cut."""
    q = bereinigen(ccw(quad))
    if not q or not reg:
        return None
    flaeche_q = abs(flaeche(q))
    xs = [p[0] for p in q]
    ys = [p[1] for p in q]
    teile = []
    gedeckt = 0.0
    for rpoly, ebene in reg:
        if (max(p[0] for p in rpoly) < min(xs) or min(p[0] for p in rpoly) > max(xs)
                or max(p[1] for p in rpoly) < min(ys) or min(p[1] for p in rpoly) > max(ys)):
            continue
        s = schnitt_konvex(q, rpoly)
        if s:
            gedeckt += abs(flaeche(s))
            teile.append((s, ebene))
    if not teile or gedeckt < 0.97 * flaeche_q:          # (partly) outside the reach: unchanged
        return None
    out = []
    geschnitten = False
    for s, (a, b, c) in teile:
        hoch = halbebene(s, a, b, c - z1)                # roof above the wall top: flat top
        tief = halbebene(s, -a, -b, z1 - c)              # roof below the wall top
        if hoch:
            out.append((hoch, z0, z1))
        if tief:
            drunter = halbebene(tief, -a, -b, -c)        # roof below the floor of the wall: not under it
            if drunter:
                out.append((drunter, z0, z1))
            darueber = halbebene(tief, a, b, c)          # roof above the floor of the wall
            mitte = halbebene(darueber, a, b, c - z0) if darueber else []   # ... and above the piece
            if mitte:
                out.append((mitte, z0, (a, b, c)))
                geschnitten = True
    return out if geschnitten else None


def oberkante(top, x, y):
    """Top height of a piece at (x, y): top is a number or a plane (a, b, c)."""
    if isinstance(top, (tuple, list)):
        return top[0] * x + top[1] * y + top[2]
    return top


def hoehe_verschoben(top, dz):
    if isinstance(top, (tuple, list)):
        return (top[0], top[1], top[2] + dz)
    return top + dz


def hoehenlinie(reg, h):
    """Contour lines of the roof at height h above the floor of the storey: [((x1, y1), (x2, y2))]
    (only the faces themselves - the triangles of the regions - are used)."""
    out = []
    for poly, (a, b, c) in reg:
        if len(poly) != 3:
            continue
        zs = [a * x + b * y + c for x, y in poly]
        if min(zs) >= h - 1e-6 or max(zs) <= h + 1e-6:
            continue
        pts = []
        for i in range(3):
            p, q = poly[i], poly[(i + 1) % 3]
            zp, zq = zs[i], zs[(i + 1) % 3]
            if (zp - h) * (zq - h) < 0:
                t = (h - zp) / (zq - zp)
                pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if len(pts) == 2 and math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]) > 1.0:
            out.append((pts[0], pts[1]))
    return out


def auf_flaechen(reg, p, tol=2.0):
    """True when the point p (x, y, z; same height basis as the regions) lies on one of the roof
    faces themselves (the triangles of the regions, not the strip outside the outline)."""
    x, y, z = p
    for poly, (a, b, c) in reg:
        if len(poly) == 3 and _im_konvex((x, y), poly, 1.5) and abs(a * x + b * y + c - z) <= tol:
            return True
    return False
