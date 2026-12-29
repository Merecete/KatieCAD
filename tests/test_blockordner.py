"""Block browser: folders added by the user can be taken off the list again (dialog and bar);
the fixed folders stay and nothing is deleted on the disk."""
import copy, os, shutil, sys, tempfile
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import katiecad.common.i18n as I
import katiecad.ui.app as A
from katiecad.ui import dialogs as D
from katiecad.model.blocks import symbol_ordner, standard_ordner

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

tmp = tempfile.mkdtemp()
eins, zwei = os.path.join(tmp, "Klemmen"), os.path.join(tmp, "3D Blöcke")
os.makedirs(os.path.join(eins, "Serie A")); os.makedirs(zwei)
datei = os.path.join(eins, "a.kdraw")
open(datei, "w").write("{}")

store = {"block_wurzeln": [eins, zwei], "block_ordner": eins}
A.lade_konfiguration = lambda: copy.deepcopy(store)
def _speichern(cfg): store.clear(); store.update(copy.deepcopy(cfg))
A.speichere_konfiguration = _speichern
A.standard_ordner = lambda: os.path.join(tmp, "Eigene")

app = A.CadApp.__new__(A.CadApp)
app.projekt = NS(bloecke_ordner=os.path.join(tmp, "Projekt", "Bloecke"))
app._blockleiste = None
pfade = lambda: [os.path.normpath(p) for _n, p in app._block_wurzeln()]

check(eins in pfade() and zwei in pfade(), "beide Ordner in der Liste")
for p, m in ((A.standard_ordner(), "eigene Blöcke"), (symbol_ordner(), "Symbole"),
             (app.projekt.bloecke_ordner, "Projekt")):
    check(app._block_wurzel_fest(p), "fest: " + m)
check(not app._block_wurzel_fest(eins), "eigener Ordner ist entfernbar")

class Baum:
    """Folder tree: roots and sub folders by their path."""
    def __init__(s): s.eltern, s.wahl = {}, ()
    def get_children(s, i=""): return [k for k, e in s.eltern.items() if e == i]
    def delete(s, i):
        for k in s.get_children(i): s.delete(k)
        s.eltern.pop(i, None)
    def exists(s, i): return i in s.eltern
    def insert(s, e, _p, iid, text, open): s.eltern[iid] = e
    def parent(s, i): return s.eltern[i]
    def selection(s): return s.wahl
    def selection_set(s, i): s.wahl = (i,)
    def see(s, i): pass
class Knopf:
    def __init__(s): s.an = None
    def state(s, st): s.an = st == ["!disabled"]

class Browser(D.BlockBrowserBasis):
    def __init__(s, wurzeln):
        s.baum, s.btn_weg, s.btn_ein, s.wurzeln = Baum(), Knopf(), None, list(wurzeln)
        s._fest, s.entfernt = app._block_wurzel_fest, []
        s._baum_aufbauen()
    def _ordner_gewaehlt(s): s._knoepfe()
    def _datei(s): return None
    def _wurzel_entfernt(s, p): s.entfernt.append(p)
    def waehle(s, p): s.baum.selection_set(p); s._ordner_gewaehlt()

b = Browser(app._block_wurzeln())
b.waehle(symbol_ordner()); check(not b.btn_weg.an, "Knopf aus bei der Symbolbibliothek")
b._ordner_entfernen(); check(not b.entfernt and symbol_ordner() in b.baum.eltern, "feste Ordner bleiben")
b.waehle(os.path.join(eins, "Serie A")); check(not b.btn_weg.an, "Knopf aus bei Unterordnern")
b._ordner_entfernen(); check(not b.entfernt, "Unterordner bleiben")
b.waehle(eins); check(b.btn_weg.an, "Knopf an bei eigenem Ordner")
b._ordner_entfernen()
check(b.entfernt == [eins] and eins not in b.baum.eltern and zwei in b.baum.eltern, "aus dem Baum entfernt")

# the docked bar follows and the folder stays away, although blocks were saved there last
weg = []
app._blockleiste = NS(wurzel_weg=weg.append)
app._block_wurzel_vergessen(eins); app._block_wurzeln_merken(b.wurzeln)
check(weg == [eins], "Leiste wird benachrichtigt")
check(eins not in pfade() and zwei in pfade(), "bleibt nach dem Neustart weg")
check(store["block_ordner"] == eins, "Speichervorschlag bleibt")
check(os.path.isfile(datei), "Dateien auf der Festplatte unverändert")
# saving a block there lists the folder again
app._block_ordner_merken(eins)
check(eins in pfade(), "nach dem Speichern wieder da")
# adding it by hand works, too
app._block_wurzel_vergessen(eins); check(eins not in pfade(), "wieder entfernt")
app._block_wurzeln_merken(app._block_wurzeln() + [("Klemmen", eins)])
check(eins in pfade(), "von Hand wieder hinzugefügt")
app._block_wurzel_vergessen(zwei); check(zwei not in pfade() and eins in pfade(), "nur der gewählte Ordner")
for spr in ("de", "en", "es", "fr"):
    I.SPRACHE["aktuell"] = spr
    check(I.tr("dlg.bb.ordner_entfernen") != "dlg.bb.ordner_entfernen", "Text " + spr)
shutil.rmtree(tmp, ignore_errors=True)
print(ok, "Checks bestanden")
