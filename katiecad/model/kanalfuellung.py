# -*- coding: utf-8 -*-
"""
katiecad/model/kanalfuellung.py - Light fill of cable ducts (NO Tkinter).

Ducts with the hatch "zart" get a translucent fill in their own colour (KANAL_DECKKRAFT). In the plan this is
simply the outline; for 3D ducts this module finds the faces that point to the viewer and - with
hidden lines - the parts of them that are not covered by other bodies.
"""
import math

from katiecad.model import geom3d as G
from katiecad.model.core import Gruppe3D, Koerper3D

EPS_PX2 = 0.05                    # smaller pieces (px^2) are dropped
TOL_MM = 0.5                      # a covering face must be clearly in front


def ist_fuellung(nz):
    """True for the mesh of a duct body with the light fill (marked by Koerper3D.netze)."""
    return bool(getattr(nz, "kanal_fuellung", False))


def _aussen(nz):
    """[(point indices, outward normal)] of the faces of a duct mesh."""
    fl, n = nz.flaechen, len(nz.punkte) // 2
    out = []
    if len(fl) == n + 2 and len(nz.punkte) == 2 * n:           # plain prism (see prisma_netz)
        p = nz.punkte
        achse = G.v_sub(p[n], p[0])
        sinn = 1.0 if G.v_dot(G._flaechen_normale([p[i] for i in fl[n]]), achse) > 0 else -1.0
        for i in range(n):
            d = G.v_sub(p[(i + 1) % n], p[i])
            out.append((fl[i], G.v_mul(G.v_cross(d, achse), sinn)))
        out.append((fl[n], G.v_mul(achse, -1.0)))
        out.append((fl[n + 1], achse))
        return out
    m = tuple(sum(q[k] for q in nz.punkte) / max(1, len(nz.punkte)) for k in range(3))
    for f in fl:                                               # rounded edges: away from the centre
        pts = [nz.punkte[i] for i in f]
        c = tuple(sum(q[k] for q in pts) / len(pts) for k in range(3))
        nm = G._flaechen_normale(pts)
        out.append((f, nm if G.v_dot(nm, G.v_sub(c, m)) >= 0 else G.v_mul(nm, -1.0)))
    return out


def dreiecke_mitte(nz):
    """[(a, b, c, centre of the face)] of all faces of a duct mesh for the GPU view: with the common
    centre the triangles of a face stay together (no gap along the diagonal)."""
    out = []
    for f in nz.flaechen:
        pts = [nz.punkte[i] for i in f]
        m = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
        out += [(pts[i], pts[j], pts[k], m) for i, j, k in G.triangulieren(pts)]
    return out


def plan_flaechen(el):
    """Plan view (from above): polygons [(x, y)...] of the filled ducts in a body / 3D block."""
    out = []
    if isinstance(el, Gruppe3D):
        for t in el.teile:
            out += plan_flaechen(t)
    elif isinstance(el, Koerper3D) and el.kanal:
        nz = el.netze()[0]
        if ist_fuellung(nz):
            for f, nm in _aussen(nz):
                if nm[2] > 1e-9 * (G.v_len(nm) or 1.0):
                    poly = [(nz.punkte[i][0], nz.punkte[i][1]) for i in f]
                    if abs(_flaeche(poly)) > 1e-6:
                        out.append(poly)
    return out


# ---- convex polygons on the screen --------------------------------------
def _flaeche(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2.0


def _teilen(poly, a, b):
    """Splits a convex polygon at the line a-b -> (left part, right part)."""
    ex, ey = b[0] - a[0], b[1] - a[1]
    links, rechts = [], []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]
        dp = ex * (p[1] - a[1]) - ey * (p[0] - a[0])
        dq = ex * (q[1] - a[1]) - ey * (q[0] - a[0])
        if (dp > 0 > dq) or (dp < 0 < dq):
            t = dp / (dp - dq)
            s = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            links.append(s)
            rechts.append(s)
        if dq >= 0:
            links.append(q)
        if dq <= 0:
            rechts.append(q)
    return links, rechts


def _konvex(p):
    vz = 0
    for i in range(len(p)):
        a, b, c = p[i - 2], p[i - 1], p[i]
        k = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(k) > 1e-9:
            if vz and (k > 0) != (vz > 0):
                return False
            vz = k
    return True


class _Flaeche:
    """Convex face on the screen (counter-clockwise) with its depth as a function of (x, y)."""
    __slots__ = ("p", "box", "g", "persp")

    def __init__(self, pts, persp):
        p = [(q[0], q[1]) for q in pts]
        a = _flaeche(p)
        self.p = p if a >= 0 else p[::-1]
        self.persp = persp
        self.box = (min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p))
        # the depth (perspective: its reciprocal) is linear on the screen
        w = [1.0 / q[2] if persp else q[2] for q in pts]
        o, best, self.g = pts[0], 0.0, None
        for i in range(1, len(pts) - 1):
            x1, y1 = pts[i][0] - o[0], pts[i][1] - o[1]
            x2, y2 = pts[i + 1][0] - o[0], pts[i + 1][1] - o[1]
            det = x1 * y2 - x2 * y1
            if abs(det) > abs(best):
                best = det
                d1, d2 = w[i] - w[0], w[i + 1] - w[0]
                gx, gy = (d1 * y2 - d2 * y1) / det, (x1 * d2 - x2 * d1) / det
                self.g = (gx, gy, w[0] - gx * o[0] - gy * o[1])

    def tiefe(self, x, y):
        w = self.g[0] * x + self.g[1] * y + self.g[2]
        if self.persp:
            return 1.0 / w if w > 1e-12 else float("inf")
        return w


