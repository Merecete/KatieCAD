# -*- coding: utf-8 -*-
"""
katiecad/model/project.py - Project management (NO Tkinter).

A project is a folder containing
    <project name>.kproj       project file (JSON: name, sheet list)
    Blatt_001.kdraw ...        one drawing file per sheet
    Bloecke/                   block files (*.kdraw of type "block") of the project

Each sheet is an ordinary KatieCAD drawing (model + layouts).
The displayed sheet number results from the order in the list (001, 002, ...). The sheet files
are named after it: "<number>_<sheet name>.kdraw" (e.g. "004_Gestellansicht Gesamt, außen.kdraw");
dateien_angleichen() renames them whenever the name or the order changes (references to them
in other sheets are updated).

File formats (since 1.2.5):
    .kdraw   drawing AND block file; the JSON starts with "dateityp": "zeichnung" | "block"
    .kproj   project file
Older names are still read: .cadjson (drawing), .katieblock (block), .katieprj (project). They are
converted to the new names when saved (single drawing: neue_endung(); project: speichern() and
dateien_angleichen()).
"""

import json
import os
import re

PROJEKT_ENDUNG = ".kproj"
BLATT_ENDUNG = ".kdraw"
BLOCK_ENDUNG = ".kdraw"
PROJEKT_ALT = (".katieprj",)                # old names, still readable
BLATT_ALT = (".cadjson",)
BLOCK_ALT = (".katieblock",)
PROJEKT_ENDUNGEN = (PROJEKT_ENDUNG,) + PROJEKT_ALT
BLATT_ENDUNGEN = (BLATT_ENDUNG,) + BLATT_ALT
BLOCK_ENDUNGEN = (BLOCK_ENDUNG,) + BLOCK_ALT
_UMSTELLUNG = {".cadjson": ".kdraw", ".katieblock": ".kdraw", ".katieprj": ".kproj"}
DATEITYP_ZEICHNUNG = "zeichnung"
DATEITYP_BLOCK = "block"
DATEITYP_PROJEKT = "projekt"
BLOCK_ORDNER = "Bloecke"
FORMAT_KENNUNG = "katiecad-projekt"
FORMAT_VERSION = 1

_UNGUELTIG = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVIERT = {"CON", "PRN", "AUX", "NUL",
               *{f"COM{i}" for i in range(1, 10)},
               *{f"LPT{i}" for i in range(1, 10)}}


def hat_endung(name, endungen):
    return str(name).lower().endswith(tuple(endungen))


def ist_altformat(pfad):
    """True for a file name with an old extension (.cadjson, .katieblock, .katieprj)."""
    return os.path.splitext(str(pfad))[1].lower() in _UMSTELLUNG


def neue_endung(pfad):
    """Path with the new extension (.cadjson / .katieblock -> .kdraw, .katieprj -> .kproj);
    everything else unchanged."""
    b, e = os.path.splitext(str(pfad))
    n = _UMSTELLUNG.get(e.lower())
    return b + n if n else str(pfad)


def vorhandene_datei(pfad):
    """`pfad` if it exists; if not and it has an old extension: the same file under the new
    extension (renamed when it was saved), otherwise `pfad` again."""
    if os.path.exists(pfad) or not ist_altformat(pfad):
        return pfad
    neu = neue_endung(pfad)
    return neu if os.path.exists(neu) else pfad


def datei_typ(pfad):
    """Kind of a KatieCAD file without reading all of it: 'zeichnung' | 'block' | 'projekt' |
    None (unknown). The old extensions say it themselves; a .kdraw has "dateityp" as its first
    key (so a look at the first bytes is enough, drawings can be large)."""
    e = os.path.splitext(str(pfad))[1].lower()
    if e == ".cadjson":
        return DATEITYP_ZEICHNUNG
    if e == ".katieblock":
        return DATEITYP_BLOCK
    if e in (".katieprj", ".kproj"):
        return DATEITYP_PROJEKT
    try:
        with open(pfad, "rb") as f:
            kopf = f.read(2048).decode("utf-8", "ignore")
    except OSError:
        return None
    m = re.search(r'"dateityp"\s*:\s*"(\w+)"', kopf)
    if m:
        return m.group(1)
    if e == ".kdraw":
        return DATEITYP_ZEICHNUNG                   # a .kdraw without a mark = drawing
    return None


