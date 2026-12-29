# -*- coding: utf-8 -*-
"""
katiecad/model/szene3d.py - Scene logic of the 3D wireframe view (NO Tkinter).

Collects the 3D bodies and the flat 2D drawing of a sheet, picks objects,
and does the maths of the 3D manipulator (X/Y/Z arrows).
"""

import copy
import math
import re

from katiecad.model.core import (Wand, Oeffnung, Decke, Treppe, Dach, Koerper3D, Gruppe3D, Skizze3D, Bemassung3D, Text3D, Linie, Rechteck,
                                 Polylinie, Kreis, Bogen, Ellipse, ZUSAMMENGESETZT, bogen_punkte,
                                 bogen_sweep, profil_aus_element, extrusion)
from katiecad.model import geom3d as G
from katiecad.model import dachkappen as DK
from katiecad.model.hutschiene import HOEHE as HUT_HOEHE, hutschiene_fangpunkte, ist_hutschiene
from katiecad.model.core import G_dot_tiefe as core_dot_tiefe

KOERPER_TYPEN = (Koerper3D, Gruppe3D)


RAUM_TYPEN = (Koerper3D, Gruppe3D, Skizze3D, Bemassung3D, Text3D)


def ist_3d(el):
    return isinstance(el, KOERPER_TYPEN)


LUFT_FLUEGEL = 15.0                                  # gap between leaf / pane and the reveal (mm)
FLUEGEL_DICKE = {"tuer": 40.0, "fenster": 30.0}     # thickness of the door leaf / window pane (3D)


def _wand_sig(el):
    if isinstance(el, Wand):
        return (tuple(tuple(p) for p in el.punkte), el.geschlossen, el.dicke, el.ausrichtung,
                el.hoehe, tuple(tuple(o) for o in getattr(el, "_oeff3", [])), el._zbasis,
                tuple((tuple(tuple(round(c, 1) for c in p) for p in q), h)
                      for q, h in zip(getattr(el, "_abzug", []), getattr(el, "_abzug_h", []))),
                tuple(r[0] for r in getattr(el, "_dach", [])), bool(getattr(el, "dach_kappen", True)),
                tuple((tuple(tuple(round(c, 1) for c in p) for p in q), a,
                       tuple(round(v, 6) for v in b) if isinstance(b, (tuple, list)) else b)
                      for q, a, b in getattr(el, "_abzug3", [])))
    if isinstance(el, Decke):
        return (tuple(tuple(p) for p in el.punkte), el.art, el.dicke, el.hoehe, el._zbasis,
                tuple(tuple(tuple(p) for p in l) for l in getattr(el, "_aussparungen", [])))
    if isinstance(el, Dach):
        return (tuple(tuple(p) for p in el.punkte), el.neigung, el.spitz, el.firsthoehe, el.traufe,
                tuple(el.giebel), el._zbasis)
    if isinstance(el, Treppe):
        return (el.x, el.y, el.winkel, el.art, el.breite, el.hoehe, el.steigungen, el.auftritt,
                el.dicke, el.bauweise, el.richtung, el.auge, el.r_innen, el.drehwinkel, el._zbasis,
                el.gelaender, el.gelaender_hoehe, el.wangen)
    return (el.x, el.y, el.winkel, el.breite, el.hoehe, el.bruestung, el.dicke, el.ausrichtung, el._zbasis,
            el.art, tuple(el._lage()), el.modell, el.spiegeln, el.umkehren, el.anteil)


def virtuelle_netze(el):
    """Meshes of the building elements that are solids in the 3D view only: a wall (with its
    height, open at doors / windows) and the door leaf / window pane. [] for everything else.
    Computed from the plan data (nothing is saved), cached on the element."""
    if isinstance(el, (Wand, Decke, Treppe, Dach)):
        quads = None
    elif isinstance(el, Oeffnung) and el.art != "durchbruch":
        quads = None
    else:
        return []
    sig = _wand_sig(el)
    c = getattr(el, "_netz3d", None)
    if c is not None and c[0] == sig:
        return c[1]
    netze = []
    if isinstance(el, Wand):
        zb = el._zbasis
        netze = wand_netze([(q, a + zb, DK.hoehe_verschoben(b, zb)) for q, a, b in el.stuecke3d()
                            if isinstance(b, (tuple, list)) or b - a > 1e-6],
                           [(q, h[0], h[1]) for q, h in zip(getattr(el, "_abzug", []),
                                                            getattr(el, "_abzug_h", []))
                            if h is not None]
                           + [(q, a + zb, DK.hoehe_verschoben(b, zb))
                              for q, a, b in getattr(el, "_abzug3", [])])
    elif isinstance(el, Treppe):
        zb = el._zbasis
        netze = wand_netze([(q, a + zb, b + zb) for q, a, b in el.stuecke3d()])
        netze += gelaender_netze(el, zb)
    elif isinstance(el, Dach):
        netze = dach_netze(el)
    elif isinstance(el, Decke):
        if len(el.punkte) >= 3:
            za, zb = el.z_bereich()
            if getattr(el, "_aussparungen", None):
                netze = [platte_netz([tuple(p) for p in el.punkte], el._aussparungen, za, zb)]
            else:
                netze = [Koerper3D("prisma", profil=[tuple(p) for p in el.punkte], z0=za,
                                   hoehe=zb - za).netz()]
    else:
        cx, cy, ux, uy, ol, orr = el._lage()
        nx, ny = -uy, ux
        h = max(1.0, el.breite / 2.0 - LUFT_FLUEGEL)  # a little air at the reveals: the outline of
        hz = max(1.0, el.hoehe - LUFT_FLUEGEL)         # the leaf stays visible in the opening
        q = (ol - orr) / 2.0                         # middle of the wall thickness
        d = FLUEGEL_DICKE.get(el.art, 30.0) / 2.0

        def pt(s, w):
            return (cx + ux * s + nx * (q + w), cy + uy * s + ny * (q + w))

        z0 = el._zbasis + el.bruestung + (LUFT_FLUEGEL if el.bruestung > 0 else 0.0)
        hh = hz - (LUFT_FLUEGEL if el.bruestung > 0 else 0.0)
        for quad in _fluegel_quads(el, pt, q, ol, orr, h, d):
            netze.append(Koerper3D("prisma", profil=quad, z0=z0, hoehe=hh).netz())
    el._netz3d = (sig, netze)
    return netze


def _fluegel_quads(el, pt, qm, ol, orr, h, d):
    """Plan outlines of the leaves for the 3D view. Windows and the roller shutter: one closed
    pane. Doors: the leaves are shown OPEN (90 degrees, towards the swing side, like the arc in
    the plan) so that direction and space needed can be judged; a sliding door is pushed aside
    in front of the wall. pt(s, w) = point at s along the wall and w across it from the wall
    middle (qm); h = half width, d = half thickness."""
    if el.art != "tuer" or el.modell == "rolltor":
        return [[pt(-h, -d), pt(h, -d), pt(h, d), pt(-h, d)]]
    seite = -1.0 if el.umkehren else 1.0
    flaeche = (ol if seite > 0 else -orr) - qm                   # wall face on the swing side (relative to qm)
    if el.modell == "schiebe":
        ri = 1.0 if el.spiegeln else -1.0
        w0 = flaeche + seite * 25.0                              # a little in front of the wall face
        w1 = w0 + seite * 2 * d
        s0, s1 = -h + ri * 2 * h, h + ri * 2 * h
        return [[pt(s0, w0), pt(s1, w0), pt(s1, w1), pt(s0, w1)]]

    def offen(sh, richtung, b):
        """Leaf hinged at sh, opened by 90 degrees to the swing side (its edge on the jamb)."""
        b = max(1.0, b - LUFT_FLUEGEL)
        t = 2 * d
        ende = flaeche + seite * b                               # tip like the arc in the plan (from the wall face)
        return [pt(sh, 0.0), pt(sh + richtung * t, 0.0),
                pt(sh + richtung * t, ende), pt(sh, ende)]
    H = el.breite / 2.0
    if el.modell == "doppel":
        return [offen(-H, 1, el.breite / 2.0), offen(H, -1, el.breite / 2.0)]
    if el.modell == "doppel_ungleich":
        gross = el.breite * el.anteil
        klein = el.breite - gross
        if el.spiegeln:
            return [offen(H, -1, gross), offen(-H, 1, klein)]
        return [offen(-H, 1, gross), offen(H, -1, klein)]
    sh = H if el.spiegeln else -H
    return [offen(sh, -1 if sh > 0 else 1, el.breite)]


def dach_netze(el):
    """Roof surface as one mesh: the faces are triangles (hidden-line), the edges are the
    outline of every roof face (eaves, ridges, hips, valleys, gable edges)."""
    g = el.geometrie()
    z0 = el._zbasis + el.traufe
    nz = G.Netz()
    cache = {}

    def pk(x, y, z):
        k = (round(x, 3), round(y, 3), round(z, 3))
        if k not in cache:
            cache[k] = nz.punkt((x, y, z0 + z))
        return cache[k]
    kanten = set()
    polys = [p for _e, p in g["flaechen"] if len(p) >= 3] + [p for p in (g["plateau"] or []) if len(p) >= 3]
    for poly in polys:
        idx = [pk(*q) for q in poly]
        # drop repeated points
        sauber = [i for k, i in enumerate(idx) if i != idx[k - 1]]
        if len(sauber) < 3:
            continue
        for a, b, c in G.triangulieren([nz.punkte[i] for i in sauber]):
            nz.flaeche([sauber[a], sauber[b], sauber[c]])
        for k in range(len(sauber)):
            a, b = sauber[k], sauber[(k + 1) % len(sauber)]
            kanten.add((min(a, b), max(a, b)))
    for a, b in sorted(kanten):
        nz.kante(a, b)
    return [nz] if nz.punkte else []


def _flaeche2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2.0


def _schneidet(a, b, c, d):
    """Do the open segments ab and cd cross (properly)?"""
    d1 = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d2 = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
    d3 = (d[0] - c[0]) * (a[1] - c[1]) - (d[1] - c[1]) * (a[0] - c[0])
    d4 = (d[0] - c[0]) * (b[1] - c[1]) - (d[1] - c[1]) * (b[0] - c[0])
    return d1 * d2 < -1e-9 and d3 * d4 < -1e-9


def _bruecke_frei(poly, oj, h, kanten, punkte):
    """May the hole corner `h` be joined to the corner number `oj` of the counter-clockwise
    polygon `poly`? The bridge has to start into the inside of the polygon (a corner that occurs
    several times has one inside per occurrence) and must not cross or touch anything."""
    p, v, n = poly[oj - 1], poly[oj], poly[(oj + 1) % len(poly)]
    dx, dy = h[0] - v[0], h[1] - v[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-9:
        return False
    links_p = (v[0] - p[0]) * dy - (v[1] - p[1]) * dx > 1e-9
    links_n = (n[0] - v[0]) * dy - (n[1] - v[1]) * dx > 1e-9
    konvex = (v[0] - p[0]) * (n[1] - v[1]) - (v[1] - p[1]) * (n[0] - v[0]) > 0
    if not ((links_p and links_n) if konvex else (links_p or links_n)):
        return False
    if any(_schneidet(v, h, c, d) for c, d in kanten):
        return False
    for q in punkte:                                     # a corner exactly on the bridge
        t = ((q[0] - v[0]) * dx + (q[1] - v[1]) * dy) / ln
        if 1e-9 < t < ln - 1e-9 and abs((q[0] - v[0]) * dy - (q[1] - v[1]) * dx) / ln < 1e-9:
            return False
    return True


def _ohr_dreiecke(poly):
    """Ear clipping of a counter-clockwise polygon that may contain duplicated points (a
    polygon with holes joined by bridges). -> [(p, q, r)] as coordinates."""
    pts = list(poly)
    out = []
    schutz = 0
    while len(pts) > 3 and schutz < 20 * len(poly) ** 2:
        schutz += 1
        n = len(pts)
        gefunden = False
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            kr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if kr <= 1e-9:
                continue
            ok = True
            for p in pts:
                if p in (a, b, c):
                    continue
                d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
                d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
                if d1 >= -1e-9 and d2 >= -1e-9 and d3 >= -1e-9:
                    ok = False
                    break
            if ok:
                out.append((a, b, c))
                del pts[i]
                gefunden = True
                break
        if not gefunden:                                 # only a corner without area is left over?
            for i in range(n):
                a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
                if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) <= 1e-9:
                    del pts[i]
                    gefunden = True
                    break
        if not gefunden:
            break
    if len(pts) == 3:
        out.append(tuple(pts))
    elif len(pts) > 3:                                   # fallback: fan
        out.extend((pts[0], pts[j], pts[j + 1]) for j in range(1, len(pts) - 1))
    return out


