# -*- coding: utf-8 -*-
"""
katiecad/model/titleblock.py - Title block templates (no Tkinter).

A title block template is an ordinary KatieCAD drawing (*.kdraw, old: *.cadjson) that is
stored in the folder ``title_blocks/`` (next to main.py, and/or in a folder
``title_blocks/`` inside the project folder).

Rules for a template drawing
  * Only the MODEL elements of the file are used.
  * The drawing's origin (0, 0) is the LOWER RIGHT corner of the sheet frame.
    The title block therefore extends to the left (x <= 0) and upwards (y >= 0).
  * Attribute definitions (ATTDEF) become fillable fields. The tags in
    RESERVED are filled in automatically and stay up to date:
        PAGE   sheet number          PAGES  number of sheets in the project
        SHEET  sheet name            PROJECT project name
        DATE   today                 SCALE  scale of the first viewport
        FORMAT paper format (e.g. A3)
    Aliases (German / other templates): SEITE = PAGE, SEITEN = PAGES,
    SIZE / BLATTFORMAT / PAPIERFORMAT = FORMAT.
    Spanish: PAGINA, PAGINAS, HOJA, PROYECTO, FECHA, ESCALA, FORMATO, UBICACION,
    DIBUJADO(_FECHA), REVISADO(_FECHA), NUMEROPLANO, EMPRESA, CLIENTE, PEDIDO,
    INSTALACION, TITULO / TITULO1..3, revision table REV1_INDICE/MODIFICACION/
    NOMBRE/FECHA or ESTADO1, MODIFICACION1(_NOMBRE/_FECHA) ...
    EINBAUORT / PLACE   installation location of the sheet (Sheet properties)
    Logo fields (LOGOFELD, a frame for the company logo): in a project the logo of Project >
    Project properties fills them on every sheet; without a project (sheet opened alone) the logo is
    chosen per sheet (double click on the field).
    From Project > Project properties (on every sheet):
        GEZEICHNET / DRAWN (+ _DATUM / _DATE), GEPRUEFT / VERIFIED (+ _DATUM),
        ZEICHNUNGSNUMMER / DRAWINGNUMBER, FIRMA / COMPANY, KUNDE / CUSTOMER,
        AUFTRAG / ORDER, ANLAGE / PLANT, REVISION
        REV1_STAND/AENDERUNG/NAME/DATUM ... REV4_*   (English: INDEX, CHANGE,
        NAME, DATE)
        TITLE / TITEL = customer - project - sheet name; the parts alone are
        TITLE1 / TITLE2 / TITLE3 (German alias: TITEL1 / TITEL2 / TITEL3)
"""

import json
import math
import os
import datetime
from katiecad.common.i18n import datum_text

from katiecad.model.core import (
    BlockReferenz, Viewport, Linie, Rechteck, Text, AttributDefinition, LogoFeld,
    FARBEN, ZEICHEN_FARBE, massstab_text,
)

PREFIX = "TITLEBLOCK:"
FOLDER_NAME = "title_blocks"
# Keys of the project data -> tags in the title block (German / English).
# They are filled in automatically on EVERY sheet of a project (Project >
# Project properties); an empty value clears the field again. Without a
# project nothing is touched.
DATA_TAGS = {
    "gezeichnet": ("GEZEICHNET", "DRAWN", "DIBUJADO"),
    "gezeichnet_datum": ("GEZEICHNET_DATUM", "DRAWN_DATE", "DIBUJADO_FECHA"),
    "geprueft": ("GEPRUEFT", "VERIFIED", "REVISADO"),
    "geprueft_datum": ("GEPRUEFT_DATUM", "VERIFIED_DATE", "REVISADO_FECHA"),
    "zeichnungsnummer": ("ZEICHNUNGSNUMMER", "DRAWINGNUMBER", "NUMEROPLANO"),
    "firma": ("FIRMA", "COMPANY", "EMPRESA"),
    "kunde": ("KUNDE", "CUSTOMER", "CLIENTE"),
    "auftrag": ("AUFTRAG", "ORDER", "PEDIDO"),
    "anlage": ("ANLAGE", "PLANT", "INSTALACION"),
    "revision": ("REVISION",),
}
REV_ROWS = 4                                   # rows of the revision table
REV_FIELDS = (("stand", ("STAND", "INDEX", "INDICE")),   # project key -> tag suffixes
              ("aenderung", ("AENDERUNG", "CHANGE", "MODIFICACION")),
              ("name", ("NAME", "NOMBRE")),
              ("datum", ("DATUM", "DATE", "FECHA")))
