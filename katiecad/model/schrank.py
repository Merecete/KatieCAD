"""Standard control cabinets as 3D blocks (generic 'Schaltschrank', no brand names).

All sizes in mm. A cabinet is built from simple boxes: frame (posts and rails), roof, floor, optional rear wall,
side panels, door, mounting plate and an optional plinth (a plain box under the cabinet). The list contains common sizes; any other
size can be entered freely."""
import copy
from katiecad.model.core import Gruppe3D, quader
from katiecad.model.geom3d import kreis_profil

# (height, width, depth, mounting plate width, mounting plate height)
SCHRAENKE = (
    (1600, 600, 400, 499, 1496),
    (1800, 600, 300, 499, 1696),
    (1800, 800, 300, 699, 1696),
    (1800, 1200, 300, 1099, 1696),
    (2000, 600, 300, 499, 1896),
    (2000, 1800, 600, 1699, 1896),
    (1200, 800, 300, 745, 1175),
    (300, 300, 210, 250, 275),
    (380, 300, 210, 250, 355),
    (380, 380, 210, 330, 355),
    (500, 500, 210, 450, 475),
)
SOCKEL_HOEHEN = (0, 100, 150, 200)
PLATTE_DICKE = 3.0
RAHMEN_BREITE = 45.0            # frame profile (posts, rails): 45 x 45 mm
RAHMEN_ANTEIL = 0.15            # compact cabinets: at most 15 % of the smallest size
DACH_DICKE = 2.0                # roof / floor sheet thickness
RUECK_DICKE = 2.0               # rear wall thickness
TUER_DICKE = 2.0                # door sheet thickness
WAND_DICKE = 1.5                # side panel thickness
GRIFF_DICKE = 8.0               # handle plate protrudes from the door front
SPALT = 3.0                     # door / side panels sit slightly inset (gap, visible in wireframe)


# parts that form the outer shell of a cabinet (snap points; the door, handle and plate are not part of it)
HUELLE = ("Gestell", "Boden", "Dach", "Rückwand", "Seitenwand links", "Seitenwand rechts", "Sockel")


def vorgabe_name(s):
    """Display text of a list entry: 'H x W x D'."""
    return f"{s[1]} x {s[0]} x {s[2]}  (B x H x T)"


def platte_vorschlag(breite, hoehe):
    """Mounting plate size for free cabinet sizes."""
    return max(10.0, breite - 100.0), max(10.0, hoehe - 100.0)


# Fixing holes of a mounting plate (all four corners): hole 1 = round hole, centre 17 mm from both edges (lies completely on the plate),
# hole 2 = round hole 87 mm from the side edge and 12 mm from the top / bottom edge.
LOCH1_ABSTAND = (17.0, 17.0)
LOCH1_DURCHMESSER = 16.0
LOCH2_ABSTAND = (87.0, 12.0)
LOCH2_DURCHMESSER = 12.5


def platte_loecher(pb, ph):
    """Hole centres and radii of a mounting plate pb x ph in plate coordinates (u to the right,
    v up from the lower left corner): [(u, v, r)] - both holes in each of the four corners."""
    out = []
    for (ax, az), d in ((LOCH1_ABSTAND, LOCH1_DURCHMESSER), (LOCH2_ABSTAND, LOCH2_DURCHMESSER)):
        if pb < 2 * ax + d or ph < 2 * az + d:           # plate too small for this hole
            continue
        for u in (ax, pb - ax):
            for v in (az, ph - az):
                out.append((u, v, d / 2.0))
    return out


def platte_bohren(k, x0, y_vorn, z0, pb, ph):
    """Cuts the fixing holes through the thickness of the upright plate body `k` (front face at
    y_vorn, lower left corner x0 / z0)."""
    ebene = (x0, y_vorn, z0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)      # front face, normal towards -Y
    for (u, v, r) in platte_loecher(pb, ph):
        k.ausschnitt_hinzufuegen(ebene, kreis_profil(u, v, r, 24), None, True)
    return k


def rahmen_profil(breite, hoehe, tiefe, platte=None):
    """Width of the square frame profile: 45 mm (all common cabinets), smaller for compact
    sizes so that frame and mounting plate still fit together."""
    p = min(RAHMEN_BREITE, RAHMEN_ANTEIL * min(breite, hoehe, tiefe))
    if platte:
        pb, ph = platte
        p = min(p, (breite - pb) / 2.0, (hoehe - 2 * DACH_DICKE - ph) / 2.0)
    return max(p, 5.0)


