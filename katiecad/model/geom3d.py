# -*- coding: utf-8 -*-
"""
katiecad/model/geom3d.py - 3D geometry for the wireframe view (NO Tkinter, BSD-3-Clause).

* Kamera: orbit camera (parallel or perspective), Z axis up.
* Netz: wireframe + faces of a body (faces only for hidden-line removal).
* Mesh builders: prism / pyramid (any base polygon), sphere.
* sichtbare_linien(): hidden-line removal by ray casting.
* Cube for the view cube (faces, hit test).
All angles in degrees, lengths in mm.
"""

import math
import numpy as np

EPS = 1e-9

# --------------------------------------------------------------------------
# vector helpers
# --------------------------------------------------------------------------
def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_mul(a, f): return (a[0] * f, a[1] * f, a[2] * f)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def v_len(a): return math.sqrt(v_dot(a, a))
def v_norm(a):
    l = v_len(a)
    return (a[0] / l, a[1] / l, a[2] / l) if l > EPS else (0.0, 0.0, 1.0)


# --------------------------------------------------------------------------
# Camera
# --------------------------------------------------------------------------
# name -> (yaw, pitch)   yaw 0 = looking from the front (-Y), 90 = from the right (+X)
ANSICHTEN = {
    "oben": (0.0, 90.0), "unten": (0.0, -90.0),
    "vorne": (0.0, 0.0), "hinten": (180.0, 0.0),
    "rechts": (90.0, 0.0), "links": (270.0, 0.0),
    "iso_sw": (-45.0, 35.264), "iso_so": (45.0, 35.264),
    "iso_no": (135.0, 35.264), "iso_nw": (225.0, 35.264),
}


class Kamera:
    def __init__(self, yaw=-45.0, pitch=35.264, ziel=(0.0, 0.0, 0.0), abstand=800.0,
                 skala=2.0, perspektive=False):
        self.yaw, self.pitch = float(yaw), float(pitch)
        self.ziel = tuple(ziel)
        self.abstand = float(abstand)        # eye distance from the target (perspective)
        self.skala = float(skala)            # pixels per mm at the target
        self.perspektive = bool(perspektive)

    # ---- orientation ----------------------------------------------------
    def ansicht_setzen(self, name):
        yaw, pitch = ANSICHTEN[name]
        self.yaw, self.pitch = yaw, pitch

    def richtung_zum_auge(self):
        y, p = math.radians(self.yaw), math.radians(self.pitch)
        return (math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))

    def basis(self):
        """(right, up, forward) unit vectors in world coordinates."""
        c = self.__dict__.get("_basis_c")
        if c is not None and c[0] == self.yaw and c[1] == self.pitch:
            return c[2]
        e = self.richtung_zum_auge()
        f = v_mul(e, -1.0)
        y = math.radians(self.yaw)
        r = (math.cos(y), math.sin(y), 0.0)
        u = v_cross(r, f)
        erg = (r, v_norm(u), f)
        self.__dict__["_basis_c"] = (self.yaw, self.pitch, erg)
        return erg

    def auge(self):
        schl = (self.yaw, self.pitch, tuple(self.ziel), self.abstand)
        c = self.__dict__.get("_auge_c")
        if c is not None and c[0] == schl:
            return c[1]
        r, u, f = self.basis()
        erg = v_sub(self.ziel, v_mul(f, self.abstand))
        self.__dict__["_auge_c"] = (schl, erg)
        return erg

    # ---- projection ------------------------------------------------------
    def proj(self, p, cx, cy):
        """-> (sx, sy, depth) or None if the point is behind the camera."""
        r, u, f = self.basis()
        if not self.perspektive:
            v = v_sub(p, self.ziel)
            return (cx + self.skala * v_dot(v, r), cy - self.skala * v_dot(v, u),
                    v_dot(v, f))
        v = v_sub(p, self.auge())
        z = v_dot(v, f)
        if z <= self.abstand * 0.02:
            return None
        k = self.skala * self.abstand / z
        return (cx + k * v_dot(v, r), cy - k * v_dot(v, u), z)

    def proj_segment(self, p, q, cx, cy):
        """Projected segment ((x1, y1), (x2, y2)) with near-plane clipping, or None."""
        if self.perspektive:
            r, u, f = self.basis()
            e = self.auge()
            near = self.abstand * 0.02
            zp = v_dot(v_sub(p, e), f)
            zq = v_dot(v_sub(q, e), f)
            if zp <= near and zq <= near:
                return None
            if zp <= near or zq <= near:
                t = (near - zp) / (zq - zp)
                m = v_add(p, v_mul(v_sub(q, p), t))
                if zp <= near:
                    p = m
                else:
                    q = m
        a, b = self.proj(p, cx, cy), self.proj(q, cx, cy)
        if a is None or b is None:
            return None
        return ((a[0], a[1]), (b[0], b[1]))

    def strahl(self, sx, sy, cx, cy):
        """Ray through the screen point: (origin, unit direction)."""
        r, u, f = self.basis()
        dx, dy = (sx - cx), -(sy - cy)
        if not self.perspektive:
            o = v_add(v_add(self.ziel, v_mul(r, dx / self.skala)), v_mul(u, dy / self.skala))
            return v_sub(o, v_mul(f, self.abstand)), f
        focal = self.skala * self.abstand
        d = v_add(v_add(v_mul(f, focal), v_mul(r, dx)), v_mul(u, dy))
        return self.auge(), v_norm(d)

    def auf_ebene(self, sx, sy, cx, cy, z=0.0):
        """Point where the ray through the screen point hits the plane Z = z, or None."""
        o, d = self.strahl(sx, sy, cx, cy)
        if abs(d[2]) < 1e-9:
            return None
        t = (z - o[2]) / d[2]
        if t < 0:
            return None
        return v_add(o, v_mul(d, t))

    # ---- navigation ------------------------------------------------------
    def orbit(self, dx_px, dy_px, empfindlichkeit=0.4):
        self.yaw = (self.yaw - dx_px * empfindlichkeit) % 360.0
        self.pitch = max(-90.0, min(90.0, self.pitch + dy_px * empfindlichkeit))

    def pan(self, dx_px, dy_px):
        r, u, f = self.basis()
        s = 1.0 / self.skala
        self.ziel = v_add(self.ziel, v_add(v_mul(r, -dx_px * s), v_mul(u, dy_px * s)))

    def zoom(self, faktor):
        self.skala = max(1e-4, min(1e4, self.skala * faktor))

    def anpassen(self, punkte, breite, hoehe, rand=40):
        """Frames all points in a window of breite x hoehe pixels."""
        if not punkte:
            return
        xs = [p[0] for p in punkte]; ys = [p[1] for p in punkte]; zs = [p[2] for p in punkte]
        self.ziel = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)
        self.skala = 1.0
        r, u, f = self.basis()
        w = h = 1e-9
        for p in punkte:
            v = v_sub(p, self.ziel)
            w = max(w, abs(v_dot(v, r)) * 2)
            h = max(h, abs(v_dot(v, u)) * 2)
        self.skala = max(1e-4, min((breite - 2 * rand) / w, (hoehe - 2 * rand) / h))
        diag = math.sqrt((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2
                         + (max(zs) - min(zs)) ** 2)
        self.abstand = max(diag * 2.5, 50.0)


# --------------------------------------------------------------------------
# Mesh
# --------------------------------------------------------------------------
class Netz:
    """Wireframe (edges) + faces (only needed for hidden-line removal)."""

    def __init__(self):
        self.punkte = []      # (x, y, z)
        self.kanten = []      # (i, j)
        self.flaechen = []    # [i, j, k, ...] planar polygons

    def punkt(self, p):
        self.punkte.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.punkte) - 1

    def kante(self, i, j):
        if i != j:
            self.kanten.append((i, j))

    def flaeche(self, idx):
        self.flaechen.append(list(idx))

    def bbox(self):
        if not self.punkte:
            return None
        xs = [p[0] for p in self.punkte]; ys = [p[1] for p in self.punkte]
        zs = [p[2] for p in self.punkte]
        return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))

    def dreiecke(self, ohne_richtung=None, min_dot=0.9):
        """All faces as triangles (a, b, c) in world coordinates.
        ohne_richtung: unit vector or list of unit vectors - faces whose outward normal points
        that way are left out (open sides of a hollow body, e.g. the open front / sides of a cabinet)."""
        out = []
        mitte = None
        if ohne_richtung is not None and ohne_richtung and not isinstance(ohne_richtung[0], (tuple, list)):
            ohne_richtung = (ohne_richtung,)               # a single direction -> list of directions
        if ohne_richtung is not None and self.punkte:
            n_ = len(self.punkte)
            mitte = (sum(p[0] for p in self.punkte) / n_, sum(p[1] for p in self.punkte) / n_,
                     sum(p[2] for p in self.punkte) / n_)
        for fl in self.flaechen:
            pts = [self.punkte[i] for i in fl]
            if mitte is not None and len(pts) >= 3:
                nm = _flaechen_normale(pts)
                ln = math.sqrt(nm[0] ** 2 + nm[1] ** 2 + nm[2] ** 2)
                if ln > 1e-12:
                    c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts),
                         sum(p[2] for p in pts) / len(pts))
                    if nm[0] * (c[0] - mitte[0]) + nm[1] * (c[1] - mitte[1]) + nm[2] * (c[2] - mitte[2]) < 0:
                        nm = (-nm[0], -nm[1], -nm[2])
                    if any((nm[0] * r[0] + nm[1] * r[1] + nm[2] * r[2]) / ln >= min_dot for r in ohne_richtung):
                        continue
            for (i, j, k) in triangulieren(pts):
                out.append((pts[i], pts[j], pts[k]))
        return out