class ProjektFehler(Exception):
    """Error with a user-readable message."""


def name_pruefen(name):
    """Returns None if the name is usable as a folder/file name,
    otherwise an error code: 'leer' | 'zeichen' | 'ende' | 'reserviert'."""
    n = (name or "").strip()
    if not n:
        return "leer"
    if _UNGUELTIG.search(n):
        return "zeichen"
    if n.endswith(".") or n.endswith(" "):
        return "ende"
    if n.split(".")[0].upper() in _RESERVIERT:
        return "reserviert"
    return None


def blattdatei_sicher(datei):
    """A sheet file name must be a plain file name in the project folder (no folders, no drive,
    no '..'), otherwise a manipulated project file could make KatieCAD read, overwrite or
    delete files elsewhere."""
    return (isinstance(datei, str) and datei not in (".", "..")
            and not _UNGUELTIG.search(datei) and datei.lower().endswith(BLATT_ENDUNGEN)
            and len(datei) <= 200)


def datei_name_fuer(index, name):
    """File name of a sheet: '<number>_<name>.kdraw' ('004_Gestellansicht Gesamt, außen.kdraw').
    Characters that are not allowed in file names become '_'."""
    n = _UNGUELTIG.sub("_", str(name or "")).strip().rstrip(". ")
    n = re.sub(r"\s+", " ", n)[:120].rstrip(". ") or "Blatt"
    return f"{index + 1:03d}_{n}{BLATT_ENDUNG}"


def _json_schreiben(pfad, daten):
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(daten, f, indent=2, ensure_ascii=False)
    os.replace(tmp, pfad)


class Blatt:
    def __init__(self, name, datei, bericht=None, einbauort="", art="",
                 beschreibung=""):
        self.name = name
        # Kind of sheet for the table of contents ("" = circuit diagram) and
        # a free description of the sheet.
        self.art = str(art or "").strip()
        self.beschreibung = str(beschreibung or "").strip()
        # Installation location (e.g. "Verteiler UV1"): applies to every object
        # on this sheet; derived when needed (title block, lists), not copied.
        self.einbauort = str(einbauort or "").strip()
        self.datei = datei          # File name relative to the project folder
        # None = drawing sheet; otherwise type of a generated report sheet
        # ("deckblatt", "inhalt", "geraete", "klemmen", "kabel")
        self.bericht = bericht

    def to_dict(self):
        d = {"name": self.name, "datei": self.datei}
        if self.bericht:
            d["bericht"] = self.bericht
        if self.einbauort:
            d["einbauort"] = self.einbauort
        if self.art:
            d["art"] = self.art
        if self.beschreibung:
            d["beschreibung"] = self.beschreibung
        return d


