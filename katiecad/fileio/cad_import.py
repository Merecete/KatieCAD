# -*- coding: utf-8 -*-
"""
katiecad/fileio/cad_import.py - Robust DXF/DWG import for KatieCAD.
Contains NO Tkinter. Called by CadApp._cad_import.

Supported (DXF):
  LINE, CIRCLE, ARC, ELLIPSE, SPLINE, LWPOLYLINE, POLYLINE (2D/3D, with
  bulges), TEXT, MTEXT, ATTRIB, HATCH, SOLID/TRACE, 3DFACE, LEADER,
  MLEADER, DIMENSION (as geometry), INSERT/MINSERT (resolved,
  also nested). 3D entities (3DSOLID, BODY, REGION, MESH, POLYFACE,
  POLYMESH, 3D polylines and 3D 3DFACE/SOLID/TRACE/LINE) are imported as
  3D bodies (Koerper3D, art "netz"); flat geometry stays 2D as before.
In addition: layer colours (ACI/RGB), layers off/frozen, line types,
line weights, units ($INSUNITS -> mm), OCS (extrusion -Z),
damaged files via ezdxf.recover.

DWG: converted to DXF by the built-in ezdwg (pip dependency, MIT); LibreDWG (dwg2dxf) only as a
fallback if the user has installed it separately (KatieCAD bundles nothing).
"""

import math
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

from katiecad.model.core import (
    FARBEN, ZEICHEN_FARBE, Layer, Linie, Kreis, Bogen, Polylinie, Text, Schraffur,
    Koerper3D,
)

try:
    import ezdxf
    from ezdxf import recover as _recover
    EZDXF_OK = True
except ImportError:                                   # pragma: no cover
    ezdxf = None
    _recover = None
    EZDXF_OK = False

# $INSUNITS -> millimetres
_EINHEIT_MM = {
    1: 25.4,        # inch
    2: 304.8,       # foot
    4: 1.0,         # mm
    5: 10.0,        # cm
    6: 1000.0,      # m
    7: 1.0e6,       # km
    8: 0.0254,      # microinch
    9: 0.0254e-3,   # mil -> (rare)
    10: 914.4,      # Yard
    13: 1.0e-3,     # micrometre
    14: 100.0,      # dm
}

_ALIGN_MAP = {
    "LEFT": "unten_links", "CENTER": "unten_zentriert", "RIGHT": "unten_rechts",
    "BOTTOM_LEFT": "unten_links", "BOTTOM_CENTER": "unten_zentriert",
    "BOTTOM_RIGHT": "unten_rechts",
    "MIDDLE_LEFT": "mitte_links", "MIDDLE_CENTER": "mitte_zentriert",
    "MIDDLE_RIGHT": "mitte_rechts", "MIDDLE": "mitte_zentriert",
    "TOP_LEFT": "oben_links", "TOP_CENTER": "oben_zentriert",
    "TOP_RIGHT": "oben_rechts",
}
_MTEXT_ATTACH = {
    1: "oben_links", 2: "oben_zentriert", 3: "oben_rechts",
    4: "mitte_links", 5: "mitte_zentriert", 6: "mitte_rechts",
    7: "unten_links", 8: "unten_zentriert", 9: "unten_rechts",
}

# Entities that are decomposed into basic elements via virtual_entities()
_EXPLODE = ("INSERT", "DIMENSION", "ARC_DIMENSION", "LARGE_RADIAL_DIMENSION",
            "MLEADER", "MULTILEADER", "MLINE")
_IGNORIERT_LEISE = {"POINT", "XLINE", "RAY", "VIEWPORT", "ATTDEF",
                    "SEQEND", "VERTEX"}


# ============================================================
# Helper functions
# ============================================================
def _hex(rgb):
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, c))) for c in rgb)


def _aci_hex(aci):
    """ACI -> hex. 7 (white/black) -> application default colour."""
    if aci == 7:
        return ZEICHEN_FARBE
    try:
        from ezdxf import colors
        return _hex(colors.aci2rgb(int(aci)))
    except Exception:
        return ZEICHEN_FARBE


