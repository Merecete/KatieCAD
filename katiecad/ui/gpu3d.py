# -*- coding: utf-8 -*-
"""
GPU renderer for the edges of the 3D view (BSD-3-Clause, part of KatieCAD).

The classic 3D drawing projects every point in Python and builds canvas items for each frame.
Here the geometry is uploaded to the graphics card once (as Kivy meshes in world coordinates) and
drawn by a small shader; turning, panning and zooming only change a few uniform values, Python
computes next to nothing per frame. Hidden lines are removed by the depth buffer: the faces are
drawn in the background colour (writing depth), the edges are drawn with depth test on top.

Drawing happens into an off-screen Fbo whose texture is shown behind the canvas items of the
3D view; everything else (sketches, selection frame, hover, view cube, texts) stays ordinary
canvas items on top.

Mapping (identical to `geom3d.Kamera.proj`, so snapping and overlays line up):
    parallel:     sx = cx + skala * (v . r),            sy = cy - skala * (v . u)      v = P - ziel
    perspective:  sx = cx + k * (v . r) / z, sy = ...   z = v . f, k = skala * abstand v = P - auge

Lines are drawn as quads expanded in the vertex shader (any width, anti-aliased, clipped at the
near plane), so the result does not depend on glLineWidth support.

Anything unexpected (no Kivy, shader error, GL error) switches the view back to the classic
drawing: `GpuSzene.erstellen` returns None / `aktiv` is set to False.
"""

import os
from array import array

from katiecad.model.core import KANAL_DECKKRAFT

import numpy as np

KANTEN_JE_MESH = 16000            # 4 vertices per edge, indices are 16 bit
DREIECKE_JE_MESH = 21000          # 3 vertices per triangle
PUNKTE_JE_MESH = 16000            # floor dots as quads