class Projekt:
    def __init__(self, name, ordner, blaetter=None, aktiv=0, naechste_id=1,
                 daten=None, doku=None):
        self.name = name
        self.ordner = ordner
        self.blaetter = list(blaetter) if blaetter else []
        self.aktiv = aktiv
        self.naechste_id = naechste_id
        # Project data for cover sheet / title block (customer, order, ...)
        self.daten = dict(daten) if isinstance(daten, dict) else {}
        # Documentation settings (selected reports, template, ...)
        self.doku = dict(doku) if isinstance(doku, dict) else {}
        self.alt_projektdatei = None     # file name of a project in the old format (.katieprj)
        # Sheet window (second KatieCAD window on the project, see common/fenster.py): it edits
        # sheet contents only and never writes the project file - the main window owns it.
        self.nur_seiten = False

    # ---- Paths --------------------------------------------------
    @property
    def projektdatei(self):
        return os.path.join(self.ordner, self.name + PROJEKT_ENDUNG)

    @property
    def datei_auf_platte(self):
        """The project file as it exists now (the old .katieprj until the first save)."""
        return self.alt_projektdatei or self.projektdatei

    @property
    def bloecke_ordner(self):
        return os.path.join(self.ordner, BLOCK_ORDNER)

    def blatt_pfad(self, blatt_oder_index):
        b = (self.blaetter[blatt_oder_index]
             if isinstance(blatt_oder_index, int) else blatt_oder_index)
        if not blattdatei_sicher(b.datei):
            raise ProjektFehler("unsichere_datei")
        return os.path.join(self.ordner, b.datei)

    @staticmethod
    def nummer(index):
        return f"{index + 1:03d}"

    # ---- Create / load / save ----------------------------------
    @classmethod
    def erstellen(cls, name, basis_ordner):
        """Creates <basis_ordner>/<name>/ and writes the project file
        (with an empty sheet list). The caller creates the first sheet."""
        name = (name or "").strip()
        fehler = name_pruefen(name)
        if fehler:
            raise ProjektFehler(fehler)
        if not basis_ordner or not os.path.isdir(basis_ordner):
            raise ProjektFehler("basis_fehlt")
        ordner = os.path.join(basis_ordner, name)
        if os.path.exists(ordner) and (not os.path.isdir(ordner)
                                       or os.listdir(ordner)):
            raise ProjektFehler("ordner_existiert")
        try:
            os.makedirs(ordner, exist_ok=True)
        except OSError as e:
            raise ProjektFehler(str(e))
        p = cls(name, ordner)
        p.speichern()
        return p

    @classmethod
    def laden(cls, pfad):
        try:
            with open(pfad, "r", encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError) as e:
            raise ProjektFehler(str(e))
        if not isinstance(d, dict) or d.get("format") != FORMAT_KENNUNG:
            raise ProjektFehler("kein_projekt")
        ordner = os.path.dirname(os.path.abspath(pfad))
        name = d.get("name") or os.path.splitext(os.path.basename(pfad))[0]
        blaetter = []
        for bd in d.get("blaetter", []):
            if isinstance(bd, dict) and bd.get("datei"):
                if not blattdatei_sicher(bd["datei"]):
                    raise ProjektFehler("unsichere_datei")
                blaetter.append(Blatt(bd.get("name") or bd["datei"],
                                      bd["datei"], bd.get("bericht") or None,
                                      bd.get("einbauort") or "",
                                      bd.get("art") or "",
                                      bd.get("beschreibung") or ""))
        p = cls(name, ordner, blaetter,
                aktiv=int(d.get("aktiv", 0) or 0),
                naechste_id=int(d.get("naechste_id", len(blaetter) + 1)),
                daten=d.get("daten"), doku=d.get("doku"))
        # The project file may be named differently than in the JSON (copied):
        # the file name takes precedence so that speichern() writes to the same place.
        p.name = os.path.splitext(os.path.basename(pfad))[0]
        if ist_altformat(pfad):                 # converted to .kproj when saved
            p.alt_projektdatei = os.path.abspath(pfad)
        if not (0 <= p.aktiv < len(p.blaetter)):
            p.aktiv = 0
        return p

    def speichern(self):
        if self.nur_seiten:
            return
        os.makedirs(self.ordner, exist_ok=True)
        _json_schreiben(self.projektdatei, {
            "dateityp": DATEITYP_PROJEKT,
            "format": FORMAT_KENNUNG,
            "version": FORMAT_VERSION,
            "name": self.name,
            "aktiv": self.aktiv,
            "naechste_id": self.naechste_id,
            "blaetter": [b.to_dict() for b in self.blaetter],
            "daten": self.daten,
            "doku": self.doku,
        })
        alt = self.alt_projektdatei
        if alt:                                  # old .katieprj: kept as <name>.kproj.bak
            self.alt_projektdatei = None
            try:
                if os.path.isfile(alt) and os.path.normcase(alt) != os.path.normcase(
                        os.path.abspath(self.projektdatei)):
                    os.replace(alt, self.projektdatei + ".bak")
            except OSError:
                pass

    def altformat(self):
        """True if the project still has files in the old format (project file or sheets)."""
        return bool(self.alt_projektdatei) or any(ist_altformat(b.datei) for b in self.blaetter)

    def umbenennen(self, neuer_name):
        """Renames the project: project file and - if the folder was previously
        named exactly like the project - the project folder too.
        -> True if the folder was renamed as well. Raises ProjektFehler
        ('leer'|'zeichen'|'ende'|'reserviert'|'existiert')."""
        neu = (neuer_name or "").strip()
        fehler = name_pruefen(neu)
        if fehler:
            raise ProjektFehler(fehler)
        alt = self.name
        if neu == alt:
            return False
        alte_datei = self.projektdatei
        ordner_neu = None
        if os.path.basename(os.path.normpath(self.ordner)) == alt:
            ordner_neu = os.path.join(os.path.dirname(os.path.normpath(self.ordner)), neu)
            if os.path.exists(ordner_neu) and neu.lower() != alt.lower():
                raise ProjektFehler("existiert")
        neue_datei = os.path.join(self.ordner, neu + PROJEKT_ENDUNG)
        if os.path.exists(neue_datei) and neu.lower() != alt.lower():
            raise ProjektFehler("existiert")
        try:
            if os.path.exists(alte_datei):
                os.replace(alte_datei, neue_datei)
            self.name = neu
            self.speichern()
            if ordner_neu:
                os.rename(self.ordner, ordner_neu)
                self.ordner = ordner_neu
                return True
        except OSError as e:
            if ordner_neu is None or self.ordner != ordner_neu:
                # Folder stayed unchanged; the project is renamed anyway
                return False
            raise ProjektFehler(str(e))
        return False

    # ---- Sheets ------------------------------------------------
    def neuer_blattname(self):
        i = len(self.blaetter) + 1
        namen = {b.name for b in self.blaetter}
        while f"Blatt {i}" in namen:
            i += 1
        return f"Blatt {i}"

    def blatt_hinzufuegen(self, name=None, nach_index=None):
        """Registers a new sheet (the caller writes the file)."""
        name = (name or "").strip() or self.neuer_blattname()
        while True:
            datei = f"Blatt_{self.naechste_id:03d}{BLATT_ENDUNG}"
            self.naechste_id += 1
            if not os.path.exists(os.path.join(self.ordner, datei)):
                break
        b = Blatt(name, datei)
        if nach_index is None or nach_index >= len(self.blaetter) - 1:
            self.blaetter.append(b)
        else:
            self.blaetter.insert(nach_index + 1, b)
        return b

    # ---- Report sheets (generated lists, cover sheet, ...) -----
    def zeichnungsblaetter(self):
        """Indices of the sheets that are NOT generated report sheets."""
        return [i for i, b in enumerate(self.blaetter) if not b.bericht]

    def berichte_entfernen(self):
        """Removes all report sheets including their files. -> count."""
        weg = [b for b in self.blaetter if b.bericht]
        for b in weg:
            self.blaetter.remove(b)
            for z in (self.blatt_pfad(b), self.blatt_pfad(b) + ".bak"):
                try:
                    os.remove(z)
                except OSError:
                    pass
        if self.aktiv >= len(self.blaetter):
            self.aktiv = max(0, len(self.blaetter) - 1)
        return len(weg)

    def bericht_einfuegen(self, name, typ, position=None):
        """Registers a report sheet at `position` (None = at the end).
        The caller writes the file."""
        b = self.blatt_hinzufuegen(name)
        self.blaetter.remove(b)
        b.bericht = typ
        if position is None or position >= len(self.blaetter):
            self.blaetter.append(b)
        else:
            self.blaetter.insert(max(0, position), b)
        return b

    def kopie_name(self, name):
        """Free name for a copy: 'X (Kopie)', 'X (Kopie 2)', ..."""
        namen = {b.name for b in self.blaetter}
        kandidat = f"{name} (Kopie)"
        i = 2
        while kandidat in namen:
            kandidat = f"{name} (Kopie {i})"
            i += 1
        return kandidat

    def blatt_duplizieren(self, index, name=None):
        """Copies sheet `index` completely (the file is copied; the caller
        must have saved the sheet before). The copy is inserted directly
        after the original. Returns the new Blatt."""
        import shutil
        if not (0 <= index < len(self.blaetter)):
            raise ProjektFehler("invalid sheet")
        quelle = self.blatt_pfad(index)
        if not os.path.isfile(quelle):
            raise ProjektFehler(f"sheet file missing: {quelle}")
        name = (name or "").strip() or self.kopie_name(self.blaetter[index].name)
        b = self.blatt_hinzufuegen(name, nach_index=index)
        b.einbauort = self.blaetter[index].einbauort
        b.art = self.blaetter[index].art
        b.beschreibung = self.blaetter[index].beschreibung
        try:
            shutil.copy2(quelle, self.blatt_pfad(b))
        except OSError:
            self.blaetter.remove(b)
            raise
        return b

    # ---- File names follow number and name --------------------
    def dateien_angleichen(self, gesperrt=None):
        """Renames the sheet files (and their .bak) to '<number>_<name>.kdraw' according to the current
        order and names, and updates references (XREF) to them in the sheets of the project.
        gesperrt(path) -> True for a sheet that another window has open: it is left alone.
        -> list of (old path, new path). Raises ProjektFehler if a file cannot be renamed (everything
        already renamed is undone)."""
        if self.nur_seiten:
            return []
        try:
            vorhanden = {f.lower() for f in os.listdir(self.ordner)}
        except OSError:
            vorhanden = set()
        eigene = {b.datei.lower() for b in self.blaetter}
        belegt = vorhanden - eigene
        for b in self.blaetter:                       # bak files of foreign names do not matter
            belegt.discard(b.datei.lower() + ".bak")
        plan = []
        for i, b in enumerate(self.blaetter):
            ziel = datei_name_fuer(i, b.name)
            if ziel == b.datei:
                belegt.add(ziel.lower())
                continue
            if gesperrt and gesperrt(self.blatt_pfad(b)):
                belegt.add(b.datei.lower())
                continue
            k, basis = 2, os.path.splitext(ziel)[0]
            while ziel.lower() in belegt:
                ziel = f"{basis} ({k}){BLATT_ENDUNG}"
                k += 1
            belegt.add(ziel.lower())
            plan.append((b, b.datei, ziel))
        if not plan:
            return []
        schritt1, schritt2 = [], []
        try:
            for n, (b, alt, neu) in enumerate(plan):
                for endung in ("", ".bak"):
                    quelle = os.path.join(self.ordner, alt + endung)
                    if os.path.exists(quelle):
                        tmp = os.path.join(self.ordner, f"{alt}{endung}.~umbenennen{n}")
                        os.replace(quelle, tmp)
                        schritt1.append((quelle, tmp))
            for n, (b, alt, neu) in enumerate(plan):
                for endung in ("", ".bak"):
                    tmp = os.path.join(self.ordner, f"{alt}{endung}.~umbenennen{n}")
                    if os.path.exists(tmp):
                        ziel = os.path.join(self.ordner, neu + endung)
                        os.replace(tmp, ziel)
                        schritt2.append((tmp, ziel))
        except OSError as e:
            for tmp, ziel in reversed(schritt2):
                try:
                    os.replace(ziel, tmp)
                except OSError:
                    pass
            for quelle, tmp in reversed(schritt1):
                try:
                    os.replace(tmp, quelle)
                except OSError:
                    pass
            raise ProjektFehler(str(e))
        paare = []
        for b, alt, neu in plan:
            paare.append((os.path.join(self.ordner, alt), os.path.join(self.ordner, neu)))
            b.datei = neu
        self._xrefs_umschreiben(paare)
        return paare

    def _xrefs_umschreiben(self, paare):
        """References (XREF) in the sheet files that point to a renamed sheet get the new path."""
        karte = {os.path.normcase(os.path.abspath(a)): n for a, n in paare}

        def neu_fuer(pfad):
            if not pfad:
                return None
            absol = pfad if os.path.isabs(pfad) else os.path.join(self.ordner, pfad)
            return karte.get(os.path.normcase(os.path.abspath(absol)))

        def laufen(x):
            geaendert = False
            if isinstance(x, dict):
                if x.get("typ") == "xref":
                    n = neu_fuer(x.get("pfad")) or neu_fuer(x.get("pfad_abs"))
                    if n:
                        x["pfad"] = n if os.path.isabs(str(x.get("pfad") or "")) else os.path.basename(n)
                        x["pfad_abs"] = n
                        geaendert = True
                for v in x.values():
                    geaendert |= laufen(v)
            elif isinstance(x, list):
                for v in x:
                    geaendert |= laufen(v)
            return geaendert

        for b in self.blaetter:
            pfad = os.path.join(self.ordner, b.datei)
            try:
                with open(pfad, "r", encoding="utf-8") as f:
                    text = f.read()
                if '"xref"' not in text:
                    continue
                daten = json.loads(text)
                if laufen(daten):
                    _json_schreiben(pfad, daten)
            except (OSError, ValueError):
                continue

    def blatt_entfernen(self, index, datei_loeschen=True):
        b = self.blaetter.pop(index)
        if datei_loeschen:
            for z in (self.blatt_pfad(b), self.blatt_pfad(b) + ".bak"):
                try:
                    os.remove(z)
                except OSError:
                    pass
        if self.aktiv >= len(self.blaetter):
            self.aktiv = max(0, len(self.blaetter) - 1)
        return b

    def blatt_verschieben(self, index, delta):
        """Returns the new index (or the old one if not possible)."""
        neu = index + delta
        if not (0 <= index < len(self.blaetter)) or \
                not (0 <= neu < len(self.blaetter)):
            return index
        self.blaetter[index], self.blaetter[neu] = \
            self.blaetter[neu], self.blaetter[index]
        return neu

    # ---- Deletion ----------------------------------------------
    def loeschen(self):
        """Deletes the project file, sheet files and block files of the project.
        Foreign files in the folder are left untouched. The folder is only
        removed if it is empty afterwards.
        Returns: (folder_removed: bool, remaining: list[str])"""
        ziele = [self.projektdatei, self.projektdatei + ".tmp", self.projektdatei + ".bak"]
        if self.alt_projektdatei:
            ziele.append(self.alt_projektdatei)
        n0 = len(ziele)
        ziele += [self.blatt_pfad(b) for b in self.blaetter]
        ziele += [z + ".bak" for z in ziele[n0:]]         # backup files of the sheets
        for z in ziele:
            try:
                os.remove(z)
            except OSError:
                pass
        bo = self.bloecke_ordner
        if os.path.isdir(bo):
            for fn in os.listdir(bo):
                if fn.lower().endswith(BLOCK_ENDUNGEN):
                    try:
                        os.remove(os.path.join(bo, fn))
                    except OSError:
                        pass
            try:
                os.rmdir(bo)
            except OSError:
                pass
        try:
            os.rmdir(self.ordner)
            return True, []
        except OSError:
            try:
                return False, sorted(os.listdir(self.ordner))
            except OSError:
                return False, []
