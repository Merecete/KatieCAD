"""Sheet files are named '<number>_<name>.kdraw' and follow name / order (references are updated)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from katiecad.model import project as P

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1

check(P.datei_name_fuer(3, "Gestellansicht Gesamt, außen") == "004_Gestellansicht Gesamt, außen.kdraw", "Namensschema 004_Name")
check(P.datei_name_fuer(0, 'A/B:C*"?') == "001_A_B_C___.kdraw", "ungültige Zeichen werden ersetzt")
check(P.blattdatei_sicher(P.datei_name_fuer(0, "x" * 500)), "lange Namen bleiben gültig")
check(P.datei_name_fuer(0, "  ") == "001_Blatt.kdraw", "leerer Name -> Blatt")

d = tempfile.mkdtemp()
p = P.Projekt.erstellen("T", d)
d = p.ordner
for n in ("A", "B", "Gestellansicht Gesamt, außen"):
    b = p.blatt_hinzufuegen(n)
    json.dump({"elemente": []}, open(p.blatt_pfad(b), "w"))
json.dump({"elemente": [{"typ": "xref", "pfad": p.blaetter[2].datei, "pfad_abs": p.blatt_pfad(2), "name": "x"}]},
          open(p.blatt_pfad(0), "w"))
open(p.blatt_pfad(2) + ".bak", "w").write("{}")
check(len(p.dateien_angleichen()) == 3, "alle drei Dateien umbenannt")
check(sorted(f for f in os.listdir(d) if f.endswith(".kdraw")) ==
      ["001_A.kdraw", "002_B.kdraw", "003_Gestellansicht Gesamt, außen.kdraw"], "Dateinamen nach Nummer_Name")
check(os.path.exists(os.path.join(d, "003_Gestellansicht Gesamt, außen.kdraw.bak")), ".bak wird mitumbenannt")
check(json.load(open(p.blatt_pfad(0)))["elemente"][0]["pfad"] == "003_Gestellansicht Gesamt, außen.kdraw", "XREF auf umbenanntes Blatt aktualisiert")
check(p.dateien_angleichen() == [], "zweiter Lauf: nichts zu tun")
p.blatt_verschieben(2, -1)
check(len(p.dateien_angleichen()) == 2, "Verschieben benennt die beiden betroffenen Dateien um")
check(os.path.exists(os.path.join(d, "002_Gestellansicht Gesamt, außen.kdraw"))
      and os.path.exists(os.path.join(d, "003_B.kdraw")), "Reihenfolge getauscht, Nummern passen")
x = json.load(open(p.blatt_pfad(0)))["elemente"][0]
check(x["pfad"] == "002_Gestellansicht Gesamt, außen.kdraw" and os.path.exists(os.path.join(d, x["pfad"])), "XREF folgt dem Verschieben")
p.blaetter[0].name = "Neu: Name?"
p.dateien_angleichen()
check(p.blaetter[0].datei == "001_Neu_ Name_.kdraw" and os.path.exists(p.blatt_pfad(0)), "Umbenennen des Blatts benennt die Datei um")
p.blaetter[1].name = "gesperrt"
check(p.dateien_angleichen(gesperrt=lambda f: os.path.basename(f) == p.blaetter[1].datei) == [] and p.blaetter[1].datei.startswith("002_Gestell"),
      "von anderem Fenster geöffnetes Blatt wird nicht umbenannt")
open(os.path.join(d, "003_X.kdraw"), "w").write("{}")           # fremde Datei mit Zielnamen
p.blaetter[2].name = "X"
p.dateien_angleichen()
check(p.blaetter[2].datei == "003_X (2).kdraw" and open(os.path.join(d, "003_X.kdraw")).read() == "{}", "fremde Datei wird nie überschrieben")
print(f"test_dateinamen: {ok} Pruefungen OK")
