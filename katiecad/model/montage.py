"""Stand-alone mounting plates and busbar sets (flat copper) as separate 3D blocks.

All sizes in mm. Front towards -Y, the rear (wall / plate side) towards +Y, like in
schrank.schrank_bauen. (x, y, z) is the base corner (smallest x, y, z) of the whole block.
No brand names: sizes are the usual flat copper profiles (width x thickness) and the usual
pole pitches of busbar systems in control cabinets."""
import math

from katiecad.model.core import Gruppe3D, quader
from katiecad.model.schrank import SCHRAENKE, PLATTE_DICKE

# mounting plate sizes (width, height) = the plates that belong to the standard cabinets
PLATTEN = tuple(sorted({(s[3], s[4]) for s in SCHRAENKE}))

# flat copper profiles (width, thickness)
PROFILE = ((12, 5), (15, 5), (20, 5), (20, 10), (25, 5), (25, 10), (30, 5), (30, 10),
           (40, 5), (40, 10), (50, 5), (50, 10), (60, 10), (80, 10), (100, 10))
POLNAMEN = ("L1", "L2", "L3", "N", "PE")            # name of pole 1..5
POL_ABSTAENDE = (30, 40, 60, 100, 185)              # common centre distances of the poles
TRAEGER_TIEFE = 25.0                                # busbar support: depth behind the bars
TRAEGER_LAENGE = 30.0                               # busbar support: length along the bars
TRAEGER_RASTER = 500.0                              # maximum distance between two supports


def platte_name(s):
    """Display text of a list entry: 'W x H'."""
    return f"{s[0]} x {s[1]}  (B x H)"


def profil_name(p):
    return f"{p[0]} x {p[1]}"


def montageplatte_bauen(breite, hoehe, x=0.0, y=0.0, z=0.0, dicke=PLATTE_DICKE):
    """Mounting plate standing upright (width along X, height along Z), thickness along Y."""
    k = quader(x, y, x + breite, y + dicke, z, hoehe)
    k.bez = "Montageplatte"
    return Gruppe3D([k], name=f"Montageplatte {breite:g}x{hoehe:g}")


def traeger_positionen(laenge):
    """Centre positions of the busbar supports along the bars (start, end, evenly in between)."""
    rand = min(50.0, laenge / 4.0)
    nutz = max(0.0, laenge - 2 * rand)
    n = max(2, int(math.ceil(nutz / TRAEGER_RASTER)) + 1)
    return [rand + nutz * i / (n - 1) for i in range(n)]


def sammelschienen_bauen(breite, dicke, laenge, pole=3, abstand=60.0, senkrecht=False,
                         flach=True, traeger=True, x=0.0, y=0.0, z=0.0):
    """Busbar set of `pole` (1..5) flat copper bars of profile breite x dicke.
    senkrecht False: bars run along X, the poles are stacked along Z;
    senkrecht True : bars run along Z, the poles stand side by side along X.
    flach True: the wide side of the profile faces the front (thickness along Y);
    False: the profile stands on edge (width along Y).
    abstand = distance centre to centre of two poles; traeger = insulating supports behind the bars."""
    pole = max(1, min(len(POLNAMEN), int(pole)))
    if pole > 1 and abstand <= (breite if flach else dicke):
        raise ValueError("abstand")
    ext_p, ext_y = (breite, dicke) if flach else (dicke, breite)     # profile: along pitch / along Y

    def kasten(p0, p1, l0, l1, y0, y1):
        """Box from p0..p1 across the pitch direction, l0..l1 along the bars, y0..y1 in depth."""
        if senkrecht:
            return quader(x + p0, y + y0, x + p1, y + y1, z + l0, l1 - l0)
        return quader(x + l0, y + y0, x + l1, y + y1, z + p0, p1 - p0)

    teile = []
    for i in range(pole):
        p0 = i * abstand
        k = kasten(p0, p0 + ext_p, 0.0, laenge, 0.0, ext_y)
        k.bez = f"Sammelschiene {POLNAMEN[i]}"
        teile.append(k)
    if traeger:
        spanne = (pole - 1) * abstand + ext_p
        for pos in traeger_positionen(laenge):
            k = kasten(0.0, spanne, pos - TRAEGER_LAENGE / 2.0, pos + TRAEGER_LAENGE / 2.0,
                       ext_y, ext_y + TRAEGER_TIEFE)
            k.bez = "Schienenträger"
            teile.append(k)
    name = (f"Sammelschiene {breite:g}x{dicke:g} {pole}-polig L={laenge:g}"
            + (" senkrecht" if senkrecht else ""))
    return Gruppe3D(teile, name=name)
