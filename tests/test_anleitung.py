# -*- coding: utf-8 -*-
"""Tests: in-program user guide (Help > User guide): all four guide files are found, are split
into the same chapters and are never empty; the plain-text conversion leaves no markup."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from katiecad.ui import anleitung as A
from katiecad.common import i18n

ok = 0


def check(b, msg):
    global ok
    if not b:
        print("FEHLER:", msg)
        sys.exit(1)
    ok += 1


ab = {}
for sp in ("de", "en", "es", "fr"):
    t = A.lesen(sp)
    check(t and len(t) > 30000, f"Anleitung {sp} vorhanden und vollstaendig ({len(t or '')} Zeichen)")
    ab[sp] = A.abschnitte(t)
    check(all(z for _n, z in ab[sp]), f"keine leeren Kapitel {sp}")
    voll = "\n".join("\n".join(z) for _n, z in ab[sp])
    check("**" not in voll and "](" not in voll and "```" not in voll, f"kein Markdown-Rest {sp}")
    check(any(n.startswith("1.") for n, _z in ab[sp]) and any(n.startswith("12.") for n, _z in ab[sp]),
          f"Kapitel 1 bis 12 {sp}")
    check(not any(n.lower() in ("inhalt", "contents", "contenido", "sommaire") for n, _z in ab[sp]),
          f"Inhaltsverzeichnis ausgelassen {sp}")
# EN, ES and FR are translations of each other: same chapters, similar size
check(len(ab["es"]) == len(ab["en"]) == len(ab["fr"]), "EN/ES/FR gleiche Kapitelzahl")
check(len(ab["de"]) >= 17, "DE: Titel + 17 Kapitel")
for sp in ("es", "fr"):
    for (n1, z1), (n2, z2) in zip(ab["en"], ab[sp]):
        check(len(z1) < 6 or 0.6 < len(z2) / len(z1) < 1.8, f"Kapitel '{n1}' in {sp} etwa gleich lang ({len(z1)}/{len(z2)} Zeilen)")
# the Help chapter and the F11 key are in all languages
for sp in ("de", "en", "es", "fr"):
    voll = A.lesen(sp)
    check("F11" in voll and ("Retina" in voll or "KATIECAD_GPU3D" in voll), f"F11 / Oberflaechengroesse {sp}")
# the German manual is written for readers: short paragraphs, no developer remarks
for _sp in ("de", "en", "es", "fr"):
    for _n, _z in ab[_sp]:
        for _zeile in _z:
            check(len(_zeile) < 900, f"Absatz {_sp} in '{_n}' nicht zu lang ({len(_zeile)} Zeichen): {_zeile[:40]}")
    check("python main.py" not in A.lesen(_sp) and "pip install" not in A.lesen(_sp), f"kein Entwickler-Text im Handbuch {_sp}")
    check(not any(w in A.lesen(_sp).lower() for w in ("einfache 3d", "simple 3d", "sencillo", "modèles 3d simples")), f"kein 'einfach' bei 3D-Modellen {_sp}")
# links between the language versions
for sp, d in A.DATEIEN.items():
    check(os.path.isfile(os.path.join(A.docs_ordner(), d)), f"Datei {d}")
# markdown converter
z = A.klartext(["| A | B |", "|---|---|", "| **x** | `y` |", "", "Text mit [Link](http://x) und *kursiv*",
                "fortgesetzt", "- Punkt", "  weiter", "### Titel"])
check(z[0] == "• x  -  \u00aby\u00bb", "Tabellenzeile (Code in Guillemets), Kopfzeile entfällt")
check("Text mit Link und kursiv fortgesetzt" in z, "Absatz zusammengefuehrt, Markup entfernt")
check("• Punkt weiter" in z, "Listenpunkt mit Folgezeile")
check(any(s.startswith("▸ TITEL") for s in z), "Zwischenueberschrift")
# i18n keys in all languages
for k in ("menu.hilfe.anleitung", "hilfe.anl.titel", "hilfe.anl.sprache", "hilfe.anl.hinweis", "hilfe.anl.fehlt"):
    for sp in ("de", "en", "es", "fr"):
        check(k in i18n.TEXTE[sp], f"i18n {k} {sp}")
# missing file: English fallback / None
check(A.datei_fuer("xx").endswith("USER_GUIDE.md"), "unbekannte Sprache -> Englisch")
print(f"OK ({ok} Pruefungen)")