_VS = """
#ifdef GL_ES
precision highp float;
#endif
attribute vec3 v_a;
attribute vec3 v_b;
attribute vec4 v_k;      // kind (0 edge, 1 face, 2 dot), t / corner x, side / corner y, width / size px
attribute vec4 v_c;
uniform vec3 u_ref;      // target (parallel) or eye (perspective)
uniform vec3 u_r;
uniform vec3 u_u;
uniform vec3 u_f;
uniform vec2 u_c;        // projection centre in pixels (top left origin)
uniform vec2 u_vp;       // size of the image in pixels
uniform float u_s;       // pixels per mm (parallel) / skala * abstand (perspective)
uniform float u_p;       // 1 = perspective
uniform vec2 u_nf;       // near, far (view depth)
uniform vec2 u_bias;     // faces are pushed back by x mm + y pixels (thin sheets next to a frame stay in front)
varying vec4 f_c;
varying float f_d;
varying float f_hw;

#define SCHRUMPF 1.3
vec4 klemme(vec3 P, vec2 bias) {
    vec3 v = P - u_ref;
    float x = dot(v, u_r);
    float y = dot(v, u_u);
    float z = dot(v, u_f);
    float pix = (u_p > 0.5) ? z / u_s : 1.0 / u_s;     // size of a pixel in mm at that depth
    float zz = z + bias.x + bias.y * pix;
    float n = u_nf.x;
    float f = u_nf.y;
    vec4 o;
    if (u_p > 0.5) {
        float k = u_s;
        float sx = u_c.x * z + k * x;
        float sy = u_c.y * z - k * y;
        o.w = z;
        o.x = 2.0 * sx / u_vp.x - z;
        o.y = z - 2.0 * sy / u_vp.y;
        o.z = ((f + n) / (f - n)) * zz - 2.0 * f * n / (f - n);
    } else {
        float sx = u_c.x + u_s * x;
        float sy = u_c.y - u_s * y;
        o.w = 1.0;
        o.x = 2.0 * sx / u_vp.x - 1.0;
        o.y = 1.0 - 2.0 * sy / u_vp.y;
        o.z = 2.0 * (zz - n) / (f - n) - 1.0;
    }
    return o;
}

void main() {
    f_c = v_c;
    f_d = 0.0;
    f_hw = 0.0;
    float kind = v_k.x;
    if (kind > 0.5 && kind < 1.5) {                    // face: depth only
        vec4 fa = klemme(v_a, u_bias);
        vec4 fc = klemme(v_b, u_bias);                 // v_b = centre of the triangle
        // the face is pulled in by about a pixel (staying in its plane): lines along its border
        // then never hide themselves, however steep the face is seen
        if (u_p < 0.5 || (fa.w > u_nf.x && fc.w > u_nf.x)) {
            vec2 sa = fa.xy / fa.w * 0.5 * u_vp;
            vec2 sc = fc.xy / fc.w * 0.5 * u_vp;
            float ln = length(sc - sa);
            float t = (ln > 1e-4) ? min(1.0, SCHRUMPF / ln) : 0.0;
            vec2 sp = mix(sa, sc, t);
            float zp = mix(fa.z / fa.w, fc.z / fc.w, t);
            gl_Position = vec4(sp * 2.0 / u_vp, zp, 1.0);
        } else {
            gl_Position = fa;
        }
        return;
    }
    if (kind > 1.5) {                                  // dot: small square of v_k.w pixels
        vec4 c = klemme(v_a, vec2(0.0));
        vec2 off = vec2(v_k.y, -v_k.z) * 0.5 * v_k.w;
        gl_Position = vec4(c.xy + off * 2.0 / u_vp * c.w, clamp(c.z, -0.999 * c.w, 0.999 * c.w), c.w);
        return;
    }
    vec4 ca = klemme(v_a, vec2(0.0));
    vec4 cb = klemme(v_b, vec2(0.0));
    if (u_p > 0.5) {                                   // clip at the near plane
        float wn = u_nf.x;
        if (ca.w < wn && cb.w < wn) {
            gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
            return;
        }
        if (ca.w < wn) {
            ca = mix(ca, cb, (wn - ca.w) / (cb.w - ca.w));
        } else if (cb.w < wn) {
            cb = mix(cb, ca, (wn - cb.w) / (ca.w - cb.w));
        }
    }
    vec2 pa = ca.xy / ca.w * 0.5 * u_vp;
    vec2 pb = cb.xy / cb.w * 0.5 * u_vp;
    float za = clamp(ca.z / ca.w, -0.999, 0.999);   // floor outside the body depth range stays drawn
    float zb = clamp(cb.z / cb.w, -0.999, 0.999);
    vec2 d = pb - pa;
    float ln = length(d);
    vec2 dir = (ln > 1e-6) ? d / ln : vec2(1.0, 0.0);
    vec2 nrm = vec2(-dir.y, dir.x);
    float hw = 0.5 * v_k.w;
    float t = v_k.y;
    vec2 p = mix(pa, pb, t) + nrm * v_k.z * (hw + 1.0) + dir * (t * 2.0 - 1.0) * 0.5;
    f_d = v_k.z * (hw + 1.0);
    f_hw = hw;
    gl_Position = vec4(p * 2.0 / u_vp, mix(za, zb, t), 1.0);
}
"""

_FS = """
#ifdef GL_ES
precision highp float;
#endif
varying vec4 f_c;
varying float f_d;
varying float f_hw;
void main() {
    float a = f_c.a;
    if (f_hw > 0.0) {
        a *= clamp(f_hw + 0.5 - abs(f_d), 0.0, 1.0);
        if (a < 0.02) {
            discard;
        }
    }
    gl_FragColor = vec4(f_c.rgb, a);
}
"""

POLY_FAKTOR, POLY_EINHEITEN = 0.0, 1.0   # glPolygonOffset of the faces (hidden-line)
BIAS = (0.05, 0.0)
_FORMAT = [(b"v_a", 3, "float"), (b"v_b", 3, "float"), (b"v_k", 4, "float"), (b"v_c", 4, "float")]
_FLOATS = 14


def gewuenscht():
    """GPU drawing wanted? (KATIECAD_GPU3D=0 switches it off.)"""
    return os.environ.get("KATIECAD_GPU3D", "1").strip().lower() not in ("0", "aus", "off", "nein")