def platte_netz(aussen, loecher, z0, z1):
    """Slab (outline `aussen`, holes `loecher` = [[(x, y)]], from z0 to z1) as one mesh: only the
    real edges (outline, hole edges, vertical edges); the faces are triangles for hidden-line."""
    aussen = list(aussen) if _flaeche2(aussen) > 0 else list(reversed(aussen))
    loecher = [list(l) if _flaeche2(l) < 0 else list(reversed(l)) for l in loecher if len(l) >= 3]
    poly = list(aussen)
    rest = list(loecher)
    # join the holes to the outline with a bridge (keyhole); a hole that is hidden behind
    # another one waits until that one has been joined
    alle = [aussen] + loecher
    kanten = [(pl[i], pl[(i + 1) % len(pl)]) for pl in alle for i in range(len(pl))]
    punkte = [p for pl in alle for p in pl]
    while rest:
        wahl = None
        for k, h in enumerate(rest):
            paare = sorted((math.hypot(hp[0] - op[0], hp[1] - op[1]), hi, oj)
                           for hi, hp in enumerate(h) for oj, op in enumerate(poly))
            for _d, hi, oj in paare:
                if _bruecke_frei(poly, oj, h[hi], kanten, punkte):
                    wahl = (k, hi, oj)
                    break
            if wahl is None and k == 0:
                notfall = (0, paare[0][1], paare[0][2])
            if wahl is not None:
                break
        k, hi, oj = wahl or notfall                      # overlapping holes: nearest corners
        h = rest.pop(k)
        kanten.append((poly[oj], h[hi]))                 # later bridges must not cross this one
        poly = poly[:oj + 1] + h[hi:] + h[:hi] + [h[hi]] + poly[oj:]
    nz = G.Netz()
    idx_cache = {}

    def pk(x, y, z):
        key = (round(x, 6), round(y, 6), z)
        if key not in idx_cache:
            idx_cache[key] = nz.punkt((x, y, z))
        return idx_cache[key]
    for a, b, c in _ohr_dreiecke(poly):
        nz.flaeche([pk(*a, z1), pk(*b, z1), pk(*c, z1)])
        nz.flaeche([pk(*c, z0), pk(*b, z0), pk(*a, z0)])
    for pl in [aussen] + loecher:
        n = len(pl)
        for i in range(n):
            a, b = pl[i], pl[(i + 1) % n]
            nz.flaeche([pk(*a, z0), pk(*b, z0), pk(*b, z1), pk(*a, z1)])
            nz.kante(pk(*a, z0), pk(*b, z0))
            nz.kante(pk(*a, z1), pk(*b, z1))
            nz.kante(pk(*a, z0), pk(*a, z1))
    return nz


def balken_netz(pts, bh, dz0, dz1):
    """Beam along the 3D polyline `pts`: horizontal half width `bh`, vertical extent z + dz0 ..
    z + dz1 at every point (slanted beams, e.g. handrails and stringers). One mesh; vertical
    segments (no plan direction) are left out."""
    nz = G.Netz()
    ok = False
    for A, B in zip(pts, pts[1:]):
        dx, dy = B[0] - A[0], B[1] - A[1]
        ln = math.hypot(dx, dy)
        if ln < 1e-6:
            continue
        nx, ny = -dy / ln * bh, dx / ln * bh
        ends = []
        for P in (A, B):
            ends.append([nz.punkt((P[0] + nx, P[1] + ny, P[2] + dz0)), nz.punkt((P[0] - nx, P[1] - ny, P[2] + dz0)),
                         nz.punkt((P[0] - nx, P[1] - ny, P[2] + dz1)), nz.punkt((P[0] + nx, P[1] + ny, P[2] + dz1))])
        e0, e1 = ends
        for e in ends:
            nz.flaeche(e)
            for i in range(4):
                nz.kante(e[i], e[(i + 1) % 4])
        for i in range(4):
            j = (i + 1) % 4
            nz.flaeche([e0[i], e0[j], e1[j], e1[i]])
            nz.kante(e0[i], e1[i])
        ok = True
    return nz if ok else None


def _vereinfachen3d(pts):
    """Removes the points that lie on a straight line between their neighbours."""
    if len(pts) < 3:
        return list(pts)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - b[0], c[1] - b[1], c[2] - b[2])
        kx = u[1] * v[2] - u[2] * v[1]
        ky = u[2] * v[0] - u[0] * v[2]
        kz = u[0] * v[1] - u[1] * v[0]
        if (kx * kx + ky * ky + kz * kz) > 1e-6 * max(1.0, (u[0] ** 2 + u[1] ** 2 + u[2] ** 2) * (v[0] ** 2 + v[1] ** 2 + v[2] ** 2)) \
                or (u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) < 0:
            out.append(b)
    out.append(pts[-1])
    return out


GELAENDER_QUERSCHNITT = 50.0                         # handrail / post cross section (mm)
WANGE_DICKE = 50.0                                   # stringer thickness
WANGE_HOEHE = 250.0                                  # stringer height (below the tread level)


def gelaender_netze(t, zb):
    """Meshes of the railing (handrail, posts) and the stringers of a stair; z absolute."""
    g = t.gelaender3d()
    netze = []
    q = GELAENDER_QUERSCHNITT
    for pl in g["schienen"]:
        n = balken_netz(_vereinfachen3d([(x, y, z + zb) for x, y, z in pl]), q / 2, -q / 2, q / 2)
        if n is not None:
            netze.append(n)
    if g["pfosten"]:
        st = []
        for x, y, z0, z1 in g["pfosten"]:
            h = q / 2
            st.append(([(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], z0 + zb, z1 + zb))
        netze += wand_netze(st)
    for pl in g["wangen"]:
        n = balken_netz(_vereinfachen3d([(x, y, z + zb) for x, y, z in pl]), WANGE_DICKE / 2, -WANGE_HOEHE, 0.0)
        if n is not None:
            netze.append(n)
    return netze


def _quad_ccw(q):
    a = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))
    return list(q) if a >= 0 else list(reversed(q))


