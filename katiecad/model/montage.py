"""Stand-alone mounting plates and busbar sets (flat copper) as separate 3D blocks.

All sizes in mm. Front towards -Y, the rear (wall / mounting side) towards +Y, like in
schrank.schrank_bauen. The point (x, y, z) given to the builders is the INSERTION POINT of the
block: BOTTOM, at the very BACK (mounting side), CENTRED across the width of the block.
No brand names: sizes are the usual flat copper profiles (width x thickness) and the usual
pole pitches of busbar systems (60, 100 and 185 mm) used for fuse switch disconnectors."""
import math
import re

from katiecad.model.core import Gruppe3D, quader
from katiecad.model.schrank import SCHRAENKE, PLATTE_DICKE, platte_bohren

# mounting plate sizes (width, height) = the plates that belong to the standard cabinets
PLATTEN = tuple(sorted({(s[3], s[4]) for s in SCHRAENKE}))

# flat copper profiles (width, thickness); every profile can also be laid double (2 x)
PROFILE = ((12, 5), (15, 5), (20, 5), (20, 10), (25, 5), (25, 10), (30, 5), (30, 10),
           (40, 5), (40, 10), (50, 5), (50, 10), (60, 10), (80, 10), (100, 10), (120, 10),
           (150, 10), (200, 10))
POLNAMEN = ("L1", "L2", "L3", "N", "PE")            # name of pole 1..5
# centre distance of the poles of the usual busbar systems (fuse switch disconnectors fit these)
POL_ABSTAENDE = (60, 100, 185)
TRAEGER_TIEFE = 40.0                                # default: distance bars - mounting surface
TRAEGER_LAENGE = 40.0                               # busbar support: length along the bars
TRAEGER_RASTER = 500.0                              # maximum distance between two supports


def platte_name(s):
    """Display text of a list entry: 'W x H'."""
    return f"{s[0]} x {s[1]}  (B x H)"


def profil_name(p, anzahl=1):
    if anzahl > 1:
        return f"{anzahl} x {p[0]} x {p[1]}  (= {p[0]} x {p[1] * anzahl})"
    return f"{p[0]} x {p[1]}"


def montageplatte_bauen(breite, hoehe, x=0.0, y=0.0, z=0.0, dicke=PLATTE_DICKE):
    """Mounting plate standing upright (width along X, height along Z), thickness along Y.
    INSERTION POINT (x, y, z): bottom edge, centred in the width, rear face of the plate
    (the plate extends towards the front, -Y)."""
    k = quader(x - breite / 2.0, y - dicke, x + breite / 2.0, y, z, hoehe)
    k.bez = "Montageplatte"
    platte_bohren(k, x - breite / 2.0, y - dicke, z, breite, hoehe)       # fixing holes in all corners
    return Gruppe3D([k], name=f"Montageplatte {breite:g}x{hoehe:g}", anker=(x, y, z))


def traeger_positionen(laenge):
    """Centre positions of the busbar supports along the bars (start, end, evenly in between)."""
    rand = min(50.0, laenge / 4.0)
    nutz = max(0.0, laenge - 2 * rand)
    n = max(2, int(math.ceil(nutz / TRAEGER_RASTER)) + 1)
    return [rand + nutz * i / (n - 1) for i in range(n)]


def profil_ausdehnung(breite, dicke, anzahl, flach):
    """(extent across the pitch direction, extent in depth) of ONE pole incl. the double bars."""
    dd = dicke * max(1, int(anzahl))
    return (breite, dd) if flach else (dd, breite)