def hex_rgba(farbe, standard=(0.8, 0.8, 0.8, 1.0)):
    """'#rrggbb' (or a Tk colour name known to the layer) -> (r, g, b, a) floats."""
    try:
        from katiecad.ui.kt import _base
        f = _base.farbe(farbe)
        if f is not None:
            return tuple(float(v) for v in f)
    except Exception:
        pass
    if isinstance(farbe, str) and farbe.startswith("#") and len(farbe) == 7:
        try:
            return (int(farbe[1:3], 16) / 255.0, int(farbe[3:5], 16) / 255.0,
                    int(farbe[5:7], 16) / 255.0, 1.0)
        except ValueError:
            pass
    return standard


def _quad_indizes(n_kanten):
    """Index list for n quads of 4 vertices (two triangles each)."""
    i = np.arange(n_kanten, dtype=np.uint32)[:, None] * 4
    return (i + np.array([0, 1, 2, 2, 1, 3], dtype=np.uint32)[None, :]).ravel().tolist()


class _Puffer:
    """Collects vertex rows (numpy blocks) of one kind."""

    def __init__(self):
        self.bloecke = []

    def add(self, arr):
        if len(arr):
            self.bloecke.append(arr)

    def leer(self):
        return not self.bloecke


def kanten_vertices(a, b, farbe, breite):
    """Vertices (4 per edge) of the edges A->B (n, 3) with colour (n, 4) and width (n,)."""
    n = len(a)
    v = np.zeros((n, 4, _FLOATS), dtype=np.float32)
    v[:, :, 0:3] = a[:, None, :]
    v[:, :, 3:6] = b[:, None, :]
    v[:, :, 6] = 0.0
    v[:, :, 7] = np.array([0.0, 0.0, 1.0, 1.0], dtype=np.float32)[None, :]          # t
    v[:, :, 8] = np.array([-1.0, 1.0, -1.0, 1.0], dtype=np.float32)[None, :]        # side
    v[:, :, 9] = np.asarray(breite, dtype=np.float32).reshape(-1, 1)
    v[:, :, 10:14] = np.asarray(farbe, dtype=np.float32).reshape(-1, 1, 4)
    return v.reshape(-1, _FLOATS)


def dreiecke_vertices(tris, farbe, mitten=None):
    """Vertices (3 per triangle) of triangles (n, 3, 3): colour = background (only the depth
    matters) or the light fill of a cable duct. mitten (n, 3): centres of the faces the triangles
    belong to (default: centre of the triangle)."""
    n = len(tris)
    v = np.zeros((n, 3, _FLOATS), dtype=np.float32)
    v[:, :, 0:3] = tris
    v[:, :, 3:6] = (tris.mean(axis=1) if mitten is None else mitten)[:, None, :]          # centre: the shader pulls the face in
    v[:, :, 6] = 1.0
    v[:, :, 10:14] = np.asarray(farbe, dtype=np.float32).reshape(1, 1, 4)
    return v.reshape(-1, _FLOATS)


def punkte_vertices(p, farbe, groesse):
    """Vertices (4 per dot) of the points p (n, 3): small squares of `groesse` pixels."""
    n = len(p)
    v = np.zeros((n, 4, _FLOATS), dtype=np.float32)
    v[:, :, 0:3] = p[:, None, :]
    v[:, :, 6] = 2.0
    v[:, :, 7] = np.array([-1.0, 1.0, -1.0, 1.0], dtype=np.float32)[None, :]
    v[:, :, 8] = np.array([-1.0, -1.0, 1.0, 1.0], dtype=np.float32)[None, :]
    v[:, :, 9] = groesse
    v[:, :, 10:14] = np.asarray(farbe, dtype=np.float32).reshape(1, 1, 4)
    return v.reshape(-1, _FLOATS)