def _im_stueck(p, st):
    x, y, z = p
    q, za, zb = st
    if z < za - 1e-9 or z > DK.oberkante(zb, x, y) + 1e-9:
        return False
    pos = neg = False
    for i in range(len(q)):
        (ax, ay), (bx, by) = q[i], q[(i + 1) % len(q)]
        c = (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        pos |= c > 1e-9
        neg |= c < -1e-9
    return not (pos and neg)


def _strikt_innen(p, st, rand=0.6):
    """Point p inside the box st = (quad, z from, z to) with a margin (the faces and the top / bottom
    plane of the box count as inside only if p is clearly inside the plan outline)."""
    x, y, z = p
    q, za, zb = st
    if z < za - rand or z > DK.oberkante(zb, x, y) + rand:
        return False
    for i in range(len(q)):
        (ax, ay), (bx, by) = q[i], q[(i + 1) % len(q)]
        d = math.hypot(bx - ax, by - ay) or 1.0
        if ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / d <= rand:
            return False
    return True


def wand_netze(stuecke, abzug=None):
    """One mesh for the whole wall (all boxes) with only the REAL edges: edges inside a
    flat face (where two boxes meet in one plane) and inside the solid are left out, so the
    wall stays in one piece in the 3D view. Faces of all boxes are kept (hidden-line)."""
    if not stuecke:
        return []
    stuecke = [(_quad_ccw(q), a, b) for q, a, b in stuecke]
    # bodies of OTHER walls (same storey): edges inside them are not drawn (where a wall ends in
    # another one, its end and the top edges inside the other wall's top face stay away)
    abzug = [(_quad_ccw(q), a, b) for q, a, b in (abzug or [])]
    nz = G.Netz()
    verts = []
    kanten = []                                   # (a, b, n1, n2)
    for q, za, zb in stuecke:
        n = len(q)
        seit = []
        for i in range(n):
            (ax, ay), (bx, by) = q[i], q[(i + 1) % n]
            d = math.hypot(bx - ax, by - ay) or 1.0
            seit.append(((by - ay) / d, -(bx - ax) / d, 0.0))        # outward (counter-clockwise)
        if isinstance(zb, (tuple, list)):                  # top cut by the roof: plane z = a*x + b*y + c
            ln_ = math.sqrt(zb[0] ** 2 + zb[1] ** 2 + 1.0)
            n_oben = (-zb[0] / ln_, -zb[1] / ln_, 1.0 / ln_)
        else:
            n_oben = (0, 0, 1.0)
        for oben in (False, True):
            hz = [DK.oberkante(zb, x, y) if oben else za for x, y in q]
            idx = [nz.punkt((x, y, z)) for (x, y), z in zip(q, hz)]
            nz.flaeche(idx if oben else list(reversed(idx)))
            nv = n_oben if oben else (0, 0, -1.0)
            for i in range(n):
                kanten.append(((*q[i], hz[i]), (*q[(i + 1) % n], hz[(i + 1) % n]), nv, seit[i]))
        for i in range(n):
            ti = DK.oberkante(zb, *q[i])
            kanten.append(((*q[i], za), (*q[i], ti), seit[i - 1], seit[i]))
            j = (i + 1) % n
            tj = DK.oberkante(zb, *q[j])
            idx = [nz.punkt((*q[i], za)), nz.punkt((*q[j], za)), nz.punkt((*q[j], tj)),
                   nz.punkt((*q[i], ti))]
            nz.flaeche(idx)
        for x, y in q:
            verts.append((x, y, za))
            verts.append((x, y, DK.oberkante(zb, x, y)))
    eps = 0.6
    gesehen = set()
    neu = G.Netz()
    neu.punkte, neu.flaechen = nz.punkte, nz.flaechen
    pidx = {}

    def pkt(p):
        k = (round(p[0], 1), round(p[1], 1), round(p[2], 1))
        if k not in pidx:
            pidx[k] = neu.punkt(p)
        return pidx[k]

    for a, b, n1, n2 in kanten:
        ex, ey, ez = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        L2 = ex * ex + ey * ey + ez * ez
        if L2 < 1e-6:
            continue
        ts = {0.0, 1.0}
        for v in verts:
            wx, wy, wz = v[0] - a[0], v[1] - a[1], v[2] - a[2]
            t = (wx * ex + wy * ey + wz * ez) / L2
            if 1e-6 < t < 1 - 1e-6:
                px, py, pz = a[0] + ex * t - v[0], a[1] + ey * t - v[1], a[2] + ez * t - v[2]
                if px * px + py * py + pz * pz < 0.01:
                    ts.add(t)
        for aq, za_, zb_ in abzug:                 # split where the edge enters / leaves another wall
            for i in range(len(aq)):
                (cx_, cy_), (dx_, dy_) = aq[i], aq[(i + 1) % len(aq)]
                fx, fy = dx_ - cx_, dy_ - cy_
                n_ = ex * fy - ey * fx
                if abs(n_) > 1e-9:
                    t = ((cx_ - a[0]) * fy - (cy_ - a[1]) * fx) / n_
                    u = ((cx_ - a[0]) * ey - (cy_ - a[1]) * ex) / n_
                    if 1e-6 < t < 1 - 1e-6 and -1e-6 <= u <= 1 + 1e-6:
                        ts.add(t)
            if abs(ez) > 1e-9:
                for zz in (za_, zb_):
                    if isinstance(zz, (tuple, list)):
                        continue
                    t = (zz - a[2]) / ez
                    if 1e-6 < t < 1 - 1e-6:
                        ts.add(t)
        ts = sorted(ts)
        for t0, t1 in zip(ts, ts[1:]):
            p0 = (a[0] + ex * t0, a[1] + ey * t0, a[2] + ez * t0)
            p1 = (a[0] + ex * t1, a[1] + ey * t1, a[2] + ez * t1)
            m = tuple((u + w) / 2 for u, w in zip(p0, p1))
            if abzug and any(_strikt_innen(m, st) for st in abzug):
                continue
            inn = []
            for s1 in (1, -1):
                for s2 in (1, -1):
                    pr = tuple(m[i] + eps * (s1 * n1[i] + s2 * n2[i]) for i in range(3))
                    inn.append(any(_im_stueck(pr, st) for st in stuecke))
            c = sum(inn)
            # inn order: (+,+) (+,-) (-,+) (-,-): diagonal pairs are (0,3) and (1,2)
            echt = c in (1, 3) or (c == 2 and inn[0] == inn[3])
            if not echt:
                continue
            k = tuple(sorted(((round(p0[0], 1), round(p0[1], 1), round(p0[2], 1)),
                              (round(p1[0], 1), round(p1[1], 1), round(p1[2], 1)))))
            if k in gesehen:
                continue
            gesehen.add(k)
            neu.kante(pkt(p0), pkt(p1))
    # roof cut: where two pieces of the wall meet with different top planes (ridge / hip / the line
    # where the roof reaches the wall top) the top surface has a crease - a real edge
    schraeg = [st for st in stuecke if isinstance(st[2], (tuple, list))
               or any(isinstance(o[2], (tuple, list)) for o in stuecke)]
    if schraeg:
        _knickkanten(stuecke, neu, pkt, gesehen)
    # where a side face of this wall meets the face of another wall (T joint, wall ending in a wall):
    # the vertical crease line there is not an edge of either box (it ends inside the other wall)
    for q, za, zb in stuecke:
        for aq, za2, zb2 in abzug:
            z0 = max(za, za2)
            if not isinstance(zb, (tuple, list)) and not isinstance(zb2, (tuple, list)):
                z1 = min(zb, zb2)
                if z1 - z0 < 1e-6:
                    continue
            for i in range(len(q)):
                (ax, ay), (bx, by) = q[i], q[(i + 1) % len(q)]
                for j in range(len(aq)):
                    (cx, cy), (dx, dy) = aq[j], aq[(j + 1) % len(aq)]
                    ex, ey, fx, fy = bx - ax, by - ay, dx - cx, dy - cy
                    n = ex * fy - ey * fx
                    if abs(n) < 1e-9 * (math.hypot(ex, ey) * math.hypot(fx, fy) or 1.0):
                        continue
                    t = ((cx - ax) * fy - (cy - ay) * fx) / n
                    u = ((cx - ax) * ey - (cy - ay) * ex) / n
                    # proper crossing only (corners are edges of the boxes anyway)
                    if not (1e-4 < t < 1 - 1e-4 and 1e-4 < u < 1 - 1e-4):
                        continue
                    px, py = ax + ex * t, ay + ey * t
                    z1 = min(DK.oberkante(zb, px, py), DK.oberkante(zb2, px, py))
                    if z1 - z0 < 1e-6:
                        continue
                    mz = (z0 + z1) / 2.0
                    if any(_strikt_innen((px, py, mz), st) for st in stuecke + abzug
                           if st is not (q, za, zb) and st is not (aq, za2, zb2)
                           and not (st[0] is q or st[0] is aq)):
                        continue
                    k = ((round(px, 1), round(py, 1), round(z0, 1)), (round(px, 1), round(py, 1), round(z1, 1)))
                    if k in gesehen:
                        continue
                    gesehen.add(k)
                    neu.kante(pkt((px, py, z0)), pkt((px, py, z1)))
    return [neu]


def _knickkanten(stuecke, netz, pkt, gesehen):
    """Top edges shared by two pieces whose tops differ in slope: drawn as edges of the wall."""
    ringe = []
    for q, za, zb in stuecke:
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            ringe.append((a, b, zb))
    for i, (a1, b1, t1) in enumerate(ringe):
        for a2, b2, t2 in ringe[i + 1:]:
            if not ((math.hypot(a1[0] - b2[0], a1[1] - b2[1]) < 0.5
                     and math.hypot(b1[0] - a2[0], b1[1] - a2[1]) < 0.5)):
                continue
            za1, zb1 = DK.oberkante(t1, *a1), DK.oberkante(t1, *b1)
            za2, zb2 = DK.oberkante(t2, *a1), DK.oberkante(t2, *b1)
            if abs(za1 - za2) > 0.5 or abs(zb1 - zb2) > 0.5:
                continue                                    # a step, not a crease (handled by the probes)
            pl1 = t1 if isinstance(t1, (tuple, list)) else (0.0, 0.0, t1)
            pl2 = t2 if isinstance(t2, (tuple, list)) else (0.0, 0.0, t2)
            if abs(pl1[0] - pl2[0]) < 1e-6 and abs(pl1[1] - pl2[1]) < 1e-6:
                continue                                    # same slope: one surface
            p0, p1 = (a1[0], a1[1], za1), (b1[0], b1[1], zb1)
            k = tuple(sorted(((round(p0[0], 1), round(p0[1], 1), round(p0[2], 1)),
                              (round(p1[0], 1), round(p1[1], 1), round(p1[2], 1)))))
            if k in gesehen:
                continue
            gesehen.add(k)
            netz.kante(pkt(p0), pkt(p1))


def wand_treffer(elemente, kamera, cx, cy, mx, my):
    """Wall under the screen point: (wall, (x, y, z) of the hit on its surface) or None.
    Near a corner / edge (no direct hit) the nearest wall by pick is used."""
    o, d = kamera.strahl(mx, my, cx, cy)
    best = None
    for el in elemente:
        if not isinstance(el, Wand):
            continue
        for nz in virtuelle_netze(el):
            for tri in nz.dreiecke():
                t = G._strahl_dreieck(o, d, tri)
                if t is not None and t > 0 and (best is None or t < best[0]):
                    best = (t, el)
    if best is not None:
        t, el = best
        return el, (o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t)
    el = pick([w for w in elemente if isinstance(w, Wand)], kamera, cx, cy, mx, my)
    if isinstance(el, Wand):
        p = kamera.auf_ebene(mx, my, cx, cy, el.hoehe / 2.0)
        if p is not None:
            return el, (p[0], p[1], el.hoehe / 2.0)
    return None


def hat_netze(el):
    """True for solids (bodies, groups) and for walls / doors / windows (seen as solids in 3D)."""
    return ist_3d(el) or bool(virtuelle_netze(el))


def netze_von(el):
    """Meshes of a solid (see hat_netze)."""
    return el.netze() if ist_3d(el) else virtuelle_netze(el)


def ist_raum(el):
    """Elements with real 3D coordinates (bodies, sketches on planes, 3D dimensions)."""
    return isinstance(el, RAUM_TYPEN)


def zuege3(el):
    """3D polylines [(points, closed)] of every non-body element (2D shapes at z = 0)."""
    if isinstance(el, Skizze3D):
        pts = el.zug3()
        return [(pts, el.geschlossen())] if len(pts) >= 2 else []
    if isinstance(el, Bemassung3D):
        return [(z, False) for z in el.zuege3()]
    if isinstance(el, Text3D):
        return [(z, False) for z in el.zuege3() if len(z) >= 2] if el.ebene is not None else []
    return [([(x, y, 0.0) for (x, y) in zug], closed) for zug, closed in flache_zuege(el)]


def koerper_netze(elemente):
    """[(top-level element, Netz)] of all 3D bodies."""
    out = []
    for el in elemente:
        for nz in netze_von(el):
            out.append((el, nz))
    return out


def _front_aus_profil(korpus):
    """Direction of the front of a cabinet carcass from its plan: the first edge of the base
    rectangle (profile point 0 -> 1) is the front; it survives moving, turning and mirroring."""
    pr = getattr(korpus, "profil", None)
    if getattr(korpus, "art", "") != "prisma" or getattr(korpus, "ebene", None) or not pr or len(pr) < 4:
        return None
    cx = sum(p[0] for p in pr) / len(pr)
    cy = sum(p[1] for p in pr) / len(pr)
    dx = (pr[0][0] + pr[1][0]) / 2.0 - cx
    dy = (pr[0][1] + pr[1][1]) / 2.0 - cy
    ln = math.hypot(dx, dy)
    return None if ln < 1e-6 else (dx / ln, dy / ln, 0.0)


def _front_richtung(teile):
    """Direction of the front of a cabinet block (None = no cabinet / unknown), whether or not
    it has a door. Recognised by the part names of schrank.schrank_bauen."""
    namen = {getattr(t, "bez", None): t for t in teile if not isinstance(t, Gruppe3D)}
    korpus, platte = namen.get("Schaltschrank"), namen.get("Montageplatte")
    if korpus is None:
        return None
    if platte is None:                      # no mounting plate: the front edge tells the side
        return _front_aus_profil(korpus)
    bk, bp = korpus.bbox3(), platte.bbox3()
    if not bk or not bp:
        return None
    d = tuple(((bk[i] + bk[i + 3]) - (bp[i] + bp[i + 3])) / 2.0 for i in range(3))
    ln = math.sqrt(sum(c * c for c in d))
    return None if ln < 1e-6 else tuple(c / ln for c in d)


def _offen_richtung(teile):
    """Cabinet without door: direction of its open front (None = closed / no cabinet)."""
    namen = {getattr(t, "bez", None) for t in teile if not isinstance(t, Gruppe3D)}
    if "Schaltschrank" not in namen or "Tür" in namen:
        return None
    return _front_richtung(teile)


def _offen_seiten(teile):
    """Directions of the open SIDES of a cabinet block: a side without side panel is open
    (see-through in the hidden-line view). [] = no cabinet or both side panels present."""
    namen = {getattr(t, "bez", None): t for t in teile if not isinstance(t, Gruppe3D)}
    korpus = namen.get("Schaltschrank")
    if korpus is None:
        return []
    links, rechts = namen.get("Seitenwand links"), namen.get("Seitenwand rechts")
    if links is not None and rechts is not None:
        return []
    bk = korpus.bbox3()
    if not bk:
        return []
    mk = ((bk[0] + bk[3]) / 2.0, (bk[1] + bk[4]) / 2.0)

    def richtung(t):                        # from the carcass centre to the side panel
        b = t.bbox3()
        if not b:
            return None
        dx, dy = (b[0] + b[3]) / 2.0 - mk[0], (b[1] + b[4]) / 2.0 - mk[1]
        ln = math.hypot(dx, dy)
        return None if ln < 1e-6 else (dx / ln, dy / ln, 0.0)

    if links is not None or rechts is not None:         # one panel there: the other side is open
        d = richtung(links if links is not None else rechts)
        return [] if d is None else [(-d[0], -d[1], 0.0)]
    f = _front_richtung(teile)                           # none: both sides, perpendicular to the front
    if f is None:
        return []
    return [(f[1], -f[0], 0.0), (-f[1], f[0], 0.0)]


TUER_TEILE = ("Tür", "Türgriff", "Schloss")


def ohne_tueren(elemente, aus=True):
    """Elements with the door parts (door, handle, lock) of cabinet blocks left out - for a
    viewport that shows the cabinet without door. The reduced copy of a block is kept on the
    block, so ids stay stable (hidden-line cache) as long as its parts do not change."""
    if not aus:
        return list(elemente)

    def reduziert(g):
        if not isinstance(g, Gruppe3D):
            return g
        if not any(getattr(t, "bez", None) in TUER_TEILE or isinstance(t, Gruppe3D)
                   for t in g.teile):
            return g
        schluessel = tuple(id(t) for t in g.teile)
        c = getattr(g, "_ohne_tuer", None)
        if c is not None and c[0] == schluessel:
            return c[1]
        neu = [reduziert(t) for t in g.teile if getattr(t, "bez", None) not in TUER_TEILE]
        if all(a is b for a, b in zip(neu, g.teile)) and len(neu) == len(g.teile):
            erg = g
        else:
            erg = copy.copy(g)
            erg.teile = neu
        g._ohne_tuer = (schluessel, erg)
        return erg

    return [reduziert(el) for el in elemente]


def _teil_traeger(traeger, gruppe, teil):
    """Element whose colour a part of a group is drawn in: the part itself if the group keeps the
    colours of its parts, else that of the group."""
    return teil if getattr(gruppe, "teilfarben", False) and not traeger.eig_farbe else traeger


def farb_netze(el):
    """Meshes of a solid with the element that gives the colour: [(element, mesh)]."""
    if not isinstance(el, Gruppe3D):
        return [(el, nz) for nz in netze_von(el)]
    aus = []

    def sammeln(traeger, g):
        for t in g.teile:
            tt = _teil_traeger(traeger, g, t)
            if isinstance(t, Gruppe3D):
                sammeln(tt, t)
            else:
                aus.extend((tt, nz) for nz in t.netze())
    sammeln(el, el)
    return aus


def farb_traeger(el):
    """The element and the parts of it that are drawn in their own colour."""
    aus = [el]

    def sammeln(traeger, g):
        for t in g.teile:
            tt = _teil_traeger(traeger, g, t)
            if tt is t:
                aus.append(t)
            if isinstance(t, Gruppe3D):
                sammeln(tt, t)
    if isinstance(el, Gruppe3D):
        sammeln(el, el)
    return aus


def koerper_netze_offen(elemente):
    """Like koerper_netze, plus {id(mesh): (directions...)} of the open sides of cabinets: the front
    without door, a side without side panel."""
    paare, offen = [], {}

    def sammeln(top, el):
        if isinstance(el, Gruppe3D):
            r = _offen_richtung(el.teile)
            offene = ([r] if r is not None else []) + _offen_seiten(el.teile)
            for t in el.teile:
                traeger = _teil_traeger(top, el, t)
                if isinstance(t, Gruppe3D):
                    sammeln(traeger, t)
                    continue
                netze = t.netze()
                paare.extend((traeger, nz) for nz in netze)
                if offene and getattr(t, "bez", None) == "Schaltschrank" and netze:
                    offen[id(netze[0])] = tuple(offene)
        else:
            paare.extend((top, nz) for nz in el.netze())

    daecher = [(DK.verschoben(d.regionen(), getattr(d, "_zbasis", 0.0))) for d in elemente
               if isinstance(d, Dach) and len(d.punkte) >= 3]
    for el in elemente:
        if ist_3d(el):
            sammeln(el, el)
        elif daecher and isinstance(el, Wand):
            paare.extend((el, _ohne_dachkanten(nz, daecher)) for nz in virtuelle_netze(el))
        else:
            paare.extend((el, nz) for nz in virtuelle_netze(el))
    return paare, offen


def _ohne_dachkanten(nz, daecher):
    """Copy of a wall mesh without the edges that lie in the surface of a shown roof: where the
    roof cuts a wall, its top edges run in the roof surface - they would show through it. The
    faces stay (hidden-line), only those edges are left out. Meshes without such edges are
    returned unchanged."""
    def auf_dach(p):
        return any(DK.auf_flaechen(reg, p) for reg in daecher)

    weg = []
    for k, (i, j) in enumerate(nz.kanten):
        a, b = nz.punkte[i], nz.punkte[j]
        m = tuple((a[c] + b[c]) / 2.0 for c in range(3))
        if auf_dach(a) and auf_dach(b) and auf_dach(m):
            weg.append(k)
    if not weg:
        return nz
    neu = G.Netz()
    neu.punkte = list(nz.punkte)
    neu.flaechen = [list(f) for f in nz.flaechen]
    skip = set(weg)
    neu.kanten = [kk for n_, kk in enumerate(nz.kanten) if n_ not in skip]
    return neu


def verdeckt_ergebnis(paare, offen, kamera, cx, cy, cache=None, signatur_extra=(), grob=False):
    """Hidden-line run over [(element, mesh)] -> {id(element): (visible polylines, hidden polylines)}
    in pixels. `cache` is a one-element list holding (signature, result)."""
    sig = [round(kamera.yaw, 4), round(kamera.pitch, 4), tuple(round(v, 3) for v in kamera.ziel),
           round(kamera.abstand, 3), round(kamera.skala, 5), kamera.perspektive,
           round(cx, 2), round(cy, 2), tuple(signatur_extra), bool(grob)]
    gruppen, index = [], {}
    for el, nz in paare:
        if id(el) not in index:
            index[id(el)] = len(gruppen)
            gruppen.append((id(el), []))
        gruppen[index[id(el)]][1].append(nz)
        sig.append((id(el), len(nz.punkte), round(sum(c for p in nz.punkte for c in p), 2),
                    offen.get(id(nz))))
    sig = tuple(sig)
    if cache and cache[0] and cache[0][0] == sig:
        return cache[0][1]
    n_tri = sum(len(nz.dreiecke()) for _k, netze in gruppen for nz in netze)
    if grob:                                  # while turning: fewer samples, still hidden-line
        erg = G.sichtbare_linien_je(gruppen, kamera, cx, cy, proben=3, min_px=40.0, offen=offen)
    else:
        erg = G.sichtbare_linien_je(gruppen, kamera, cx, cy, proben=10 if n_tri < 1500 else 5,
                                    offen=offen)
    if cache is not None:
        cache[:] = [(sig, erg)]
    return erg


def flache_zuege(el):
    """2D polylines [(points, closed)] of a 2D element or composite (3D bodies
    are skipped: they are drawn as solids)."""
    if ist_3d(el) or virtuelle_netze(el):
        return []
    if isinstance(el, Linie):
        return [([(el.x1, el.y1), (el.x2, el.y2)], False)]
    if isinstance(el, Rechteck):
        return [([(el.x1, el.y1), (el.x2, el.y1), (el.x2, el.y2), (el.x1, el.y2)], True)]
    if isinstance(el, Polylinie):
        return [(list(el.punkte), bool(el.geschlossen))] if len(el.punkte) >= 2 else []
    if isinstance(el, Kreis):
        n = 48
        return [([(el.cx + el.r * math.cos(2 * math.pi * i / n),
                   el.cy + el.r * math.sin(2 * math.pi * i / n)) for i in range(n)], True)]
    if isinstance(el, Bogen):
        sw = bogen_sweep(el.start, el.ende)
        n = max(8, int(sw / 6))
        return [(bogen_punkte(el.cx, el.cy, el.r, el.start, el.ende, n), False)]
    if isinstance(el, ZUSAMMENGESETZT):
        out = []
        rahmen = getattr(el, "_fp", None)            # XREF: the dashed footprint frame is for the 2D
        rahmen = rahmen[1] if rahmen else None       # views only - in 3D the bodies are drawn
        for k in el.aufgeloest():
            if rahmen is not None and k is rahmen:
                continue
            if ist_raum(k):                          # 3D content of a block: see BlockReferenz.welt3d
                continue
            out.extend(flache_zuege(k))
        return out
    return []


def szene_punkte(elemente):
    """All 3D points of the scene (2D shapes at z = 0) for 'zoom extents'."""
    pts = []
    for _el, nz in koerper_netze(elemente):
        pts.extend(nz.punkte)
    for el in elemente:
        if ist_3d(el):
            continue
        for zug, _c in zuege3(el):
            pts.extend(zug)
    return pts


def _abstand_zug(kamera, cx, cy, mx, my, zug, geschlossen):
    pts = list(zug) + ([zug[0]] if geschlossen and len(zug) > 2 else [])
    best = None
    for a, b in zip(pts, pts[1:]):
        seg = kamera.proj_segment(a, b, cx, cy)
        if seg is None:
            continue
        d = G.abstand_punkt_segment(mx, my, seg[0], seg[1])
        if best is None or d < best:
            best = d
    return best


def auswahl_im_rahmen(elemente, kamera, cx, cy, rahmen, kreuzend):
    """Elements inside (kreuzend=False) or touching (True) the screen rectangle
    rahmen = (x1, y1, x2, y2) - same logic as the 2D selection window."""
    x1, y1, x2, y2 = rahmen
    out = []
    for el in elemente:
        pts = []
        if hat_netze(el):
            for nz in netze_von(el):
                pts.extend(nz.punkte)
        else:
            for zug, _c in zuege3(el):
                pts.extend(zug)
        sp = [q for q in (kamera.proj(p, cx, cy) for p in pts) if q is not None]
        if not sp:
            continue
        bx1, by1 = min(q[0] for q in sp), min(q[1] for q in sp)
        bx2, by2 = max(q[0] for q in sp), max(q[1] for q in sp)
        if kreuzend:
            if bx2 >= x1 and bx1 <= x2 and by2 >= y1 and by1 <= y2:
                out.append(el)
        elif bx1 >= x1 and bx2 <= x2 and by1 >= y1 and by2 <= y2:
            out.append(el)
    return out


def pick(elemente, kamera, cx, cy, mx, my, tol=8.0):
    """Object under the screen point: 3D bodies first, then 2D shapes."""
    best, bd = None, None
    for el, nz in koerper_netze(elemente):
        d = G.abstand_zu_netz(nz, kamera, cx, cy, mx, my)
        if d is not None and d <= tol and (bd is None or d < bd):
            best, bd = el, d
    if best is not None:
        return best
    for el in reversed(elemente):
        if hat_netze(el):
            continue
        if isinstance(el, Text3D) and el.ebene is None:
            q = kamera.proj(el.p, cx, cy)
            if q:
                zeilen = (el.inhalt or " ").split("\n")
                w = max(len(z) for z in zeilen) * el.hoehe * kamera.skala * 0.65
                h = len(zeilen) * el.hoehe * kamera.skala * 1.3
                if q[0] - tol <= mx <= q[0] + w + tol and q[1] - h - tol <= my <= q[1] + tol:
                    if bd is None or 0.0 < bd:
                        best, bd = el, 0.0
            continue
        for zug, geschlossen in zuege3(el):
            d = _abstand_zug(kamera, cx, cy, mx, my, zug, geschlossen)
            if d is not None and d <= tol and (bd is None or d < bd):
                best, bd = el, d
    return best


def drehen3d(auswahl, p0, achse, winkel_deg):
    """Rotates the selection about the axis through p0. 3D objects turn about any axis,
    2D shapes only about Z. Returns the number of rotated objects."""
    n = 0
    z_achse = abs(achse[0]) < 1e-9 and abs(achse[1]) < 1e-9
    for el in auswahl:
        if hasattr(el, "drehen3"):
            el.drehen3(p0, achse, winkel_deg)
            n += 1
        elif z_achse and hasattr(el, "drehen"):
            el.drehen(p0[0], p0[1], winkel_deg if achse[2] > 0 else -winkel_deg)
            n += 1
    return n


def auswahl_zentrum3(auswahl):
    """Centre of the bounding box of the selection in 3D (2D shapes at z = 0)."""
    if len(auswahl) == 1 and isinstance(auswahl[0], Gruppe3D) and auswahl[0].anker:
        return tuple(auswahl[0].anker)                  # block with an insertion point (busbar ...)
    xs, ys, zs = [], [], []
    for el in auswahl:
        if ist_3d(el):
            b = el.bbox3()
            if b:
                xs += [b[0], b[3]]; ys += [b[1], b[4]]; zs += [b[2], b[5]]
        elif ist_raum(el):
            c = el.zentrum3()
            xs.append(c[0]); ys.append(c[1]); zs.append(c[2])
        elif hasattr(el, "bbox"):
            b = el.bbox()
            xs += [b[0], b[2]]; ys += [b[1], b[3]]; zs += [0.0]
    if not xs:
        return None
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)


