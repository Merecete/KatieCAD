"""Cable: attribute texts (CAB / MAN / TYP) can be hidden like on devices and terminals."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from katiecad.model.core import Kabel

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1

def texte(k):
    return [e.inhalt for e in k.aufgeloest(True) if hasattr(e, "inhalt")]

w = {"CAB": "S01", "MAN": "LAB", "TYP": "YY"}
check({"S01", "LAB", "YY"} <= set(texte(Kabel(0, 0, w, laenge=40))), "all texts visible")
k = Kabel(0, 0, w, laenge=40, ausgeblendet=["TYP", "CAB", "XXX"])
t = texte(k)
check("S01" not in t and "YY" not in t and "LAB" in t, "CAB/TYP hidden, MAN stays")
check(k.ausgeblendet == {"TYP", "CAB"}, "unknown tag dropped")
d = k.to_dict()
check(d["ausgeblendet"] == ["CAB", "TYP"], "saved")
d.pop("typ", None)
k2 = Kabel(**d)
check(k2.ausgeblendet == {"CAB", "TYP"}, "loaded")
k3 = Kabel(0, 0, {"CAB": "S01"}, laenge=40, ausgeblendet=["CAB"])
check(not any("<CAB>" in x or "S01" in x for x in texte(k3)), "no placeholder for hidden")
print(f"test_kabel_attr: {ok} Pruefungen OK")