def _linientyp_name(name):
    n = (name or "").upper()
    if not n or n in ("CONTINUOUS", "BYLAYER", "BYBLOCK"):
        return "Volllinie (schmal)"
    if any(k in n for k in ("CENTER", "PHANTOM", "DASHDOT", "DIVIDE",
                            "ACAD_ISO04", "ACAD_ISO05", "ACAD_ISO10")):
        return "Strichpunktlinie (Achse)"
    if any(k in n for k in ("DASH", "HIDDEN", "ACAD_ISO02", "ACAD_ISO03")):
        return "Strichlinie (verdeckt)"
    if "DOT" in n:
        return "Freihandlinie"
    return "Volllinie (schmal)"


def _cleanup_text(s):
    if not s:
        return ""
    s = (s.replace("%%d", "°").replace("%%D", "°")
          .replace("%%p", "±").replace("%%P", "±")
          .replace("%%c", "Ø").replace("%%C", "Ø")
          .replace("%%%", "%"))
    return s.replace("\r\n", "\n").replace("\r", "\n")


def _extrusion_z(e):
    try:
        if e.dxf.hasattr("extrusion"):
            return float(e.dxf.extrusion[2])
    except Exception:
        pass
    return 1.0


def _ocs_wcs(n, x, y, z):
    """Transforms a point from the object coordinate system (normal `n`) into the world coordinate system."""
    nx, ny, nz = (float(c) for c in n)
    ln = (nx * nx + ny * ny + nz * nz) ** 0.5
    if ln < 1e-12:
        return (x, y, z)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    if abs(nx) + abs(ny) < 1e-9:                  # (0, 0, +-1)
        return (x, y, z) if nz > 0 else (x, -y, -z)
    inv = 1.0 / (nx * nx + ny * ny) ** 0.5        # u = (-ny, nx, 0) / |..|
    ux, uy = -ny * inv, nx * inv
    vx, vy, vz = -nz * uy, nz * ux, nx * uy - ny * ux   # v = n x u
    return (ux * x + vx * y + nx * z,
            uy * x + vy * y + ny * z,
            nz * z)


def _flach(punkte, tol=1e-7):
    """True if all points lie in the plane z = 0 (within tolerance)."""
    for p in punkte:
        z = p[2] if len(p) > 2 else 0.0
        if abs(z) > tol:
            return False
    return True


def _kanten_aus_flaeche(flaeche):
    """The edges of the given faces (each face: sequence of point indices), deduplicated and sorted."""
    kanten = set()
    for f in flaeche:
        n = len(f)
        for i in range(n):
            a, b = f[i], f[(i + 1) % n]
            if a != b:
                kanten.add((a, b) if a < b else (b, a))
    return [[a, b] for a, b in sorted(kanten)]