def extrudierbar(el):
    if isinstance(el, Skizze3D):
        return el.geschlossen() and len(el.profil()) >= 3
    return (not ist_raum(el)) and profil_aus_element(el) is not None


# --------------------------------------------------------------------------
# Manipulator (axes X / Y / Z)
# --------------------------------------------------------------------------
ACHSEN = {"x": (1.0, 0.0, 0.0), "y": (0.0, 1.0, 0.0), "z": (0.0, 0.0, 1.0)}


def achsen_info(kamera, zentrum, cx, cy, laenge_px=70.0):
    """For each axis: {"von": (x, y), "bis": (x, y), "dir": (ux, uy) unit vector
    on the screen, "px_pro_mm": scale along the axis}. Axes pointing at the
    viewer (almost zero length on screen) are left out."""
    p0 = kamera.proj(zentrum, cx, cy)
    if p0 is None:
        return {}
    L = laenge_px / max(kamera.skala, 1e-9)
    out = {}
    for name, a in ACHSEN.items():
        q = (zentrum[0] + a[0] * L, zentrum[1] + a[1] * L, zentrum[2] + a[2] * L)
        p1 = kamera.proj(q, cx, cy)
        if p1 is None:
            continue
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        l = math.hypot(dx, dy)
        if l < 12.0:
            continue
        out[name] = {"von": (p0[0], p0[1]), "bis": (p1[0], p1[1]),
                     "dir": (dx / l, dy / l), "px_pro_mm": l / L}
    return out


def manip_treffer(infos, mx, my, tol=7.0):
    best, bd = None, None
    for name, i in infos.items():
        d = G.abstand_punkt_segment(mx, my, i["von"], i["bis"])
        if d <= tol and (bd is None or d < bd):
            best, bd = name, d
    return best


def verschiebung_mm(info, dx_px, dy_px, raster=None):
    """Signed distance along the axis for a mouse movement of (dx, dy) pixels."""
    mm = (dx_px * info["dir"][0] + dy_px * info["dir"][1]) / info["px_pro_mm"]
    if raster and raster > 0:
        mm = round(mm / raster) * raster
    return mm


def verschieben_achse(auswahl, achse, mm):
    a = ACHSEN[achse]
    for el in auswahl:
        if isinstance(el, Oeffnung) and achse == "z":       # window / door: height above the floor
            el.bruestung = max(0.0, el.bruestung + mm)
            continue
        if hasattr(el, "verschieben"):
            if ist_raum(el):
                el.verschieben(a[0] * mm, a[1] * mm, a[2] * mm)
            elif achse != "z":
                el.verschieben(a[0] * mm, a[1] * mm)


def verschieben_vektor(auswahl, dx, dy, dz):
    """Move the selection by a 3D vector (drag on a work plane). Flat elements only in X / Y."""
    for el in auswahl:
        if isinstance(el, Oeffnung):
            if hasattr(el, "verschieben"):
                el.verschieben(dx, dy)
            continue
        if hasattr(el, "verschieben"):
            if ist_raum(el):
                el.verschieben(dx, dy, dz)
            else:
                el.verschieben(dx, dy)


def gruppe_bilden(elemente, auswahl, name="3D-Block"):
    """Puts the selected 3D bodies into one Gruppe3D (replaces them in `elemente`).
    Returns the group or None."""
    teile = [e for e in auswahl if ist_3d(e)]
    if len(teile) < 2:
        return None
    ids = {id(t) for t in teile}
    pos = min(i for i, e in enumerate(elemente) if id(e) in ids)
    rest = [e for e in elemente if id(e) not in ids]
    g = Gruppe3D(teile, name, layer=teile[0].layer, farbe=teile[0].farbe,
                 linientyp=teile[0].linientyp, eig_farbe=teile[0].eig_farbe,
                 staerke=teile[0].staerke)
    rest.insert(min(pos, len(rest)), g)
    elemente[:] = rest
    return g


def ist_3d_block(definition):
    """Block definition made of 3D bodies only: it is inserted as a 3D block (Gruppe3D)."""
    return (bool(definition.elemente) and all(ist_3d(e) for e in definition.elemente)
            and len(getattr(definition, "varianten", None) or []) < 2)


def block_gruppe(definition, layer="0"):
    """3D block (Gruppe3D) of a block definition with its insertion point at the origin; bodies of
    different colours keep their colours."""
    teile = [copy.deepcopy(e) for e in definition.elemente]
    if len(teile) == 1 and isinstance(teile[0], Gruppe3D):    # e.g. a cabinet: stays what it is
        g = teile[0]
        g.name = definition.name
        if g.eig_farbe:
            g.layer = layer
    else:
        g = Gruppe3D(teile, definition.name, layer=layer, teilfarben=True)
    if g.anker is None:
        g.anker = (0.0, 0.0, 0.0)
    return g