def rahmen_bauen(fx0, fy0, fz0, fx1, fy1, fz1, p):
    """The frame (4 posts + 4 rails on top + 4 rails at the bottom, all p x p) in the box
    fx0..fx1 / fy0..fy1 / fz0..fz1. Posts run through, the rails sit between them."""
    teile = []
    h = fz1 - fz0
    for x1 in (fx0, fx1 - p):
        for y1 in (fy0, fy1 - p):
            teile.append(_bez(quader(x1, y1, x1 + p, y1 + p, fz0, h), "Gestell"))
    for zz in (fz0, fz1 - p):
        if fx1 - fx0 > 2 * p:                                   # front / rear rails (along X)
            for y1 in (fy0, fy1 - p):
                teile.append(_bez(quader(fx0 + p, y1, fx1 - p, y1 + p, zz, p), "Gestell"))
        if fy1 - fy0 > 2 * p:                                   # left / right rails (along Y)
            for x1 in (fx0, fx1 - p):
                teile.append(_bez(quader(x1, fy0 + p, x1 + p, fy1 - p, zz, p), "Gestell"))
    return teile


def schrank_bauen(breite, hoehe, tiefe, x=0.0, y=0.0, z=0.0, platte=None, sockel=0.0,
                  tuer=False, seite_l=False, seite_r=False, griff_links=False, rueckwand=True):
    """Cabinet as a 3D block. Front towards -Y, rear wall at y + depth.
    platte = (width, height) of the mounting plate or None; sockel = plinth height (0 = none).
    (x, y, z) is the base corner of the whole block (floor level); width / height / depth are
    the OUTER dimensions.

    Structure: the frame (45 mm profiles) in the middle; roof, floor, rear wall, side panels and
    door are mounted directly outside of it, the mounting plate is fixed to the rear members of
    the frame. The frame is made smaller by the panels that are present, so the outer
    dimensions stay as entered."""
    teile = []
    z0 = z + sockel
    if sockel and sockel > 0:
        teile.append(_bez(quader(x, y, x + breite, y + tiefe, z, sockel), "Sockel"))
    # frame box = outer box minus the panel layers that are there
    fx0 = x + (WAND_DICKE if seite_l else 0.0)
    fx1 = x + breite - (WAND_DICKE if seite_r else 0.0)
    fy0 = y + (TUER_DICKE if tuer else 0.0)
    fy1 = y + tiefe - (RUECK_DICKE if rueckwand else 0.0)
    fz0, fz1 = z0 + DACH_DICKE, z0 + hoehe - DACH_DICKE
    p = rahmen_profil(breite, hoehe, tiefe, platte)
    teile.extend(rahmen_bauen(fx0, fy0, fz0, fx1, fy1, fz1, p))
    teile.append(_bez(quader(x, y, x + breite, y + tiefe, z0, DACH_DICKE), "Boden"))
    teile.append(_bez(quader(x, y, x + breite, y + tiefe, z0 + hoehe - DACH_DICKE, DACH_DICKE), "Dach"))
    if rueckwand:                  # rear wall directly behind the frame
        teile.append(_bez(quader(x, y + tiefe - RUECK_DICKE, x + breite, y + tiefe,
                                 fz0, fz1 - fz0), "Rückwand"))
    if platte:                     # fixed to the rear members of the frame, centred in the frame
        pb, ph = platte
        px = fx0 + ((fx1 - fx0) - pb) / 2.0
        pz = fz0 + ((fz1 - fz0) - ph) / 2.0
        py2 = fy1 - p
        pl = _bez(quader(px, py2 - PLATTE_DICKE, px + pb, py2, pz, ph), "Montageplatte")
        teile.append(platte_bohren(pl, px, py2 - PLATTE_DICKE, pz, pb, ph))
    if tuer:                       # door: thin panel on the front face (inside the cabinet depth)
        teile.append(_bez(quader(x + SPALT, y, x + breite - SPALT, y + TUER_DICKE,
                                 z0 + SPALT, hoehe - 2 * SPALT), "Tür"))
    if tuer:                       # rectangular handle plate with square lock insert, right (default) or left
        gb = min(40.0, breite * 0.15)
        gh = min(120.0, hoehe * 0.3)
        if griff_links:
            gx1 = x + SPALT + 20.0
            gx2 = min(x + breite - SPALT - 5.0, gx1 + gb)
        else:
            gx2 = x + breite - SPALT - 20.0
            gx1 = max(x + SPALT + 5.0, gx2 - gb)
        gz = z0 + min(hoehe * 0.55, hoehe - gh - 20.0) - gh / 2.0
        teile.append(_bez(quader(gx1, y - GRIFF_DICKE, gx2, y, gz, gh), "Türgriff"))
        sq = min(24.0, gb * 0.6)
        cx, cz = (gx1 + gx2) / 2.0, gz + gh / 2.0
        teile.append(_bez(quader(cx - sq / 2, y - GRIFF_DICKE - 4.0, cx + sq / 2, y - GRIFF_DICKE,
                                 cz - sq / 2, sq), "Schloss"))
    for aktiv, x1, bez in ((seite_l, x, "Seitenwand links"),
                           (seite_r, x + breite - WAND_DICKE, "Seitenwand rechts")):
        if aktiv:                  # side panels: thin panels on the left / right face
            teile.append(_bez(quader(x1, y + SPALT, x1 + WAND_DICKE, y + tiefe - SPALT,
                                     z0 + SPALT, hoehe - 2 * SPALT), bez))
    name = f"Schaltschrank {breite:g}x{hoehe:g}x{tiefe:g}"
    if platte:
        name += " + MP"
    if tuer:
        name += " + Tür"
    return Gruppe3D(teile, name=name)