class GpuSzene:
    """The GPU layer of one 3D view (see module description)."""

    def __init__(self, canvas):
        from kivy.graphics import InstructionGroup
        self.cv = canvas
        self.aktiv = True
        self._fbo = None
        self._gruppe = InstructionGroup()
        self._groesse = (0, 0)
        self._pos = (0, 0)
        self._rect = None
        self._zeigen = True
        self._geom = None                 # key of the uploaded body geometry
        self._boden = None                # key of the uploaded floor
        self._kugeln = []                 # [(centre, radius)] of body geometry and floor
        self._koerper_kugel = None
        self._boden_kugel = None
        self._mit_flaechen = None
        self._bg = None
        self._kam_args = None
        self._koerper_meshes = []
        self._boden_meshes = []
        self._quad_cache = {}
        self.fehler = None
        self.anzahl_kanten = 0
        self.anzahl_dreiecke = 0
        self.neu_gebaut = 0               # counts uploads (diagnosis / tests)
        canvas._kt_gpu_anbinden(self)

    # ------------------------------------------------------------ setup
    @classmethod
    def erstellen(cls, canvas):
        if not gewuenscht() or not hasattr(canvas, "_kt_gpu_anbinden"):
            return None
        try:
            return cls(canvas)
        except Exception as ex:                                  # pragma: no cover - no GL
            print(f"[KatieCAD] GPU-3D nicht verfuegbar ({ex!r}) - klassische Darstellung")
            return None

    def _fbo_bauen(self, w, h):
        from kivy.graphics import Fbo, Color, Rectangle
        self._fbo = Fbo(size=(w, h), with_depthbuffer=True, clear_color=(0, 0, 0, 1), vs=_VS, fs=_FS)
        self._fbo.texture.min_filter = "linear"
        self._fbo.texture.mag_filter = "linear"
        self._gruppe.clear()
        self._gruppe.add(self._fbo)
        self._gruppe.add(Color(1, 1, 1, 1))
        self._rect = Rectangle(texture=self._fbo.texture, pos=self._pos, size=(w, h) if self._zeigen else (0, 0))
        self._gruppe.add(self._rect)
        self._groesse = (w, h)
        self._szene_neu()
        if self._kam_args is not None:
            self.kamera(*self._kam_args)

    def gruppe(self):
        return self._gruppe

    def platzieren(self, kx, ky, w, h):
        """The widget moved / was resized (called by the canvas)."""
        w, h = max(1, int(round(w))), max(1, int(round(h)))
        self._pos = (kx, ky)
        if self._fbo is None or (w, h) != self._groesse:
            if self._fbo is None:
                self._fbo_bauen(w, h)
            else:
                self._fbo.size = (w, h)
                self._rect.texture = self._fbo.texture
                self._groesse = (w, h)
                if self._kam_args is not None:
                    self.kamera(*self._kam_args)
        if self._rect is not None:
            self._rect.pos = (kx, ky)
            self._rect.size = (w, h) if self._zeigen else (0, 0)

    def sichtbar(self, ja):
        """Shows / hides the picture (the scene stays; used when the exact drawing is shown)."""
        self._zeigen = bool(ja)
        if self._rect is not None:
            w, h = self._groesse
            self._rect.size = (w, h) if ja else (0, 0)
        if not ja:
            self._geom = None          # the model may change meanwhile: rebuilt when shown again

    def weg(self):
        """The view is closed."""
        self.aktiv = False
        try:
            self._gruppe.clear()
        except Exception:
            pass
        self._fbo = None
        self._koerper_meshes = []
        self._boden_meshes = []

    # ------------------------------------------------------------ geometry upload
    def _meshes(self, puffer, modus_dreieck):
        """numpy blocks -> list of Kivy Mesh instructions (chunked for 16 bit indices)."""
        from kivy.graphics import Mesh
        meshes = []
        if puffer.leer():
            return meshes
        v = np.concatenate(puffer.bloecke, axis=0)
        if modus_dreieck == "quad":
            je, n_je = 4, KANTEN_JE_MESH
        else:
            je, n_je = 3, DREIECKE_JE_MESH
        schritt = n_je * je
        for a in range(0, len(v), schritt):
            teil = v[a:a + schritt]
            if modus_dreieck == "quad":
                nq = len(teil) // 4
                ind = self._quad_cache.get(nq)
                if ind is None:
                    ind = _quad_indizes(nq)
                    if len(self._quad_cache) > 6:
                        self._quad_cache.clear()
                    self._quad_cache[nq] = ind
                meshes.append(Mesh(vertices=array("f", teil.ravel().tolist()),
                                   indices=ind, fmt=_FORMAT, mode="triangles"))
            else:
                ind = self._quad_cache.get(("t", len(teil)))
                if ind is None:
                    ind = list(range(len(teil)))
                    if len(self._quad_cache) > 6:
                        self._quad_cache.clear()
                    self._quad_cache[("t", len(teil))] = ind
                meshes.append(Mesh(vertices=array("f", teil.ravel().tolist()),
                                   indices=ind, fmt=_FORMAT, mode="triangles"))
        return meshes

    def koerper_setzen(self, schluessel, kanten, dreiecke, bg, kugel, fuellung=()):
        """New body geometry.
        kanten: list of (A (n,3), B (n,3), colour (4,), width); dreiecke: list of (m,3,3) arrays or
        None (wireframe); kugel: (centre (3,), radius) around everything;
        fuellung: list of (triangles (m,3,3), face centres (m,3), colour (4,)) = cable ducts with the light fill."""
        pk, pd = _Puffer(), _Puffer()
        nk = 0
        for (a, b, farbe, breite) in kanten:
            n = len(a)
            if n:
                pk.add(kanten_vertices(a, b, np.tile(np.asarray(farbe, np.float32), (n, 1)),
                                       np.full(n, float(breite))))
                nk += n
        nd = 0
        for t in (dreiecke or []):
            if len(t):
                pd.add(dreiecke_vertices(t, bg))
                nd += len(t)
        for t, mitten, farbe in fuellung:
            if len(t):
                a = KANAL_DECKKRAFT
                if dreiecke is not None:             # hidden-line: opaque, mixed with the background
                    f = tuple(bg[i] * (1.0 - a) + farbe[i] * a for i in range(3)) + (1.0,)
                else:                                # wireframe: front and back face add up to `a`
                    f = tuple(farbe[:3]) + (1.0 - (1.0 - a) ** 0.5,)
                pd.add(dreiecke_vertices(t, f, mitten))
                nd += len(t)
        self._koerper_meshes = ([("tri", m) for m in self._meshes(pd, "tri")]
                                + [("quad", m) for m in self._meshes(pk, "quad")])
        self.anzahl_kanten, self.anzahl_dreiecke = nk, nd
        self._geom = schluessel
        self._mit_flaechen = dreiecke is not None
        self._koerper_kugel = kugel
        self.neu_gebaut += 1
        self._szene_neu()

    def boden_setzen(self, schluessel, linien, punkte, kugel):
        """Floor grid / dots and axes. linien: list of (A, B, colour, width); punkte: (p (n,3),
        colour (4,), size px) or None."""
        pk, pp = _Puffer(), _Puffer()
        for (a, b, farbe, breite) in linien:
            n = len(a)
            if n:
                pk.add(kanten_vertices(a, b, np.tile(np.asarray(farbe, np.float32), (n, 1)),
                                       np.full(n, float(breite))))
        if punkte is not None and len(punkte[0]):
            pp.add(punkte_vertices(punkte[0], punkte[1], punkte[2]))
        self._boden_meshes = ([("quad", m) for m in self._meshes(pp, "quad")]
                              + [("quad", m) for m in self._meshes(pk, "quad")])
        self._boden = schluessel
        self._boden_kugel = kugel
        self._szene_neu()

    def _szene_neu(self):
        """(Re)builds the instruction list of the Fbo from the uploaded meshes."""
        if self._fbo is None:
            return
        from kivy.graphics import ClearBuffers, ClearColor, Callback
        from kivy.graphics.opengl import (glBlendFunc, glBlendFuncSeparate, glDepthFunc, glDisable,
                                          glEnable, glPolygonOffset, GL_DEPTH_TEST, GL_LEQUAL, GL_POLYGON_OFFSET_FILL,
                                          GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE)
        fbo = self._fbo
        mit_tiefe = bool(self._mit_flaechen)

        def start(_i):
            glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE)
            glDisable(GL_DEPTH_TEST)

        def tiefe_an(_i):
            if mit_tiefe:
                glEnable(GL_DEPTH_TEST)
                glDepthFunc(GL_LEQUAL)
                glEnable(GL_POLYGON_OFFSET_FILL)            # faces slightly back, slope dependent
                glPolygonOffset(POLY_FAKTOR, POLY_EINHEITEN)

        def ende(_i):
            glDisable(GL_POLYGON_OFFSET_FILL)
            glDisable(GL_DEPTH_TEST)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        fbo.clear()
        with fbo:
            bg = self._bg or (0.0, 0.0, 0.0, 1.0)
            ClearColor(*bg)
            ClearBuffers(clear_color=True, clear_depth=True)
            Callback(start)
            # floor first without depth test (faces paint over it), then faces (depth), then edges
            for art, m in self._boden_meshes:
                fbo.add(m)
            Callback(tiefe_an)
            for art, m in self._koerper_meshes:
                if art == "tri":
                    fbo.add(m)
            for art, m in self._koerper_meshes:
                if art == "quad":
                    fbo.add(m)
            Callback(ende)

    def hintergrund(self, bg):
        """Background colour of the picture."""
        if bg != self._bg:
            self._bg = bg
            self._szene_neu()

    # ------------------------------------------------------------ camera
    def kamera(self, k, breite, hoehe, cx, cy):
        """Sets the camera uniforms (cheap - this is all that happens while turning)."""
        self._kam_args = (k, breite, hoehe, cx, cy)
        fbo = self._fbo
        if fbo is None:
            return
        r, u, f = k.basis()
        persp = bool(k.perspektive)
        ref = k.auge() if persp else k.ziel
        n, fern = _tiefe(k, f, ref, persp, self._koerper_kugel, self._boden_kugel, bool(self._mit_flaechen))
        w, h = self._groesse
        fbo["u_ref"] = tuple(float(v) for v in ref)
        fbo["u_r"] = tuple(float(v) for v in r)
        fbo["u_u"] = tuple(float(v) for v in u)
        fbo["u_f"] = tuple(float(v) for v in f)
        fbo["u_c"] = (float(cx), float(cy))
        fbo["u_vp"] = (float(w), float(h))
        fbo["u_s"] = float(k.skala * k.abstand) if persp else float(k.skala)
        fbo["u_p"] = 1.0 if persp else 0.0
        fbo["u_nf"] = (float(n), float(fern))
        fbo["u_bias"] = BIAS
        fbo.ask_update()