def _achsen_auf(n):
    """Axes (u, v) of a block standing on a face with the normal n: upright, i.e. v points up as far
    as possible; horizontal faces: world X / Y."""
    if abs(n[2]) > 0.999:
        return (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
    v = G.v_norm(G.v_sub((0.0, 0.0, 1.0), G.v_mul(n, n[2])))
    return G.v_cross(v, n), v


def _schiene_achse(k):
    """Top-hat rail -> (start of the centre line on the plate, x axis, normal, length) with the x
    axis chosen so that blocks on the rail stand upright (vertical rail: from top to bottom)."""
    pkt = hutschiene_fangpunkte(k)
    if len(pkt) < 3:
        return None
    a, b = pkt[1], pkt[2]
    lg = G.v_len(G.v_sub(b, a))
    if lg < 1e-6:
        return None
    n = G.v_norm(tuple(k.ebene[6:9]))
    u = G.v_mul(G.v_sub(b, a), 1.0 / lg)
    oben = (0.0, 1.0, 0.0) if abs(n[2]) > 0.999 else (0.0, 0.0, 1.0)
    h = G.v_dot(G.v_cross(n, u), oben)
    if h < -1e-6 or (abs(h) <= 1e-6 and G.v_dot(u, oben) > 0):
        a, u = b, G.v_mul(u, -1.0)
    return a, u, n, lg


def _spanne(el, u):
    """Extent of a body along the direction u."""
    if max(abs(c) for c in u) > 1.0 - 1e-9:                   # along an axis: the box is exact
        b = el.bbox3()
        w = (G.v_dot(b[:3], u), G.v_dot(b[3:], u)) if b else ()
    else:
        w = [G.v_dot(p, u) for nz in el.netze() for p in nz.punkte]
    return (min(w), max(w)) if w else None


SCHIENE_TIEFE = 100.0    # mm: a rail this far behind the point hit still attracts blocks (ducts; not a cabinet door)
KUPFER_ABSTAND = 185.0   # mm: pole distance of the busbars for NH fuse switch strips
SCHIENE_PX = 25.0        # pixels: smallest catching distance of a rail


def schienen_hoehe(g):
    """Block in its own axes (block_gruppe: insertion point = origin, z = off the plate) -> (y0, y1),
    its extent across a horizontal rail, or None if it cannot stand on a rail (it reaches through
    the plate like a push button, lies beside the origin, is too large or is itself a rail / duct)."""
    b = g.bbox3()
    if not b or b[2] < -1.0 or b[1] > 0.0 or b[4] < 0.0 or b[4] - b[1] > 300.0:
        return None
    if any(ist_hutschiene(k) or getattr(k, "kanal", None) for k in g.koerper()):
        return None
    return b[1], b[4]


def _achse_nahe(achsen, kamera, cx, cy, sx, sy, breite, hoehe, treffer, h):
    """Rail (axis as returned by _schiene_achse) that attracts the block at the screen point -> (axis of the rail, position on it) or None:
    the block would cover the centre line, or it is closer than SCHIENE_PX. `treffer` = point hit
    by the mouse (None: nothing), h = height above the plate in which the mouse is measured."""
    o, d = kamera.strahl(sx, sy, cx, cy)
    best = None
    for achse in achsen:
        a, u, n, lg = achse
        nd = G.v_dot(n, d)
        if nd > -0.05 or lg < breite[1] - breite[0]:              # seen from behind / too short
            continue
        if treffer is not None and G.v_dot(G.v_sub(treffer, a), n) > SCHIENE_TIEFE:
            continue
        q = G.v_sub(G.v_add(o, G.v_mul(d, (G.v_dot(G.v_sub(a, o), n) + h) / nd)), a)
        t, quer = G.v_dot(q, u), G.v_dot(q, G.v_cross(n, u))
        t_n = max(0.0, min(lg, t))
        auf = G.v_add(a, G.v_mul(n, h))
        m = kamera.proj(G.v_add(auf, G.v_mul(u, t_n)), cx, cy)
        nah = m is not None and math.hypot(m[0] - sx, m[1] - sy) <= SCHIENE_PX
        deckt = -hoehe[1] <= quer <= -hoehe[0] and -breite[1] <= t <= lg - breite[0]
        if (nah or deckt) and (best is None or abs(quer) < best[0]):
            best = (abs(quer), achse, t_n)
    return best[1:] if best else None


def block_ablage(elemente, kamera, cx, cy, sx, sy, breite=(0.0, 0.0), raster=None, fang_px=0.0,
                 hoehe=None, h=HUT_HOEHE, linie=None):
    """Where a 3D block is put down under the screen point (sx, sy).
    -> (point, u, v, on_rail, snap point or None) or None (nothing there: floor).
    On a body: on the face hit, upright. On a top-hat rail (or on a block that stands on one): on the
    centre line of the rail; with fang_px it snaps to the neighbouring blocks and the rail ends.
    breite = (x0, x1): extent of the block along its x axis. hoehe = schienen_hoehe(): with fang_px
    a rail nearby attracts the block, too (h: height above the plate the mouse is measured in).
    linie = (axis, position on it): already decided (busbars), nothing is searched for."""
    k = ebene = p = None
    rand = []
    r = None if linie else flaeche_pick(elemente, kamera, cx, cy, sx, sy)
    if r is not None:
        q = G.strahl_auf_ebene(r[1], *kamera.strahl(sx, sy, cx, cy))
        if q is not None:
            k, ebene, rand = r
            p = G.ebene_punkt(ebene, q[0], q[1])              # point under the mouse on the face

    schienen = [t for el in elemente if ist_3d(el) for t in el.koerper() if ist_hutschiene(t)]
    steht = []                                                # blocks that can stand on a rail
    if schienen or linie:
        steht = [el for el in elemente if isinstance(el, Gruppe3D) and el.anker]
    ziel, t = linie or (None, None)
    if k is None:
        pass
    elif any(t_ is k for t_ in schienen):
        ziel = _schiene_achse(k)
    elif steht:
        g = next((el for el in steht if any(t_ is k for t_ in el.koerper())), None)
        ziel = next((s for s in map(_schiene_achse, schienen)
                     if g is not None and s and _auf_achse(g.anker, s)), None)
    if hoehe and fang_px and schienen and not linie and (ziel is None or h != HUT_HOEHE):
        nahe = _achse_nahe(filter(None, map(_schiene_achse, schienen)), kamera, cx, cy, sx, sy, breite, hoehe, p, h)
        if nahe:
            ziel, t = nahe
    if ziel:
        a, u, n, lg = ziel
        v = G.v_cross(n, u)
        if t is None:
            ts = [G.v_dot(G.v_sub(q, a), u) for q in rand]
            t = max(min(ts), min(max(ts), G.v_dot(G.v_sub(p, a), u)))
        t_r = round(t / raster) * raster if raster else t
        marke = None
        if fang_px:
            basis = G.v_dot(a, u)
            kand = [(-breite[0], 0.0), (lg - breite[1], lg)]  # (position, touching point)
            belegt = []
            for el in steht:
                sp = _spanne(el, u) if _auf_achse(el.anker, ziel) else None
                if sp:
                    belegt.append((sp[0] - basis, sp[1] - basis))
            for x0, x1 in belegt:
                kand += [(x1 - breite[0], x1), (x0 - breite[1], x0)]
            kand = [c for c in kand if not any(c[0] + breite[0] < x1 - 0.01 and c[0] + breite[1] > x0 + 0.01
                                               for x0, x1 in belegt)]
            if hoehe and lg >= breite[1] - breite[0]:         # never beyond the ends of the rail
                kand = [c for c in kand if -0.01 <= c[0] + breite[0] and c[0] + breite[1] <= lg + 0.01] or kand
                t_r = max(-breite[0], min(lg - breite[1], t_r))
            if any(x0 < t < x1 or (hoehe and t_r + breite[0] < x1 - 0.01 and t_r + breite[1] > x0 + 0.01)
                   for x0, x1 in belegt):                     # over a block / no room: next free place
                fang_px = math.inf
            m = kamera.proj(G.v_add(a, G.v_mul(u, t)), cx, cy)
            best = None
            for t_k, t_m in kand:
                s = kamera.proj(G.v_add(a, G.v_mul(u, t_k)), cx, cy)
                if s is None or m is None:
                    continue
                ab = math.hypot(s[0] - m[0], s[1] - m[1])
                if ab <= fang_px and (best is None or ab < best[0]):
                    best = (ab, t_k, t_m)
            if best:
                t_r, marke = best[1], G.v_add(a, G.v_mul(u, best[2]))
        return G.v_add(a, G.v_mul(u, t_r)), u, v, True, marke
    if p is None:
        return None
    n = G.ebene_basis(ebene)[2]
    u, v = _achsen_auf(n)
    if raster:
        for achse in (u, v):
            w = G.v_dot(p, achse)
            p = G.v_add(p, G.v_mul(achse, round(w / raster) * raster - w))
    return p, u, v, False, None


def gruppen_achsen(g, definition):
    """Axes (u, v) of a 3D block in space = where the x and y axis of its definition point to,
    found by comparing the points of both; None if it is not (or no longer) this block."""
    if definition is None or not isinstance(g, Gruppe3D) or not g.anker or not ist_3d_block(definition):
        return None
    vor = block_gruppe(definition)
    a = [G.v_sub(p, vor.anker) for nz in vor.netze() for p in nz.punkte]
    b = [G.v_sub(p, g.anker) for nz in g.netze() for p in nz.punkte]
    if len(a) != len(b) or len(a) < 3:
        return None
    i = max(range(len(a)), key=lambda j: G.v_len(a[j]))
    j = max(range(len(a)), key=lambda m: G.v_len(G.v_cross(a[i], a[m])))

    def basis(p, q):
        w = G.v_cross(p, q)
        if G.v_len(w) < 1e-6:
            return None
        x, z = G.v_norm(p), G.v_norm(w)
        return x, G.v_cross(z, x), z
    ba, bb = basis(a[i], a[j]), basis(b[i], b[j])
    if ba is None or bb is None:
        return None

    def drehen(p):
        c = [G.v_dot(p, x) for x in ba]
        return tuple(sum(c[m] * bb[m][n] for m in range(3)) for n in range(3))
    if any(abs(x - y) > 0.05 for p, q in zip(a, b) for x, y in zip(drehen(p), q)):
        return None                                           # changed, scaled or mirrored
    return tuple(tuple(round(c, 9) + 0.0 for c in drehen(x)) for x in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)))


def schienen_satz(elemente, definition):
    """Blocks that are moved together onto a rail or beside a tall device (one block or a row of blocks
    turned alike) -> {"anker", "achsen", "breite", "hoehe", "reihe"} of the row measured from its first
    block, or None. reihe: tall devices (reihen_geraet) instead of rail-mounted ones.
    definition(name) -> block definition or None."""
    if not elemente or not all(isinstance(x, Gruppe3D) and x.anker for x in elemente):
        return None
    achsen, defs, kaesten, arten = None, {}, [], set()
    for x in elemente:
        if x.name not in defs:
            defs[x.name] = d = definition(x.name)
            if d is None or not ist_3d_block(d):
                return None
        lage = gruppen_achsen(x, defs[x.name])
        if lage is None or (achsen and max(abs(c - e) for q, r in zip(lage, achsen) for c, e in zip(q, r)) > 1e-4):
            return None
        achsen = achsen or lage
        d = G.v_sub(x.anker, elemente[0].anker)
        quer = [G.v_dot(d, achsen[1]), G.v_dot(d, G.v_cross(*achsen))]
        if max(map(abs, quer)) > 0.5:                         # not in one row
            return None
        vor = block_gruppe(defs[x.name])
        arten.add(reihen_geraet(vor))
        if len(arten) > 1 or (schienen_hoehe(vor) is None and True not in arten):
            return None
        kaesten.append((G.v_dot(d, achsen[0]), vor.bbox3()))
    return {"anker": tuple(elemente[0].anker), "achsen": achsen,
            "breite": (min(t + b[0] for t, b in kaesten), max(t + b[3] for t, b in kaesten)),
            "hoehe": (min(b[1] for _t, b in kaesten), max(b[4] for _t, b in kaesten)),
            "reihe": True in arten}


def lage_setzen(el, von, achsen, p):
    """Moves a block of a schienen_satz `von` to the axes (u, v) with the first block at p."""
    alt, neu = von["achsen"], achsen
    if max(abs(c - e) for q, r in zip(alt, neu) for c, e in zip(q, r)) > 1e-9:
        for basis, zurueck in ((alt, True), (neu, False)):    # back to the axes of the block, then on
            achse, w = G.drehung_aus_basis(*basis)
            if w:
                el.drehen3(von["anker"], achse, -w if zurueck else w)
    el.verschieben(*G.v_sub(p, von["anker"]))


def reihen_geraet(g):
    """True for a tall device that is mounted side by side on busbars or a plate instead of a DIN rail
    (e.g. NH fuse switch strips); g in its own axes. Not: door devices, ducts, plates, cabinets."""
    b = g.bbox3()
    return bool(b and b[2] >= -1.0 and b[1] < -10.0 and b[4] > 10.0 and b[4] - b[1] > 300.0
                and 20.0 <= b[5] - b[2] <= 300.0
                and not any(ist_hutschiene(k) or getattr(k, "kanal", None) for k in g.koerper()))


def _reihen_nachbarn(elemente, definition, merker):
    """Tall devices in the drawing -> [(insertion point, u, v, box in its own axes)].
    merker: dict that keeps the result while the mouse moves."""
    out = []
    for el in elemente:
        if not isinstance(el, Gruppe3D) or not el.anker:
            continue
        key = (id(el), tuple(el.anker))
        if key not in merker:
            d = definition(el.name)
            lage = vor = None
            if d is not None and ist_3d_block(d):
                vor = block_gruppe(d)
                lage = gruppen_achsen(el, d) if reihen_geraet(vor) else None
            merker[key] = (tuple(el.anker), lage[0], lage[1], vor.bbox3()) if lage else None
        if merker[key]:
            out.append(merker[key])
    return out


def _kupfer_achse(g):
    """Busbar set with a pole distance of 185 mm, L1 on top -> axis like _schiene_achse: (start of the
    centre line of L2 on the front of the copper, x axis, normal, length), else None."""
    pkt = {}
    for t in g.teile:
        m = re.match(r"Sammelschiene (L[123])( \(|$)", getattr(t, "bez", "") or "")
        if m:
            pkt.setdefault(m.group(1), []).extend(p for nz in t.netze() for p in nz.punkte)
    if len(pkt) < 3 or not g.anker:
        return None
    c1, c2, c3 = (tuple(sum(p[i] for p in pkt[n]) / len(pkt[n]) for i in range(3)) for n in ("L1", "L2", "L3"))
    v = G.v_sub(c1, c2)
    if abs(G.v_len(v) - KUPFER_ABSTAND) > 1.0 or G.v_len(G.v_sub(v, G.v_sub(c2, c3))) > 0.5:
        return None
    v = G.v_norm(v)
    stange = next(t for t in g.teile if t.bez.startswith("Sammelschiene L2"))
    kanten = [G.v_sub(nz.punkte[j], nz.punkte[i]) for nz in stange.netze() for i, j in nz.kanten]
    u = G.v_norm(max(kanten, key=G.v_len))                    # run of the bars = longest edge
    if abs(G.v_dot(u, v)) > 1e-3:
        return None
    n = G.v_cross(u, v)
    if G.v_dot(G.v_sub(c2, g.anker), n) < 0:                  # the insertion point is at the rear
        u, n = G.v_mul(u, -1.0), G.v_mul(n, -1.0)
    if G.v_dot(_achsen_auf(n)[1], v) < 0.999:                 # vertical bars / L3 on top
        return None
    vorn = max(G.v_dot(p, n) for ps in pkt.values() for p in ps)
    ts = [G.v_dot(G.v_sub(p, c2), u) for p in pkt["L2"]]
    a = G.v_add(G.v_add(c2, G.v_mul(n, vorn - G.v_dot(c2, n))), G.v_mul(u, min(ts)))
    return a, u, n, max(ts) - min(ts)


