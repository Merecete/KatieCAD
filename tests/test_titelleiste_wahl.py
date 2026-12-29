"""Settings > Own KatieCAD window frame: config key + environment variable."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()
os.environ["APPDATA"] = os.environ["XDG_CONFIG_HOME"]
os.environ.pop("KATIECAD_TITELLEISTE", None)
from katiecad.common import config, i18n
from katiecad.ui.kt import _base
ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1
check(_base.titelleiste_gewuenscht() is True, "Standard: KatieCAD-Rahmen")
d = config.lade_konfiguration(); d["eigene_titelleiste"] = False; config.speichere_konfiguration(d)
check(_base.titelleiste_gewuenscht() is False, "Einstellung aus: Systemrahmen")
d["eigene_titelleiste"] = True; config.speichere_konfiguration(d)
check(_base.titelleiste_gewuenscht() is True, "Einstellung an")
os.environ["KATIECAD_TITELLEISTE"] = "system"
check(_base.titelleiste_gewuenscht() is False, "Umgebungsvariable system")
os.environ.pop("KATIECAD_TITELLEISTE")
for l in ("de", "en", "es", "fr"):
    for k in ("menu.einst.titelleiste", "msg.titelleiste"):
        check(k in i18n.TEXTE[l], k + " " + l)
print(f"test_titelleiste_wahl - OK ({ok} Pruefungen)")
