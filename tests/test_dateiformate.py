# -*- coding: utf-8 -*-
"""File formats since 1.2.5: .kdraw (drawing and block, "dateityp"), .kproj (project); the old names
.cadjson / .katieblock / .katieprj are still read and converted when saved; XREF stays valid."""
import json
import os
import sys
import tempfile
from unittest.mock import MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.ui.app as A
import katiecad.model.core as C
import katiecad.model.project as P
import katiecad.model.blocks as B
from katiecad.common import i18n

ok = 0


def check(b, msg):
    global ok
    if not b:
        print("FEHLER:", msg)
        sys.exit(1)
    ok += 1


def schreibe(pfad, daten):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(daten, f)


tmp = tempfile.mkdtemp()

# ---- extensions ------------------------------------------------------------------------
check((P.PROJEKT_ENDUNG, P.BLATT_ENDUNG, P.BLOCK_ENDUNG) == (".kproj", ".kdraw", ".kdraw"), "neue Endungen")
check(P.neue_endung("a/x.cadjson") == "a/x.kdraw" and P.neue_endung("x.KATIEBLOCK") == "x.kdraw"
      and P.neue_endung("x.katieprj") == "x.kproj" and P.neue_endung("x.kdraw") == "x.kdraw"
      and P.neue_endung("x.dxf") == "x.dxf", "neue_endung")
check(P.ist_altformat("x.cadjson") and not P.ist_altformat("x.kdraw"), "ist_altformat")
check(P.blattdatei_sicher("a.cadjson") and P.blattdatei_sicher("a.kdraw") and not P.blattdatei_sicher("a.txt"),
      "Blattdateien: alt und neu erlaubt")
check(P.datei_typ("x.cadjson") == "zeichnung" and P.datei_typ("x.katieblock") == "block"
      and P.datei_typ("x.katieprj") == "projekt", "Typ der alten Endungen")
schreibe(os.path.join(tmp, "z.kdraw"), {"dateityp": "zeichnung", "elemente": []})
schreibe(os.path.join(tmp, "b.kdraw"), {"dateityp": "block", "format": "katiecad-block", "block": {}})
schreibe(os.path.join(tmp, "o.kdraw"), {"elemente": []})
check(P.datei_typ(os.path.join(tmp, "z.kdraw")) == "zeichnung" and P.datei_typ(os.path.join(tmp, "b.kdraw")) == "block"
      and P.datei_typ(os.path.join(tmp, "o.kdraw")) == "zeichnung", "Typ aus dem Dateikopf")
check(P.vorhandene_datei(os.path.join(tmp, "z.cadjson")) == os.path.join(tmp, "z.kdraw"), "alter Name findet umbenannte Datei")
check(P.vorhandene_datei(os.path.join(tmp, "nix.cadjson")) == os.path.join(tmp, "nix.cadjson"), "fehlt: unveraendert")

# ---- blocks ----------------------------------------------------------------------------
d = C.BlockDefinition("Schuetz", (0, 0), [C.Linie(0, 0, 10, 0)])
fac = lambda dd: C.Linie(dd["x1"], dd["y1"], dd["x2"], dd["y2"]) if dd.get("typ") == "linie" else None
bd = os.path.join(tmp, "bloecke")
neu = B.block_speichern(os.path.join(bd, B.vorschlag_dateiname("Schuetz")), d)
check(neu.endswith("Schuetz.kdraw"), "Blockdatei heisst .kdraw")
check(open(neu, encoding="utf-8").read(60).replace(" ", "").replace("\n", "").startswith('{"dateityp":"block"'), "dateityp steht zuerst")
check(P.datei_typ(neu) == "block" and B.block_laden(neu, fac).name == "Schuetz", "Block lesen")
# old block: reading works; saving writes .kdraw and keeps the old one as .kdraw.bak
alt = os.path.join(bd, "Alt.katieblock")
schreibe(alt, {"format": "katiecad-block", "version": 1, "block": d.to_dict()})
check(B.block_laden(alt, fac) is not None, ".katieblock wird gelesen")
neu2 = B.block_speichern(alt, d)
check(neu2.endswith("Alt.kdraw") and os.path.isfile(neu2) and not os.path.exists(alt)
      and os.path.isfile(neu2 + ".bak"), "alter Block -> .kdraw, Original als .bak")