def reihen_ablage(elemente, kamera, cx, cy, sx, sy, breite, hoehe, raster, definition, merker):
    """Where a tall device (reihen_geraet) locks: on a busbar set under it (insertion point on the
    centre line of L2, next to the devices already there) or flush beside another one. -> like
    block_ablage or None. merker: dict kept while the mouse moves."""
    schienen = []
    for el in elemente:
        if isinstance(el, Gruppe3D) and el.anker:
            key = ("cu", id(el), tuple(el.anker))
            if key not in merker:
                merker[key] = _kupfer_achse(el)
            if merker[key]:
                schienen.append(merker[key])
    if schienen:
        treffer = None
        _reihen_nachbarn(elemente, definition, merker)        # look through devices already there
        geraete = {key[0] for key, w in merker.items() if w and key[0] != "cu"}
        r = flaeche_pick([el for el in elemente if id(el) not in geraete], kamera, cx, cy, sx, sy)
        if r is not None:
            q = G.strahl_auf_ebene(r[1], *kamera.strahl(sx, sy, cx, cy))
            treffer = G.ebene_punkt(r[1], q[0], q[1]) if q is not None else None
        linie = _achse_nahe(schienen, kamera, cx, cy, sx, sy, breite, hoehe, treffer, 0.0)
        if linie:
            return block_ablage(elemente, kamera, cx, cy, sx, sy, breite, raster, 12.0, hoehe, linie=linie)
    return nachbar_ablage(elemente, kamera, cx, cy, sx, sy, breite, hoehe, definition, merker)


def nachbar_ablage(elemente, kamera, cx, cy, sx, sy, breite, hoehe, definition, merker):
    """A tall device (reihen_geraet) next to one that is already there: flush beside it, insertion
    points at the same height and depth. Attracts when it would cover the neighbour or stand less
    than SCHIENE_PX beside it. (sx, sy) = insertion point on the screen, breite / hoehe = extent along
    its x / y axis. -> (point, u, v, True, touching point) like block_ablage, or None."""
    nachbarn = _reihen_nachbarn(elemente, definition, merker)
    if not nachbarn:
        return None
    o, d = kamera.strahl(sx, sy, cx, cy)
    best = None
    for a, u, v, b in nachbarn:
        n = G.v_cross(u, v)
        nd = G.v_dot(n, d)
        if nd > -0.05:                                        # seen from behind / edge-on
            continue
        q = G.v_sub(G.v_add(o, G.v_mul(d, G.v_dot(G.v_sub(a, o), n) / nd)), a)
        t, quer = G.v_dot(q, u), G.v_dot(q, v)
        if quer + hoehe[0] >= b[4] or quer + hoehe[1] <= b[1]:
            continue                                          # completely above or below
        belegt = []                                           # what stands in the same plane
        for a2, u2, v2, b2 in nachbarn:
            w = G.v_sub(a2, a)
            if G.v_dot(u, u2) > 0.9999 and G.v_dot(v, v2) > 0.9999 and abs(G.v_dot(w, n)) < 0.5:
                y = G.v_dot(w, v)
                if y + b2[1] < hoehe[1] - 0.01 and y + b2[4] > hoehe[0] + 0.01:
                    belegt.append((G.v_dot(w, u) + b2[0], G.v_dot(w, u) + b2[3]))
        deckt = t + breite[0] < b[3] and t + breite[1] > b[0]
        m = kamera.proj(G.v_add(a, G.v_mul(u, t)), cx, cy)
        for t_k, t_m in [(x1 - breite[0], x1) for _x0, x1 in belegt] + [(x0 - breite[1], x0) for x0, _x1 in belegt]:
            if any(t_k + breite[0] < x1 - 0.01 and t_k + breite[1] > x0 + 0.01 for x0, x1 in belegt):
                continue
            p = G.v_add(a, G.v_mul(u, t_k))
            s = kamera.proj(p, cx, cy)
            if m is None or s is None:
                continue
            ab = math.hypot(s[0] - m[0], s[1] - m[1])
            if (deckt or ab <= SCHIENE_PX) and (best is None or ab < best[0] - 1e-6):
                best = (ab, p, u, v, G.v_add(a, G.v_mul(u, t_m)))
    return (best[1], best[2], best[3], True, best[4]) if best else None


def _auf_achse(p, schiene):
    """True if the point lies on the centre line of the rail (0.5 mm)."""
    a, u, _n, lg = schiene
    d = G.v_sub(p, a)
    t = G.v_dot(d, u)
    return -0.5 <= t <= lg + 0.5 and G.v_len(G.v_sub(d, G.v_mul(u, t))) < 0.5


def _schnittkoerper(k):
    """Cutters (holes, cut-outs) of a body as closed meshes, slightly longer than the cut so
    that no coplanar faces remain after the subtraction."""
    host = k.netz()
    out = []
    if k.art != "prisma":
        return out
    if not k.ebene:
        oben = max(k.z0, k.z0 + k.hoehe)
        unten = min(k.z0, k.z0 + k.hoehe)
        for (x, y, r, tiefe) in k.loecher:
            h = (oben - unten) if tiefe is None else min(abs(tiefe), oben - unten)
            extra = 1.0 if tiefe is None else 0.0
            out.append(G.prisma_netz(G.kreis_profil(x, y, r, 24), oben - h - extra,
                                     h + extra + 1.0, True))
    for a in k.ausschnitte:
        e, tiefe = a["ebene"], a["tiefe"]
        extra = 0.0
        if tiefe is None:
            tiefe = max([core_dot_tiefe(e, p) for p in host.punkte] or [0.0])
            extra = 1.0
        tiefe = max(tiefe, 1e-3)
        out.append(G.netz_abbilden(G.prisma_netz(a["profil"], 1.0, -(tiefe + 1.0 + extra),
                                                 a["rund"]), e))
    return out


def verschmelzen(elemente, auswahl, vorher=None):
    """Boolean union of the selected 3D bodies (also the parts of 3D blocks) to ONE body
    (replaces them in `elemente`). Returns the new body; ValueError (csg3d.CSGFehler)
    if the bodies cannot be merged; None if fewer than two bodies are selected."""
    from katiecad.model import csg3d
    ziele = [e for e in auswahl if ist_3d(e) and e in elemente]
    teile = [k for e in ziele for k in e.koerper()]
    if len(teile) < 2:
        return None
    erg = csg3d.vereinigen([(k.netz(), _schnittkoerper(k)) for k in teile])
    if vorher:
        vorher()                      # e.g. undo snapshot - only when the merge worked
    ids = {id(t) for t in ziele}
    pos = min(i for i, e in enumerate(elemente) if id(e) in ids)
    rest = [e for e in elemente if id(e) not in ids]
    n = Koerper3D(art="netz", netzdaten=erg, layer=ziele[0].layer, farbe=ziele[0].farbe,
                  linientyp=ziele[0].linientyp, eig_farbe=ziele[0].eig_farbe,
                  staerke=ziele[0].staerke)
    rest.insert(min(pos, len(rest)), n)
    elemente[:] = rest
    return n


def gruppe_aufloesen(elemente, gruppen):
    """Replaces the groups by their parts; returns the freed parts."""
    frei = []
    for g in gruppen:
        if not isinstance(g, Gruppe3D) or g not in elemente:
            continue
        i = next(k for k, e in enumerate(elemente) if e is g)
        elemente[i:i + 1] = g.teile
        frei.extend(g.teile)
    return frei


def extrudieren(elemente, ziele, hoehe, z0=0.0, original_behalten=False):
    """Replaces the closed 2D shapes `ziele` by prisms of the given (signed) height."""
    neu = []
    for el in ziele:
        k = extrusion(el, hoehe, z0)
        if k is None:
            continue
        if not original_behalten:
            for i, e in enumerate(elemente):
                if e is el:
                    elemente[i] = k
                    break
        else:
            elemente.append(k)
        neu.append(k)
    return neu


# --------------------------------------------------------------------------
# Holes (bores)
# --------------------------------------------------------------------------
def loch_ziele(auswahl):
    """Prism bodies of the selection (also inside 3D blocks) that can get a hole."""
    out = []
    for el in auswahl:
        if ist_3d(el):
            out.extend(k for k in el.koerper() if k.art == "prisma")
    return out


def loch_oben_z(koerper):
    return max(koerper.z0, koerper.z0 + koerper.hoehe)


def loch_setzen(koerper, x, y, r, tiefe=None):
    """Adds a hole; False if the centre lies outside the base polygon."""
    if koerper.art != "prisma" or r <= 0:
        return False
    if koerper.profil and not G.punkt_in_polygon(x, y, koerper.profil):
        return False
    koerper.loch_hinzufuegen(x, y, r, tiefe)
    return True


# --------------------------------------------------------------------------
# Faces, work planes, sketches
# --------------------------------------------------------------------------
def _netz_offen(nz, richtungen):
    """Copy of mesh `nz` without the faces whose outward normal points in one of the directions
    (the open sides of a hollow body: they must not be hit or picked)."""
    if not richtungen or not nz.punkte:
        return nz
    n_ = len(nz.punkte)
    mitte = (sum(p[0] for p in nz.punkte) / n_, sum(p[1] for p in nz.punkte) / n_,
             sum(p[2] for p in nz.punkte) / n_)
    neu = G.Netz()
    neu.punkte = list(nz.punkte)
    neu.kanten = list(nz.kanten)
    for fl in nz.flaechen:
        pts = [nz.punkte[i] for i in fl]
        nm = G._flaechen_normale(pts) if len(pts) >= 3 else None
        ln = math.sqrt(sum(c * c for c in nm)) if nm else 0.0
        if ln > 1e-12:
            c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts),
                 sum(p[2] for p in pts) / len(pts))
            if nm[0] * (c[0] - mitte[0]) + nm[1] * (c[1] - mitte[1]) + nm[2] * (c[2] - mitte[2]) < 0:
                nm = (-nm[0], -nm[1], -nm[2])
            if any((nm[0] * r[0] + nm[1] * r[1] + nm[2] * r[2]) / ln >= 0.9 for r in richtungen):
                continue
        neu.flaechen.append(list(fl))
    return neu


def _pick_netze(el):
    """[(body, mesh)] of an element for face picking: the carcass of a cabinet block without its open
    sides (front without door, side without side panel), so the mounting plate inside can be picked."""
    if not isinstance(el, Gruppe3D):
        return [(k, k.netz()) for k in el.koerper()]
    r = _offen_richtung(el.teile)
    offene = ([r] if r is not None else []) + _offen_seiten(el.teile)
    return [(k, _netz_offen(k.netz(), offene) if offene and getattr(k, "bez", None) == "Schaltschrank"
            else k.netz()) for k in el.koerper()]


def flaeche_pick(elemente, kamera, cx, cy, mx, my, tol=10.0):
    """Face of a body under the screen point -> (body, plane, face points) or None.
    Directly on an edge or corner (no face is hit exactly) the visible face whose
    outline is within `tol` pixels wins, so edge points can be snapped."""
    o, d = kamera.strahl(mx, my, cx, cy)
    best = None
    for el in elemente:
        if not ist_3d(el):
            continue
        for k, nz in _pick_netze(el):
            tr_ = G.flaeche_treffer(nz, o, d)
            if tr_ is None or (best is not None and tr_[0] >= best[0]):
                continue
            pts = [nz.punkte[i] for i in nz.flaechen[tr_[1]]]
            e = G.ebene_von_flaeche(pts, k.zentrum3())
            if e is not None:
                best = (tr_[0], k, e, pts)
    if best is not None:
        return best[1], best[2], best[3]
    # fallback: front-facing face with the outline closest to the cursor
    cand = None
    for el in elemente:
        if not ist_3d(el):
            continue
        for k, nz in _pick_netze(el):
            zen = k.zentrum3()
            for f in nz.flaechen:
                pts = [nz.punkte[i] for i in f]
                e = G.ebene_von_flaeche(pts, zen)
                if e is None:
                    continue
                w = G.ebene_basis(e)[2]
                _o2, d2 = kamera.strahl(mx, my, cx, cy)
                if G.v_dot(w, d2) > 1e-6:                     # back face
                    continue
                dist = _abstand_zug(kamera, cx, cy, mx, my, pts, True)
                if dist is None or dist > tol:
                    continue
                key = (round(dist, 1), G.v_dot(w, d2))        # nearer outline, then more frontal
                if cand is None or key < cand[0]:
                    cand = (key, k, e, pts)
    if cand is None:
        return None
    return cand[1], cand[2], cand[3]


def punkt_auf_ebene(kamera, cx, cy, mx, my, ebene, raster=None):
    """Local plane coordinates (x, y) under the screen point (grid snapped) or None."""
    o, d = kamera.strahl(mx, my, cx, cy)
    p = G.strahl_auf_ebene(ebene, o, d)
    if p is None:
        return None
    if raster and raster > 0:
        p = (round(p[0] / raster) * raster, round(p[1] / raster) * raster)
    return p


def _zug_fang(zug, geschlossen, out):
    """End points + edge midpoints of a short polyline (round shapes: nothing)."""
    pts = list(zug)
    if len(pts) > 24:
        return
    for p in pts:
        out.append((p, "end"))
    kanten = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if geschlossen and len(pts) > 2 else [])
    for a, b in kanten:
        out.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), "mitte"))