def _flaechen_px(punkte, idx_liste, persp):
    """Projected faces (points `punkte`, None = behind the camera) as convex _Flaeche objects."""
    out = []
    for idx in idx_liste:
        pts = [punkte[i] for i in idx]
        if len(pts) < 3 or any(q is None for q in pts):
            continue
        teile = [pts] if len(pts) == 3 or _konvex(pts) else [
            [pts[a], pts[b], pts[c]] for a, b, c in G.triangulieren([(q[0], q[1], 0.0) for q in pts])]
        for t in teile:
            if abs(_flaeche(t)) > EPS_PX2:
                f = _Flaeche(t, persp)
                if f.g is not None:
                    out.append(f)
    return out


def _trifft(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _abziehen(stuecke, fl, decker, gleich_deckt):
    """Removes from the convex pieces of face `fl` what the face `decker` covers."""
    out = []
    q = decker.p
    for st in stuecke:
        rest, neu = st, []
        for i in range(len(q)):
            rest, weg = _teilen(rest, q[i - 1], q[i])
            if len(weg) >= 3 and abs(_flaeche(weg)) > EPS_PX2:
                neu.append(weg)
            if len(rest) < 3:
                break
        if len(rest) < 3 or abs(_flaeche(rest)) <= EPS_PX2:    # no overlap: stays in one piece
            out.append(st)
            continue
        x = sum(p[0] for p in rest) / len(rest)
        y = sum(p[1] for p in rest) / len(rest)
        d = fl.tiefe(x, y) - decker.tiefe(x, y)
        if d > TOL_MM or (gleich_deckt and d > -TOL_MM):
            out.extend(neu)
        else:
            out.append(st)
    return out


def _signatur(paare, offen, kamera, cx, cy, verdeckt):
    return (round(kamera.yaw, 4), round(kamera.pitch, 4), tuple(round(v, 3) for v in kamera.ziel),
            round(kamera.abstand, 3), round(kamera.skala, 5), kamera.perspektive, round(cx, 2),
            round(cy, 2), verdeckt,
            tuple((id(el), ist_fuellung(nz), len(nz.punkte),
                   round(sum(c for p in nz.punkte for c in p), 2), offen.get(id(nz)))
                  for el, nz in paare if verdeckt or ist_fuellung(nz)))


def sichtbare_flaechen(paare, offen, kamera, cx, cy, verdeckt=False, cache=None):
    """Light fill of the 3D ducts: [(element, [polygon in pixels, ...])].
    paare / offen: as from szene3d.koerper_netze_offen. verdeckt: only the parts that no other
    body covers. `cache`: list that keeps (signature, result)."""
    if not any(ist_fuellung(nz) for _el, nz in paare):
        return []
    sig = _signatur(paare, offen, kamera, cx, cy, verdeckt)
    if cache and cache[0][0] == sig:
        return cache[0][1]
    persp = kamera.perspektive
    f = kamera.basis()[2]
    auge = kamera.auge()
    kanaele = []                                               # (element, mesh id, front faces)
    for el, nz in paare:
        if ist_fuellung(nz):
            vorn = []
            for idx, nm in _aussen(nz):
                blick = G.v_sub(nz.punkte[idx[0]], auge) if persp else f
                if G.v_dot(nm, blick) < -1e-9 * (G.v_len(nm) * G.v_len(blick) or 1.0):
                    vorn.append(idx)
            px = [kamera.proj(p, cx, cy) for p in nz.punkte]
            kanaele.append((el, id(nz), _flaechen_px(px, vorn, persp)))
    boxen = [fl.box for _e, _i, fls in kanaele for fl in fls]
    decker = []                                                # faces of all other bodies
    if verdeckt and boxen:
        gesamt = (min(b[0] for b in boxen), min(b[1] for b in boxen),
                  max(b[2] for b in boxen), max(b[3] for b in boxen))
        for _el, nz in paare:
            if ist_fuellung(nz) or not nz.punkte:
                continue
            px = [kamera.proj(p, cx, cy) for p in nz.punkte]
            da = [q for q in px if q is not None]
            if not da or not _trifft((min(q[0] for q in da), min(q[1] for q in da),
                                      max(q[0] for q in da), max(q[1] for q in da)), gesamt):
                continue
            if offen.get(id(nz)):                              # open cabinet: without its open sides
                tris = [[kamera.proj(p, cx, cy) for p in t] for t in nz.dreiecke(offen[id(nz)])]
                pkt = [q for t in tris for q in t]
                decker += _flaechen_px(pkt, [(i, i + 1, i + 2) for i in range(0, len(pkt), 3)], persp)
            else:
                decker += _flaechen_px(px, nz.flaechen, persp)
    je_el, folge = {}, []
    for k, (el, _nid, fls) in enumerate(kanaele):
        for m, fl in enumerate(fls):
            stuecke = [fl.p]
            for d in decker:
                if _trifft(d.box, fl.box):
                    stuecke = _abziehen(stuecke, fl, d, False)
                    if not stuecke:
                        break
            for k2, (_e2, _n2, fls2) in enumerate(kanaele):    # other ducts, own faces (T-piece)
                if k2 != k and not verdeckt:
                    continue
                for m2, d in enumerate(fls2):
                    if stuecke and d is not fl and _trifft(d.box, fl.box):
                        # ducts overlapping in one plane (corners): filled only once
                        stuecke = _abziehen(stuecke, fl, d, k2 < k)
            if stuecke:
                if id(el) not in je_el:
                    je_el[id(el)] = []
                    folge.append((el, je_el[id(el)]))
                je_el[id(el)].extend(stuecke)
    if cache is not None:
        cache[:] = [(sig, folge)]
    return folge