def _bez(k, bez):
    k.bez = bez
    return k


def params_ermitteln(g):
    """Parameters of an existing cabinet block, read from its parts (so they stay correct after
    moving / stretching): -> (par, (x, y, z)) with par as in the cabinet dialog (mm), (x, y, z) =
    base corner; or None if `g` is no cabinet with a frame (e.g. the old solid cabinet body)."""
    teile = getattr(g, "teile", None)
    if not teile:
        return None
    nach = {}
    for t in teile:
        nach.setdefault(getattr(t, "bez", ""), []).append(t)
    if "Gestell" not in nach or "Dach" not in nach or "Boden" not in nach:
        return None
    boden, dach = nach["Boden"][0].bbox3(), nach["Dach"][0].bbox3()
    if not boden or not dach:
        return None
    breite, tiefe = boden[3] - boden[0], boden[4] - boden[1]
    sockel = 0.0
    if "Sockel" in nach and nach["Sockel"][0].bbox3():
        sb = nach["Sockel"][0].bbox3()
        sockel = sb[5] - sb[2]
    hoehe = dach[5] - boden[2]
    par = {"breite": breite, "hoehe": hoehe, "tiefe": tiefe, "sockel": sockel,
           "platte": 0, "pb": max(10.0, breite - 100.0), "ph": max(10.0, hoehe - 100.0),
           "rueckwand": 1 if "Rückwand" in nach else 0, "tuer": 1 if "Tür" in nach else 0,
           "seite_l": 1 if "Seitenwand links" in nach else 0,
           "seite_r": 1 if "Seitenwand rechts" in nach else 0, "griff_links": 0}
    if "Montageplatte" in nach and nach["Montageplatte"][0].bbox3():
        b = nach["Montageplatte"][0].bbox3()
        par["platte"], par["pb"], par["ph"] = 1, b[3] - b[0], b[5] - b[2]
    if "Türgriff" in nach and nach["Türgriff"][0].bbox3():
        b = nach["Türgriff"][0].bbox3()
        par["griff_links"] = 1 if (b[0] + b[3]) / 2.0 < boden[0] + breite / 2.0 else 0
    pos = (boden[0], boden[1], boden[2] - sockel)
    return par, pos


def schrank_aus_params(par, pos, alt=None):
    """Cabinet block from dialog parameters at `pos`. alt: the block that is being changed; its
    mounting plate (with all its bores) is kept if the plate size stays the same."""
    platte = (par["pb"], par["ph"]) if par.get("platte") else None
    neu = schrank_bauen(par["breite"], par["hoehe"], par["tiefe"], pos[0], pos[1], pos[2], platte,
                        par.get("sockel", 0.0), bool(par.get("tuer")), bool(par.get("seite_l")),
                        bool(par.get("seite_r")), bool(par.get("griff_links")),
                        bool(par.get("rueckwand", 1)))
    if platte and alt is not None:
        ap = [t for t in alt.teile if getattr(t, "bez", "") == "Montageplatte"]
        np_ = [i for i, t in enumerate(neu.teile) if getattr(t, "bez", "") == "Montageplatte"]
        alt_erg = params_ermitteln(alt)
        if ap and np_ and ap[0].bbox3() and alt_erg:
            a, b = ap[0].bbox3(), neu.teile[np_[0]].bbox3()
            if abs((a[3] - a[0]) - (b[3] - b[0])) < 1e-6 and abs((a[5] - a[2]) - (b[5] - b[2])) < 1e-6:
                # the existing plate (with its bores and everything mounted on it) keeps its place relative
                # to the cabinet's left edge, REAR face and floor of the interior - so it does not wander
                # when the cabinet gets wider / deeper / a plinth is added
                ap_par, ap_pos = alt_erg
                dx = pos[0] - ap_pos[0]
                dy = (pos[1] + par["tiefe"]) - (ap_pos[1] + ap_par["tiefe"])
                dz = (pos[2] + par.get("sockel", 0.0)) - (ap_pos[2] + ap_par["sockel"])
                keep = copy.deepcopy(ap[0])
                keep.verschieben(dx, dy, dz)
                neu.teile[np_[0]] = keep
    return neu