def _kreis_fang(c, r, u, v, out):
    out.append((c, "zentrum"))
    for sx, sy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        out.append(((c[0] + r * (sx * u[0] + sy * v[0]), c[1] + r * (sx * u[1] + sy * v[1]),
                     c[2] + r * (sx * u[2] + sy * v[2])), "end"))


def _el_fang(el, out):
    if isinstance(el, Bemassung3D):
        return
    if isinstance(el, Decke):
        za, zb = el.z_bereich()
        for x, y in el.punkte:
            out.append(((x, y, 0.0), "end"))
        return
    if isinstance(el, Dach):
        z0 = el._zbasis + el.traufe
        for x, y in el.punkte:
            out.append(((x, y, z0), "end"))
        g = el.geometrie()
        for a, b in g["grate"]:
            for q in (a, b):
                out.append(((q[0], q[1], z0 + q[2]), "end"))
        return
    if isinstance(el, Treppe):
        out.append(((el.x, el.y, el._zbasis), "end"))
        return
    if isinstance(el, Wand):                      # centre line of the wall (to join walls)
        for x, y in el.punkte:
            out.append(((x, y, 0.0), "achse"))
            out.append(((x, y, el._zbasis + el.hoehe), "achse"))             # also at the top of the wall
            if el._zbasis:
                out.append(((x, y, el._zbasis), "achse"))
        for i, j in el._segmente():
            (ax, ay), (bx, by) = el.punkte[i], el.punkte[j]
            out.append((((ax + bx) / 2, (ay + by) / 2, 0.0), "mitte"))
        return
    if isinstance(el, Skizze3D):
        if el.form == "kreis" and len(el.daten) >= 3:
            u, v, _w = G.ebene_basis(el.ebene)
            c = G.ebene_punkt(el.ebene, el.daten[0], el.daten[1])
            _kreis_fang(c, float(el.daten[2]), u, v, out)
        elif el.form == "bogen" and len(el.daten) >= 6:
            for i in (0, 4):                              # start and end point
                out.append((G.ebene_punkt(el.ebene, el.daten[i], el.daten[i + 1]), "end"))
            pr = el.profil()
            if pr:
                m = pr[len(pr) // 2]
                out.append((G.ebene_punkt(el.ebene, m[0], m[1]), "mitte"))
        elif el.form == "ellipse" and len(el.daten) >= 4:
            cx, cy, a_, b_ = (float(v) for v in el.daten[:4])
            rot = math.radians(float(el.daten[4]) if len(el.daten) > 4 else 0.0)
            out.append((G.ebene_punkt(el.ebene, cx, cy), "zentrum"))
            for sx, sy in ((a_, 0), (0, b_), (-a_, 0), (0, -b_)):
                x = cx + sx * math.cos(rot) - sy * math.sin(rot)
                y = cy + sx * math.sin(rot) + sy * math.cos(rot)
                out.append((G.ebene_punkt(el.ebene, x, y), "end"))
        elif el.form == "spline":
            for pt in el.daten[:50]:
                out.append((G.ebene_punkt(el.ebene, pt[0], pt[1]), "end"))
        else:
            _zug_fang(el.zug3(), el.geschlossen(), out)
        return
    if isinstance(el, Kreis):
        _kreis_fang((el.cx, el.cy, 0.0), el.r, (1, 0, 0), (0, 1, 0), out)
        return
    if isinstance(el, Bogen):
        out.append(((el.cx, el.cy, 0.0), "zentrum"))
        bp = bogen_punkte(el.cx, el.cy, el.r, el.start, el.ende, 2)
        for x, y in (bp[0], bp[-1]):
            out.append(((x, y, 0.0), "end"))
        return
    if isinstance(el, Ellipse):
        out.append(((el.cx, el.cy, 0.0), "zentrum"))
        return
    if isinstance(el, ZUSAMMENGESETZT):
        for k in el.aufgeloest():
            _el_fang(k, out)
        return
    for zug, closed in flache_zuege(el):
        _zug_fang([(x, y, 0.0) for x, y in zug], closed, out)


def _prisma_ringe(nz):
    """Prism mesh (as built by prisma_netz): (n, ring0, ring1, set of the profile points with a vertical edge)
    or None. Works for any orientation of the body (also on a tilted work plane)."""
    if len(nz.punkte) < 6 or len(nz.punkte) % 2:
        return None
    n = len(nz.punkte) // 2
    kset = set()
    for i, j in nz.kanten:
        kset.add((i, j) if i < j else (j, i))
    if (0, n) not in kset:
        return None
    ring0, ring1 = nz.punkte[:n], nz.punkte[n:]
    scharf = {i for i in range(n) if (i, i + n) in kset}
    return n, ring0, ring1, scharf


def _ring_rund(ring):
    """True if the points lie on a circle (cylinder cap)."""
    n = len(ring)
    c = tuple(sum(p[k] for p in ring) / n for k in range(3))
    r = [math.dist(p, c) for p in ring]
    m = sum(r) / n
    return m > 1e-9 and (max(r) - min(r)) / m < 0.02, c


def fang_kandidaten(elemente):
    """Snap candidates [(3D point, kind)] with kind end / mitte / zentrum."""
    out = []
    for _el, nz in koerper_netze(elemente):
        pr = _prisma_ringe(nz) if len(nz.punkte) > 24 else None
        if pr is not None:
            n, ring0, ring1, scharf = pr
            rund, c0 = _ring_rund(ring0)
            if rund:                                              # cylinder: only the cap centres
                out.append((c0, "zentrum"))
                out.append((_ring_rund(ring1)[1], "zentrum"))
                continue
            # profile with rounded corners: only the sharp points (ends of the arcs) and the straight
            # edges between two of them; the points inside an arc are no snap points
            for i in sorted(scharf):
                a, b = ring0[i], ring1[i]
                out.append((a, "end"))
                out.append((b, "end"))
                out.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), "mitte"))
                j = (i + 1) % n
                if j in scharf:
                    for ring in (ring0, ring1):
                        a2, b2 = ring[i], ring[j]
                        if math.dist(a2, b2) < 3.0:             # tiny pieces between two arcs: no midpoint
                            continue
                        out.append((((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2, (a2[2] + b2[2]) / 2), "mitte"))
            continue
        if ist_3d(_el) and len(nz.punkte) > 24:                       # other round body: only the cap centres
            zs = [p[2] for p in nz.punkte]
            z0, z1 = min(zs), max(zs)
            for zz in (z0, z1):
                ring = [p for p in nz.punkte if abs(p[2] - zz) < 1e-6]
                if ring:
                    out.append(((sum(p[0] for p in ring) / len(ring),
                                 sum(p[1] for p in ring) / len(ring), zz), "zentrum"))
            continue
        for p in nz.punkte:
            out.append((p, "end"))
        for i, j in nz.kanten:
            a, b = nz.punkte[i], nz.punkte[j]
            out.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), "mitte"))
    for el in elemente:                       # top-hat rail: centre of the underside (where devices are placed)
        for t in (el.teile if isinstance(el, Gruppe3D) else [el]):
            for pkt in hutschiene_fangpunkte(t):
                out.append((pkt, "mitte"))
    for el in elemente:
        if not ist_3d(el):
            _el_fang(el, out)
    return out


def _ebenen_segmente(elemente, ebene, grenze=600):
    """Straight segments (local plane coordinates) of body edges and sketch lines lying in the plane."""
    segs = []

    def add(a, b):
        la, lb = G.ebene_lokal(ebene, a), G.ebene_lokal(ebene, b)
        if abs(la[2]) < 1e-3 and abs(lb[2]) < 1e-3 and (la[0] - lb[0]) ** 2 + (la[1] - lb[1]) ** 2 > 1e-9:
            segs.append(((la[0], la[1]), (lb[0], lb[1])))
    for el in elemente:
        if len(segs) > grenze:
            break
        if ist_3d(el):
            for nz in netze_von(el):
                for i, j in nz.kanten:
                    add(nz.punkte[i], nz.punkte[j])
        elif isinstance(el, Skizze3D) and el.form not in ("kreis", "bogen", "ellipse", "spline"):
            z = list(el.zug3())
            for a_, b_ in zip(z, z[1:]) if len(z) < 200 else []:
                add(a_, b_)
            if el.geschlossen() and len(z) > 2 and len(z) < 200:
                add(z[-1], z[0])
    return segs


def schnitt_kandidaten(elemente, ebene):
    """Intersection points [(3D point, "schnitt")] of the straight edges / lines lying in `ebene`
    (crossings and T-junctions inside the segments; shared end points are snapped as end points)."""
    segs = _ebenen_segmente(elemente, ebene)
    out, n = [], len(segs)
    for i in range(n):
        (x1, y1), (x2, y2) = segs[i]
        for j in range(i + 1, n):
            (x3, y3), (x4, y4) = segs[j]
            d1x, d1y, d2x, d2y = x2 - x1, y2 - y1, x4 - x3, y4 - y3
            den = d1x * d2y - d1y * d2x
            if abs(den) < 1e-9 * (math.hypot(d1x, d1y) * math.hypot(d2x, d2y) + 1e-12):
                continue
            t = ((x3 - x1) * d2y - (y3 - y1) * d2x) / den
            u = ((x3 - x1) * d1y - (y3 - y1) * d1x) / den
            if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
                out.append((G.ebene_punkt(ebene, x1 + t * d1x, y1 + t * d1y), "schnitt"))
    return out


def fang_suche(elemente, kamera, cx, cy, mx, my, tol=12.0, filt=None, ebene=None):
    """Nearest snap candidate within `tol` pixels -> (point, kind) or None.
    Centres win over end points, end points over midpoints on a tie."""
    rang = {"achse": 0, "zentrum": 0, "end": 1, "schnitt": 1, "mitte": 2}
    best, bw = None, None
    kand = fang_kandidaten(elemente)
    if ebene is not None:
        kand = kand + schnitt_kandidaten(elemente, ebene)
    for p, art in kand:
        if filt is not None and not filt(p):
            continue
        q = kamera.proj(p, cx, cy)
        if q is None:
            continue
        d = math.hypot(q[0] - mx, q[1] - my)
        if d > tol:
            continue
        w = (round(d / 4.0), rang.get(art, 3), d)
        if bw is None or w < bw:
            best, bw = (p, art), w
    return best


def fang_punkt(elemente, kamera, cx, cy, mx, my, tol=12.0):
    """Nearest snap point of the scene within `tol` pixels (point only)."""
    r = fang_suche(elemente, kamera, cx, cy, mx, my, tol)
    return r[0] if r else None


def host_finden(elemente, ebene, punkt=None):
    """Body whose face lies in the work plane `ebene`. With `punkt` (local plane point,
    e.g. the sketch centre) the body whose face contains that point wins, so two bodies
    with faces in the same plane are told apart; otherwise the first match."""
    u, v, w = G.ebene_basis(ebene)
    erste = None
    for el in elemente:
        if not ist_3d(el):
            continue
        for k in el.koerper():
            if k.art != "prisma":
                continue
            nz = k.netz()
            zen = k.zentrum3()
            for f in nz.flaechen:
                pts = [nz.punkte[i] for i in f]
                e2 = G.ebene_von_flaeche(pts, zen)
                if e2 is None:
                    continue
                w2 = G.ebene_basis(e2)[2]
                if G.v_dot(w, w2) < 0.999:
                    continue
                if abs(G.v_dot(G.v_sub(tuple(ebene[:3]), tuple(e2[:3])), w2)) > 1e-3:
                    continue
                if erste is None:
                    erste = k
                if punkt is None:
                    return k
                wp = G.ebene_punkt(ebene, punkt[0], punkt[1])
                lok = [G.ebene_lokal(ebene, p) for p in pts]
                if G.punkt_in_polygon(G.ebene_lokal(ebene, wp)[0], G.ebene_lokal(ebene, wp)[1],
                                      [(q[0], q[1]) for q in lok]):
                    return k
    return erste


def skizze_in_ausschnitt(elemente, skizze, tiefe=None):
    """Cuts the sketch into the body it lies on (hole / pocket); True if done."""
    prof = skizze.profil()
    mitte = (sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)) if prof else None
    host = host_finden(elemente, skizze.ebene, mitte)
    if host is None or len(prof) < 3:
        return False
    host.ausschnitt_hinzufuegen(skizze.ebene, prof, tiefe, skizze.rund())
    for i, e in enumerate(elemente):
        if e is skizze:
            del elemente[i]
            break
    return True


def extrusion_abschliessen(elemente, koerper):
    """After pulling a sketch downwards (negative height) the prism becomes a
    pocket of the body it was sitting on. True if converted."""
    if not isinstance(koerper, Koerper3D) or not koerper.ebene or koerper.hoehe >= -1e-9:
        return False
    pr = koerper.profil
    mitte = (sum(p[0] for p in pr) / len(pr), sum(p[1] for p in pr) / len(pr)) if pr else None
    host = host_finden([e for e in elemente if e is not koerper], koerper.ebene, mitte)
    if host is None:
        return False
    host.ausschnitt_hinzufuegen(koerper.ebene, koerper.profil, abs(koerper.hoehe), koerper.rund)
    for i, e in enumerate(elemente):
        if e is koerper:
            del elemente[i]
            break
    return True


# --------------------------------------------------------------------------
# Dimensions of a body (size editing)
# --------------------------------------------------------------------------
def _profil_art(k):
    pr = k.profil
    if len(pr) == 4:
        xs = sorted(set(round(p[0], 6) for p in pr)); ys = sorted(set(round(p[1], 6) for p in pr))
        if len(xs) == 2 and len(ys) == 2:
            return "rechteck"
    if k.rund and len(pr) >= 8:
        return "kreis"
    return "frei"