# a drawing is not a block; listing separates them
schreibe(os.path.join(bd, "Zeichnung.kdraw"), {"dateityp": "zeichnung", "elemente": []})
schreibe(os.path.join(bd, "Nur_alt.katieblock"), {"format": "katiecad-block", "version": 1, "block": d.to_dict()})
schreibe(os.path.join(bd, "Beides.katieblock"), {"format": "katiecad-block", "version": 1, "block": d.to_dict()})
B.block_speichern(os.path.join(bd, "Beides.kdraw"), d) if False else None
schreibe(os.path.join(bd, "Beides.kdraw"), {"dateityp": "block", "format": "katiecad-block", "version": 1, "block": d.to_dict()})
namen = [n for n, _ in B.blockdateien(bd)]
check(namen == ["Alt.kdraw", "Beides.kdraw", "Nur_alt.katieblock", "Schuetz.kdraw"], f"Liste: nur Blocks, neu vor alt {namen}")
try:
    B.block_laden(os.path.join(bd, "Zeichnung.kdraw"), fac)
    check(False, "Zeichnung ist kein Block")
except B.BlockDateiFehler:
    check(True, "")

# ---- project in the old format ---------------------------------------------------------
pd = os.path.join(tmp, "Anlage")
leer = {"elemente": [], "layers": []}
schreibe(os.path.join(pd, "Blatt_001.cadjson"), leer)
schreibe(os.path.join(pd, "Blatt_002.cadjson"), {"elemente": [{"typ": "xref", "pfad": "Blatt_001.cadjson", "pfad_abs": ""}]})
open(os.path.join(pd, "Blatt_002.cadjson.bak"), "w").write("{}")
schreibe(os.path.join(pd, "Anlage.katieprj"), {
    "format": "katiecad-projekt", "version": 1, "name": "Anlage", "aktiv": 0, "naechste_id": 3,
    "blaetter": [{"name": "Erstes", "datei": "Blatt_001.cadjson"}, {"name": "Zweites", "datei": "Blatt_002.cadjson"}]})
p = P.Projekt.laden(os.path.join(pd, "Anlage.katieprj"))
check(p.altformat() and p.alt_projektdatei and len(p.blaetter) == 2, "altes Projekt wird gelesen")
check(p.datei_auf_platte.endswith("Anlage.katieprj") and p.projektdatei.endswith("Anlage.kproj"), "Pfade")
check(os.path.isfile(p.blatt_pfad(0)), "Blattdatei alt vorhanden")
p.speichern()
check(os.path.isfile(os.path.join(pd, "Anlage.kproj")) and not os.path.exists(os.path.join(pd, "Anlage.katieprj"))
      and os.path.isfile(os.path.join(pd, "Anlage.kproj.bak")), "Speichern: .kproj, altes als .kproj.bak")
check(json.load(open(os.path.join(pd, "Anlage.kproj")))["dateityp"] == "projekt", "Projekt-Dateityp")
paare = p.dateien_angleichen()
check(len(paare) == 2 and [b.datei for b in p.blaetter] == ["001_Erstes.kdraw", "002_Zweites.kdraw"], "Blaetter -> .kdraw")
check(all(os.path.isfile(os.path.join(pd, f)) for f in ("001_Erstes.kdraw", "002_Zweites.kdraw", "002_Zweites.kdraw.bak")),
      ".bak wird mitumbenannt (.kdraw.bak)")
check(not os.path.exists(os.path.join(pd, "Blatt_001.cadjson")), "alte Blattdatei weg")
check(json.load(open(os.path.join(pd, "002_Zweites.kdraw")))["elemente"][0]["pfad"] == "001_Erstes.kdraw",
      "XREF auf umbenanntes Blatt aktualisiert")
check(not p.altformat(), "danach kein Altformat mehr")
p.speichern()
p2 = P.Projekt.laden(os.path.join(pd, "Anlage.kproj"))
check(len(p2.blaetter) == 2 and not p2.altformat(), "neues Projekt wieder lesbar")
p2.loeschen()
check(not os.path.exists(pd) or not [f for f in os.listdir(pd) if f.endswith((".kdraw", ".kproj", ".bak"))], "Projekt loeschen")

# ---- XREF finds a renamed drawing ----------------------------------------------------
xd = os.path.join(tmp, "xr")
schreibe(os.path.join(xd, "plan.kdraw"), leer)
C.XREF_BASIS = lambda: xd
check(C.xref_pfad_aufloesen("plan.cadjson") == os.path.join(xd, "plan.kdraw"), "XREF alt -> neu (relativ)")
check(C.xref_pfad_aufloesen("", os.path.join(xd, "plan.cadjson")) == os.path.join(xd, "plan.kdraw"), "XREF alt -> neu (absolut)")
check(C.xref_pfad_aufloesen("plan.kdraw") == os.path.join(xd, "plan.kdraw"), "XREF neu")

# ---- single drawing in the application -----------------------------------------------
cfg = {}
A.lade_konfiguration = lambda: dict(cfg)
A.speichere_konfiguration = lambda d: (cfg.clear(), cfg.update(d))