FORMAT_TAGS = ("FORMAT", "SIZE", "BLATTFORMAT", "PAPIERFORMAT", "PAPER", "FORMATO")
TITLE_TAGS = ("TITLE", "TITEL", "TITULO")      # kunde - project - sheet
TITLE_PARTS = (("TITEL1", "TITLE1", "TITULO1"), ("TITEL2", "TITLE2", "TITULO2"),
               ("TITEL3", "TITLE3", "TITULO3"))   # (German, English, Spanish)
TITLE_SEPARATOR = " - "


def rev_tags(row):
    """All tag spellings of revision row 1..REV_ROWS: {key: (tags)}.
    German: REV1_STAND, REV1_AENDERUNG, REV1_NAME, REV1_DATUM
    English: REV1_INDEX, REV1_CHANGE, REV1_NAME, REV1_DATE"""
    return {k: tuple("REV%d_%s" % (row, sfx) for sfx in sfxs)
            for k, sfxs in REV_FIELDS}


def _alle_data_tags():
    out = set()
    for tags in DATA_TAGS.values():
        out.update(tags)
    for r in range(1, REV_ROWS + 1):
        for tags in rev_tags(r).values():
            out.update(tags)
    return out


PLACE_TAGS = ("EINBAUORT", "PLACE", "UBICACION")
_BASIS = {"PAGE", "PAGES", "SHEET", "PROJECT", "DATE", "SCALE", "SEITE",
          "SEITEN", "PAGINA", "PAGINAS", "HOJA", "PROYECTO", "FECHA",
          "ESCALA"} | set(PLACE_TAGS) | set(FORMAT_TAGS)
_TITEL = set(TITLE_TAGS) | {t for pair in TITLE_PARTS for t in pair}
DATA_ONLY = frozenset(_alle_data_tags())        # empty value = keep as is
RESERVED = tuple(sorted(_BASIS | _TITEL | DATA_ONLY))


def norm_tag(tag):
    """Tolerant spelling of a tag: upper case, umlauts resolved, only letters
    and digits  ('Geprüft_Datum' -> 'GEPRUEFTDATUM', 'Rev-1 Stand' -> 'REV1STAND')."""
    t = str(tag or "").upper()
    for a, b in (("Ä", "AE"), ("Ö", "OE"), ("Ü", "UE"), ("ß", "SS"), ("ẞ", "SS")):
        t = t.replace(a, b)
    return "".join(c for c in t if c.isalnum())


# Accepted words for the four revision columns (compared after norm_tag)
_REV_WOERTER = {
    "stand": {"STAND", "STATUS", "INDEX", "IDX", "REV", "REVISION", "ST", "ESTADO", "INDICE",
              "AENDERUNGSINDEX", "AENDERUNGSSTAND", "AENDINDEX", "REVINDEX",
              "REVSTAND"},
    "aenderung": {"AENDERUNG", "AENDERUNGEN", "AENDERUNGSTEXT", "AEND",
                  "CHANGE", "CHANGES", "DESCRIPTION", "BESCHREIBUNG",
                  "BEZEICHNUNG", "REVCHANGE", "REVAENDERUNG", "MODIFICACION",
                  "CAMBIO", "DESCRIPCION"},
    "name": {"NAME", "NAM", "BEARBEITER", "BEARB", "AUTHOR", "BY", "REVNAME", "NOMBRE"},
    "datum": {"DATUM", "DATE", "DAT", "REVDATUM", "REVDATE", "FECHA"},
}
_REV_VORSILBEN = ("REVISIONSTABELLE", "AENDERUNGSTABELLE", "AENDERUNGSINDEX", "MODIFICACION", "ESTADO",
                  "AENDERUNGS", "AENDERUNG", "REVISION", "CHANGE", "TABELLE",
                  "ZEILE", "INDEX", "STAND", "ROW", "REV", "AEND", "BEARB",
                  "Z", "R")


def parse_rev_tag(tag):
    """Revision table field from a free spelling -> (row 1..4, key) or None.
    Row = the number in the tag, key = stand / aenderung / name / datum.
    Examples: REV2_NAME, Stand1, 3_Datum, AENDERUNG_4, Status 2, ZEILE1NAME."""
    import re
    t = norm_tag(tag)
    m = re.fullmatch(r"([A-Z]*?)0*(\d)([A-Z]*)", t)
    if m:
        row = int(m.group(2))
        wort = m.group(1) + m.group(3)
        if not (1 <= row <= REV_ROWS):
            return None
        kandidaten = [wort]
        for _runde in range(2):                  # optional prefixes / suffixes
            for w in list(kandidaten):
                for v in _REV_VORSILBEN:
                    if w.startswith(v) and len(w) > len(v):
                        kandidaten.append(w[len(v):])
                    if w.endswith(v) and len(w) > len(v):
                        kandidaten.append(w[:-len(v)])
        for k in kandidaten:
            for key, woerter in _REV_WOERTER.items():
                if k in woerter and k:
                    return row, key
    return None