def _flaechen_normale(pts):
    n = (0.0, 0.0, 0.0)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n = (n[0] + (a[1] - b[1]) * (a[2] + b[2]),
             n[1] + (a[2] - b[2]) * (a[0] + b[0]),
             n[2] + (a[0] - b[0]) * (a[1] + b[1]))
    return n


def triangulieren(pts):
    """Ear clipping of a planar polygon (3D points) -> [(i, j, k)]."""
    n = len(pts)
    if n < 3:
        return []
    if n == 3:
        return [(0, 1, 2)]
    nm = _flaechen_normale(pts)
    ax = max(range(3), key=lambda a: abs(nm[a]))          # dominant axis
    k1, k2 = [(1, 2), (2, 0), (0, 1)][ax]
    p2 = [(p[k1], p[k2]) for p in pts]
    orient = -1.0 if nm[ax] < 0 else 1.0

    def kreuz(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def im_dreieck(p, a, b, c):
        d1, d2, d3 = kreuz(a, b, p), kreuz(b, c, p), kreuz(c, a, p)
        neg = d1 < -1e-12 or d2 < -1e-12 or d3 < -1e-12
        pos = d1 > 1e-12 or d2 > 1e-12 or d3 > 1e-12
        return not (neg and pos)

    idx = list(range(n))
    out = []
    schutz = 0
    while len(idx) > 3 and schutz < 10 * n * n:
        schutz += 1
        gefunden = False
        for m in range(len(idx)):
            i0, i1, i2 = idx[m - 1], idx[m], idx[(m + 1) % len(idx)]
            a, b, c = p2[i0], p2[i1], p2[i2]
            if orient * kreuz(a, b, c) <= 1e-12:           # reflex / degenerate
                continue
            if any(im_dreieck(p2[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            del idx[m]
            gefunden = True
            break
        if not gefunden:
            break
    if len(idx) == 3:
        out.append((idx[0], idx[1], idx[2]))
    elif len(idx) > 3:                                      # fallback: fan
        out.extend((idx[0], idx[j], idx[j + 1]) for j in range(1, len(idx) - 1))
    return out


def prisma_netz(profil, z0, hoehe, rund=False, senkrechte=8, glatt=None):
    """Prism over the closed base polygon `profil` from z0 to z0 + hoehe
    (hoehe may be negative). Round bodies draw only `senkrechte` vertical edges;
    `glatt[i]` True = profile point inside a rounded corner (no vertical edge)."""
    nz = Netz()
    n = len(profil)
    if n < 3:
        return nz
    z1 = z0 + hoehe
    ub = [nz.punkt((x, y, z0)) for (x, y) in profil]
    ut = [nz.punkt((x, y, z1)) for (x, y) in profil]
    for i in range(n):
        j = (i + 1) % n
        nz.kante(ub[i], ub[j]); nz.kante(ut[i], ut[j])
        nz.flaeche([ub[i], ub[j], ut[j], ut[i]])
    schritt = max(1, n // senkrechte) if rund else 1
    for i in range(0, n, schritt):
        if glatt and i < len(glatt) and glatt[i]:
            continue
        nz.kante(ub[i], ut[i])
    nz.flaeche(ub); nz.flaeche(ut)
    return nz


def profil_einruecken(pts, d):
    """Closed polygon moved inwards by d (miter at the corners)."""
    n = len(pts)
    if n < 3 or abs(d) < 1e-12:
        return [tuple(p) for p in pts]
    flaeche = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    vorz = 1.0 if flaeche > 0 else -1.0                    # CCW: inside is on the left
    nor = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1.0
        nor.append((-dy / l * vorz, dx / l * vorz))
    out = []
    for i in range(n):
        n1, n2 = nor[i - 1], nor[i]
        k = 1.0 + n1[0] * n2[0] + n1[1] * n2[1]
        if k < 0.05:
            out.append((pts[i][0] + n2[0] * d, pts[i][1] + n2[1] * d))
        else:
            out.append((pts[i][0] + (n1[0] + n2[0]) / k * d, pts[i][1] + (n1[1] + n2[1]) / k * d))
    return out


def prisma_netz_gerundet(profil, z0, hoehe, rund=False, glatt=None, r_unten=0.0, r_oben=0.0, n=4):
    """Prism whose bottom / top perimeter edges are rounded (quarter-round, n steps):
    a stack of inset outlines along the arc. Falls back to prisma_netz without rounding."""
    za, zb = min(z0, z0 + hoehe), max(z0, z0 + hoehe)
    h = zb - za
    if len(profil) < 3 or h <= 0 or (r_unten <= 1e-9 and r_oben <= 1e-9):
        return prisma_netz(profil, z0, hoehe, rund, glatt=glatt)
    r_unten = min(r_unten, h / 2) if r_oben > 1e-9 else min(r_unten, h)
    r_oben = min(r_oben, h - r_unten)
    schichten = []                                         # (z, inset)
    if r_unten > 1e-9:
        for k in range(n + 1):                             # bottom face -> side
            t = math.radians(90.0 * (1 - k / n))
            schichten.append((za + r_unten - r_unten * math.sin(t), r_unten - r_unten * math.cos(t)))
    else:
        schichten.append((za, 0.0))
    if r_oben > 1e-9:
        for k in range(n + 1):                             # side -> top face
            t = math.radians(90.0 * k / n)
            schichten.append((zb - r_oben + r_oben * math.sin(t), r_oben - r_oben * math.cos(t)))
    else:
        schichten.append((zb, 0.0))
    nz = Netz()
    ringe = []
    m = len(profil)
    for z, d in schichten:
        poly = profil_einruecken(profil, d) if d > 1e-9 else [tuple(p) for p in profil]
        ringe.append([nz.punkt((x, y, z)) for (x, y) in poly])
    for ring in ringe:
        for i in range(m):
            nz.kante(ring[i], ring[(i + 1) % m])
    schritt = max(1, m // 8) if rund else 1
    for li in range(len(ringe) - 1):
        for i in range(0, m, schritt):
            if glatt and i < len(glatt) and glatt[i] and not rund:
                continue
            nz.kante(ringe[li][i], ringe[li + 1][i])
        for i in range(m):
            j = (i + 1) % m
            nz.flaeche([ringe[li][i], ringe[li][j], ringe[li + 1][j], ringe[li + 1][i]])
    nz.flaeche(ringe[0]); nz.flaeche(ringe[-1])
    return nz


def profil_abrunden(pts, r, n=6):
    """Rounds all corners of the closed polygon `pts` with radius r (limited per corner
    to half of the shorter neighbouring edge). Returns (points, glatt) where glatt[i] is
    True for points inside an arc (tangent points and straight corners are False)."""
    m = len(pts)
    if m < 3 or r <= 0:
        return [tuple(p) for p in pts], [False] * m
    out, glatt = [], []
    for i in range(m):
        P = pts[i]; A = pts[i - 1]; B = pts[(i + 1) % m]
        ux, uy = A[0] - P[0], A[1] - P[1]
        wx, wy = B[0] - P[0], B[1] - P[1]
        lu, lw = math.hypot(ux, uy), math.hypot(wx, wy)
        if lu < 1e-9 or lw < 1e-9:
            out.append(tuple(P)); glatt.append(False)
            continue
        ux, uy, wx, wy = ux / lu, uy / lu, wx / lw, wy / lw
        cosf = max(-1.0, min(1.0, ux * wx + uy * wy))
        phi = math.acos(cosf)
        if phi < 1e-3 or phi > math.pi - 1e-3:               # degenerate / straight
            out.append(tuple(P)); glatt.append(False)
            continue
        t = r / math.tan(phi / 2)
        tmax = min(lu, lw) / 2
        re = r
        if t > tmax:
            t = tmax
            re = t * math.tan(phi / 2)
        bx, by = ux + wx, uy + wy
        bl = math.hypot(bx, by)
        d = re / math.sin(phi / 2)
        cx, cy = P[0] + bx / bl * d, P[1] + by / bl * d
        t1 = (P[0] + ux * t, P[1] + uy * t)
        t2 = (P[0] + wx * t, P[1] + wy * t)
        a1 = math.atan2(t1[1] - cy, t1[0] - cx)
        a2 = math.atan2(t2[1] - cy, t2[0] - cx)
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            a = a1 + da * k / n
            out.append((cx + re * math.cos(a), cy + re * math.sin(a)))
            glatt.append(0 < k < n)
    return out, glatt


def v_rotieren(v, achse, winkel_deg):
    """Rotates vector v about the axis direction `achse` (Rodrigues)."""
    l = math.sqrt(sum(a * a for a in achse)) or 1.0
    k = tuple(a / l for a in achse)
    w = math.radians(winkel_deg)
    c, s = math.cos(w), math.sin(w)
    kv = k[0] * v[0] + k[1] * v[1] + k[2] * v[2]
    kx = (k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0])
    return tuple(v[i] * c + kx[i] * s + k[i] * kv * (1 - c) for i in range(3))


def punkt_rotieren(p, p0, achse, winkel_deg):
    d = v_rotieren((p[0] - p0[0], p[1] - p0[1], p[2] - p0[2]), achse, winkel_deg)
    return (p0[0] + d[0], p0[1] + d[1], p0[2] + d[2])


def pyramide_netz(profil, z0, hoehe, spitze=None, rund=False, senkrechte=8):
    """Pyramid / cone: base polygon at z0, apex at z0 + hoehe above `spitze`
    (default: centre of the base)."""
    nz = Netz()
    n = len(profil)
    if n < 3:
        return nz
    if spitze is None:
        spitze = (sum(p[0] for p in profil) / n, sum(p[1] for p in profil) / n)
    ub = [nz.punkt((x, y, z0)) for (x, y) in profil]
    ap = nz.punkt((spitze[0], spitze[1], z0 + hoehe))
    for i in range(n):
        j = (i + 1) % n
        nz.kante(ub[i], ub[j])
        nz.flaeche([ub[i], ub[j], ap])
    schritt = max(1, n // senkrechte) if rund else 1
    for i in range(0, n, schritt):
        nz.kante(ub[i], ap)
    nz.flaeche(ub)
    return nz


def kugel_netz(mx, my, mz, r, laengen=16, breiten=8, zeichnen_laengen=8):
    """Sphere: latitude rings and `zeichnen_laengen` meridians drawn; the full
    grid is used for hidden-line occlusion."""
    nz = Netz()
    if r <= 0:
        return nz
    ringe = []
    sued = nz.punkt((mx, my, mz - r))
    for b in range(1, breiten):
        phi = -math.pi / 2 + math.pi * b / breiten
        z = mz + r * math.sin(phi)
        rr = r * math.cos(phi)
        ringe.append([nz.punkt((mx + rr * math.cos(2 * math.pi * k / laengen),
                                my + rr * math.sin(2 * math.pi * k / laengen), z))
                      for k in range(laengen)])
    nord = nz.punkt((mx, my, mz + r))
    for ring in ringe:
        for k in range(laengen):
            nz.kante(ring[k], ring[(k + 1) % laengen])
    schritt = max(1, laengen // zeichnen_laengen)
    for k in range(0, laengen, schritt):
        nz.kante(sued, ringe[0][k])
        for a, b in zip(ringe, ringe[1:]):
            nz.kante(a[k], b[k])
        nz.kante(ringe[-1][k], nord)
    for k in range(laengen):
        k2 = (k + 1) % laengen
        nz.flaeche([sued, ringe[0][k2], ringe[0][k]])
        for a, b in zip(ringe, ringe[1:]):
            nz.flaeche([a[k], a[k2], b[k2], b[k]])
        nz.flaeche([ringe[-1][k], ringe[-1][k2], nord])
    return nz


def kreis_profil(cx, cy, r, n=32, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot) + 2 * math.pi * i / n),
             cy + r * math.sin(math.radians(rot) + 2 * math.pi * i / n)) for i in range(n)]


def rechteck_profil(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def bogen_3punkt_profil(p1, pm, p2, schritt_grad=5.0):
    """Points of the circular arc from p1 over pm to p2 (all 2D); [] when the three points
    lie on a line (or the circle would be absurdly large / not finite)."""
    try:
        ax, ay = float(p1[0]), float(p1[1])
        bx, by = float(pm[0]), float(pm[1])
        qx, qy = float(p2[0]), float(p2[1])
    except (TypeError, ValueError, IndexError):
        return []
    d = 2.0 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by))
    if not math.isfinite(d) or abs(d) < 1e-9:
        return []
    a2, b2, q2 = ax * ax + ay * ay, bx * bx + by * by, qx * qx + qy * qy
    ux = (a2 * (by - qy) + b2 * (qy - ay) + q2 * (ay - by)) / d
    uy = (a2 * (qx - bx) + b2 * (ax - qx) + q2 * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    if not (1e-6 < r < 1e8):
        return []
    w1 = math.atan2(ay - uy, ax - ux)
    w2 = math.atan2(qy - uy, qx - ux)
    ccw = (bx - ax) * (qy - by) - (by - ay) * (qx - bx) > 0          # direction p1 -> pm -> p2
    if ccw:
        sweep = (w2 - w1) % (2 * math.pi)
    else:
        sweep = -((w1 - w2) % (2 * math.pi))
    n = max(6, min(180, int(abs(math.degrees(sweep)) / max(schritt_grad, 0.5)) + 1))
    pts = [(ux + r * math.cos(w1 + sweep * i / n), uy + r * math.sin(w1 + sweep * i / n))
           for i in range(n + 1)]
    pts[0], pts[-1] = (ax, ay), (qx, qy)
    return pts


# --------------------------------------------------------------------------
# Hidden-line removal
# --------------------------------------------------------------------------
def _strahl_dreieck(o, d, tri):
    """Moeller-Trumbore: parameter t of the hit (o + t d) or None."""
    a, b, c = tri
    e1, e2 = v_sub(b, a), v_sub(c, a)
    pv = v_cross(d, e2)
    det = v_dot(e1, pv)
    if abs(det) < 1e-12:
        return None
    inv = 1.0 / det
    tv = v_sub(o, a)
    u = v_dot(tv, pv) * inv
    if u < -1e-9 or u > 1 + 1e-9:
        return None
    qv = v_cross(tv, e1)
    v = v_dot(d, qv) * inv
    if v < -1e-9 or u + v > 1 + 1e-9:
        return None
    return v_dot(e2, qv) * inv


def _tris_vorbereiten(netze, kamera, cx, cy, offen=None):
    """[(triangle, screen bbox or None)] of all meshes (occluders).
    offen: {id(mesh): direction} - the face of that mesh pointing that way does not hide."""
    tris = []
    for nz in netze:
        tris.extend(nz.dreiecke((offen or {}).get(id(nz))))
    if not tris:
        return []
    T = np.asarray(tris, dtype=float)                      # (n, 3, 3)
    pts = T.reshape(-1, 3)
    sx, sy, ok = _proj_np(kamera, pts, cx, cy)
    sx, sy, ok = sx.reshape(-1, 3), sy.reshape(-1, 3), ok.reshape(-1, 3).all(axis=1)
    x0, x1 = sx.min(axis=1), sx.max(axis=1)
    y0, y1 = sy.min(axis=1), sy.max(axis=1)
    out = []
    for n, t in enumerate(tris):
        out.append((t, (float(x0[n]), float(y0[n]), float(x1[n]), float(y1[n]))
                    if ok[n] else None))
    return out


def _proj_np(kamera, P, cx, cy):
    """Vectorised Kamera.proj for points P (m, 3) -> (sx, sy, ok): ok False = behind the camera."""
    r, u, f = kamera.basis()
    r, u, f = np.asarray(r, float), np.asarray(u, float), np.asarray(f, float)
    if not kamera.perspektive:
        v = P - np.asarray(kamera.ziel, float)
        return (cx + kamera.skala * (v @ r), cy - kamera.skala * (v @ u),
                np.ones(len(P), dtype=bool))
    v = P - np.asarray(kamera.auge(), float)
    z = v @ f
    ok = z > kamera.abstand * 0.02
    k = kamera.skala * kamera.abstand / np.where(ok, z, 1.0)
    return cx + k * (v @ r), cy - k * (v @ u), ok


RASTER_PX = 48.0


def _tri_raster(tris):
    """Screen grid over the triangle boxes: ({cell: [index]}, [index without box]). Finds the
    triangles that can hide an edge without testing all of them (large models)."""
    zellen, ohne = {}, []
    for n, (_t, bb) in enumerate(tris):
        if bb is None:
            ohne.append(n)
            continue
        for cxi in range(int(bb[0] // RASTER_PX) - 0, int(bb[2] // RASTER_PX) + 1):
            for cyi in range(int(bb[1] // RASTER_PX), int(bb[3] // RASTER_PX) + 1):
                zellen.setdefault((cxi, cyi), []).append(n)
    return zellen, ohne


def _clip_box_np(x1, y1, x2, y2, BB):
    """Vectorised _clip_box for the boxes BB (k, 4): (ta, tb, valid)."""
    k = len(BB)
    ta, tb = np.zeros(k), np.ones(k)
    gut = np.ones(k, dtype=bool)
    for a, d, lo, hi in ((x1, x2 - x1, BB[:, 0], BB[:, 2]), (y1, y2 - y1, BB[:, 1], BB[:, 3])):
        if abs(d) < 1e-12:
            gut &= ~((a < lo) | (a > hi))
            continue
        t0, t1 = (lo - a) / d, (hi - a) / d
        ta = np.maximum(ta, np.minimum(t0, t1))
        tb = np.minimum(tb, np.maximum(t0, t1))
    return ta, tb, gut & (ta <= tb)


def _sichtbarkeit(netze, tris, kamera, cx, cy, rad, proben, min_px, raster=None):
    """Visible / hidden parts of the edges of `netze` against the occluders `tris`.
    -> (sichtbar, verdeckt): polylines [(sx, sy), ...] in pixels.
    The ray tests of all samples of an edge against all candidate triangles run as numpy arrays."""
    if raster is None and len(tris) > 60:
        raster = _tri_raster(tris)
    r, u, f = kamera.basis()
    eye = kamera.auge()
    F = np.asarray(f, float)
    if tris:
        T = np.asarray([t for t, _bb in tris], dtype=float)
        TA = T[:, 0]
        E1 = T[:, 1] - TA
        E2 = T[:, 2] - TA
        BB = np.array([bb if bb is not None else (np.nan,) * 4 for _t, bb in tris], dtype=float)
        # per triangle: plane normal and the barycentric gradients, so a ray test is only dot
        # products (matrix products for all samples x triangles at once)
        NN = np.cross(E1, E2)
        n2 = (NN * NN).sum(axis=1)
        gut_t = n2 > 0.0
        inv_n2 = 1.0 / np.where(gut_t, n2, 1.0)
        G1 = np.cross(NN, E1) * inv_n2[:, None]          # v = (H - A) . G1
        G2 = np.cross(E2, NN) * inv_n2[:, None]          # u = (H - A) . G2
        NA = (NN * TA).sum(axis=1)
        AG1 = (TA * G1).sum(axis=1)
        AG2 = (TA * G2).sum(axis=1)
        # one row per triangle: box | N | G1 | G2 | N.A, A.G1, A.G2 | usable  (one fancy index per edge)
        PK = np.hstack([BB, NN, G1, G2, NA[:, None], AG1[:, None], AG2[:, None], gut_t[:, None]])
    sicht, verdeckt = [], []
    for nz in netze:
        for (i, j) in nz.kanten:
            p, q = nz.punkte[i], nz.punkte[j]
            seg = kamera.proj_segment(p, q, cx, cy)
            if seg is None:
                continue
            (x1, y1), (x2, y2) = seg
            laenge = math.hypot(x2 - x1, y2 - y1)
            if laenge < 0.5:                         # edge seen end-on: nothing to draw
                continue
            n = max(1, min(proben, int(laenge / min_px) + 1))
            if not tris:
                sicht.append([(x1, y1), (x2, y2)])
                continue
            # only triangles whose screen box touches the edge can hide a part of it
            ex0, ex1 = min(x1, x2) - 1, max(x1, x2) + 1
            ey0, ey1 = min(y1, y2) - 1, max(y1, y2) + 1
            if raster is not None and (ex1 - ex0) * (ey1 - ey0) < 4e8:
                zellen, ohne = raster
                nums = set(ohne)
                for cxi in range(int(ex0 // RASTER_PX), int(ex1 // RASTER_PX) + 1):
                    for cyi in range(int(ey0 // RASTER_PX), int(ey1 // RASTER_PX) + 1):
                        nums.update(zellen.get((cxi, cyi), ()))
                idx = np.fromiter(sorted(nums), dtype=np.intp, count=len(nums))
            else:
                idx = np.arange(len(tris))
            pk = PK[idx]
            b = pk[:, :4]
            with np.errstate(invalid="ignore"):          # boxes of triangles behind the camera are NaN: kept
                weg = (b[:, 2] < ex0) | (b[:, 0] > ex1) | (b[:, 3] < ey0) | (b[:, 1] > ey1)
            if weg.any():
                pk = pk[~weg]
            kBB = pk[:, :4]
            nk = len(pk)
            kN, kG1, kG2 = pk[:, 4:7], pk[:, 7:10], pk[:, 10:13]
            kNA, kAG1, kAG2, kgut = pk[:, 13], pk[:, 14], pk[:, 15], pk[:, 16] > 0.5
            pa = np.asarray(p, float)
            qp = np.asarray(q, float) - pa

            def frei_viele(ts):
                """Per parameter: 1 = visible, 0 = hidden, -1 = not computable."""
                ts = np.asarray(ts, dtype=float)
                if nk == 0:
                    kette = [ts]
                else:                                    # keep the m x k work arrays small
                    teil = max(1, int(400000 // nk))
                    kette = [ts[a:a + teil] for a in range(0, len(ts), teil)]
                erg = []
                for tt_ in kette:
                    P = pa + qp * tt_[:, None]
                    ax, ay, ok = _proj_np(kamera, P, cx, cy)
                    if kamera.perspektive:
                        O = np.broadcast_to(np.asarray(eye, float), P.shape)
                    else:
                        O = P - F * rad
                    D = P - O
                    ok = ok & (np.sqrt((D * D).sum(axis=1)) >= 1e-9)
                    verd = np.zeros(len(P), dtype=bool)
                    if nk:
                        with np.errstate(invalid="ignore", divide="ignore"):
                            # a triangle whose screen box does not contain the sample cannot cover it:
                            # only these (sample, triangle) pairs get the ray test
                            innen = ~((ax[:, None] < kBB[None, :, 0] - 1) | (ax[:, None] > kBB[None, :, 2] + 1)
                                      | (ay[:, None] < kBB[None, :, 1] - 1) | (ay[:, None] > kBB[None, :, 3] + 1))
                            si, ti = np.nonzero(innen)
                            if len(si):
                                Op, Dp = O[si], D[si]
                                Np, G1p, G2p = kN[ti], kG1[ti], kG2[ti]
                                dn = (Dp * Np).sum(axis=1)                       # N . D  (= -det)
                                gueltig = (np.abs(dn) >= 1e-12) & kgut[ti]
                                tt = (kNA[ti] - (Op * Np).sum(axis=1)) / np.where(gueltig, dn, 1.0)
                                uu = (Op * G2p).sum(axis=1) + tt * (Dp * G2p).sum(axis=1) - kAG2[ti]
                                vv = (Op * G1p).sum(axis=1) + tt * (Dp * G1p).sum(axis=1) - kAG1[ti]
                                treffer = (gueltig & (uu >= -1e-9) & (uu <= 1 + 1e-9) & (vv >= -1e-9)
                                           & (uu + vv <= 1 + 1e-9) & (tt > 1e-6) & (tt < 1.0 - 1e-4))
                                verd[si[treffer]] = True
                    erg.append(np.where(ok, np.where(verd, 0, 1), -1))
                return np.concatenate(erg)

            def frei(t):
                return int(frei_viele([t])[0])

            # samples: slightly inside both ends plus the middle of n equal parts; the ends are sampled too,
            # so a piece shorter than half a sample distance that is hidden (e.g. where one duct butts
            # against another) is not drawn
            e_ = min(0.25, 2.0 / laenge)             # 2 pixels inside the end
            ts = [e_] + [(k + 0.5) / n for k in range(n)] + [1.0 - e_]
            # extra samples where another body can cover the edge on the screen (union of the screen boxes
            # of the candidate triangles): a narrow body (e.g. a 50 mm duct) between two regular samples
            # would otherwise be overlooked. Outside these ranges nothing can hide the edge.
            mit_box = ~np.isnan(kBB[:, 0])
            if mit_box.any():
                ta, tb, gut = _clip_box_np(x1, y1, x2, y2, kBB[mit_box])
                gut &= (tb - ta) > 1e-6
                ta, tb = ta[gut], tb[gut]
                if len(ta):
                    o_ = np.argsort(ta, kind="stable")
                    ta, tb = ta[o_], tb[o_]
                    hoch = np.maximum.accumulate(tb)                  # union of the ranges
                    anfang = np.concatenate(([True], ta[1:] > hoch[:-1]))
                    ende = np.concatenate((anfang[1:], [True]))
                    ua, ub = ta[anfang], hoch[ende]
                    gesamt = float((ub - ua).sum()) * laenge
                    schritt = max(5.0, gesamt / 160.0)           # at most ~160 extra samples per edge
                    m = ((ub - ua) * laenge / schritt).astype(int) + 1
                    start = np.repeat(ua, m)
                    breit = np.repeat(ub - ua, m)
                    mm = np.repeat(m, m)
                    j = np.arange(len(mm)) - np.repeat(np.cumsum(m) - m, m)
                    extra = start + breit * (j + 0.5) / mm
                    extra = extra[(extra > e_) & (extra < 1.0 - e_)]
                    ts = sorted(set(ts + extra.tolist()))
            tsa = np.asarray(ts, dtype=float)
            zust = frei_viele(tsa)
            grenzen = np.concatenate(([0.0], (tsa[1:] + tsa[:-1]) / 2, [1.0]))
            # refine the switch between two samples (bisection) where visible meets hidden
            for k in (np.nonzero((zust[1:] != zust[:-1]) & (zust[1:] >= 0) & (zust[:-1] >= 0))[0] + 1).tolist():
                lo, hi = ts[k - 1], ts[k]
                zl = int(zust[k - 1])
                for _ in range(8):
                    mi = (lo + hi) / 2
                    zm = frei(mi)
                    if zm < 0:
                        break
                    if zm == zl:
                        lo = mi
                    else:
                        hi = mi
                grenzen[k] = (lo + hi) / 2
            # runs of equal state -> one straight piece each (not computable samples are skipped)
            gut = np.nonzero(zust >= 0)[0]
            if len(gut):
                zg = zust[gut]
                wechsel = np.nonzero(zg[1:] != zg[:-1])[0] + 1
                anf = np.concatenate(([0], wechsel))
                end = np.concatenate((wechsel, [len(gut)])) - 1
                for a_, e2 in zip(anf.tolist(), end.tolist()):
                    t0, t1 = grenzen[gut[a_]], grenzen[gut[e2] + 1]
                    stuck = [(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0),
                             (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1)]
                    (sicht if zg[a_] == 1 else verdeckt).append(stuck)
    return sicht, verdeckt


def _strahl_laenge(netze, kamera):
    """Ray length for the parallel projection: beyond all geometry."""
    alle = [p for nz in netze for p in nz.punkte]
    if alle:
        return max(v_len(v_sub(p, kamera.ziel)) for p in alle) + kamera.abstand
    return kamera.abstand


def sichtbare_linien(netze, kamera, cx, cy, proben=14, min_px=10.0, zeichnen=None):
    """Hidden-line removal for a list of Netz objects.
    -> (sichtbar, verdeckt): lists of polylines [(sx, sy), ...] in pixels."""
    tris = _tris_vorbereiten(netze, kamera, cx, cy)
    rad = _strahl_laenge(netze, kamera)
    zu = [nz for nz in netze if zeichnen is None or id(nz) in zeichnen]
    return _sichtbarkeit(zu, tris, kamera, cx, cy, rad, proben, min_px)


def sichtbare_linien_je(gruppen, kamera, cx, cy, proben=10, min_px=14.0, offen=None):
    """Hidden-line removal for several objects at once (every object keeps its own
    colour when drawn). gruppen: [(key, [Netz, ...]), ...]; all meshes hide each other.
    offen: {id(Netz): direction} for hollow bodies with an open side.
    -> {key: (sichtbar, verdeckt)}; polylines [(sx, sy), ...] in pixels."""
    alle = [nz for _k, netze in gruppen for nz in netze]
    tris = _tris_vorbereiten(alle, kamera, cx, cy, offen)
    rad = _strahl_laenge(alle, kamera)
    out = {}
    raster = _tri_raster(tris) if len(tris) > 60 else None
    for key, netze in gruppen:
        s, v = _sichtbarkeit(netze, tris, kamera, cx, cy, rad, proben, min_px, raster)
        a, b = out.get(key, ([], []))
        out[key] = (a + s, b + v)
    return out


# --------------------------------------------------------------------------
# Picking
# --------------------------------------------------------------------------
def abstand_punkt_segment(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    if l2 < 1e-12:
        return math.hypot(px - a[0], py - a[1])
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / l2))
    return math.hypot(px - (a[0] + t * dx), py - (a[1] + t * dy))


def abstand_zu_netz(netz, kamera, cx, cy, mx, my):
    """Smallest screen distance (pixels) from (mx, my) to the edges of the mesh."""
    best = None
    for (i, j) in netz.kanten:
        seg = kamera.proj_segment(netz.punkte[i], netz.punkte[j], cx, cy)
        if seg is None:
            continue
        d = abstand_punkt_segment(mx, my, seg[0], seg[1])
        if best is None or d < best:
            best = d
    return best


# --------------------------------------------------------------------------
# View cube
# --------------------------------------------------------------------------
WUERFEL_FLAECHEN = {          # view name -> (outward normal, 4 corners)
    "oben":   ((0, 0, 1),  [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    "unten":  ((0, 0, -1), [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]),
    "vorne":  ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
    "hinten": ((0, 1, 0),  [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)]),
    "rechts": ((1, 0, 0),  [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]),
    "links":  ((-1, 0, 0), [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)]),
}



# Orientation of the text on a face: (right, up) in cube coordinates, so that it reads upright
# when the face is seen from outside.
WUERFEL_TEXT = {
    "vorne": ((1, 0, 0), (0, 0, 1)), "hinten": ((-1, 0, 0), (0, 0, 1)),
    "rechts": ((0, 1, 0), (0, 0, 1)), "links": ((0, -1, 0), (0, 0, 1)),
    "oben": ((1, 0, 0), (0, 1, 0)), "unten": ((1, 0, 0), (0, -1, 0)),
}


WUERFEL_MIN_YAW = 30.0            # at least this far from an exact front / side view (degrees)
WUERFEL_MIN_NICK = 28.0           # at least this much tilt from the side
WUERFEL_MAX_NICK = 58.0           # from above / below: no steeper than this


def wuerfel_kamera(kamera):
    """Camera the cube is drawn with: turned further than the real view so that three faces of
    a good size can always be seen and clicked, even in an exact front, side or top view."""
    yaw = kamera.yaw
    d = (yaw + 45.0) % 90.0 - 45.0              # distance to the nearest axis view: -45 .. 45
    if abs(d) < WUERFEL_MIN_YAW:
        yaw += (WUERFEL_MIN_YAW if d >= 0 else -WUERFEL_MIN_YAW) - d
    p = kamera.pitch
    if p >= 0:
        p = max(WUERFEL_MIN_NICK, min(WUERFEL_MAX_NICK, p))
    else:
        p = min(-WUERFEL_MIN_NICK, max(-WUERFEL_MAX_NICK, p))
    return Kamera(yaw=yaw, pitch=p)


def wuerfel_zeichnung(kamera, mx, my, groesse):
    """View cube centred at (mx, my) with half edge `groesse` pixels.
    -> [(name, [(x, y)...], (tx, ty), sichtbarkeit)] back to front; only
    faces turned towards the viewer are returned."""
    r, u, f = wuerfel_kamera(kamera).basis()
    zum_auge = v_mul(f, -1.0)
    s = groesse / math.sqrt(3.0)
    out = []
    for name, (nrm, ecken) in WUERFEL_FLAECHEN.items():
        q = v_dot(nrm, zum_auge)
        if q <= 0.02:
            continue
        pts = [(mx + s * v_dot(e, r), my - s * v_dot(e, u)) for e in ecken]
        c = (sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4)
        out.append((name, pts, c, q))
    out.sort(key=lambda t: t[3])
    return out


def abgerundet(pts, anteil=0.2, n=5):
    """Polygon with rounded corners (quadratic curves); `anteil` = share of the edge length."""
    out = []
    k = len(pts)
    for i in range(k):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % k]
        a = (p1[0] + (p0[0] - p1[0]) * anteil, p1[1] + (p0[1] - p1[1]) * anteil)
        b = (p1[0] + (p2[0] - p1[0]) * anteil, p1[1] + (p2[1] - p1[1]) * anteil)
        for j in range(n + 1):
            t = j / n
            out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * p1[0] + t * t * b[0],
                        (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * p1[1] + t * t * b[1]))
    return out


def wuerfel_schrift(kamera, name, text, mx, my, groesse):
    """Poly-lines of `text` as if printed on the cube face `name` (turned and foreshortened
    with the face) -> [[(x, y), ...]] or None when the font has no glyph for a character."""
    from katiecad.model import strichschrift
    if not strichschrift.hat_glyphen(text):
        return None
    breite = strichschrift.text_breite(text, strichschrift.KAPPE)
    if breite <= 0:
        return []
    linien = strichschrift.text_zuege(text, strichschrift.KAPPE)
    nrm, _e = WUERFEL_FLAECHEN[name]
    rechts, oben = WUERFEL_TEXT[name]
    r, u, _f = wuerfel_kamera(kamera).basis()
    s = groesse / math.sqrt(3.0)
    k = min(1.5 / breite, 0.68 / 6.0)    # at most 75 % of the face wide and 34 % high (face = 2)
    out = []
    for zug in linien:
        pts = []
        for px, py in zug:
            tx = (px - breite / 2.0) * k
            ty = (py - 3.0) * k
            p = tuple(nrm[i] + rechts[i] * tx + oben[i] * ty for i in range(3))
            pts.append((mx + s * v_dot(p, r), my - s * v_dot(p, u)))
        out.append(pts)
    return out


def punkt_in_polygon(px, py, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def wuerfel_treffer(kamera, mx, my, groesse, px, py):
    """Name of the cube face under (px, py) or None."""
    for name, pts, _c, _q in reversed(wuerfel_zeichnung(kamera, mx, my, groesse)):
        if punkt_in_polygon(px, py, pts):
            return name
    return None


# Rings around the view cube: a horizontal one (turns the view around the vertical axis) and a
# vertical one (tilts it). Both are drawn as flat ellipses on the screen, so they can always be
# reached; the near half is drawn bright, the far half dim.
RING_FAKTOR = 1.5             # ring radius in cube half edges
RING_FLACH = 0.34             # minor / major axis of the ellipses


def wuerfel_ringe(mx, my, groesse):
    """-> {name: (mx, my, rx, ry)}; "wagerecht" turns (yaw), "senkrecht" tilts (pitch)."""
    rad = groesse * RING_FAKTOR
    return {"wagerecht": (mx, my, rad, rad * RING_FLACH),
            "senkrecht": (mx, my, rad * RING_FLACH, rad)}


def ring_punkte(ring, n=72):
    """Points of a ring -> [(x, y, near)]; near = nearer half (below / right of the centre)."""
    mx, my, rx, ry = ring
    out = []
    for i in range(n + 1):
        t = 2.0 * math.pi * i / n
        x, y = mx + rx * math.cos(t), my + ry * math.sin(t)
        out.append((x, y, (math.sin(t) >= 0) if rx > ry else (math.cos(t) >= 0)))
    return out


def ring_winkel(ring, x, y):
    """Angle (degrees) of the point (x, y) on the ellipse; screen y points down."""
    mx, my, rx, ry = ring
    return math.degrees(math.atan2((y - my) / ry, (x - mx) / rx))


def ring_abstand(ring, x, y):
    """Distance in pixels from (x, y) to the ring line."""
    best = None
    for px, py, _n in ring_punkte(ring, 90):
        d = math.hypot(px - x, py - y)
        if best is None or d < best:
            best = d
    return best


# order of the right-click menu of the cube: standard views, then the 45 degree views
MENUE_ANSICHTEN = ("oben", "unten", "rechts", "links", "vorne", "hinten", "-",
                   "iso_so", "iso_sw", "iso_no", "iso_nw")

KUGEL_R = 5.0                 # radius of the balls on the rings (pixels)

# the view the cube rings lead to, view name -> ball position (rings are flat ellipses)
KUGEL_ANSICHTEN = ("rechts", "links", "oben", "unten")


def wuerfel_kugeln(mx, my, groesse):
    """Balls on the rings: right / left on the horizontal, top / bottom on the vertical ring
    -> {view name: (x, y)}; a click on one leads exactly to that view."""
    rad = groesse * RING_FAKTOR
    return {"rechts": (mx + rad, my), "links": (mx - rad, my),
            "oben": (mx, my - rad), "unten": (mx, my + rad)}


def kugel_treffer(mx, my, groesse, x, y, toleranz=KUGEL_R + 4.0):
    """Name of the ball under (x, y) or None."""
    best, name = toleranz, None
    for k, (kx, ky) in wuerfel_kugeln(mx, my, groesse).items():
        d = math.hypot(x - kx, y - ky)
        if d <= best:
            best, name = d, k
    return name


def ring_treffer(mx, my, groesse, x, y, toleranz=7.0):
    """Name of the ring under (x, y) or None."""
    best, name = toleranz, None
    for k, ring in wuerfel_ringe(mx, my, groesse).items():
        d = ring_abstand(ring, x, y)
        if d <= best:
            best, name = d, k
    return name


def ring_drehen(name, yaw, pitch, w0, w1):
    """New (yaw, pitch) when the pointer moves on the ring from angle w0 to w1 (degrees); the
    ring follows the pointer one to one."""
    d = (w1 - w0 + 180.0) % 360.0 - 180.0
    if name == "wagerecht":
        return (yaw + d) % 360.0, pitch
    return yaw, max(-90.0, min(90.0, pitch + d))


def ring_schritt(ring, x, y, name):
    """Key of the 90 / 45 degree step for a plain click on a ring: right / left half of the
    horizontal ring, upper / lower half of the vertical ring."""
    mx, my = ring[0], ring[1]
    if name == "wagerecht":
        return "rechts" if x >= mx else "links"
    return "oben" if y <= my else "unten"


# --------------------------------------------------------------------------
# Work planes ("Ebene"): 9-tuple (ox, oy, oz,  ux, uy, uz,  vx, vy, vz);
# the normal is w = u x v. Local (x, y, z) -> world  o + x u + y v + z w.
# --------------------------------------------------------------------------
BODEN_EBENE = (0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0)


def ebene_basis(e):
    u = (e[3], e[4], e[5]); v = (e[6], e[7], e[8])
    return u, v, v_cross(u, v)


def ebene_punkt(e, x, y, z=0.0):
    u, v, w = ebene_basis(e)
    return (e[0] + x * u[0] + y * v[0] + z * w[0],
            e[1] + x * u[1] + y * v[1] + z * w[1],
            e[2] + x * u[2] + y * v[2] + z * w[2])


def ebene_lokal(e, p):
    u, v, w = ebene_basis(e)
    d = (p[0] - e[0], p[1] - e[1], p[2] - e[2])
    return (v_dot(d, u), v_dot(d, v), v_dot(d, w))


def netz_abbilden(nz, e):
    """Copy of mesh `nz` (local coordinates) mapped into the world via plane `e`."""
    out = Netz()
    out.punkte = [ebene_punkt(e, *p) for p in nz.punkte]
    out.kanten = list(nz.kanten)
    out.flaechen = [list(f) for f in nz.flaechen]
    return out


def ebene_von_flaeche(pts, zentrum):
    """Work plane of a planar face (list of 3D points); the normal points away
    from `zentrum` (the centre of the body)."""
    n = v_norm(_flaechen_normale(pts))
    if v_len(n) < 1e-12:
        return None
    mitte = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts),
             sum(p[2] for p in pts) / len(pts))
    if v_dot(n, v_sub(mitte, zentrum)) < 0:
        n = v_mul(n, -1.0)
    # u: first edge of the face, made perpendicular to n
    u = None
    for i in range(len(pts)):
        d = v_sub(pts[(i + 1) % len(pts)], pts[i])
        d = v_sub(d, v_mul(n, v_dot(d, n)))
        if v_len(d) > 1e-9:
            u = v_norm(d)
            o = pts[i]
            break
    if u is None:
        return None
    v = v_cross(n, u)
    return (o[0], o[1], o[2], u[0], u[1], u[2], v[0], v[1], v[2])


def strahl_auf_ebene(e, o, d):
    """Local (x, y) where the ray o + t d (t > 0) meets the plane, or None."""
    u, v, w = ebene_basis(e)
    nenner = v_dot(d, w)
    if abs(nenner) < 1e-9:
        return None
    t = v_dot(v_sub((e[0], e[1], e[2]), o), w) / nenner
    if t <= 0:
        return None
    p = v_add(o, v_mul(d, t))
    l = ebene_lokal(e, p)
    return (l[0], l[1])


def flaeche_treffer(nz, o, d):
    """Nearest face of mesh `nz` hit by the ray -> (t, face_index) or None."""
    best = None
    for fi, fl in enumerate(nz.flaechen):
        pts = [nz.punkte[i] for i in fl]
        for (i, j, k) in triangulieren(pts):
            t = _strahl_dreieck(o, d, (pts[i], pts[j], pts[k]))
            if t is not None and t > 1e-6 and (best is None or t < best[0]):
                best = (t, fi)
    return best