# ============================================================
# Converter
# ============================================================
class DxfImporter:
    """Converts an ezdxf document into KatieCAD elements."""

    def __init__(self, doc, layers, einheit_auto=True):
        self.doc = doc
        self.layers = layers              # dict name -> layer (extended as needed)
        self.elemente = []
        self.uebersprungen = Counter()
        self.fehler = 0
        self.neue_layer = []
        self.faktor = 1.0
        if einheit_auto:
            try:
                u = int(doc.header.get("$INSUNITS", 0) or 0)
                self.faktor = _EINHEIT_MM.get(u, 1.0)
            except Exception:
                self.faktor = 1.0
        self._layer_lt = {}
        self._layer_aus = set()
        self._layer_lesen()

    # ---- Layers ------------------------------------------------
    def _layer_lesen(self):
        try:
            for l in self.doc.layers:
                name = l.dxf.name
                aus = False
                try:
                    aus = l.is_off() or l.is_frozen()
                except Exception:
                    pass
                if aus:
                    self._layer_aus.add(name)
                self._layer_lt[name] = _linientyp_name(l.dxf.get("linetype", ""))
                if name in self.layers:
                    continue
                farbe = ZEICHEN_FARBE
                try:
                    if l.dxf.hasattr("true_color"):
                        farbe = _hex(ezdxf.colors.int2rgb(l.dxf.true_color))
                    else:
                        farbe = _aci_hex(abs(l.dxf.get("color", 7)))
                except Exception:
                    pass
                staerke = 0.35
                try:
                    lw = l.dxf.get("lineweight", -3)
                    if lw and lw > 0:
                        staerke = max(0.13, min(2.0, lw / 100.0))
                except Exception:
                    pass
                self.layers[name] = Layer(name, farbe, staerke,
                                          sichtbar=not aus)
                self.neue_layer.append(name)
        except Exception as ex:
            print(f"[Import] Layertabelle nicht lesbar: {ex}")

    def _sicher_layer(self, name):
        if name not in self.layers:
            self.layers[name] = Layer(name, ZEICHEN_FARBE, 0.35)
            self.neue_layer.append(name)

    # ---- Common attributes -------------------------------------
    def _attr(self, e):
        layer = "0"
        try:
            layer = e.dxf.get("layer", "0") or "0"
        except Exception:
            pass
        self._sicher_layer(layer)
        kw = {"layer": layer, "farbe": ZEICHEN_FARBE,
              "linientyp": self._layer_lt.get(layer, "Volllinie (schmal)")}
        try:
            lt = e.dxf.get("linetype", "BYLAYER")
            if lt and lt.upper() not in ("BYLAYER", "BYBLOCK"):
                kw["linientyp"] = _linientyp_name(lt)
        except Exception:
            pass
        try:
            if e.dxf.hasattr("true_color"):
                kw["farbe"] = _hex(ezdxf.colors.int2rgb(e.dxf.true_color))
                kw["eig_farbe"] = True
            else:
                aci = e.dxf.get("color", 256)
                if aci not in (0, 256) and 1 <= aci <= 255:
                    kw["farbe"] = _aci_hex(aci)
                    kw["eig_farbe"] = True
        except Exception:
            pass
        try:
            lw = e.dxf.get("lineweight", -1)
            if lw and lw > 0:
                kw["staerke"] = max(0.13, min(2.0, lw / 100.0))
        except Exception:
            pass
        return kw

    def _p(self, v):
        return (float(v[0]) * self.faktor, float(v[1]) * self.faktor)

    def _punkt3(self, e, v):
        """3D point in world coordinates (respects the entity's OCS), scaled to mm."""
        x, y = float(v[0]), float(v[1])
        try:
            z = float(v[2])
        except (IndexError, TypeError):
            z = 0.0
        try:
            if e.dxf.hasattr("extrusion"):
                x, y, z = _ocs_wcs(e.dxf.extrusion, x, y, z)
        except Exception:
            pass
        return (x * self.faktor, y * self.faktor, z * self.faktor)

    def _netz3d(self, e, punkte, kanten=None, flaeche=None, bez=""):
        """Free mesh as a 3D body (Koerper3D, art "netz")."""
        if kanten is None:
            kanten = _kanten_aus_flaeche(flaeche or [])
        return self._add(Koerper3D(
            "netz",
            netzdaten={"p": [[float(c) for c in p] for p in punkte],
                       "k": [[int(i), int(j)] for i, j in kanten],
                       "f": [[int(i) for i in f] for f in (flaeche or [])
                             if len(f) >= 3]},
            bez=bez or self._typ(e), **self._attr(e)))

    # ---- Main loop ---------------------------------------------
    def importiere(self, entitaeten, tiefe=0):
        for e in entitaeten:
            try:
                self._entity(e, tiefe)
            except Exception as ex:
                self.fehler += 1
                print(f"[Import] {self._typ(e)} nicht importiert: "
                      f"{type(ex).__name__}: {ex}")

    @staticmethod
    def _typ(e):
        try:
            return e.dxftype()
        except Exception:
            return "?"

    def _entity(self, e, tiefe):
        typ = self._typ(e)
        try:
            if e.dxf.get("invisible", 0):
                return
        except Exception:
            pass

        if typ in _EXPLODE:
            if tiefe > 8:
                self.uebersprungen[typ + " (zu tief)"] += 1
                return
            self.importiere(list(e.virtual_entities()), tiefe + 1)
            if typ == "INSERT":
                try:                               # visible attributes
                    self.importiere(list(e.attribs), tiefe + 1)
                except Exception:
                    pass
            return

        m = getattr(self, "_c_" + typ.lower(), None)
        if m is None:
            if typ not in _IGNORIERT_LEISE:
                self.uebersprungen[typ] += 1
            return
        if m(e):
            return
        self.uebersprungen[typ] += 1

    # ---- Simple geometry ---------------------------------------
    def _add(self, el):
        self.elemente.append(el)
        return True

    def _c_line(self, e):
        s = self._punkt3(e, e.dxf.start)
        en = self._punkt3(e, e.dxf.end)
        if _flach((s, en)):
            return self._add(Linie(s[0], s[1], en[0], en[1], **self._attr(e)))
        return self._netz3d(e, [s, en], [[0, 1]])

    def _c_circle(self, e):
        c = e.dxf.center
        z = _extrusion_z(e)
        if abs(abs(z) - 1.0) > 1e-6:
            return self._via_pfad(e)
        cx, cy = self._p(c)
        if z < 0:
            cx = -cx
        return self._add(Kreis(cx, cy, e.dxf.radius * self.faktor,
                               **self._attr(e)))

    def _c_arc(self, e):
        z = _extrusion_z(e)
        if abs(abs(z) - 1.0) > 1e-6:
            return self._via_pfad(e)
        cx, cy = self._p(e.dxf.center)
        s, en = e.dxf.start_angle, e.dxf.end_angle
        if z < 0:
            cx = -cx
            s, en = 180.0 - en, 180.0 - s
        return self._add(Bogen(cx, cy, e.dxf.radius * self.faktor,
                               s % 360.0, en % 360.0, **self._attr(e)))

    def _punkte_zu_poly(self, e, pts, geschlossen):
        pts = [self._p(p) for p in pts]
        if len(pts) < 2:
            return False
        return self._add(Polylinie(pts, geschlossen=bool(geschlossen),
                                   **self._attr(e)))

    def _via_pfad(self, e, geschlossen=None):
        """Generic way: ezdxf.path (returns WCS points)."""
        from ezdxf import path as ezpath
        p = ezpath.make_path(e)
        dist = max(self._groesse(e) / 800.0, 1e-9)
        ok = False
        for sub in p.sub_paths():
            pts = list(sub.flattening(dist))
            if len(pts) >= 2:
                geschl = (geschlossen if geschlossen is not None
                          else sub.is_closed)
                ok = self._punkte_zu_poly(e, pts, geschl) or ok
        return ok

    @staticmethod
    def _groesse(e):
        try:
            from ezdxf import bbox
            b = bbox.extents([e])
            return max(b.size.x, b.size.y, 1e-9)
        except Exception:
            return 1000.0

    # ---- Curves ------------------------------------------------
    def _c_ellipse(self, e):
        dist = max(self._groesse(e) / 800.0, 1e-9)
        pts = list(e.flattening(dist))
        tau = 2 * math.pi
        voll = abs((e.dxf.end_param - e.dxf.start_param) - tau) < 1e-6
        return self._punkte_zu_poly(e, pts, voll)

    def _c_spline(self, e):
        dist = max(self._groesse(e) / 1000.0, 1e-9)
        pts = list(e.flattening(dist))
        if len(pts) < 2:
            return False
        return self._punkte_zu_poly(e, pts, getattr(e, "closed", False))

    # ---- Polylines ---------------------------------------------
    def _c_lwpolyline(self, e):
        raw = list(e.get_points("xyb"))
        if any(abs(b) > 1e-9 for (_, _, b) in raw):
            # Bulges -> lines + arcs
            self.importiere(list(e.virtual_entities()), 1)
            return True
        pts = list(e.vertices_in_wcs())
        return self._punkte_zu_poly(e, pts, e.closed)

    def _c_polyline(self, e):
        if e.is_poly_face_mesh:
            return self._c_polyface(e)
        if e.is_polygon_mesh:
            return self._c_polymesh(e)
        if e.is_2d_polyline and any(
                abs(v.dxf.get("bulge", 0.0)) > 1e-9 for v in e.vertices):
            self.importiere(list(e.virtual_entities()), 1)
            return True
        try:
            pts = [self._punkt3(e, v.dxf.location) for v in e.vertices]
        except Exception:
            pts = [(float(p[0]), float(p[1]),
                    float(p[2]) if len(p) > 2 else 0.0)
                   for p in e.points_in_wcs()]
        if e.is_3d_polyline or not _flach(pts):
            if len(pts) < 2:
                return False
            kanten = [[i, i + 1] for i in range(len(pts) - 1)]
            if e.is_closed:
                kanten.append([len(pts) - 1, 0])
            return self._netz3d(e, pts, kanten)
        return self._add(Polylinie([(p[0], p[1]) for p in pts],
                                   geschlossen=bool(e.is_closed), **self._attr(e)))

    def _c_polyface(self, e):
        """POLYFACE: mesh of 3DFACE-like faces sharing vertices."""
        try:
            vertices, faces = e.indexed_faces()
        except Exception:
            return False
        if not vertices:
            return False
        pts = [self._punkt3(e, v.dxf.location) for v in vertices]
        flaeche = [[int(i) for i in f.indices] for f in faces
                   if len(f.indices) >= 3]
        if not flaeche:
            return False
        if _flach(pts):
            ok = False
            for f in flaeche:
                ok = self._add(Polylinie([(pts[i][0], pts[i][1]) for i in f],
                                         geschlossen=True, **self._attr(e))) or ok
            return ok
        return self._netz3d(e, pts, None, flaeche)

    def _c_polymesh(self, e):
        """POLYGON_MESH: regular (m x n) grid of quadrilateral faces."""
        try:
            cache = e.get_mesh_vertex_cache()
            m_count = int(e.dxf.m_count)
            n_count = int(e.dxf.n_count)
        except Exception:
            return False
        if m_count < 1 or n_count < 1:
            return False
        idx = {}
        pts = []
        for m in range(m_count):
            for n in range(n_count):
                idx[(m, n)] = len(pts)
                pts.append(self._punkt3(e, cache[m, n]))
        m_bis = m_count - int(not e.is_m_closed)
        n_bis = n_count - int(not e.is_n_closed)
        flaeche = []
        for m in range(m_bis):
            for n in range(n_bis):
                nm = (m + 1) % m_count
                nn = (n + 1) % n_count
                flaeche.append([idx[(m, n)], idx[(nm, n)],
                                idx[(nm, nn)], idx[(m, nn)]])
        if _flach(pts):
            ok = False
            for f in flaeche:
                ok = self._add(Polylinie([(pts[i][0], pts[i][1]) for i in f],
                                         geschlossen=True, **self._attr(e))) or ok
            return ok
        return self._netz3d(e, pts, None, flaeche)

    # ---- Areas -------------------------------------------------
    def _c_solid(self, e):
        d = e.dxf
        v = [d.vtx0, d.vtx1, d.vtx3 if d.hasattr("vtx3") else d.vtx2, d.vtx2]
        pts = [self._punkt3(e, p) for p in v]
        sauber = []
        for p in pts:
            if not sauber or (abs(p[0] - sauber[-1][0]) > 1e-12 or
                              abs(p[1] - sauber[-1][1]) > 1e-12 or
                              abs(p[2] - sauber[-1][2]) > 1e-12):
                sauber.append(p)
        if len(sauber) < 3:
            return False
        if _flach(sauber):
            return self._add(Schraffur([(p[0], p[1]) for p in sauber],
                                       muster="solid", **self._attr(e)))
        fl = [[0, 1, 2]] if len(sauber) == 3 else [[0, 1, 2, 3]]
        return self._netz3d(e, sauber, None, fl)

    _c_trace = _c_solid

    def _c_3dface(self, e):
        d = e.dxf
        pts = [self._punkt3(e, p) for p in (d.vtx0, d.vtx1, d.vtx2, d.vtx3)]
        if _flach(pts):
            return self._add(Polylinie([(p[0], p[1]) for p in pts],
                                       geschlossen=True, **self._attr(e)))
        if pts[2] == pts[3]:                      # triangle: vtx3 == vtx2
            return self._netz3d(e, pts, None, [[0, 1, 2]])
        return self._netz3d(e, pts, None, [[0, 1, 2, 3]])

    def _c_mesh(self, e):
        """MESH: free mesh of vertices, edges and faces."""
        try:
            punkte = [self._punkt3(e, v) for v in e.vertices]
        except Exception:
            return False
        if not punkte:
            return False
        flaeche = [[int(i) for i in f] for f in e.faces if len(f) >= 3]
        kanten = [[int(i), int(j)] for i, j in e.edges]
        if _flach(punkte):
            ok = False
            for f in flaeche:
                ok = self._add(Polylinie([(punkte[i][0], punkte[i][1]) for i in f],
                                         geschlossen=True, **self._attr(e))) or ok
            if not flaeche:
                for i, j in kanten:
                    ok = self._add(Linie(punkte[i][0], punkte[i][1],
                                         punkte[j][0], punkte[j][1],
                                         **self._attr(e))) or ok
            return ok
        return self._netz3d(e, punkte, kanten, flaeche)

    def _acis(self, e):
        """3DSOLID / BODY / REGION via ezdxf.acis (SAT/SAB -> mesh)."""
        try:
            from ezdxf.acis.api import load_dxf, mesh_from_body
            bodies = load_dxf(e)
        except Exception:
            return False
        punkte, flaeche = [], []
        for body in bodies:
            try:
                meshes = mesh_from_body(body)
            except Exception:
                continue
            for mt in meshes:
                basis = len(punkte)
                for v in mt.vertices:
                    punkte.append((v.x * self.faktor, v.y * self.faktor,
                                   v.z * self.faktor))
                for f in mt.faces:
                    flaeche.append([basis + int(i) for i in f])
        if not punkte:
            return False
        if _flach(punkte):
            ok = False
            for f in flaeche:
                ok = self._add(Polylinie([(punkte[i][0], punkte[i][1]) for i in f],
                                         geschlossen=True, **self._attr(e))) or ok
            return ok
        return self._netz3d(e, punkte, None, flaeche)

    def _c_3dsolid(self, e):
        return self._acis(e)

    _c_body = _c_3dsolid
    _c_region = _c_3dsolid
    _c_planesurface = _c_3dsolid
    _c_extrudedsurface = _c_3dsolid
    _c_loftedsurface = _c_3dsolid
    _c_revolvedsurface = _c_3dsolid
    _c_sweepsurface = _c_3dsolid

    def _c_leader(self, e):
        return self._punkte_zu_poly(e, list(e.vertices), False)

    def _c_hatch(self, e):
        from ezdxf import path as ezpath
        dist = max(self._groesse(e) / 800.0, 1e-9)
        polys = []
        for sub in ezpath.make_path(e).sub_paths():
            pts = [self._p(p) for p in sub.flattening(dist)]
            if len(pts) >= 3:
                polys.append(pts)
        if not polys:
            return False

        def flaeche(pts):
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            return (max(xs) - min(xs)) * (max(ys) - min(ys))
        polys.sort(key=flaeche, reverse=True)
        aussen = polys[0]
        xs = [p[0] for p in aussen]
        ys = [p[1] for p in aussen]
        diag = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
        kw = self._attr(e)
        solid = bool(e.dxf.get("solid_fill", 0))
        winkel = 45.0
        try:
            if not solid:
                winkel = float(e.pattern.lines[0].angle) if e.pattern else 45.0
        except Exception:
            pass
        abstand = max(diag / 25.0, 1e-6)
        self._add(Schraffur(aussen, muster="solid" if solid else "linien",
                            winkel=winkel, abstand=abstand, **kw))
        for ins in polys[1:]:                     # Islands as outline
            self._add(Polylinie(ins, geschlossen=True, **self._attr(e)))
        return True

    # ---- Text --------------------------------------------------
    def _text_el(self, e, inhalt, pos, hoehe, winkel, ep):
        inhalt = _cleanup_text(inhalt)
        if not inhalt.strip():
            return True
        x, y = self._p(pos)
        return self._add(Text(x, y, inhalt, max(hoehe * self.faktor, 1e-6),
                              float(winkel or 0.0), "Arial",
                              einfuegepunkt=ep, **self._attr(e)))

    def _c_text(self, e):
        align, p1, p2 = e.get_placement()
        name = getattr(align, "name", str(align))
        ep = _ALIGN_MAP.get(name, "unten_links")
        pos = p1
        return self._text_el(e, e.dxf.text, pos, e.dxf.get("height", 3.5),
                             e.dxf.get("rotation", 0.0), ep)

    _c_attrib = _c_text

    def _c_mtext(self, e):
        try:
            inhalt = e.plain_text()
        except Exception:
            inhalt = e.text
        try:
            winkel = e.get_rotation()
        except Exception:
            winkel = e.dxf.get("rotation", 0.0)
        ep = _MTEXT_ATTACH.get(e.dxf.get("attachment_point", 1), "oben_links")
        return self._text_el(e, inhalt, e.dxf.insert,
                             e.dxf.get("char_height", 3.5), winkel, ep)