def sammelschienen_bauen(breite, dicke, laenge, pole=3, abstand=60.0, senkrecht=False,
                         flach=True, traeger=True, x=0.0, y=0.0, z=0.0, anzahl=1,
                         traeger_tiefe=TRAEGER_TIEFE):
    """Busbar set of `pole` (1..5) flat copper bars of profile breite x dicke; `anzahl` bars
    per pole are laid on top of each other in the thickness direction (2 -> 2 x 200 x 10 is a
    200 x 20 section).
    senkrecht False: bars run along X, L1 on top, the other poles below it;
    senkrecht True : bars run along Z, L1 on the left, the other poles to the right of it.
    flach True: the wide side of the profile faces the front (thickness along Y);
    False: the profile stands on edge (width along Y).
    abstand = distance centre to centre of two poles; traeger = insulating supports between
    the bars and the mounting surface, `traeger_tiefe` high (= distance bars - housing).
    INSERTION POINT (x, y, z): BOTTOM edge of the set, at the very BACK (rear face of the
    supports = mounting side, the set extends towards the front, -Y), CENTRED across the width
    of the set (horizontal: middle of the bar length; vertical: middle of the pole set)."""
    pole = max(1, min(len(POLNAMEN), int(pole)))
    anzahl = max(1, int(anzahl))
    ext_p, ext_y = profil_ausdehnung(breite, dicke, anzahl, flach)
    if pole > 1 and abstand <= ext_p:
        raise ValueError("abstand")
    tt = max(0.0, float(traeger_tiefe))
    spanne = (pole - 1) * abstand + ext_p
    ymin = y - tt - ext_y                                      # front face of the bars
    if senkrecht:                                              # run along Z, poles along X
        x0 = x - spanne / 2.0
    else:                                                      # run along X, poles stacked along Z
        x0 = x - laenge / 2.0
        z_oben = z + spanne

    def kasten(p0, p1, l0, l1, y0, y1):
        """Box: p0..p1 across the pitch direction, l0..l1 along the bars (from the start of the
        bars), y0..y1 in depth."""
        if senkrecht:                                          # across = +X, along = Z (from the bottom)
            return quader(x0 + p0, y0, x0 + p1, y1, z + l0, l1 - l0)
        return quader(x0 + l0, y0, x0 + l1, y1, z_oben - p1, p1 - p0)   # across = downwards from the top

    teile = []
    for i in range(pole):
        p0 = i * abstand
        for j in range(anzahl):
            if flach:                                          # thickness along Y
                k = kasten(p0, p0 + ext_p, 0.0, laenge, ymin + j * dicke, ymin + (j + 1) * dicke)
            else:                                              # thickness along the pitch axis
                k = kasten(p0 + j * dicke, p0 + (j + 1) * dicke, 0.0, laenge, ymin, ymin + ext_y)
            k.bez = f"Sammelschiene {POLNAMEN[i]}" + (f" ({j + 1})" if j else "")
            teile.append(k)
    if traeger and tt > 0:
        for pos in traeger_positionen(laenge):
            k = kasten(0.0, spanne, pos - TRAEGER_LAENGE / 2.0, pos + TRAEGER_LAENGE / 2.0,
                       ymin + ext_y, ymin + ext_y + tt)
            k.bez = "Schienenträger"
            teile.append(k)
    pro = f"{anzahl}x" if anzahl > 1 else ""
    name = (f"Sammelschiene {pro}{breite:g}x{dicke:g} {pole}-polig L={laenge:g}"
            + (" senkrecht" if senkrecht else ""))
    return Gruppe3D(teile, name=name, anker=(x, y, z))


_NAME = re.compile(r"Sammelschiene (?:(\d+)x)?([\d.]+)x([\d.]+) (\d)-polig L=([\d.]+)( senkrecht)?$")


def sammelschiene_params(g):
    """Parameters of an existing busbar set (group built by sammelschienen_bauen) ->
    (par, (x, y, z)) as the builder takes them, or None if g is not such a set.
    Size / poles / length / direction come from the group name, the rest from the geometry."""
    if not isinstance(g, Gruppe3D) or g.anker is None:
        return None
    m = _NAME.match(g.name or "")
    if not m:
        return None
    anzahl = int(m.group(1) or 1)
    breite, dicke, laenge = float(m.group(2)), float(m.group(3)), float(m.group(5))
    pole, senkrecht = int(m.group(4)), bool(m.group(6))
    stangen = {t.bez: t for t in g.teile if (getattr(t, "bez", "") or "").startswith("Sammelschiene ")}
    l1, l2 = stangen.get("Sammelschiene L1"), stangen.get("Sammelschiene L2")
    if l1 is None or (pole > 1 and l2 is None) or not 1 <= pole <= len(POLNAMEN):
        return None
    x, y, z = g.anker
    b1 = l1.bbox3()
    flach = abs((b1[4] - b1[1]) - dicke * anzahl) < 1e-6
    ext_y = profil_ausdehnung(breite, dicke, anzahl, flach)[1]
    abstand = 60.0
    if pole > 1:
        b2 = l2.bbox3()
        abstand = (b2[0] - b1[0]) if senkrecht else (b1[5] - b2[5])
        if abstand <= 0:
            return None
    traeger = [t for t in g.teile if getattr(t, "bez", "") == "Schienenträger"]
    par = {"breite": breite, "dicke": dicke, "laenge": laenge, "pole": pole, "abstand": abstand,
           "senkrecht": 1 if senkrecht else 0, "flach": 1 if flach else 0, "anzahl": anzahl,
           "traeger": 1 if traeger else 0, "traeger_tiefe": max(0.0, y - b1[1] - ext_y)}
    return par, (x, y, z)


def sammelschiene_aus_params(par, pos):
    """Rebuilds a busbar set from par / position (as returned by sammelschiene_params)."""
    return sammelschienen_bauen(par["breite"], par["dicke"], par["laenge"], int(par.get("pole", 3)),
                                par.get("abstand", 60.0), bool(par.get("senkrecht")),
                                bool(par.get("flach", 1)), bool(par.get("traeger", 1)),
                                pos[0], pos[1], pos[2], int(par.get("anzahl", 1)),
                                par.get("traeger_tiefe", TRAEGER_TIEFE))