def parameter(el):
    """[(key, value_mm)] that can be edited for a body / sketch; [] if none."""
    if isinstance(el, Koerper3D):
        if el.art == "kugel" and el.kugel:
            return [("radius", el.kugel[3])]
        art = _profil_art(el)
        out = []
        if art == "rechteck":
            xs = [p[0] for p in el.profil]; ys = [p[1] for p in el.profil]
            out += [("breite", max(xs) - min(xs)), ("tiefe", max(ys) - min(ys))]
        elif art == "kreis":
            cx = sum(p[0] for p in el.profil) / len(el.profil)
            cy = sum(p[1] for p in el.profil) / len(el.profil)
            out.append(("radius", max(math.hypot(p[0] - cx, p[1] - cy) for p in el.profil)))
        else:
            out.append(("faktor", 100.0))
        if el.art in ("prisma", "pyramide"):
            out.append(("hoehe", abs(el.hoehe)))
        return out
    if isinstance(el, Skizze3D):
        d = el.daten
        if el.form == "kreis" and len(d) >= 3:
            return [("radius", d[2])]
        if el.form == "rechteck" and len(d) >= 4:
            return [("breite", abs(d[2] - d[0])), ("tiefe", abs(d[3] - d[1]))]
    return []


def parameter_setzen(el, par):
    """Applies the values of `par` (key -> mm); bodies keep their lower left corner /
    centre. Returns True if something changed."""
    if isinstance(el, Skizze3D):
        d = el.daten
        if el.form == "kreis" and "radius" in par and par["radius"] > 0:
            d[2] = par["radius"]
            return True
        if el.form == "rechteck" and len(d) >= 4:
            x1, x2 = sorted((d[0], d[2])); y1, y2 = sorted((d[1], d[3]))
            w = par.get("breite", x2 - x1); t = par.get("tiefe", y2 - y1)
            if w <= 0 or t <= 0:
                return False
            el.daten = [x1, y1, x1 + w, y1 + t]
            return True
        return False
    if not isinstance(el, Koerper3D):
        return False
    ok = False
    if el.art == "kugel" and el.kugel and par.get("radius", 0) > 0:
        el.kugel = (el.kugel[0], el.kugel[1], el.kugel[2], par["radius"])
        ok = True
    elif el.profil:
        art = _profil_art(el)
        xs = [p[0] for p in el.profil]; ys = [p[1] for p in el.profil]
        fx = fy = 1.0
        ax, ay = min(xs), min(ys)
        if art == "rechteck":
            w0, t0 = max(xs) - min(xs), max(ys) - min(ys)
            fx = par.get("breite", w0) / w0 if w0 > 1e-12 else 1.0
            fy = par.get("tiefe", t0) / t0 if t0 > 1e-12 else 1.0
        elif art == "kreis":
            ax = sum(xs) / len(xs); ay = sum(ys) / len(ys)
            r0 = max(math.hypot(p[0] - ax, p[1] - ay) for p in el.profil)
            fx = fy = par.get("radius", r0) / r0 if r0 > 1e-12 else 1.0
        else:
            ax = sum(xs) / len(xs); ay = sum(ys) / len(ys)
            fx = fy = par.get("faktor", 100.0) / 100.0
        if fx > 0 and fy > 0 and (abs(fx - 1) > 1e-12 or abs(fy - 1) > 1e-12):
            el.profil = [(ax + (x - ax) * fx, ay + (y - ay) * fy) for (x, y) in el.profil]
            if el.spitze:
                el.spitze = (ax + (el.spitze[0] - ax) * fx, ay + (el.spitze[1] - ay) * fy)
            ok = True
    if el.art in ("prisma", "pyramide") and par.get("hoehe", 0) > 0:
        el.hoehe = math.copysign(par["hoehe"], el.hoehe if el.hoehe else 1.0)
        ok = True
    return ok


# --------------------------------------------------------------------------
# 3D view inside a layout viewport
# --------------------------------------------------------------------------
def vp_ansicht_setzen(vp, elemente, yaw, pitch, persp=False):
    """Switches viewport `vp` to the 3D wireframe view and fits it to the model."""
    k = G.Kamera(yaw=yaw, pitch=pitch, perspektive=persp)
    pts = szene_punkte(elemente)
    if pts:
        k.anpassen(pts, vp.breite, vp.hoehe, rand=max(2.0, min(vp.breite, vp.hoehe) * 0.05))
        vp.zoom = k.skala
        vp.modell_zentrum_x, vp.modell_zentrum_y = k.ziel[0], k.ziel[1]
        zielz, abstand = k.ziel[2], k.abstand
    else:
        zielz, abstand = 0.0, 1500.0
    verdeckt = bool((vp.ansicht3d or {}).get("verdeckt"))    # setting stays when the view changes
    vp.ansicht3d = {"yaw": float(yaw), "pitch": float(pitch), "persp": bool(persp),
                    "zielz": float(zielz), "abstand": float(abstand)}
    if verdeckt:
        vp.ansicht3d["verdeckt"] = True


def vp_kamera(vp, skala):
    a = vp.ansicht3d or {}
    return G.Kamera(yaw=a.get("yaw", -45.0), pitch=a.get("pitch", 35.264),
                    ziel=(vp.modell_zentrum_x, vp.modell_zentrum_y, a.get("zielz", 0.0)),
                    abstand=a.get("abstand", 1500.0), skala=skala,
                    perspektive=bool(a.get("persp")))


def szene_segmente(elemente, kamera, cx, cy, sichtbar=None, verdeckt=False, cache=None, aufloesung=1.0):
    """Projected wireframe of the scene: ([(element, ((x1, y1), (x2, y2))...)], [(element, (x, y), text)]).
    verdeckt=True: only the visible edges of the 3D bodies (hidden-line removal, no dashed lines)."""
    linien, texte = [], []
    if verdeckt:
        sicht_el = [el for el in elemente if sichtbar is None or sichtbar(el)]
        paare, offen = koerper_netze_offen(sicht_el)
        f = float(aufloesung)            # PDF (mm): compute magnified, so the pixel tolerances fit
        if f != 1.0:
            k2 = copy.copy(kamera)
            k2.skala = kamera.skala * f
            erg = verdeckt_ergebnis(paare, offen, k2, cx * f, cy * f, cache) if paare else {}
        else:
            erg = verdeckt_ergebnis(paare, offen, kamera, cx, cy, cache) if paare else {}
        fertig = set()
        for el, _nz in paare:
            if id(el) in fertig:
                continue
            fertig.add(id(el))
            for pl in erg.get(id(el), ([], []))[0]:
                linien.extend((el, ((a[0] / f, a[1] / f), (b[0] / f, b[1] / f)))
                              for a, b in zip(pl, pl[1:]))
    for el in elemente:
        if sichtbar is not None and not sichtbar(el):
            continue
        if hat_netze(el):
            if verdeckt:
                continue
            for traeger, nz in farb_netze(el):
                for (i, j) in nz.kanten:
                    seg = kamera.proj_segment(nz.punkte[i], nz.punkte[j], cx, cy)
                    if seg:
                        linien.append((traeger, seg))
            continue
        for zug, geschlossen in zuege3(el):
            pts = list(zug) + ([zug[0]] if geschlossen and len(zug) > 2 else [])
            for a, b in zip(pts, pts[1:]):
                seg = kamera.proj_segment(a, b, cx, cy)
                if seg:
                    linien.append((el, seg))
        if isinstance(el, Bemassung3D):
            q = kamera.proj(el.text_pos3(), cx, cy)
            if q:
                texte.append((el, (q[0], q[1]), el.wert_text()))
        elif isinstance(el, Text3D) and el.ebene is None:
            q = kamera.proj(el.p, cx, cy)
            if q:
                texte.append((el, (q[0], q[1]), el.inhalt))
    return linien, texte


def kanal_fuellung(elemente, kamera, cx, cy, sichtbar=None, verdeckt=False, cache=None, aufloesung=1.0):
    """Light fill of the cable ducts for szene_segmente: [(element, [polygon, ...])]."""
    from katiecad.model.kanalfuellung import sichtbare_flaechen
    paare, offen = koerper_netze_offen([el for el in elemente if (verdeckt or ist_3d(el))
                                        and (sichtbar is None or sichtbar(el))])
    f = float(aufloesung)
    k = copy.copy(kamera)
    k.skala = kamera.skala * f
    return [(el, [[(x / f, y / f) for x, y in p] for p in polys]) for el, polys in
            sichtbare_flaechen(paare, offen, k, cx * f, cy * f, verdeckt, cache)]


def clip_segment(seg, rect):
    """Liang-Barsky: segment clipped to rect (x1, y1, x2, y2) or None."""
    (x0, y0), (x1, y1) = seg
    xmin, ymin, xmax, ymax = rect
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return None
            t0 = max(t0, t)
        else:
            if t < t0:
                return None
            t1 = min(t1, t)
    return ((x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy))


# ============================================================
# Stretch (command STRECKEN in 3D)
# ============================================================
def _teile_flach(elemente):
    out = []
    for el in elemente:
        if isinstance(el, Gruppe3D):
            out.extend(_teile_flach(el.teile))
        else:
            out.append(el)
    return out


def auswahl_bbox3(elemente):
    bs = [b for b in (t.bbox3() for t in _teile_flach(elemente) if hasattr(t, "bbox3")) if b]
    if not bs:
        return None
    return (min(b[0] for b in bs), min(b[1] for b in bs), min(b[2] for b in bs),
            max(b[3] for b in bs), max(b[4] for b in bs), max(b[5] for b in bs))


def _koerper_dehnen(k, i, lo, hi, nlo, nhi):
    """Resizes the extent [lo, hi] of the body `k` along axis i to [nlo, nhi].
    -> False if this kind of body cannot be stretched (work plane, merged body, sphere,
    cut-outs)."""
    if k.art not in ("prisma", "pyramide") or k.ebene or k.ausschnitte:
        return False
    if hi - lo < 1e-9 or nhi - nlo < 1e-6:
        return False
    if i == 2:
        if k.hoehe >= 0:
            k.z0, k.hoehe = nlo, nhi - nlo
        else:
            k.z0, k.hoehe = nhi, -(nhi - nlo)
        return True
    f = (nhi - nlo) / (hi - lo)

    def m(u):
        return nlo + (u - lo) * f

    k.profil = [((m(x), y) if i == 0 else (x, m(y))) for (x, y) in k.profil]
    if k.spitze:
        k.spitze = (m(k.spitze[0]), k.spitze[1]) if i == 0 else (k.spitze[0], m(k.spitze[1]))
    k.loecher = [((m(x), y, r, t) if i == 0 else (x, m(y), r, t)) for (x, y, r, t) in k.loecher]
    return True


def strecken(elemente, i, seite, delta, tol=None, gross=0.5):
    """Stretches 3D objects along axis i (0 = X, 1 = Y, 2 = Z): the face of the
    selection on `seite` (+1 = maximum side, -1 = minimum side) moves by `delta`.
    Parts that reach the moving face (within `tol`, default 1 % of the extent, at least 5 mm) and are large along the axis (>= `gross` of the whole
    extent, e.g. carcass or door) change their size, small parts there (rails, handles ...)
    move along, all other parts stay. -> (stretched, moved, unchanged)"""
    teile = _teile_flach(elemente)
    bb = auswahl_bbox3(elemente)
    if bb is None or abs(delta) < 1e-12:
        return 0, 0, 0
    lo_g, hi_g = bb[i], bb[i + 3]
    C = hi_g if seite > 0 else lo_g
    gesamt = max(hi_g - lo_g, 1e-9)
    if tol is None:                  # parts slightly set back (door, side panels) still count
        tol = max(5.0, 0.01 * gesamt)
    n_dehn = n_bew = n_fest = 0
    alt, spaeter = [], []                # old boxes of the parts that moved / stretched, large parts left over
    for t in teile:
        b = t.bbox3() if hasattr(t, "bbox3") else None
        if not b:
            n_fest += 1
            continue
        lo, hi = b[i], b[i + 3]
        beruehrt = hi >= C - tol if seite > 0 else lo <= C + tol
        if not beruehrt:
            if isinstance(t, Koerper3D) and (hi - lo) >= gross * gesamt:
                spaeter.append((t, b))
            continue
        alt.append(b)
        gross_genug = (hi - lo) >= gross * gesamt
        if gross_genug and isinstance(t, Koerper3D):
            nlo, nhi = (lo, hi + delta) if seite > 0 else (lo + delta, hi)
            if _koerper_dehnen(t, i, lo, hi, nlo, nhi):
                n_dehn += 1
                continue
            n_fest += 1                      # large but not stretchable: stays
            continue
        if hasattr(t, "verschieben"):
            d = [0.0, 0.0, 0.0]
            d[i] = delta
            t.verschieben(*d)
            n_bew += 1
        else:
            n_fest += 1
    # large parts that end exactly at a part that moved (frame rails between the posts) follow it
    for t, b in spaeter:
        lo, hi = b[i], b[i + 3]
        kante = hi if seite > 0 else lo
        for a_ in alt:
            nahe = abs(a_[i] - kante) < 1e-6 if seite > 0 else abs(a_[i + 3] - kante) < 1e-6
            quer = all(a_[k] <= b[k + 3] + 1e-6 and b[k] <= a_[k + 3] + 1e-6 for k in range(3) if k != i)
            if nahe and quer:
                nlo, nhi = (lo, hi + delta) if seite > 0 else (lo + delta, hi)
                if _koerper_dehnen(t, i, lo, hi, nlo, nhi):
                    n_dehn += 1
                break
    return n_dehn, n_bew, n_fest