# ============================================================
# Reading files
# ============================================================
def dxf_lesen(pfad):
    """Reads DXF; falls back to ezdxf.recover on errors.
    Returns: (doc, hints:list[str])"""
    hinweise = []
    try:
        return ezdxf.readfile(pfad), hinweise
    except (ezdxf.DXFStructureError, UnicodeDecodeError, ezdxf.DXFError):
        doc, auditor = _recover.readfile(pfad)
        if auditor.has_errors:
            hinweise.append(f"{len(auditor.errors)} reparierte Fehler")
        return doc, hinweise


def dxf_doc_als_dwg_speichern(doc, pfad, version="R2018"):
    """Writes an ezdxf document as DWG with the built-in writer (ezdwg). Returns a short report
    text (what was written / left out), raises RuntimeError with a readable text."""
    from katiecad.fileio import dwg_schreiben
    try:
        return "ezdwg: " + dwg_schreiben.dxf_doc_zu_dwg(doc, pfad, version).text()
    except Exception as ex:
        raise RuntimeError(str(ex) + "\n\nAlternativ als DXF exportieren.")


def dwg_zu_dxf_doc(pfad):
    """Converts DWG -> ezdxf document with the built-in ezdwg; LibreDWG (dwg2dxf) only as a
    fallback if the user has installed it. Returns: (doc, source) or raises RuntimeError."""
    fehler = []
    try:
        return _ezdwg_zu_dxf_doc(pfad), "ezdwg"
    except Exception as ex:
        fehler.append(f"ezdwg: {ex}")
    exe = shutil.which("dwg2dxf")
    if exe:
        try:
            with tempfile.TemporaryDirectory() as td:
                ziel = os.path.join(td, "out.dxf")
                subprocess.run([exe, "-y", "-o", ziel, os.path.abspath(pfad)], check=True,
                               capture_output=True, timeout=300)
                return dxf_lesen(ziel)[0], "LibreDWG"
        except Exception as ex:
            fehler.append(f"LibreDWG: {ex}")
    raise RuntimeError("; ".join(fehler))


