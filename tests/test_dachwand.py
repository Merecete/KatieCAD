"""Roof cuts the walls (attic): cut pieces, knee wall, ridge crease, guide lines, save / load."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.common.i18n as I; I.SPRACHE["aktuell"] = "de"
from katiecad.model import core, szene3d as S, dachkappen as DK
from katiecad.model.core import Wand, Dach

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

def szene(giebel_h=4000, traufe=1000, kappen=True, dach_etage=0):
    d = Dach([(0, 0), (6000, 0), (6000, 4000), (0, 4000)], neigung=40, spitz=True, traufe=traufe,
             giebel=[2, 4], etage=dach_etage)
    w_g = Wand([(0, 0), (0, 4000)], dicke=300, hoehe=giebel_h, dach_kappen=kappen)    # gable wall on the outline
    w_t = Wand([(0, 0), (6000, 0)], dicke=300, hoehe=1000)                              # knee wall
    w_i = Wand([(3000, 0), (3000, 4000)], dicke=120, hoehe=3000, dach_kappen=kappen)    # across the ridge
    w_p = Wand([(1500, 2000), (2500, 2000)], dicke=120, hoehe=3000, dach_kappen=kappen) # along the ridge
    el = [d, w_g, w_t, w_i, w_p]
    core.wand_verknuepfen(el)
    return d, w_g, w_t, w_i, w_p

d, w_g, w_t, w_i, w_p = szene()
reg = d.regionen()
check(abs(DK.hoehe_an(reg, 3000, 2000) - (1000 + 1000 * 1.678)) < 5, "Firsthoehe 40 Grad, Traufe 1000")
check(abs(DK.hoehe_an(reg, 3000, 0) - 1000) < 5, "Traufe")
check(abs(DK.hoehe_an(reg, -100, 2000) - DK.hoehe_an(reg, 100, 2000)) < 1, "Giebel: Hoehe geht nach aussen weiter")
check(DK.hoehe_an(reg, -5000, 2000) is None, "weit ausserhalb: kein Dach")

# gable wall: gable shape, ends at the eaves height and at the ridge
st = w_g.stuecke3d()
check(w_g.dach_aktiv() and all(isinstance(b, tuple) for _q, _a, b in st), "Giebelwand gekappt")
zs = [DK.oberkante(b, x, y) for q, _a, b in st for x, y in q]
check(abs(max(zs) - 2678.2) < 5 and abs(min(zs) - 1000) < 5, f"Giebel von Traufe bis First {min(zs):.0f}..{max(zs):.0f}")
# knee wall as high as the eaves: unchanged (boxes)
check(not w_t.dach_aktiv() and all(not isinstance(b, tuple) for _q, _a, b in w_t.stuecke3d()), "Kniestockwand unveraendert")
# partition walls follow the slope
zs = [DK.oberkante(b, x, y) for q, _a, b in w_i.stuecke3d() for x, y in q]
check(abs(max(zs) - 2678.2) < 5 and min(zs) < 1010, "Trennwand ueber den First")
zs = [DK.oberkante(b, x, y) for q, _a, b in w_p.stuecke3d() for x, y in q]
check(abs(max(zs) - 2678.2) < 5, "Wand am First")
# tops never above the wall height or the roof
for w in (w_g, w_i, w_p):
    for q, a, b in w.stuecke3d():
        for x, y in q:
            top = DK.oberkante(b, x, y)
            check(top <= w.hoehe + 1e-6 and top >= a - 1e-6, "Oberkante innerhalb der Wandhoehe")

# without the tick / roof on another storey / roof higher than the wall: boxes
ww = szene(kappen=False)
check(not any(w.dach_aktiv() for w in ww[1:]), "Haken aus: nicht gekappt")
# the roof cuts every wall under it, whatever storey the wall is tagged with: roof on storey 1
# (floor 2700, eaves 1000 -> starts at 3700 above zero), walls on storey 0
dk0 = core.Decke([(0, 0), (6000, 0), (6000, 4000), (0, 4000)], art="decke", dicke=200, hoehe=2500, etage=0)
d1_, wg_, wt_, wi_, wp_ = szene(dach_etage=1)[0:5]
core.wand_verknuepfen([dk0, d1_, wg_, wt_, wi_, wp_])
check(wg_.dach_aktiv() and not wi_.dach_aktiv(), "Dach von Etage 1 schneidet die 4-m-Wand von Etage 0, die 3-m-Wand nicht")
zs = [DK.oberkante(b, x, y) for q, _a, b in wg_.stuecke3d() for x, y in q]
check(abs(min(zs) - 3700) < 5, f"Dach beginnt bei Traufe 1000 ueber Boden Etage 1 = 3700 ({min(zs):.0f})")
# a wall that stands above the roof (its floor higher than the roof) is not touched
wob = Wand([(1000, 1000), (2000, 1000)], dicke=120, hoehe=800, etage=2)
dk1 = core.Decke([(0, 0), (6000, 0), (6000, 4000), (0, 4000)], art="decke", dicke=200, hoehe=2500, etage=1)
dflach = Dach([(0, 0), (6000, 0), (6000, 4000), (0, 4000)], neigung=10, spitz=False, firsthoehe=500,
              traufe=1000, etage=0)
core.wand_verknuepfen([dk0, dk1, dflach, wob])
check(not wob.dach_aktiv(), "Wand ueber dem Dach unberuehrt")
ww = szene(traufe=4500)
check(not any(w.dach_aktiv() for w in ww[1:]), "Dach hoeher als die Waende: keine Kappung")

# meshes build; the ridge crease of the wall across the ridge is an edge
for w in (w_g, w_i, w_p):
    n = S.virtuelle_netze(w)
    check(n and n[0].flaechen and n[0].kanten, "Netz der gekappten Wand")
nz = S.virtuelle_netze(w_i)[0]
def kante(p, q):
    return any({tuple(round(c) for c in nz.punkte[a]), tuple(round(c) for c in nz.punkte[b])} ==
               {tuple(round(c) for c in p), tuple(round(c) for c in q)} for a, b in nz.kanten)
zf = round(DK.hoehe_an(reg, 3000, 2000))
check(any(abs(nz.punkte[a][2] - zf) < 3 and abs(nz.punkte[b][2] - zf) < 3 and
          abs(nz.punkte[a][0] - nz.punkte[b][0]) > 100 for a, b in nz.kanten), "Firstknick als Kante")
# a flat wall is still built from boxes (no cut regions): same mesh as before
check(len(S.virtuelle_netze(w_t)) == 1, "Kniestockwand: Netz")

# plan: guide lines at 1 m / 2 m, only below 2 m eaves height; switchable
n_mit = len(d.prims())
d.hilfslinien = False
n_ohne = len(d.prims())
check(n_mit > n_ohne, "Hilfslinien im Grundriss")
d.hilfslinien = True
d.traufe = 2700
check(len(d.prims()) == n_ohne, "Traufe ueber 2 m: keine Hilfslinien")

# save / load
dd = w_g.to_dict(); dd.pop("typ", None)
check("dach_kappen" in dd and not any(k in dd for k in ("_dach", "_abzug3", "_stk")), "gespeichert ohne Laufzeitdaten")
check(Wand(**dd).dach_kappen is True, "Round-Trip an")
dd["dach_kappen"] = False
check(Wand(**dd).dach_kappen is False, "Round-Trip aus")
dd.pop("dach_kappen")
check(Wand(**dd).dach_kappen is True, "alte Datei: Kappung an")
dr = d.to_dict(); dr.pop("typ", None)
check("hilfslinien" in dr and "_regionen" not in dr and Dach(**dr).hilfslinien, "Dach Round-Trip")
dr.pop("hilfslinien")
check(Dach(**dr).hilfslinien is True, "altes Dach: Hilfslinien an")

# real attic: ceiling over storey 0, walls and roof on storey 1 (heights count from its floor)
dk = core.Decke([(0, 0), (6000, 0), (6000, 4000), (0, 4000)], art="decke", dicke=200, hoehe=2500, etage=0)
d1 = Dach([(0, 0), (6000, 0), (6000, 4000), (0, 4000)], neigung=40, spitz=True, traufe=1000, giebel=[2, 4], etage=1)
wg1 = Wand([(0, 0), (0, 4000)], dicke=300, hoehe=4000, etage=1)
core.wand_verknuepfen([dk, d1, wg1])
zb = wg1._zbasis
check(zb > 2500 and wg1.dach_aktiv(), f"Dachgeschoss: Wand gekappt (Boden {zb:.0f})")
zmax = max(DK.oberkante(b, x, y) for q, _a, b in wg1.stuecke3d() for x, y in q)
nz1 = S.virtuelle_netze(wg1)[0]
check(abs(max(p[2] for p in nz1.punkte) - (zb + zmax)) < 1, "Netz der Dachgeschosswand liegt auf der Etage")

# shown roof: the top edges of the cut walls (they lie in the roof surface) are left out of the
# meshes; hidden roof: all edges stay
d, w_g, w_t, w_i, w_p = szene()
mit, _o = S.koerper_netze_offen([d, w_i, w_p])
ohne, _o = S.koerper_netze_offen([w_i, w_p])
def n_kanten(paare, el):
    return sum(len(nz.kanten) for e, nz in paare if e is el)
check(n_kanten(mit, w_i) < n_kanten(ohne, w_i) and n_kanten(mit, w_p) < n_kanten(ohne, w_p),
      "Dach sichtbar: Wandkanten in der Dachflaeche entfallen")
check(all(len(a.flaechen) == len(b.flaechen) for (e1, a), (e2, b) in zip(mit[1:], ohne)),
      "Flaechen bleiben (verdeckte Linien)")
check(n_kanten(ohne, w_i) == sum(len(nz.kanten) for nz in S.virtuelle_netze(w_i)),
      "Dach ausgeblendet: alle Wandkanten bleiben")

for sp in ("de", "en", "es", "fr"):
    for k in ("dlg.wand.dach_kappen", "dlg.dach.hilfslinien", "dlg.dach.traufe", "dlg.dach.hinweis"):
        check(I.TEXTE[sp].get(k), f"i18n {k} {sp}")
print("test_dachwand OK", ok)
