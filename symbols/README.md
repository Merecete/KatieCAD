# Symbol library

Basic symbols for electrical diagrams, ready to use in KatieCAD. Open them with
**Blocks > Insert block/device (I)**; the library appears there as **symbols**
(German UI: *Symbole*) with one sub-folder per category.

Deutsch: Grundsymbole für Stromlaufpläne. Zu finden unter **Blöcke > Block/Gerät einfügen (I)**
im Eintrag **Symbole**, je Kategorie ein Unterordner.

## Conventions

* Vertical orientation, 5 mm pole pitch, pins at +-7.5 mm (two-pin symbols).
* Every device symbol carries **one electrical mask** (IND / TYP / PER).
  Coils, motors, fuses, breakers, lamps etc. are *main devices*;
  contacts, push buttons and switches that belong to a coil or a control element are
  *auxiliary devices* (role "Hilfsgerät"), so that they refer to the main device with the
  same IND (e.g. coil `K1` and its contacts `K1`). Change the role with **Edit attributes** if needed.
* Pin numbering follows the usual contact designations (13/14 NO, 21/22 NC, 11/12/14 changeover,
  1..6 main contacts, A1/A2 coils, 95/96 overload contact).
* Line weight 0.35 mm, text height 2 mm.
* Placeholder values (`IND`, `TYP`, `PER`) are treated as "not filled in" by the lists.

## Notes

* The symbols are **simplified drawings in the spirit of IEC 60617 / DIN EN 60617**,
  drawn from scratch for this project. They are not a copy of the standard. Please check
  them against the standard (and your company rules) before using them in released drawings;
  corrections are welcome.
* Actuator heads of push buttons and hand-operated switches, the thermal release of the motor
  protection switch and the overload relay are particularly simplified.
* **Regenerate / extend:** the files are produced by `tools/make_symbols.py`. Add a symbol
  there (a few lines of drawing code) and run `python tools/make_symbols.py`. Hand-made blocks
  can simply be placed in any sub-folder of `symbols/` as `*.kdraw` block files (old `*.katieblock` files are still read)
  (**Blocks > Save block as file...**), but regenerating deletes the category sub-folders first,
  so keep your own symbols in your own block folder or add them to the script.