def _ezdwg_zu_dxf_doc(pfad):
    """Converts a DWG with ezdwg into a DXF file and reads it with ezdxf."""
    import ezdwg
    with tempfile.TemporaryDirectory() as td:
        ziel = os.path.join(td, "out.dxf")
        # No "types" filter: export everything ezdwg supports
        try:
            ezdwg.to_dxf(pfad, ziel, dxf_version="R2010")
        except TypeError:
            ezdwg.to_dxf(pfad, ziel)
        return dxf_lesen(ziel)[0]


# ============================================================
# Public entry points
# ============================================================
class ImportErgebnis:
    def __init__(self):
        self.elemente = []
        self.uebersprungen = Counter()
        self.fehler = 0
        self.neue_layer = []
        self.faktor = 1.0
        self.quelle = ""
        self.hinweise = []


def dwg_version(pfad):
    """DWG format code from the file header, e.g. "AC1021" (R2007) / "AC1032" (R2018); "" if unknown."""
    try:
        with open(pfad, "rb") as f:
            kopf = f.read(6).decode("ascii", "replace")
        return kopf if kopf.startswith("AC") else ""
    except OSError:
        return ""


def _papierbereich_nutzen(doc, imp, erg, n_modell):
    """Nothing in the model space: many files keep their content in a layout (paper space).
    Imports the fullest layout instead and tells what the file contains."""
    from katiecad.common.i18n import tr
    layouts = []
    try:
        for lay in doc.layouts:
            if getattr(lay, "is_modelspace", False) or str(getattr(lay, "name", "")).lower() == "model":
                continue
            n = len(lay)
            if n:
                layouts.append((n, lay))
    except Exception:
        pass
    inhalt = ", ".join(f"{getattr(l, 'name', '?')} ({n})" for n, l in layouts) or "-"
    erg.hinweise.append(tr("msg.import.inhalt", modell=n_modell, layouts=inhalt))
    if layouts:
        n, lay = max(layouts, key=lambda t: t[0])
        imp.importiere(list(lay))
        if imp.elemente:
            erg.hinweise.append(tr("msg.import.papierbereich", name=getattr(lay, "name", "?")))