def _bereich(f, ref, obj):
    """(min, max) view depth of an object: (centre, radius) or (centre, radius, (lo, hi) box)."""
    if len(obj) > 2 and obj[2] is not None:
        lo, hi = obj[2]
        ds = [((x - ref[0]) * f[0] + (y - ref[1]) * f[1] + (z - ref[2]) * f[2])
              for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        return min(ds), max(ds)
    c, rad = obj[0], obj[1]
    d = (c[0] - ref[0]) * f[0] + (c[1] - ref[1]) * f[1] + (c[2] - ref[2]) * f[2]
    return d - rad, d + rad


def _tiefe(k, f, ref, persp, koerper, boden, mit_tiefe):
    """Near / far view depth. With hidden-line the depth buffer has only 16 bits, so the range
    is that of the bodies alone (tight); the floor outside of it is clamped in the shader. In
    perspective the near plane must still reach the floor, or it would be cut off."""
    lo, hi = None, None
    for obj in ((koerper,) if (mit_tiefe and koerper is not None) else (koerper, boden)):
        if obj is None:
            continue
        a, b = _bereich(f, ref, obj)
        lo = a if lo is None else min(lo, a)
        hi = b if hi is None else max(hi, b)
    if lo is None:
        lo, hi = -1000.0, 1000.0
    if persp:
        nah = k.abstand * 0.02
        if mit_tiefe and boden is not None:
            lo = min(lo, _bereich(f, ref, boden)[0])
        n = max(nah, 0.95 * lo)
        fe = max(hi, n * 2.0)
        return n, fe * 1.02
    pad = max(0.5, (hi - lo) * 0.01)
    return lo - pad, hi + pad
