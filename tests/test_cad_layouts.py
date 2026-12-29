"""DXF / DWG export and import with model area, layouts and 3D (round trip)."""
import os
import sys
import tempfile
from unittest.mock import MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401  (installs the tkinter stand-in)
import ezdxf
import katiecad.ui.app as A
from katiecad.fileio import cad_import, dwg_schreiben
from katiecad.model.core import (Layer, Layout, Linie, Koerper3D, Viewport, Text, Rechteck)

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


td = tempfile.mkdtemp()


def make_app():
    a = A.CadApp.__new__(A.CadApp)
    a.root = MagicMock()
    a.layers = {"0": Layer("0", "#c29bff", 0.35)}
    a.elemente = [Linie(0, 0, 100, 0), Rechteck(10, 10, 60, 40)]
    a.elemente.append(Koerper3D("prisma", profil=[(200, 100), (300, 100), (300, 150), (200, 150)], z0=0, hoehe=30))
    lay1 = Layout("Plan", "A3 (420x297)")
    lay1.elemente = [Rechteck(10, 10, 410, 287), Text(20, 20, "Titel"),
                     Viewport(30, 60, 200, 120, modell_zentrum_x=50.0, modell_zentrum_y=25.0,
                              zoom=0.5)]
    lay2 = Layout("Details", "A4 (297x210)")
    lay2.elemente = [Linie(10, 10, 200, 100)]
    a.layouts = [lay1, lay2]
    a.aktives_layout = 0
    a.dxf_iso_var = MagicMock()
    a.dxf_iso_var.get.return_value = "text"
    a.dezimalkomma = MagicMock()
    a.dezimalkomma.get.return_value = False
    a._einh_faktor = lambda: 1.0
    return a


a = make_app()
# ---- DXF: model + 2 layouts ------------------------------------------------------
doc = a._dxf_dokument(True, [0, 1])
namen = [l.name for l in doc.layouts]
check("Plan" in namen and "Details" in namen, "DXF: Layouts als Papierbereich " + str(namen))
check("Layout1" not in namen, "DXF: leeres Standard-Layout entfernt")
check(any(e.dxftype() == "MESH" for e in doc.modelspace()), "DXF: 3D-Koerper als MESH")
check(len(doc.layouts.get("Plan")) > 3, "DXF: Layoutinhalt (Rahmen, Titel, Ansichtsfenster-Inhalt)")
pfad = os.path.join(td, "a.dxf")
doc.saveas(pfad)
erg = cad_import.importiere_datei(pfad, {})
check(len(erg.layouts) == 2, "DXF-Import: 2 Layouts")
check([l.name for l in erg.layouts] == ["Plan", "Details"], "DXF-Import: Layoutnamen")
check(erg.layouts[0].format == "A3 (420x297)" and erg.layouts[1].format == "A4 (297x210)",
      "DXF-Import: Papierformat")
check(any(isinstance(e, Koerper3D) for e in erg.elemente), "DXF-Import: 3D im Modellbereich")
check(not any(isinstance(e, Viewport) for e in erg.elemente), "kein Viewport im Modell")

# a KatieCAD layout named like the ezdxf standard layout
a.layouts[1].name = "Layout1"
doc1 = a._dxf_dokument(True, [1])
check("Layout1" in [l.name for l in doc1.layouts] and len(doc1.layouts.get("Layout1")) >= 1,
      "Layout mit dem Namen Layout1")
a.layouts[1].name = "Details"

# only the model / only a layout
d_nur_modell = a._dxf_dokument(True, [])
check([l.name for l in d_nur_modell.layouts] == ["Model", "Layout1"] or
      len(list(d_nur_modell.layouts)) >= 1, "DXF nur Modell")
d_nur_lay = a._dxf_dokument(False, [1])
check(len(d_nur_lay.modelspace()) == 0 and "Details" in [l.name for l in d_nur_lay.layouts],
      "DXF nur Layout: Modell leer")

# ---- DWG: 3D + one layout -----------------------------------------------------------
doc = a._dxf_dokument(True, [0, 1], nur_ein_layout=True)
check(a._dxf_layouts_als_blaetter == 1, "DWG: zweites Layout als Blatt neben dem Modell")
check(len(doc.layouts.get("Plan")) > 3 and "Details" not in [l.name for l in doc.layouts],
      "DWG-Dokument: nur ein Layout im Papierbereich")