NORM_RESERVED = {norm_tag(t) for t in RESERVED}


def is_auto_tag(tag):
    """True if the attribute with this tag is filled in automatically."""
    return norm_tag(tag) in NORM_RESERVED or parse_rev_tag(tag) is not None

MARGIN_LEFT = 20.0        # mm, binding margin (A3 and larger)
MARGIN_OTHER = 5.0        # mm, top / right / bottom
A4_SIZE = (297, 210)      # landscape A4
A4_MARGIN_LEFT = 5.0      # mm, A4: punched margin is at the TOP
A4_MARGIN_TOP = 15.0      # mm


# ---------------------------------------------------------------
# Frame geometry
# ---------------------------------------------------------------
def margins(width, height):
    """(left, top, right, bottom) of the sheet frame in mm.
    A4: 5 mm left, 15 mm top (punched margin), 5 mm right/bottom.
    All other formats: 20 mm left, 5 mm elsewhere."""
    if (round(width), round(height)) == A4_SIZE:
        return (A4_MARGIN_LEFT, A4_MARGIN_TOP, MARGIN_OTHER, MARGIN_OTHER)
    return (MARGIN_LEFT, MARGIN_OTHER, MARGIN_OTHER, MARGIN_OTHER)


def frame_rects(width, height):
    """((paper edge), (inner frame)) as (x1, y1, x2, y2) in mm."""
    left, top, right, bottom = margins(width, height)
    return ((0.0, 0.0, width, height),
            (left, bottom, width - right, height - top))


def old_frame_rects(width, height):
    """Inner frames drawn by earlier versions (to be replaced)."""
    return [(10.0, 5.0, width - 5.0, height - 5.0),     # 10 mm left margin
            (20.0, 5.0, width - 5.0, height - 5.0),     # 20 mm left, also on A4
            (5.0, 15.0, width - 5.0, height - 15.0)]    # A4 frame


def block_origin(width, height):
    """Where the template's (0, 0) is placed: lower right corner of the frame."""
    _l, _t, right, bottom = margins(width, height)
    return (width - right, bottom)


# ---------------------------------------------------------------
# Template files
# ---------------------------------------------------------------
def program_folder():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(root, FOLDER_NAME)


def template_folders(project_folder=None):
    folders = [program_folder()]
    if project_folder:
        folders.append(os.path.join(project_folder, FOLDER_NAME))
    return folders


def list_templates(folders):
    """[(display name, path)] sorted by name. A project template overrides a
    program template with the same name."""
    found = {}
    for folder in folders:
        try:
            names = sorted(os.listdir(folder))
        except OSError:
            continue
        for ext in (".cadjson", ".kdraw"):          # the new format wins over an old one
            for n in names:
                if n.lower().endswith(ext):
                    found[os.path.splitext(n)[0]] = os.path.join(folder, n)
    return sorted(found.items(), key=lambda kv: kv[0].lower())