def app():
    a = A.CadApp.__new__(A.CadApp)
    a.root = MagicMock(); a.status = MagicMock()
    a._dirty = False; a.projekt = None
    a._zeichnung_daten = lambda: {"dateityp": "zeichnung", "elemente": []}
    a._mark_clean = lambda: None
    return a


ed = os.path.join(tmp, "ein")
schreibe(os.path.join(ed, "plan.cadjson"), {"elemente": [], "layers": []})
a = app()
a._einzeldatei_schreiben(os.path.join(ed, "plan.cadjson"))
check(a._datei_pfad == os.path.join(ed, "plan.kdraw") and os.path.isfile(a._datei_pfad), "Einzelzeichnung -> .kdraw")
check(not os.path.exists(os.path.join(ed, "plan.cadjson")) and os.path.isfile(os.path.join(ed, "plan.kdraw.bak")),
      "alte Datei als .kdraw.bak gesichert")
check(json.load(open(a._datei_pfad))["dateityp"] == "zeichnung", "Zeichnung traegt Dateityp")
a._einzeldatei_schreiben(a._datei_pfad)
check(os.path.isfile(os.path.join(ed, "plan.kdraw.bak")), "weiteres Speichern: .kdraw.bak")
# a different file with the new name is not overwritten
schreibe(os.path.join(ed, "b.cadjson"), {"elemente": []})
schreibe(os.path.join(ed, "b.kdraw"), {"elemente": ["fremd"]})
a._einzeldatei_schreiben(os.path.join(ed, "b.cadjson"))
check(a._datei_pfad == os.path.join(ed, "b (2).kdraw") and json.load(open(os.path.join(ed, "b.kdraw")))["elemente"] == ["fremd"],
      "vorhandene .kdraw bleibt unberuehrt")
check(A.CadApp._zielpfad_neues_format(os.path.join(ed, "neu.kdraw")) == os.path.join(ed, "neu.kdraw"), "neuer Name bleibt")
# a block file is opened as a drawing (origin = insertion point) and saved as a block again
meldung = []
A.messagebox = MagicMock(); A.messagebox.showerror = lambda *x, **k: meldung.append(x)
blk = os.path.join(bd, "Schuetz.kdraw")
a3 = app()
a3.elemente = [C.Linie(0, 0, 10, 0), C.Linie(0, 0, 0, 10)]
a3._datei_pfad = blk
a3._block_def = {"pfad": os.path.normcase(os.path.abspath(blk)), "name": "Schuetz", "erste": "A", "weitere": []}
check(a3._block_gueltig() and A.CadApp._ist_blockdaten({"dateityp": "block"})
      and A.CadApp._ist_blockdaten({"format": "katiecad-block"}) and not A.CadApp._ist_blockdaten({"elemente": []}),
      "Blockdokument erkannt")
check(a3._einzeldatei_schreiben(blk), "Block speichern")
d3 = B.block_laden(blk, fac)
check(d3.name == "Schuetz" and len(d3.elemente) == 2 and P.datei_typ(blk) == "block", "bleibt Block mit geaenderten Elementen")
a3.elemente = []
check(a3._einzeldatei_schreiben(blk) is False and meldung, "leerer Block wird nicht gespeichert")
# variants: the first one is edited, the others are kept
a4 = app()
a4.elemente = [C.Linie(0, 0, 5, 0)]
vp = os.path.join(bd, "Var.kdraw")
a4._datei_pfad = vp
a4._block_def = {"pfad": os.path.normcase(os.path.abspath(vp)), "name": "Var", "erste": "A",
                 "weitere": [("B", [C.Linie(0, 0, 0, 5)])]}
check(a4._einzeldatei_schreiben(vp), "Block mit Varianten speichern")
dv = B.block_laden(vp, fac)
check([n for n, _ in dv.variante_liste()] == ["A", "B"], "Varianten bleiben erhalten")
# an ordinary drawing is not saved as a block
a5 = app()
a5._datei_pfad = os.path.join(ed, "gewoehnlich.kdraw")
a5._block_def = None
check(not a5._block_gueltig(), "Zeichnung ist kein Blockdokument")
a5._block_def = {"pfad": "anderer/pfad", "name": "x", "erste": "A", "weitere": []}
check(not a5._block_gueltig(), "anderer Pfad: kein Blockdokument")
for sp in ("de", "en", "es", "fr"):
    for k in ("msg.block.geoeffnet", "msg.block.geoeffnet_var", "msg.block.leer"):
        check(i18n.TEXTE[sp].get(k), f"i18n {sp} {k}")
print(f"test_dateiformate OK ({ok} Pruefungen)")