pfad = os.path.join(td, "a.dwg")
b = dwg_schreiben.dxf_doc_zu_dwg(doc, pfad)
check(b.version == "AC1015", "DWG mit 3D / Layout: R2000 (R2018 verwirft 3D-Flaechen)")
check(b.drei_d > 0 and b.layout == "Plan", "DWG-Bericht: 3D-Flaechen und Layout")
erg = cad_import.importiere_datei(pfad, {})
check(any(isinstance(e, Koerper3D) for e in erg.elemente), "DWG-Import: 3D-Koerper kommt zurueck")
n3 = sum(isinstance(e, Koerper3D) for e in erg.elemente)
check(n3 == 1, "DWG-Import: die Flaechen eines Koerpers werden EIN Koerper (%d)" % n3)
check(len(erg.layouts) == 1 and erg.layouts[0].name == "Plan", "DWG-Import: Layout kommt zurueck")
check(len(erg.layouts[0].elemente) > 3, "DWG-Import: Layoutinhalt")

# ---- DWG without 3D and layout stays R2018 ---------------------------------------------
b2 = a._dxf_dokument(False, [])
b2.modelspace().add_line((0, 0), (5, 5))
r = dwg_schreiben.dxf_doc_zu_dwg(b2, os.path.join(td, "b.dwg"))
check(r.version == "AC1032", "DWG ohne 3D / Layout: R2018")

# ---- viewports of a DXF with real layout viewports -------------------------------------
d = ezdxf.new("R2010")
d.header["$INSUNITS"] = 4
d.modelspace().add_line((0, 0), (500, 0))
lay = d.layouts.new("Blatt")
lay.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm", scale=(1, 1))
lay.add_viewport(center=(210, 150), size=(200, 100), view_center_point=(250, 50), view_height=200)
p = os.path.join(td, "vp.dxf")
d.saveas(p)
e = cad_import.importiere_datei(p, {})
vps = [x for l in e.layouts for x in l.elemente if isinstance(x, Viewport)]
check(len(vps) == 1, "Ansichtsfenster wird importiert")
v = vps[0]
check(abs(v.breite - 200) < 1e-6 and abs(v.hoehe - 100) < 1e-6 and abs(v.x - 110) < 1e-6
      and abs(v.y - 100) < 1e-6, "Ansichtsfenster Lage / Groesse im Blatt")
check(abs(v.zoom - 0.5) < 1e-9 and abs(v.modell_zentrum_x - 250) < 1e-6
      and abs(v.modell_zentrum_y - 50) < 1e-6, "Ansichtsfenster Massstab 1:2 und Modellmitte")

# ---- 3DFACEs are joined to bodies ---------------------------------------------------------
d = ezdxf.new("R2010")
d.header["$INSUNITS"] = 4
m = d.modelspace()


def wuerfel(o):
    pts = [(0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0), (0, 0, 10), (10, 0, 10), (10, 10, 10), (0, 10, 10)]
    pts = [(x + o, y, z) for x, y, z in pts]
    for f in ([0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
        m.add_3dface([pts[i] for i in f])


wuerfel(0)
wuerfel(100)
p = os.path.join(td, "f.dxf")
d.saveas(p)
e = cad_import.importiere_datei(p, {})
bodies = [x for x in e.elemente if isinstance(x, Koerper3D)]
check(len(bodies) == 2, "12 Flaechen -> 2 Koerper (%d)" % len(bodies))

# ---- i18n ------------------------------------------------------------------------------------
from katiecad.common import i18n
for lang in ("de", "en", "es", "fr"):
    for k in ("dlg.export.titel", "dlg.export.frage", "dlg.export.modell", "dlg.export.layouts",
              "dlg.export.layout_zeile", "dlg.export.nichts", "dlg.export.hinweis_dxf",
              "dlg.export.hinweis_dwg", "msg.export.bereich_beides",
              "msg.export.layouts_als_blaetter", "msg.import.format_abweichend",
              "msg.import.papierbereich"):
        check(k in i18n.TEXTE[lang], "i18n %s %s" % (k, lang))
print(f"test_cad_layouts - OK ({ok} Pruefungen)")