def load_template(path, element_factory):
    """Model elements of a template file (list). Raises OSError/ValueError."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("not a KatieCAD drawing")
    out = []
    for d in data.get("elemente", []):
        if not isinstance(d, dict):
            continue
        el = element_factory(d)
        if el is not None and not isinstance(el, Viewport):
            out.append(el)
    if not out:
        raise ValueError("template contains no elements")
    return out


def template_data(elements):
    """Minimal drawing dict (can be opened in KatieCAD) for `elements`."""
    return {"einheit": "mm", "layers": [], "elemente": [e.to_dict() for e in elements],
            "layouts": [], "aktives_layout": 0, "ansicht": "modell"}


# ---------------------------------------------------------------
# Built-in default template
# ---------------------------------------------------------------
def default_elements(lang="en"):
    i = {"de": 0, "es": 2, "fr": 3}.get(lang, 1)          # German / English (default) / Spanish / French
    _w = {"project": ("Projekt", "Project", "Proyecto", "Projet"),
          "title": ("Titel", "Title", "Título", "Titre"),
          "date": ("Datum", "Date", "Fecha", "Date"),
          "drawn": ("Gezeichnet", "Drawn by", "Dibujado por", "Dessiné par"),
          "sheet": ("Blatt", "Sheet", "Hoja", "Feuille"),
          "scale": ("Maßstab", "Scale", "Escala", "Échelle"),
          "page": ("Seite", "Page", "Página", "Page")}
    L = {k: v[i] for k, v in _w.items()}
    thick = {"layer": "0", "farbe": ZEICHEN_FARBE, "eig_farbe": True,
             "linientyp": "Volllinie (breit)", "staerke": 0.7}
    thin = {"layer": "0", "farbe": ZEICHEN_FARBE, "eig_farbe": True,
            "linientyp": "Volllinie (schmal)", "staerke": 0.35}
    el = [Rechteck(-180, 0, 0, 40, **thick),
          Linie(-180, 20, 0, 20, **thin),
          Linie(-110, 20, -110, 40, **thin),
          Linie(-40, 20, -40, 40, **thin),
          Linie(-140, 0, -140, 20, **thin),
          Linie(-70, 0, -70, 20, **thin),
          Linie(-40, 0, -40, 20, **thin)]
    # (x0, y0 of the cell, label, tag, prompt)
    cells = [(-180, 20, L["project"], "PROJECT", L["project"]),
             (-110, 20, L["title"], "TITLE", L["title"]),
             (-40, 20, L["date"], "DATE", L["date"]),
             (-180, 0, L["drawn"], "DRAWN", L["drawn"]),
             (-140, 0, L["sheet"], "SHEET", L["sheet"]),
             (-70, 0, L["scale"], "SCALE", L["scale"]),
             (-40, 0, L["page"], "PAGE", L["page"])]
    for x0, y0, label, tag, prompt in cells:
        el.append(Text(x0 + 1.5, y0 + 18.5, label, 2.0, 0.0, "Arial",
                       einfuegepunkt="oben_links", **thin))
        el.append(AttributDefinition(x0 + 2.0, y0 + 4.0, None, 4.0, 0.0, "Arial",
                                     "unten_links", tag=tag, prompt=prompt,
                                     wert="", **thin))
    el.append(Text(-26.5, 4.0, "/", 4.0, 0.0, "Arial", "unten_links", **thin))
    el.append(AttributDefinition(-23.5, 4.0, None, 4.0, 0.0, "Arial", "unten_links",
                                 tag="PAGES", prompt=L["page"] + " (total)",
                                 wert="", **thin))
    return el


# ---------------------------------------------------------------
# Block reference + automatic fields
# ---------------------------------------------------------------
def is_title_block(el):
    return isinstance(el, BlockReferenz) and str(el.block_name).startswith(PREFIX)


def make_block(name, elements, width, height, **style):
    x, y = block_origin(width, height)
    return BlockReferenz(x, y, PREFIX + name, elements, **style)


def daten_werte(daten, projekt, sheet, lang="en", today=None):
    """Tag values from the project data (title block fields of every sheet).
    Title: customer, then project name, then sheet name."""
    if daten is None:                  # no project: leave all fields alone
        return {}
    today = today or datetime.date.today()
    kurz = datum_text(today, lang)
    d = dict(daten)
    if d.get("gezeichnet") or d.get("datum"):
        d["gezeichnet_datum"] = (d.get("gezeichnet_datum") or d.get("datum")
                                 or kurz)
    if d.get("geprueft") or d.get("geprueft_datum"):
        d["geprueft_datum"] = d.get("geprueft_datum") or d.get("datum") or kurz
    out = {}
    for key, tags in DATA_TAGS.items():
        v = str(d.get(key, "") or "")
        for t in tags:                 # empty = clears the field again
            out[t] = v
    rev = d.get("rev")
    rev = rev if isinstance(rev, list) else []
    for r in range(1, REV_ROWS + 1):
        zeile = rev[r - 1] if r - 1 < len(rev) and isinstance(rev[r - 1], dict) else {}
        for key, tags in rev_tags(r).items():
            v = str(zeile.get(key, "") or "")
            for t in tags:
                out[t] = v
    kunde = str(d.get("kunde", "") or "")
    proj = str(d.get("anlage", "") or projekt or "")
    teile = [kunde, proj, sheet or ""]
    for namen, v in zip(TITLE_PARTS, teile):
        for t in namen:
            out[t] = v
    kombi = TITLE_SEPARATOR.join(t for t in teile if t)
    for t in TITLE_TAGS:
        out[t] = kombi
    return out


def info_values(nr, total, sheet, project, lang="en", paper_format="", today=None,
                daten=None, einbauort=None):
    """Values for the reserved tags from plain numbers / names."""
    today = today or datetime.date.today()
    date = datum_text(today, lang)
    short = (paper_format or "").split(" ")[0]
    out = daten_werte(daten, project, sheet, lang, today)
    out.update({"PAGE": str(nr), "PAGES": str(total), "SHEET": sheet,
                "PROJECT": project, "DATE": date,
                "SEITE": str(nr), "SEITEN": str(total),
                "PAGINA": str(nr), "PAGINAS": str(total), "HOJA": sheet,
                "PROYECTO": project, "FECHA": date})
    for t in FORMAT_TAGS:
        out[t] = short
    if einbauort is not None:           # None = no project: leave fields alone
        for t in PLACE_TAGS:
            out[t] = str(einbauort)
    return out


KEIN_PROJEKT = object()       # logo argument: no project -> logo fields stay as they are


def make_logo(project):
    """Company logo of the project for refresh_fields (dict or None), KEIN_PROJEKT without project."""
    if project is None:
        return KEIN_PROJEKT
    b = (project.daten or {}).get("logo")
    return b if isinstance(b, dict) and b.get("daten") else None


def logo_felder(block):
    """All logo fields of a title block (current content and every variant)."""
    out = []
    for liste in [block.elemente] + [els for _n, els in block.varianten]:
        out += [c for c in liste if isinstance(c, LogoFeld)]
    return out


def standalone_defaults(lang="en", today=None):
    """Start values of a sheet that is opened WITHOUT a project: they are only entered while the
    field is still empty, so that everything can be changed by hand."""
    date = datum_text(today or datetime.date.today(), lang)
    out = {"PAGE": "1", "PAGES": "1", "SEITE": "1", "SEITEN": "1", "PAGINA": "1", "PAGINAS": "1",
           "DATE": date, "FECHA": date}
    return out


def standalone_auto_tags():
    """Tags that stay automatic on a sheet without a project (format, scale)."""
    return set(FORMAT_TAGS) | {"SCALE", "ESCALA"}


def make_info(project, sheet_index, lang="en", paper_format="", today=None):
    """Values for the reserved tags (SCALE is determined per layout).
    Without a project only the paper format is automatic - everything else can be typed in."""
    if project is None:
        short = (paper_format or "").split(" ")[0]
        return {t: short for t in FORMAT_TAGS}
    daten = None
    ort = None
    if project is not None:
        nr = sheet_index + 1
        total = len(project.blaetter)
        sheet = project.blaetter[sheet_index].name if 0 <= sheet_index < total else ""
        proj = project.name
        daten = project.daten
        ort = (getattr(project.blaetter[sheet_index], "einbauort", "")
               if 0 <= sheet_index < total else "")
    else:
        nr, total, sheet, proj = 1, 1, "", ""
    return info_values(nr, total, sheet, proj, lang, paper_format, today, daten, ort)


def refresh_fields(layout_elements, info, fallback_scale="", logo=KEIN_PROJEKT, vorbelegen=None):
    """Writes the automatic values into all title blocks of a layout.
    logo: dict / None = logo of the project for all logo fields of the title blocks (KEIN_PROJEKT:
    leave them alone). vorbelegen: {TAG: value} entered only where the field is still empty.
    Returns the number of changed values."""
    vps = [e for e in layout_elements if isinstance(e, Viewport)]
    scale = massstab_text(vps[0].zoom) if vps else fallback_scale
    values = dict(info)
    values["SCALE"] = scale
    values["ESCALA"] = scale
    norm = {}
    for k, v in values.items():
        norm[norm_tag(k)] = (k, v)
    vor = {norm_tag(k): v for k, v in (vorbelegen or {}).items()}
    changed = 0
    for el in layout_elements:
        if not is_title_block(el):
            continue
        if logo is not KEIN_PROJEKT:
            for liste in [el.elemente] + [els for _n, els in el.varianten]:
                for c in liste:
                    neu = dict(logo) if logo else None
                    if isinstance(c, LogoFeld) and c.bild != neu:
                        c.bild = neu
                        el._cache = None
                        changed += 1
        for ad in el.attribut_definitionen():
            v0 = vor.get(norm_tag(ad.tag))
            if v0 is not None and not str(el.attribute.get(ad.tag, "") or "").strip():
                el.attribute[ad.tag] = v0
                changed += 1
            hit = norm.get(norm_tag(ad.tag))
            if hit is None:
                pr = parse_rev_tag(ad.tag)         # free spelling of a revision field
                if pr is not None:
                    kanon = "REV%d_%s" % (pr[0], dict(REV_FIELDS)[pr[1]][0])
                    if kanon in values:
                        hit = (kanon, values[kanon])
            if hit is None:
                continue
            key, val = hit
            new = str(val)
            if el.attribute.get(ad.tag) != new:
                el.attribute[ad.tag] = new
                changed += 1
    return changed