def importiere_datei(pfad, layers):
    """Reads .dxf or .dwg and returns an ImportErgebnis.
    'layers' (dict) is extended with new layers.
    Raises exceptions with a readable message."""
    ext = os.path.splitext(pfad)[1].lower()
    erg = ImportErgebnis()

    _r2007 = False
    if ext == ".dwg":
        if not EZDXF_OK:
            raise RuntimeError("ezdxf ist nicht installiert (pip install ezdxf).")
        try:
            doc, erg.quelle = dwg_zu_dxf_doc(pfad)
        except RuntimeError as konv_fehler:
            raise RuntimeError(
                "Die DWG-Datei konnte nicht gelesen werden.\n\n"
                "Tipp: Datei in AutoCAD/LibreCAD/DraftSight als DXF oder als "
                "neueres DWG (R2013/R2018) speichern und erneut importieren.\n\n"
                "Details: " + str(konv_fehler))
        _r2007 = erg.quelle == "ezdwg" and dwg_version(pfad) == "AC1021"
    else:
        if not EZDXF_OK:
            raise RuntimeError("ezdxf ist nicht installiert (pip install ezdxf).")
        doc, hin = dxf_lesen(pfad)
        erg.hinweise += hin
        erg.quelle = "ezdxf"

    imp = DxfImporter(doc, layers)
    modell = list(doc.modelspace())
    imp.importiere(modell)
    if not imp.elemente:
        _papierbereich_nutzen(doc, imp, erg, len(modell))
    erg.elemente = imp.elemente
    erg.uebersprungen = imp.uebersprungen
    erg.fehler = imp.fehler
    erg.neue_layer = imp.neue_layer
    erg.faktor = imp.faktor
    n3d = sum(1 for el in imp.elemente if isinstance(el, Koerper3D))
    if n3d:
        erg.hinweise.append(
            f"{n3d} Objekt(e) als 3D-Körper importiert "
            "(in der 3D-Ansicht sichtbar).")
    if _r2007 and (erg.fehler or erg.uebersprungen):
        from katiecad.common.i18n import tr
        erg.hinweise.append(tr("msg.dwg.r2007_hinweis"))
    return erg
