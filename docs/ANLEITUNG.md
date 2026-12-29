# KatieCAD – Handbuch (Deutsch)

> English version: [USER_GUIDE.md](USER_GUIDE.md) · Versión en español: [USER_GUIDE.es.md](USER_GUIDE.es.md) · Version française : [USER_GUIDE.fr.md](USER_GUIDE.fr.md)

Dieses Handbuch erklärt dir Schritt für Schritt, wie du mit KatieCAD arbeitest. Du kannst es von vorn lesen oder gezielt ein Kapitel aufschlagen, wenn du eine bestimmte Funktion suchst. Im Programm findest du es unter **Hilfe › Anleitung**; dort kannst du auch nach Begriffen suchen.

## Inhalt

1. [Willkommen bei KatieCAD](#1-willkommen-bei-katiecad)
2. [Schnellstart: deine erste Zeichnung](#2-schnellstart-deine-erste-zeichnung)
3. [Das Programmfenster](#3-das-programmfenster)
4. [Ansicht, Fangen und Eingabezeile](#4-ansicht-fangen-und-eingabezeile)
5. [Zeichnen](#5-zeichnen)
6. [Auswählen und Bearbeiten](#6-auswählen-und-bearbeiten)
7. [Layer, Farben, Linien und Schriften](#7-layer-farben-linien-und-schriften)
8. [Dateien: Speichern, Import und Export](#8-dateien-speichern-import-und-export)
9. [Projekte und Blätter](#9-projekte-und-blätter)
10. [Layout, Schriftkopf und Drucken](#10-layout-schriftkopf-und-drucken)
11. [Blöcke, Attribute und Externe Referenzen](#11-blöcke-attribute-und-externe-referenzen)
12. [Elektro: Schaltpläne zeichnen](#12-elektro-schaltpläne-zeichnen)
13. [Listen und Dokumentation erzeugen](#13-listen-und-dokumentation-erzeugen)
14. [Gebäude planen](#14-gebäude-planen)
15. [3D-Ansicht und Schaltschrank](#15-3d-ansicht-und-schaltschrank)
16. [Tastenkürzel, Mausaktionen und Befehle](#16-tastenkürzel-mausaktionen-und-befehle)
17. [Probleme lösen und häufige Fragen](#17-probleme-lösen-und-häufige-fragen)

---

## 1. Willkommen bei KatieCAD

KatieCAD ist ein CAD-Programm zum Zeichnen von technischen Plänen. Du zeichnest damit zum Beispiel:

- allgemeine 2D-Zeichnungen mit Linien, Kreisen, Texten und Bemaßungen,
- Elektro-Schaltpläne mit automatischen Leitungen, Klemmenplänen, Geräte- und Stücklisten,
- Gebäudegrundrisse mit Wänden, Türen, Fenstern, Räumen, Dach und Treppen,
- 3D-Modelle, zum Beispiel einen Schaltschrank mit Montageplatte und Sammelschienen.

### Die wichtigsten Begriffe

- **Zeichnung:** Eine Datei mit der Endung `.kdraw`. Sie enthält alles, was du gezeichnet hast.
- **Modell:** Der Zeichenbereich, in dem du in Originalgröße zeichnest (1 Einheit = 1 Millimeter, wenn du nichts anderes einstellst).
- **Layout:** Das Papierblatt (zum Beispiel DIN A4 quer). Auf dem Layout liegen der Zeichnungsrahmen, der Schriftkopf und Ansichtsfenster.
- **Ansichtsfenster (Viewport):** Ein Fenster auf dem Layout, das einen Ausschnitt des Modells in einem bestimmten Maßstab zeigt.
- **Projekt:** Eine Sammlung mehrerer Zeichnungsblätter, die zusammengehören (zum Beispiel alle Seiten eines Schaltplans). Die Projektdatei hat die Endung `.kproj`.
- **Blatt:** Eine einzelne Zeichnung innerhalb eines Projekts.
- **Block:** Eine wiederverwendbare Gruppe von Objekten, zum Beispiel ein Schaltzeichen. Du erzeugst ihn einmal und fügst ihn beliebig oft ein.
- **Layer:** Eine „Folie“, auf der Objekte liegen. Du kannst Layer ein- und ausblenden und für jeden eine Farbe festlegen.

### Sprache und Hilfe

- Die Sprache stellst du unter **Einstellungen › Sprache** ein (Deutsch, English, Español, Français). Sie wird gespeichert.
- **Hilfe › Anleitung** öffnet dieses Handbuch.
- **Hilfe › Tastenkürzel und Befehle** (Taste F1) zeigt alle Tasten, Mausaktionen und Befehle in einer durchsuchbaren Liste.
- **Hilfe › Info** zeigt Version und Lizenz und öffnet bei Bedarf die Log-Datei (siehe Kapitel 17).

## 2. Schnellstart: deine erste Zeichnung

In zehn Schritten zeichnest du ein kleines Beispiel und speicherst es. Alle Funktionen werden in den späteren Kapiteln genauer erklärt.

1. **Programm starten.** Es öffnet sich eine leere Zeichnung.
2. **Rechteck zeichnen.** Wähle das Werkzeug **Rechteck** (Symbol in der Werkzeugleiste oder Menü **Einfügen › Rechteck**). Klicke zwei gegenüberliegende Ecken in die Zeichenfläche.
3. **Linie zeichnen.** Wähle das Werkzeug **Linie**, klicke den Startpunkt und dann den Endpunkt. Mit **Esc** beendest du das Zeichnen einer Linie.
4. **Genau zeichnen.** Schalte den **Objektfang** ein (Taste **F3**). Wenn du jetzt in die Nähe einer Ecke klickst, rastet der Punkt dort ein. Alternativ tippst du Koordinaten als `x,y` in die Eingabezeile unter der Zeichenfläche und bestätigst mit Enter.
5. **Text schreiben.** Wähle das Werkzeug **Text**, klicke die Stelle in der Zeichnung und tippe den Text im Dialog.
6. **Bemaßen.** Wähle das Werkzeug **Bemaßung**, klicke zwei Punkte und danach die Stelle für die Maßlinie.
7. **Etwas ändern.** Wähle das Werkzeug **Auswahl**, klicke ein Objekt an und verschiebe es über **Bearbeiten › Verschieben**. Mit den gelben Griffen am markierten Objekt änderst du Größe und Form direkt.
8. **Rückgängig.** Mit **Strg+Z** nimmst du den letzten Schritt zurück, mit **Strg+Y** stellst du ihn wieder her.
9. **Speichern.** Drücke **Strg+S**. Beim ersten Mal wählst du im Dateidialog Ordner und Namen. Die Datei bekommt die Endung `.kdraw`.
10. **Als PDF ausgeben.** Wähle **Datei › Drucken…** (Strg+P), dann **PDF speichern…**.

Auf dem Mac nimmst du die Taste **Cmd** statt **Strg**.

## 3. Das Programmfenster

Von oben nach unten besteht das Fenster aus diesen Bereichen:

- **Menüleiste:** Datei, Projekt, Bearbeiten, Einfügen, Ansicht, Blöcke, Elektro, 3D, Einstellungen, Hilfe.
- **Werkzeugleisten:** Symbole für die wichtigsten Funktionen. Es gibt eine Leiste für Zeichenwerkzeuge (lila), eine für Elektro-Werkzeuge (rot), eine für 3D und je eine für Bau und Schaltschrank. Wenn du die Maus kurz auf einem Symbol ruhen lässt, erscheint sein Name. Das aktive Werkzeug hat einen helleren Hintergrund.
- **Einstellungen für neue Objekte:** In der Leiste wählst du Layer, Farbe, Linienart, Linienstärke, Einheit und Maßstab. Sie gelten für alles, was du als Nächstes zeichnest.
- **Seitenleiste** (links): Zeigt bei einem Projekt die Blattliste. **F4** blendet sie aus und ein.
- **Zeichenfläche:** Hier zeichnest du. Hast du mehrere Zeichnungen geöffnet, hat jede einen eigenen Tab.
- **Eingabezeile** (unter der Zeichenfläche): Hier tippst du Koordinaten und Befehle.
- **Statusleiste** (ganz unten): Zeigt Mauskoordinaten, Zoom, Layer und Auswahl sowie einen Hinweis, was das aktive Werkzeug als Nächstes erwartet. Dort schaltest du auch Objektfang, Raster und Ortho ein und aus.

### Werkzeugleisten anordnen

- Ziehe eine Leiste am Griff ⋮⋮ an ihrem Anfang an den oberen, unteren, rechten oder linken Fensterrand. Dort rastet sie ein.
- Mit einem Rechtsklick auf eine Leiste blendest du sie aus. Dasselbe Menü blendet ausgeblendete Leisten wieder ein und stellt die Standardanordnung wieder her.
- Alle Einstellungen findest du auch unter **Ansicht › Werkzeugleisten**.

### Aussehen einstellen

- **Einstellungen › Farbschema:** Violett (Standard), Schwarz oder Hell. Die Umstellung wirkt sofort.
- **Einstellungen › Hintergrund Modell… / Hintergrund Layout…:** Hintergrundfarbe der Zeichenfläche. Sie gilt für dein Programm, nicht für die Zeichnungsdatei.
- **Einstellungen › Rasterfarbe…:** Farbe des Rasters.
- **Einstellungen › Oberflächengröße:** Wirkt auf einem hochauflösenden Bildschirm (4K) alles zu klein, wähle hier 150 % oder 200 %. Die Änderung wirkt nach einem Neustart.
- **Ansicht › Vollbild** (Taste F11): Blendet Titelleiste und Taskleiste aus.

### Einen Assistenten anbinden (MCP)

Ein KI-Assistent wie Claude kann in deiner geöffneten Zeichnung mitarbeiten: Du siehst live, wie er zeichnet, verschiebt oder löscht, ein Projekt mit mehreren Blättern anlegt, Symbole aus der Bibliothek einfügt und Schaltpläne aufbaut. Er kann den Schaltplan auch selbst prüfen (Projektprüfung, offene Anschlüsse, Verbindungs-, Geräte- und Klemmenliste). Jede Änderung lässt sich mit **Strg+Z** zurücknehmen.

1. Schalte unter **Einstellungen › MCP-Schnittstelle** den Haken ein. Danach zeigt dir KatieCAD die Verbindungsdaten.
2. Verbinde deinen Assistenten damit. Für Claude Code liegt der fertige Befehl in der Zwischenablage. Für Claude Desktop trägst du die Brücke `tools/katiecad_mcp_bridge.py` ein (der Pfad steht in den Verbindungsdaten).
3. Die Verbindungsdaten rufst du jederzeit unter **Einstellungen › MCP-Verbindungsdaten…** wieder auf.

Die Schnittstelle ist nur auf deinem Computer erreichbar und durch ein geheimes Token geschützt. Gib das Token nicht weiter, denn wer es kennt, kann deine Zeichnung ändern. Ist der Haken aus, läuft nichts.

## 4. Ansicht, Fangen und Eingabezeile

### Mit der Maus navigieren

- **Mausrad:** Zoomt zum Mauszeiger hin.
- **Rechte Maustaste gedrückt halten und ziehen:** Verschiebt die Ansicht. Ein kurzer Rechtsklick öffnet das Kontextmenü.
- **Doppelklick mit der mittleren oder rechten Taste** (oder Taste **G**): Zeigt die ganze Zeichnung (Zoom Grenzen).

### Genau zeichnen: Fang, Raster und Ortho

Diese Hilfen schaltest du in der Statusleiste oder mit einer Taste ein und aus:

- **Objektfang (F3):** Der Mauszeiger rastet an Endpunkten, Mittelpunkten, Kreismittelpunkten, Schnittpunkten, Quadrantenpunkten, Lotpunkten und dem nächsten Punkt eines Objekts ein. Im 3D-Bereich gilt er für Körperecken, Kantenmitten und Zentren.
- **Raster anzeigen (F7):** Zeigt ein Punkt- oder Linienraster.
- **Rasterfang (F9):** Der Zeiger rastet auf den Rasterpunkten ein.
- **Ortho (F8):** Beschränkt Linien und Kabelkanäle auf waagerecht und senkrecht, auch in der 3D-Ansicht.

### Die Eingabezeile

Unter der Zeichenfläche liegt die Eingabezeile. Sie ist immer tippbereit, solange kein anderes Eingabefeld aktiv ist.

- **Koordinaten:** Tippe `x,y` (zum Beispiel `100,50`) und bestätige mit Enter. Mit `@dx,dy` gibst du einen Punkt relativ zum letzten Punkt an.
- **Befehle:** Tippe den Kurzbefehl und bestätige mit Enter. Häufige Befehle sind:
  - `L` Linie, `K` Kreis, `REC` Rechteck, `T` Text
  - `M` Verschieben, `KO` Kopieren, `RO` Drehen, `AR` Reihe, `STR` Strecken
  - `TR` Stutzen, `BR` Brechen, `O` Versatz, `F` Abrunden
  - `ZG` Zoom Grenzen, `U` Rückgängig
  - `B` Block erzeugen, `I` Block einfügen, `X` Block auflösen

Alle Befehle mit ihren Kurzformen siehst du in **Hilfe › Tastenkürzel und Befehle**. Die Befehle gibt es auch auf Englisch.

### Abbrechen und beenden

- **Esc** bricht den aktuellen Vorgang ab und schaltet auf das Werkzeug **Auswahl** zurück. Bei Wand, Raum, Boden/Decke, Dach und Kabelkanal verwirft das erste Esc nur die angefangene Eingabe. Erst das zweite Esc schaltet auf Auswahl zurück.
- **Enter** in der leeren Eingabezeile oder ein **Rechtsklick** beendet ein Werkzeug wie Polylinie, Wand oder Raum.

## 5. Zeichnen

Wähle ein Werkzeug in der Werkzeugleiste oder im Menü **Einfügen**. Dann klickst du Punkte in die Zeichnung oder tippst Koordinaten in die Eingabezeile. Der Hinweis in der Statusleiste sagt dir, was das Werkzeug als Nächstes erwartet.

### Linie, Polylinie, Kreis, Bogen

- **Linie:** Startpunkt und Endpunkt klicken. Das Werkzeug bleibt aktiv, sodass du gleich die nächste Linie zeichnen kannst. Esc beendet es.
- **Polylinie:** Mehrere Punkte nacheinander klicken. Enter oder Rechtsklick beendet sie. Ein Klick auf den Startpunkt schließt sie.
- **Kreis:** Mittelpunkt klicken, dann den Radius klicken oder in die Eingabezeile tippen.
- **Bogen:** In der Werkzeugleiste wählst du die Art. Bei **Mitte-Start-Ende** (Standard) klickst du den Mittelpunkt, den Startpunkt (er bestimmt den Radius) und den Endpunkt; die Richtung folgt der Maus. Bei **3 Punkte** klickst du den Startpunkt, einen Punkt auf dem Bogen und den Endpunkt.

### Rechteck, Ellipse, Spline

- **Rechteck:** Zwei gegenüberliegende Ecken klicken.
- **Ellipse:** Mittelpunkt, Ende der ersten Achse und dann die Länge der zweiten Halbachse angeben.
- **Spline:** Stützpunkte nacheinander setzen. Die Kurve läuft glatt durch alle Punkte. Enter oder Rechtsklick beendet sie, ein Klick auf den Startpunkt schließt sie.

### Text

Wähle das Werkzeug **Text**, klicke die Stelle und gib den Text im Dialog ein. Dort stellst du auch Texthöhe, Winkel und Schriftart ein. Ein Doppelklick auf einen vorhandenen Text öffnet den Dialog wieder.

### Bemaßen

Das Menü **Einfügen › Bemaßung** enthält:

- **Längenbemaßung:** Zwei Punkte klicken, dann die Lage der Maßlinie.
- **Radius-Bemaßung** und **Durchmesser-Bemaßung:** Kreis oder Bogen anklicken, dann die Lage des Maßtexts.
- **Kettenbemaßung:** Wie die Längenbemaßung. Danach genügt ein Klick pro weiterem Punkt, und jede neue Maßzahl setzt am letzten Punkt an.
- **Winkelbemaßung (3 Punkte):** Scheitelpunkt, Punkt auf dem ersten Schenkel, Punkt auf dem zweiten Schenkel, dann die Lage des Maßbogens.
- **Winkelbemaßung (2 Linien):** Beide Linien anklicken, dann den Maßbogen platzieren.

Mit einem Doppelklick auf eine Bemaßung änderst du den angezeigten Text, die Texthöhe, die Schriftart, die Pfeilform und die Nachkommastellen. In das Feld *Angezeigter Text* kannst du einen eigenen Text schreiben. Das Zeichen `<>` steht darin für den gemessenen Wert. *Messwert wiederherstellen* zeigt wieder den echten Wert.

### Schraffur

Wähle **Einfügen › Schraffur auf Auswahl**, dann Muster, Abstand und Winkel. Klicke anschließend in einen umschlossenen Bereich: KatieCAD findet die kleinste Fläche um den Klickpunkt und schraffiert sie. Du kannst mehrere Bereiche nacheinander anklicken. Esc oder Rechtsklick beendet. Ist vorher schon eine geschlossene Kontur markiert, wird diese schraffiert.

### Bilder und Logos einfügen

- **Bild:** Über **Datei › Import…** fügst du ein Foto oder eine Grafik ein (PNG, JPG, BMP, GIF, TIFF). Das Bild wird in der Zeichnung gespeichert, die Originaldatei brauchst du danach nicht mehr. Die Größe änderst du am gelben Eckgriff. Verschieben, Drehen und Spiegeln gehen wie bei anderen Objekten.
- **Logo-Feld:** Über **Einfügen › Logo-Feld** zeichnest du einen Rahmen mit zwei Eckpunkten. Ein Doppelklick auf den Rahmen öffnet einen Dateidialog; das gewählte Bild wird passend eingesetzt, das Seitenverhältnis bleibt erhalten. Größe und Lage änderst du wie bei einem Rechteck. Der Rahmen ist auf dem Bildschirm sehr dünn und wird nicht gedruckt.

## 6. Auswählen und Bearbeiten

### Objekte auswählen

Mit dem Werkzeug **Auswahl** markierst du Objekte:

- **Klick** auf ein Objekt markiert es. Weitere Klicks fügen Objekte zur Auswahl hinzu.
- **Rahmen aufziehen:** Ziehst du von links nach rechts, werden nur Objekte markiert, die komplett im Rahmen liegen. Ziehst du von rechts nach links, werden alle markiert, die der Rahmen berührt.
- **Strg+A** markiert alles. **Esc** hebt die Auswahl auf.
- **Bearbeiten › Schnellauswahl** (Befehl `QS`) wählt alle Objekte mit einer bestimmten Objektart, einem Layer, einer Farbe oder einem Linientyp. Mehrere Bedingungen gelten gemeinsam.

Markierte Objekte zeigen gelbe Griffe. Ziehst du an einem Griff, änderst du das Objekt direkt. Bei Linien funktionieren dabei Objektfang und Ortho. Ein Doppelklick auf ein Objekt öffnet seinen Bearbeitungsdialog.

### Verschieben, Kopieren, Drehen

Markiere zuerst die Objekte. Dann findest du alles im Menü **Bearbeiten** und im Rechtsklickmenü:

- **Verschieben (Basispunkt):** Klicke einen Basispunkt am Objekt und dann den Zielpunkt. Du kannst auch einen Abstand eintippen.
- **Kopieren:** Wie Verschieben, aber das Original bleibt. **Kopieren mit Basispunkt** und **Kopieren präzise** setzen mehrere Kopien nacheinander; Esc beendet.
- **Duplizieren** (Strg+D): Erzeugt eine Kopie mit kleinem Versatz.
- **Drehen…:** Basispunkt klicken, dann den Winkel angeben.
- **Skalieren** (Befehl `SKALIEREN` oder `SC`): Basispunkt klicken, Faktor eingeben (zum Beispiel `2` oder `0,5`). Blöcke werden mit ihrer Größe skaliert. Fest dimensionierte Elektro-Elemente (Verbindungen, Querverweise, Masken, Klemmen) behalten ihre Größe und wandern nur an die neue Position.
- **Spiegeln** (Befehl `SPIEGELN` oder `MI`): Zwei Punkte der Spiegelachse klicken, dann festlegen, ob die Originale gelöscht werden. Texte bleiben lesbar.
- **Reihe / Anordnung…:** Erzeugt viele Kopien in einem regelmäßigen Muster.
- **Ausschneiden, Kopieren, Einfügen:** Strg+X, Strg+C, Strg+V. Die Zwischenablage funktioniert auch zwischen Blättern.

Der **Manipulator** (Bearbeiten › Manipulator ein/aus, Befehl `MANIP`) zeigt an der Auswahl ein Achsenkreuz. Klicke auf den roten X-Pfeil oder den grünen Y-Pfeil, dann bewegt sich das Objekt nur auf dieser Achse. Du kannst den Abstand auch eintippen. Das gelbe Quadrat verschiebt frei.

### Formen ändern

- **Strecken** (Befehl `STR`): Ziehe ein Fenster von rechts nach links über die Punkte, die verschoben werden sollen. Dann Basispunkt und Zielpunkt klicken. Hast du die Objekte vorher schon mit einem solchen Fenster markiert, geht es sofort mit dem Basispunkt weiter.
- **Stutzen** (Befehl `TR`): Vorher markierte Objekte sind die Schnittkanten, ohne Markierung sind es alle sichtbaren Objekte. Klicke dann das Stück an, das wegfallen soll. Enter, Rechtsklick oder Esc beendet.
- **Brechen** (Befehl `BR`): Klicke das Objekt am ersten Bruchpunkt an und dann den zweiten Bruchpunkt. Das Stück dazwischen entfällt.
- **Versatz** (Befehle `VERSATZ` oder `O`): Abstand eingeben, Objekt anklicken, dann die Seite anklicken, auf der die parallele Kopie entstehen soll. Das geht mit Linien, Kreisen, Bögen, Rechtecken und Polylinien.
- **Länge ändern** (Befehl `LAENGE`): Klicke die Linie nahe an dem Ende, das sich ändern soll. Dann klickst du das neue Ende an oder tippst `+5` (verlängern um 5), `-5` (kürzen um 5) oder `=50` (Länge auf 50 setzen).
- **Abrunden** (Befehl `ABRUNDEN` oder `F`) und **Fase** (Befehl `FASE`): Radius beziehungsweise Abstand eingeben, dann zwei Linien anklicken. Du kannst auch ein Rechteck oder eine Polylinie anklicken: Ein Klick auf eine Ecke bearbeitet nur diese Ecke, ein Klick auf eine Kante alle Ecken. Ist die Rundung nicht möglich (zum Beispiel bei parallelen Linien), meldet KatieCAD das.
- **Ausrichten:** Unter **Bearbeiten › Ausrichten** gibt es **An zwei Punkten ausrichten** (wie in AutoCAD) sowie das Ausrichten mehrerer Objekte an der linken, rechten, oberen oder unteren Kante oder an der Mitte.

### Eigenschaften ändern

- **Eigenschaften** (Strg+1 oder **Bearbeiten › Eigenschaften…**): Öffnet ein Fenster für die aktuelle Auswahl mit Layer, Farbe, Linientyp und Linienstärke, bei Texten auch Texthöhe, Winkel und Schriftart. Unterschiedliche Werte zeigt das Feld als *VERSCHIEDEN*. Eine Änderung gilt sofort für alle markierten Objekte.
- **Eigenschaften übertragen** (Befehl `EU`): Klicke erst das Quellobjekt, dann nacheinander die Zielobjekte. Übertragen werden Layer, Farbe, Linientyp und Linienstärke, bei Texten auch Höhe und Schriftart.
- **Zeichenreihenfolge:** Was über was liegt, bestimmst du unter **Bearbeiten › Zeichenreihenfolge** (In den Vordergrund, Eine Ebene nach vorn, Eine Ebene nach hinten, In den Hintergrund).

### Suchen, Ersetzen und Messen

- **Suchen und Ersetzen** (Strg+F): Gib Suchtext und neuen Text ein und wähle den Bereich: *Aktuelles Blatt*, *Ganzes Projekt* oder *Nur Auswahl*. KatieCAD listet alle Treffer mit Blatt, Objektart und Feld. Ein Doppelklick auf einen Treffer springt zum Objekt. Durchsucht werden Texte, Bemaßungstexte, Querverweise, Masken, Klemmen, Kabel, Pins und Block-Attribute. *Auswahl ersetzen* ändert nur die markierten Zeilen, *Alle ersetzen* alle. Änderungen im geöffneten Blatt kannst du mit Strg+Z zurücknehmen, Änderungen in anderen Blättern werden sofort gespeichert (KatieCAD fragt vorher nach).
- **Messen** (Befehle `MESS` oder `DI`): Zwei Punkte anklicken. In der Statusleiste erscheinen Abstand, dX, dY und Winkel. Esc beendet.

### Rückgängig und Wiederholen

**Strg+Z** nimmt den letzten Schritt zurück, **Strg+Y** stellt ihn wieder her. Im Projekt gilt das für jedes Blatt einzeln.

## 7. Layer, Farben, Linien und Schriften

### Layer

Ein Layer ist eine Ebene, auf der Objekte liegen. Mit Layern behältst du den Überblick: Du kannst Layer ausblenden und jedem eine Farbe und Linienstärke geben.

- **Layer verwalten:** Der Knopf **Layer…** in der Werkzeugleiste öffnet das Layerfenster. Dort legst du Layer an, benennst sie um und stellst Farbe und Stärke ein.
- **Layer eines Objekts ändern:** Objekte markieren und in der Layer-Liste der Werkzeugleiste einen anderen Layer wählen. Der aktuelle Layer für neue Objekte bleibt dabei unverändert.
- **Bereinigen:** Der Knopf *Bereinigen* im Layerfenster löscht alle Layer, die kein Objekt benutzt. Layer 0 und der aktuelle Layer bleiben. Vorher fragt KatieCAD mit einer Liste nach.
- **Layer übernehmen:** *Aus Datei übernehmen…* kopiert die Layer mit Farbe und Stärke aus einer anderen Zeichnung oder einem Projekt.
- **Vorlage:** *Als Vorlage speichern* merkt sich alle Layer der aktuellen Zeichnung für neue Zeichnungen. *Vorlage zurücksetzen* stellt die Standard-Layer wieder her. Bestehende Dateien ändern sich dadurch nie.

### Farbe und Linienstärke

- In der Werkzeugleiste stellst du Farbe, Linienart und Linienstärke für neue Objekte ein.
- **Von Layer:** Steht Farbe oder Stärke auf *Von Layer*, übernehmen neue Objekte den Wert des Layers. Ändert sich die Layerfarbe, ändern sich alle Objekte darauf mit. Das ist die Standardeinstellung.
- **Farbwähler:** Überall, wo du eine Farbe wählst, öffnet sich der KatieCAD-Farbwähler. Er hat drei Reiter: **RAL** (RAL-Classic-Palette, Eingabe der vierstelligen RAL-Nummer), **Farbfeld** (Farbton, Sättigung, Helligkeit, Hex-Wert oder Rot/Grün/Blau) und **ACI** (AutoCAD-Farbindex 1 bis 255). Die RAL-Werte sind Bildschirmnäherungen.

### Schriften

- Standardmäßig stehen die gängigen Schriften deines Rechners zur Verfügung.
- **Normschrift:** Die Schriften **ISO** und **ISO kursiv** sind in KatieCAD eingebaut (Strichschrift nach dem Vorbild von ISO 3098). Sie sehen auf jedem Rechner und im PDF gleich aus und müssen nirgends installiert werden.
- **Eigene Schriften:** Unter **Einstellungen › Schriften verwalten…** wählst du zusätzliche Schriften aus, die auf deinem Rechner installiert sind. Sie erscheinen danach in der Schriftliste. Im PDF werden sie eingebettet.
- **DXF-Export der ISO-Schrift** (Einstellungen): *Als Text* schreibt normalen DXF-Text mit dem Schriftstil ISO, der in anderen Programmen editierbar bleibt. *Als Linien* sieht überall gleich aus, ist aber kein Text mehr.

## 8. Dateien: Speichern, Import und Export

### Der Dateidialog

KatieCAD hat einen eigenen Dateidialog, der auf allen Systemen gleich aussieht. Links stehen die Orte (Home, Desktop, Laufwerke), in der Mitte die Ordnerliste. Ein Doppelklick öffnet einen Ordner oder eine Datei. Oben steht die Pfadzeile: Dort kannst du einen Pfad eintippen und mit Enter hinspringen. Der Pfeil ↑ wechselt in den übergeordneten Ordner. Unten wählst du Dateiname und Dateityp. Mit *Neuer Ordner* legst du einen Ordner an. Existiert beim Speichern schon eine Datei mit dem Namen, fragt KatieCAD vor dem Ersetzen nach.

### Öffnen und Speichern

- **Datei › Neu:** Öffnet eine leere Zeichnung in einem neuen Tab. Ist ein Projekt offen, schließt KatieCAD es nach Rückfrage.
- **Datei › Öffnen…:** Öffnet `.kdraw`, aber auch `.dwg` und `.dxf` als eigene Zeichnung. Du kannst eine Datei auch mit einem Doppelklick im Datei-Explorer öffnen.
- **Datei › Speichern** (Strg+S): Speichert. Hat die Zeichnung noch keine Datei, fragst du nach dem Namen. In einem Projekt speichert Strg+S das ganze Projekt.
- **Datei › Speichern unter…** (Strg+Umschalt+S): Speichert unter einem neuen Namen. Du kannst `.kdraw`, `.dxf` oder `.dwg` wählen. Danach speichert Strg+S in diesem Format weiter.

Hinweis zu DXF und DWG: Diese Formate kennen keine KatieCAD-Blockdefinitionen mit Attributen und keine Layouts im KatieCAD-Sinn. Was sie nicht enthalten können, geht beim Speichern in diesem Format verloren. KatieCAD zeigt dir, was betroffen war. Speichere die vollständige Zeichnung deshalb zusätzlich als `.kdraw`.

### Sicherungen

- **Datei › Sicherungsdatei (.bak) anlegen** (standardmäßig an): Beim Speichern bleibt die vorherige Version als `<Dateiname>.bak` neben der Datei liegen. Zum Zurückholen kopierst du die `.bak`-Datei und entfernst die Endung `.bak`.
- **Datei › Automatisch speichern…:** Legt in einem einstellbaren Abstand (Standard 10 Minuten, 0 = aus) eine Sicherung ab, wenn es ungespeicherte Änderungen gibt. Die Originaldatei wird dabei nie angefasst. Nach einem Absturz fragt KatieCAD beim nächsten Start, ob die Sicherung wiederhergestellt werden soll. Speichere sie danach unter einem Namen.

### Importieren

**Datei › Import…** fügt Inhalte in die **aktuelle** Zeichnung ein:

- **DWG und DXF:** KatieCAD fragt, ob die Datei als neue Zeichnung geöffnet oder in die aktuelle eingefügt werden soll. Danach zoomt die Ansicht auf die Zeichnung. Der Modellbereich kommt in den Modellbereich, jedes Layout (Papierbereich) wird als eigenes Layout mit Papierformat und Ansichtsfenstern übernommen; auch eine Datei, die nur Layouts enthält, wird geöffnet. 3D-Flächen (3DFACE, MESH) werden zu 3D-Körpern, zusammenhängende Flächen zu einem Körper. Der DWG-Import funktioniert ohne Zusatzprogramm. Wird eine DWG-Datei nicht sauber gelesen, speichere sie im Quellprogramm als DXF oder als neueres DWG (R2013 oder R2018).
- **.kdraw:** Objekte, Layer und Blockdefinitionen samt Attributen werden übernommen. Bereits vorhandene Blocknamen bleiben unverändert.
- **PDF:** Eine Seite des PDFs wird als Vektorgeometrie eingelesen, nicht als Bild. Du wählst die Seite und einen Maßstabsfaktor (1 = Papiergröße; für einen Plot 1:50 gibst du 50 ein). Layer aus dem PDF werden zu KatieCAD-Layern. Nicht übernommen werden eingescannte Bilder, Schraffurmuster und Strichlinientypen.
- **Bilder:** Siehe Kapitel 5.

### Exportieren

- **Datei › Export…:** Schreibt die Zeichnung als DXF, DWG oder `.kdraw`. Die geöffnete Zeichnung behält dabei ihre eigene Datei. Bei DXF und DWG fragt ein Dialog, was exportiert wird: der **Modellbereich**, ein oder mehrere **Layouts** oder beides. Layouts landen als echte Papierbereich-Layouts (Blattgröße, Rahmen, Texte; Ansichtsfenster werden wie beim Drucken als Geometrie abgelegt) in der Datei, 3D-Körper als MESH (DXF) bzw. 3DFACE (DWG).
- **DWG-Export:** Funktioniert ohne Zusatzprogramm. Enthält die Zeichnung 3D-Körper oder Layouts, schreibt KatieCAD das Format R2000 (AC1015), denn nur dieses enthält 3D-Flächen und einen Papierbereich; sonst R2018. Ein DWG kann ein Layout im Papierbereich tragen; weitere Layouts legt KatieCAD als Blätter neben dem Modell ab und sagt es dir nach dem Export. Der Schreiber kennt nicht alle Elementarten: Ellipsen, Splines und Bogenpolylinien werden als Linien und Bögen übernommen, Schraffuren nur als Umriss. KatieCAD zeigt nach dem Export, was betroffen war. Bei wichtigen Abgaben solltest du zusätzlich als DXF exportieren und im Zielprogramm prüfen.
- **Projekt als DWG / DXF exportieren…** (Projekt-Menü): Legt alle Blätter wie beim Drucken in einer Datei nebeneinander ab.
- **PDF und Papierausgabe:** Siehe Kapitel 10.
- **Listen:** Siehe Kapitel 13.

## 9. Projekte und Blätter

Ein **Projekt** fasst mehrere Zeichnungsblätter zusammen. Es besteht aus einem Ordner mit einer Projektdatei (`.kproj`), einer Datei je Blatt und einem Ordner `Bloecke` für Blockdateien. Die Blattdateien heißen immer `<Blattnummer>_<Blattname>.kdraw`. Wenn du ein Blatt umbenennst, verschiebst, löschst oder duplizierst, benennt KatieCAD die Dateien automatisch um und passt Verweise (XREFs) zwischen den Blättern an.

### Projekt anlegen und öffnen

Alles steht im Menü **Projekt**:

- **Projekt erstellen…:** Name und Speicherort wählen. Das erste Blatt wird angelegt.
- **Projekt öffnen… / speichern / schließen / umbenennen… / löschen…**
- **Projekteigenschaften…:** Hier trägst du Anlage, Kunde, Auftragsnummer, Zeichnungsnummer, Firma, Gezeichnet/Geprüft von, Datum, Revision und den Änderungsindex ein. Außerdem wählst du das **Firmen-Logo**. Diese Angaben erscheinen automatisch in den Schriftköpfen aller Blätter.
- **Dateinamen im Projekt angleichen:** Benennt Dateien älterer Projekte nach dem Schema `<Blattnummer>_<Blattname>.kdraw` um.

### Mit Blättern arbeiten

- In der **Seitenleiste** wechselst du mit einem Klick das Blatt. Das aktuelle Blatt wird dabei automatisch gespeichert.
- **Neues Blatt** und **Blatt duplizieren…** findest du im Projekt-Menü.
- **Blatt-Eigenschaften** (Taste F2, Doppelklick auf ein Blatt oder Rechtsklick › *Blatt-Eigenschaften…*): Hier gibst du Blattname, **Einbauort** (zum Beispiel „Verteiler UV1“), die **Art des Blatts** (Schaltplan, Gestellansicht, Übersicht, Layout oder eigener Text) und eine Beschreibung ein. Einbauort, Art und Beschreibung erscheinen im Schriftkopf und im Inhaltsverzeichnis.
- Mit **Strg** oder **Umschalt** + Klick markierst du mehrere Blätter. Du verschiebst sie mit den Pfeiltasten oder löschst sie mit „−“.
- Unter der Blattliste stellst du ein, was beim Blattwechsel erscheint: *Zuletzt verwendet*, immer der *Modellbereich* oder immer der *Layoutbereich*.

### Ohne Projekt arbeiten

Du kannst auch eine einzelne Zeichnung ohne Projekt benutzen (Menü **Datei**). Alles in diesem Handbuch gilt dann ebenfalls, nur Projektfunktionen wie Blattliste, Dokumentation und Projektprüfung gibt es dort nicht.

## 10. Layout, Schriftkopf und Drucken

### Modell und Layout

Im **Modell** (Menü **Ansicht › Modell**) zeichnest du in Originalgröße. Das **Layout** (**Ansicht › Layout**) ist das Papierblatt, auf dem du die Zeichnung für den Druck zusammenstellst.

- **Viewport platzieren** (**Einfügen › Viewport platzieren**): Legt im Layout ein Ansichtsfenster an, das einen Ausschnitt des Modells in einem eigenen Maßstab zeigt. Ein Doppelklick auf den Viewport aktiviert ihn, dann kannst du darin zoomen und verschieben. Ein Doppelklick außerhalb verlässt ihn wieder.
- Ein Blatt kann **mehrere Layouts** haben (zum Beispiel A0 und A1).
- Ein Viewport kann auch eine **3D-Ansicht** zeigen (siehe Kapitel 15).

### Rahmen und Schriftkopf

**Einfügen › Rahmen + Schriftkopf…** setzt Blattrand und Schriftkopf aus einer Vorlage auf das Layout. Die Felder des Schriftkopfs (Seite, Seitenzahl, Blattname, Projektname, Datum, Maßstab, Format, Kunde, Gezeichnet, Revisionen …) füllen sich automatisch.

**Im Projekt:**

- Die Angaben kommen aus **Projekt › Projekteigenschaften…** und aus den Blatt-Eigenschaften.
- Das Blattformat folgt dem gewählten Layout-Format.

**Ohne Projekt:**

- Du kannst alle Felder von Hand ausfüllen. Mach einen Doppelklick auf den Schriftkopf oder wähle Rechtsklick › *Attribute bearbeiten*. Nur Blattformat und Maßstab bleiben automatisch.
- Beim Einfügen bekommen Datum und Seite einmal einen Startwert. Du kannst beides ändern.
- Öffnest du dasselbe Blatt später über ein Projekt, werden die Projektfelder wieder mit den Projektwerten überschrieben. Felder, die nicht aus dem Projekt kommen, bleiben.

### Firmen-Logo

Die mitgelieferten Schriftköpfe haben im Feld *Firma* einen Rahmen für dein Logo.

- **Einzelne Zeichnung:** Doppelklick auf den Rahmen, dann im Dateidialog das Bild wählen. Rechtsklick auf den Schriftkopf bietet *Logo wählen* und *Logo entfernen*. Du kannst das Logo auch im Dialog **Attribute** des Schriftkopfs (Doppelklick auf den Schriftkopf) in der Zeile *Firmen-Logo* mit *Bild wählen …* bzw. *Entfernen* einstellen. In einem Projekt steht dort stattdessen ein Hinweis, dass das Logo aus den Projekteigenschaften kommt.
- **Projekt:** Wähle das Logo einmal unter **Projekt › Projekteigenschaften… › Firmen-Logo**. Es gilt dann automatisch für alle Blätter und Berichtsseiten mit einem solchen Schriftkopf. Ein Doppelklick auf den Rahmen öffnet in einem Projekt die Projekteigenschaften.

Schriftköpfe, die du vor dieser Funktion eingefügt hast, haben noch keinen Logo-Rahmen. Füge in diesem Fall den Schriftkopf mit **Rahmen + Schriftkopf…** neu ein.

### Eigene Schriftkopf-Vorlagen

Schriftköpfe sind normale Zeichnungen (`.kdraw`) im Ordner `title_blocks`. Mit **Einfügen › Zeichnung als Schriftkopf-Vorlage speichern…** legst du aus einer Zeichnung eine neue Vorlage an. Der Nullpunkt der Vorlage ist die untere rechte Ecke des Blattrandes. Die Feldnamen stehen in `title_blocks/README.md`. **Hilfe › Schriftkopf-Felder prüfen…** zeigt, welche Felder ein Schriftkopf kennt.

### Drucken und PDF

- **Datei › Drucken…** (Strg+P) druckt das aktuelle Blatt, **Projekt › Projekt drucken…** mehrere Blätter in einer Datei. Im Dialog wählst du:
  - **Layout** (Blatt, Maßstab wie in den Viewports) oder **Modell** (passend auf das Blatt).
  - Das **Blattformat**.
  - **Schwarzweiß** (empfohlen) oder **Farbig** (mit den Layerfarben).
  - Ob die **Viewport-Rahmen** mitgedruckt werden.
- Dann klickst du auf **Vorschau**, **PDF speichern…** oder **Drucken**.
- Hat ein Blatt mehrere Layouts, kommt jedes Layout auf eine eigene Seite. Leere Layouts entfallen.
- Im PDF liegen die KatieCAD-Layer als PDF-Layer. In einem PDF-Programm kannst du sie ein- und ausblenden.

## 11. Blöcke, Attribute und Externe Referenzen

### Blöcke

Ein **Block** ist eine Gruppe von Objekten, die du als Einheit mehrfach einfügst. Alles dazu steht im Menü **Blöcke**.

- **Block erzeugen** (Befehl `B`): Objekte markieren, `B` eingeben, Basispunkt klicken, Name und Speicherort wählen. Der Basispunkt ist später der Einfügepunkt.
- **Block/Gerät einfügen** (Befehl `I`, Strg+B): Öffnet den Block-Browser. Mit einem Doppelklick auf einen Block setzt du ihn in die Zeichnung.
- **Block auflösen** (Befehl `X`): Zerlegt einen Block wieder in seine Einzelteile.
- **Block/Gerät als Datei speichern / aus Datei laden:** Blöcke sind normale `.kdraw`-Dateien.

Über **Ansicht › Block-Browser-Leiste** (oder den Knopf *Als Leiste andocken*) dockst du den Block-Browser links oder rechts an die Zeichenfläche an. Der Browser zeigt auch die mitgelieferte Symbolbibliothek mit den Grundsymbolen für Schaltpläne (Kontakte, Taster, Sicherungen, Schutzschalter, Spulen, Motoren, Messgeräte …) und den Ordner `Bloecke` deines Projekts.

Mit *Ordner hinzufügen…* nimmst du weitere Ordner in den Block-Browser auf. Mit *Ordner entfernen* (Knopf im Fenster oder Rechtsklick auf den Ordner, auch in der Leiste) nimmst du sie wieder aus der Liste. Die Dateien auf der Festplatte bleiben dabei erhalten. Das geht mit ganzen, selbst hinzugefügten Ordnern; Symbolbibliothek, eigene Blöcke und Projekt-Blöcke bleiben immer in der Liste. Speicherst du später einen Block in einem entfernten Ordner, erscheint dieser wieder.

Einen Block kannst du auch als Zeichnung öffnen und bearbeiten (Datei › Öffnen). Der Nullpunkt der Zeichnung ist dann der Einfügepunkt des Blocks. Speichern schreibt wieder die Blockdatei.

Texte in Blöcken stehen nie auf dem Kopf. Dreht sich ein Block so, dass ein Text umgekehrt stünde, dreht KatieCAD den Text zurück und lässt ihn lesbar.

### Attribute

Ein **Attribut** ist ein Textfeld im Block, dessen Wert bei jedem eingefügten Block anders sein kann (zum Beispiel die Gerätebezeichnung).

1. Zeichne das Symbol und füge mit **Blöcke › Attribut definieren…** (Befehl `ATTDEF`) die Attribute hinzu.
2. Markiere Symbol und Attribute zusammen und erzeuge den Block.
3. Beim Einfügen fragt KatieCAD die Werte ab.
4. Später änderst du sie mit **Blöcke › Attribute bearbeiten…** (Befehl `ATTEDIT`) oder per Doppelklick auf den Block.

### Varianten

Ein Block kann mehrere **Varianten** haben, zum Beispiel eine Steckdose in vier Ausrichtungen.

1. Erzeuge den Block mit der ersten Variante.
2. Zeichne die weitere Variante und markiere sie.
3. Wähle **Blöcke › Variante zu Block hinzufügen…**, klicke den Basispunkt, wähle die Blockdatei und gib einen Variantennamen ein.

Beim Einfügen und später im Bearbeitungsdialog wählst du die Variante im Feld **Variante** oben. Attributwerte bleiben beim Wechsel erhalten.

### Externe Referenzen (XREF)

Mit einer **Referenz** legst du eine andere Zeichnung unter die aktuelle, zum Beispiel einen Grundriss unter einen Installationsplan, ohne sie zu kopieren. Ändert sich die Quelldatei, aktualisiert sich die Referenz von selbst.

Öffne **Blöcke › Externe Referenzen (XREF)…**. Dort findest du:

- **Hinzufügen…:** Datei wählen (`.kdraw`, `.dxf` oder `.dwg`) und Einfügepunkt klicken.
- **Ein / Aus:** Schaltet die Referenz an oder aus (auch per Doppelklick auf die Zeile).
- **Aktualisieren:** Liest die Datei neu.
- **Pfad ändern…:** Zeigt auf eine andere Datei, zum Beispiel nach dem Verschieben. Fehlt die Datei, steht im Fenster „Datei fehlt“.
- **Entfernen:** Löscht die Referenz.

Die Referenz wird nur angezeigt und nicht bearbeitet, aber der Objektfang rastet an ihr ein. Sie erscheint auch in DXF, DWG und PDF. Enthält die Quelldatei 3D-Körper, erscheinen sie in der 3D-Ansicht an der Stelle der Referenz. Menü **3D › Externe Referenz (XREF3D)…** fügt eine Referenz direkt in der 3D-Ansicht ein.

## 12. Elektro: Schaltpläne zeichnen

Alle Elektro-Werkzeuge stehen im Menü **Elektro** und in der roten Werkzeugleiste. Elektro-Objekte landen automatisch auf eigenen Layern: **E_DEVICES** (Geräte), **E_LINES** (Leitungen, Verbindungen, Querverweise), **E_CABLE** (Kabel), **E_CLAMPS** (Klemmen) und **E_PIN** (einzelne Pins).

### Die Bausteine

- **Pin** (`PIN`): Ein Anschlusspunkt mit Bezeichnung (zum Beispiel `1`, `2`, `A1`). Hier enden Leitungen.
- **Elektro-Maske** (`MASKE`): Das Beschriftungsfeld eines Geräts mit den Feldern **IND** (Betriebsmittelkennzeichen, zum Beispiel `K1`), **MAN** (Hersteller), **TYP** und **PER** (Benennung). Das Feld **REF** füllt sich selbst.
- **Verbindung** (`VERBINDUNG`): Eine Ecke, ein T-Stück oder eine Kreuzung. Im Dialog hakst du die Richtungen (Nord, West, Ost, Süd) an, in denen eine Leitung angeschlossen wird (mindestens zwei). Mit „Mit Punkt“ ist die Verbindung elektrisch verbunden. Eine Kreuzung ohne Punkt ist nur eine Überkreuzung.
- **Querverweis** (`QV`): Ein Pfeil, der einen Stromweg zu einem anderen Blatt weiterführt. Gleicher Text bedeutet: zusammengehörig.
- **Klemme** (`KLEMME`): Eine Reihenklemme mit zwei Anschlüssen (oben und unten) und den Feldern IND (Klemmleiste), MAN, TYP, PER und NUM (Nummer).
- **Kabel** (`KABEL`): Eine waagerechte Linie mit Beschriftung. Wo eine senkrechte Leitung sie kreuzt, entsteht automatisch ein Aderstrich (L1, L2, L3, N, PE …).
- **Koordinatenfeld** (`FELD`): Ein Spalten-und-Zeilen-Raster des Blatts, damit Verweise als „Blatt/Spalte/Zeile“ angegeben werden können. Im Dialog wählst du DIN A4, DIN A3 oder eigene Werte.
- **Funktionstext** (`FTEXT`): Ein mehrzeiliger Text, der beschreibt, wofür die Geräte und Klemmen hinter seinem Einfügepunkt da sind. Ein Gerät oder eine Klemme gehört zum nächsten Funktionstext desselben Blatts, der links von ihr oder direkt darüber liegt. Der Text erscheint in der Geräteliste und im Klemmenplan in der Spalte *Funktion*.

In den Dialogen von Geräten, Klemmen und Kabeln kannst du bei jedem Textfeld den Haken **anzeigen** abwählen. Dann erscheint der Text nicht in der Zeichnung, bleibt aber für die Listen erhalten. Die Beschriftungen lassen sich am gelben Griff frei verschieben. *Textpositionen zurücksetzen* im Rechtsklickmenü stellt die Standardlage wieder her.

### Fertige Symbole benutzen

Im Block-Browser (**Blöcke › Block/Gerät einfügen…**, Befehl `I`) findest du die Symbolbibliothek. Ein Doppelklick setzt ein Symbol ein. Maske und Pins sind bereits vorbereitet. Beim Einfügen fragt KatieCAD Kennzeichen (IND), Hersteller (MAN), Typ (TYP), Benennung (PER) und die Pin-Namen ab.

### Ein eigenes Gerät anlegen

1. Zeichne das Symbol mit Linien, Rechtecken und anderem und setze die **Pins** daran.
2. Setze eine **Elektro-Maske** daneben. Wähle die Art: **Hauptgerät** (zum Beispiel eine Spule) oder **Hilfsgerät** (zum Beispiel ein Hilfskontakt).
3. Markiere Symbol, Pins und Maske **zusammen**. Der Auswahlrahmen muss auch den Text der Maske ganz enthalten.
4. Wähle **Elektro › Gerät aus Auswahl erstellen…**, klicke den Basispunkt und vergib einen Namen.
5. Setze das Gerät mit **Block/Gerät einfügen** (Befehl `I`) oder **Block/Gerät aus Datei laden…**.

Geräte mit **gleichem Kennzeichen (IND)** gehören zusammen: Das Hauptgerät zeigt in REF die Blätter aller Hilfsgeräte, ein Hilfsgerät zeigt das Hauptgerät. So hast du zum Beispiel eine Spule `K1` auf Blatt 3 und ihre Kontakte `K1` auf den Blättern 5 und 6. Jedes Gerät darf nur eine Maske enthalten. Bei Geräten mit mehreren Kontakten legst du jeden Kontakt als eigenes Hilfsgerät an.

### Leitungen

- **Automatisch:** Liegen zwei Anschlusspunkte (Pins, Verbindungen, Klemmen, Querverweise) genau waagerecht oder senkrecht auf einer Linie und passen ihre Richtungen, entsteht die rote Leitung von selbst. Sie verschwindet, wenn du einen der Punkte wegnimmst.
- **Von Hand:** Wähle das Werkzeug **Leitung** (`LEITUNG`) und klicke nacheinander zwei Anschlüsse an.
- **Leitung unterbrechen:** Setzt du einen Pin, ein Gerät, eine Klemme oder eine Verbindung auf eine bestehende Leitung, wird die Leitung dort unterbrochen und angeschlossen.
- **Schutzleiter:** Ist ein Punkt eines zusammenhängenden Leitungsnetzes mit **PE** oder **PEN** beschriftet, werden alle automatischen Leitungen dieses Netzes gezeichnet: bei PE gestrichelt, bei PEN strichpunktiert.
- Ein Doppelklick auf eine Verbindung ändert Richtungen und Punkt.

Entsteht eine Leitung nicht, prüfe, ob die Anschlusspunkte genau untereinander oder nebeneinander liegen. Mit eingeschaltetem Objektfang (F3) triffst du genau.

### Querverweise über mehrere Blätter

Setze am Ende einer Leitung einen **Querverweis** (Art *abgehend* oder *ankommend*, Richtung, Text zum Beispiel `L1`) und auf dem anderen Blatt einen mit gleichem Text. Das Ziel (Blatt/Spalte/Zeile) erscheint automatisch.

- **Kette über mehrere Blätter:** Mit gleichem Namen zeigt ein abgehender Pfeil auf den ankommenden Pfeil des nächsten Blatts und ein ankommender auf den abgehenden des vorherigen. So läuft `L1` von Blatt 1 über 2 und 3 nach 4, ohne dass du `L1.1`, `L1.2` … schreiben musst.
- **Übergabe / extern:** Querverweise, die bewusst ohne Gegenstück bleiben (zum Beispiel eine Einspeisung), markierst du im Querverweis-Dialog mit *Übergabe / extern*. Sie erscheinen nicht in der Projektprüfung.
- **Texte:** Bezeichnung und Zielangabe haben getrennt einstellbare Höhen und lassen sich am gelben Griff verschieben.

### Klemmen und Kabel setzen

- **Klemmen:** Setze die Klemmen nebeneinander. **NUM** zählt beim nächsten Setzen selbst hoch. Die Klemmleiste (IND) musst du nur an der ersten Klemme einer Reihe eintragen; die Klemmen rechts davon übernehmen sie. Unter *Darstellung* wählst du einen Kreis oder ein Rechteck mit Nummer. Rechtecke im Abstand von 5 mm bilden eine bündige Klemmleiste.
- **Kabel:** Setze das Kabel mit zwei Klicks (Anfang, Ende) quer über die senkrechten Leitungen. CAB ist die Kennung des Kabels (zum Beispiel `W1`). Das Ende lässt sich am Griff verlängern.

### Einpolige Darstellung

Zeichnest du dasselbe Gerät einmal mehrpolig (Stromlaufplan) und einmal einpolig (zum Beispiel Verteilerplan), setze im Dialog des einpoligen Symbols den Haken **Einpolige Darstellung**. Ein so markiertes Symbol wird in Listen, Netz, Querverweisen und Projektprüfung nicht mitgezählt. Gib dem einpoligen Symbol dieselbe Kennzeichnung (IND) wie dem mehrpoligen. Im Feld **Polzahl** trägst du zum Beispiel `3` oder `3+N` ein; sie steht über der Kennzeichnung.

Ein Gerät, das nur einpolig gezeichnet ist, taucht in keiner Liste auf, außer du setzt im Dokumentations-Dialog den Haken **Einpolige Darstellung mit auswerten**. Zeichnest du dasselbe Gerät mehrpolig und einpolig, lass diesen Haken aus, sonst erscheint es doppelt.

### Kontaktspiegel

Im Geräte-Dialog wählst du unter *Darstellung*: Referenzliste, Kontaktspiegel rechts vom Symbol oder (bei Relais) unterhalb. KatieCAD ermittelt die Kontakte aus den Hilfsteilen mit gleichem Kennzeichen. Schließer, Öffner und Wechsler erkennt es an den Pin-Bezeichnungen (13/14, 21/22, 11/12/14 …). Den Kontaktspiegel verschiebst du am gelben Griff.

### Projekt prüfen

**Projekt › Projekt prüfen…** untersucht alle Blätter auf häufige Fehler: doppelte Hauptgeräte und Kabel, Hilfsteile ohne Hauptgerät, doppelte Klemmen, Querverweise ohne Gegenstück, mit mehr als zwei Vorkommen oder gleicher Pfeilart, und offene Klemmenanschlüsse. Ein Doppelklick auf einen Befund springt zur Stelle.

## 13. Listen und Dokumentation erzeugen

### Dokumentation erzeugen

**Projekt › Dokumentation erzeugen / aktualisieren…** erstellt aus deinen Schaltplänen automatisch Blätter im Projekt, wahlweise in DIN A4 oder DIN A3:

- **Deckblatt** und **Inhaltsverzeichnis** (vor den Zeichnungsblättern).
- **Geräteliste**, **Klemmenplan** und **Kabelplan** (dahinter).
- **SPS-Liste:** Die E/A-Liste aller SPS-Baugruppen. Als SPS-Baugruppe gilt jeder Block mit dem Attribut `SPS` = `DI`, `DO`, `AI` oder `AO` (die Symbole aus „10 PLC“ haben es).
- Weitere Listen, die du im Dialog zuschaltest: **Verbindungsliste**, **Stückliste**, **Querverweisliste**, **Potenzialübersicht**, **Steckerübersicht**, **Etikettenliste** und **Revisionsübersicht**.

Im Dialog wählst du die gewünschten Blätter, die Schriftkopf-Vorlage, die Schriftart der Dokumente (Standard Arial, wählbar zum Beispiel ISO) und das Blattformat. Die Berichtsblätter werden bei jedem Lauf komplett neu erzeugt. Änderungen, die du von Hand darin machst, gehen verloren. Deine eigenen Zeichnungsblätter bleiben unverändert. Die Projektdaten (Anlage, Kunde, Firma …) änderst du nur unter **Projekt › Projekteigenschaften…**; der Dialog verwendet sie für Deckblatt und Schriftköpfe.

### Woher kommen die Angaben?

Die Listen entstehen aus den Masken (IND, MAN, TYP, PER), den Klemmen, den Kabeln und den Leitungen dazwischen. Fundstellen stehen als Blatt/Spalte/Zeile. In den Listen heißen die Spalten: *ID* (IND), *Hersteller* (MAN), *Typenbezeichnung* (TYP) und *Leistung* (PER).

- **Hersteller (MAN):** Erscheint in Geräteliste, Klemmenplan, Kabelplan und Stückliste. In der Stückliste gilt zuerst das MAN-Feld des Geräts; fehlt es, der Hersteller aus dem Bauteilkatalog.
- **Bauteilkatalog** (**Projekt › Bauteilkatalog…**): Hier ordnest du jedem TYP Hersteller, Bestellnummer und Beschreibung zu. *Typen aus Zeichnung übernehmen* trägt alle gefundenen TYP-Werte ein; du ergänzt nur noch die Angaben. Die Stückliste übernimmt sie automatisch.
- **Einbauort:** Die Spalte *Einbauort* erscheint in Geräte-, Klemmen- und Kabelliste, sobald mindestens ein Blatt einen Einbauort hat. Gleiche Kennzeichen an verschiedenen Einbauorten zählen als verschiedene Geräte.
- **Funktion:** Die Spalte *Funktion* kommt aus den Funktionstexten.

### Geräte automatisch nummerieren

**Projekt › Geräte automatisch nummerieren** (Befehl `NUMMERIEREN`) vergibt Kennzeichen an Geräte, die nur ein Präfix haben (`-K` oder `K?`): `-K1`, `-K2` … Die Nummern setzen hinter der höchsten schon vergebenen fort. Bereits vergebene Nummern ändern sich nie. Du wählst, ob das ganze Projekt oder nur das aktuelle Blatt nummeriert wird.

### Der Klemmenplan

- Jede Klemmleiste (je Einbauort) beginnt auf einem eigenen Blatt. Lange Leisten laufen auf Folgeblätter.
- Die Spalten sind: Klemmleiste, Einbauort, Typ, Anschluss oben, Klemme (NUM), Brücke, Anschluss unten und Blatt/Spalte/Zeile.
- Klemmen derselben Leiste, die du oben oder unten direkt verbindest, gelten als **Brücke**. Die Spalte *Brücke* erscheint nur, wenn es mindestens eine Brücke gibt.
- Hängt eine Klemme an einer Potentialschiene (zum Beispiel PE oder N), steht bei „Anschluss“ nur der Potentialname.

### Listen exportieren

**Projekt › Listen exportieren…** speichert Listen außerhalb von KatieCAD. Du wählst die gewünschten Listen aus (die Zahl in Klammern ist die Zeilenanzahl) und im Speichern-Fenster das Dateiformat:

- **Excel** (`.xlsx`): Ein Tabellenblatt je Liste.
- **OpenDocument-Tabelle** (`.ods`): Für LibreOffice, ein Blatt je Liste.
- **OpenDocument-Text** (`.odt`): Ein Textdokument mit Überschrift und Tabelle je Liste.
- **CSV:** Eine Datei je Liste, Semikolon-getrennt, UTF-8.

Du brauchst dafür weder Excel noch eine Zusatzbibliothek.

### Spalten der Listen anpassen

Kopiere `report_templates/geraete.example.json` und benenne die Kopie in `geraete.json`, `klemmen.json`, `kabel.json` oder `inhalt.json` um. Dann kannst du Spalten ändern. Mehr dazu steht in `report_templates/README.md`.

## 14. Gebäude planen

Die Bauwerkzeuge stehen im Menü **Einfügen** und in der Werkzeugleiste **Bau**. Sie funktionieren im 2D-Grundriss und zum Teil auch direkt in der 3D-Ansicht.

### Wände

1. Wähle **Einfügen › Wand (Gebäude)…**.
2. Gib die **Wandstärke** und die **Lage der gezeichneten Linie** an (Wandmitte, linke oder rechte Kante) sowie die **Wandhöhe** (Standard 2500 mm).
3. Klicke die Eckpunkte nacheinander an. Du kannst auch Koordinaten oder Länge und Winkel eintippen.
4. Enter oder Rechtsklick beendet die Wand. Ein Klick auf den Startpunkt (oder die Eingabe `S`) schließt einen Raum.

Wände liegen auf einer eigenen Ebene „Wände“. Ein Doppelklick auf eine Wand öffnet ihre Eigenschaften: Stärke, Lage der Linie, Höhe und **Schraffur** (keine, schräg 45°, Kreuz oder Vollfläche).

- **Wände verbinden:** Wähle **Wände verbinden**, dann klicke zwei Wände nacheinander an. Sie werden an ihren nächsten Enden zu einer Wand mit sauberer Gehrungsecke verbunden. Alternativ markierst du zwei Wände und wählst Rechtsklick › *Wände verbinden*.
- **Wand schließen:** Klicke dieselbe Wand ein zweites Mal an (oder Rechtsklick › *Wand schließen*).
- **T-Anschluss:** Endet eine Wand an einer anderen, wird sie bis zu deren Mittellinie verlängert oder gekürzt.
- Berühren oder überlappen sich Wände, bilden sie automatisch eine gemeinsame Kontur.
- Mit **Esc** verwirfst du die angefangene Wand.

### Türen, Fenster und Durchbrüche

- **Tür in Wand / Fenster in Wand:** Es erscheint zuerst ein Eigenschaftsfenster, dessen Werte für alle folgenden Klicks gelten. Dann klickst du auf die Wand. Das Objekt richtet sich nach Richtung und Stärke der Wand aus, und eine Tür schneidet die Lücke in die Wand.
- **Türmodelle:** Einflügelig, Doppeltür, Doppeltür mit größerem Flügel, Rolltor und Schiebetür.
- **Wanddurchbruch:** Wie ein Fenster, nur ohne Glasscheibe.
- Türen und Fenster kannst du wie alle Objekte auswählen, verschieben, kopieren, spiegeln, drehen und löschen. Mit den Endgriffen änderst du die Breite.
- Ein Doppelklick öffnet die Eigenschaften: Breite, Höhe, bei Fenstern die Höhe vom Boden, bei Türen die Haken *Scharnier auf der anderen Seite* und *Tür öffnet zur anderen Wandseite*.

### Räume

Wähle **Einfügen › Raum** und klicke die Ecken des Raums nacheinander an (auch L- oder U-förmig, am besten mit Objektfang an den Wandinnenecken). Ein Klick auf den ersten Punkt oder Enter schließt den Raum. Dann trägst du Raumnummer und Bezeichnung ein. KatieCAD berechnet die **Fläche in m²** automatisch. Sichtbar ist nur die Schrift. Ein Klick auf die Schrift zeigt den Kasten mit Eckgriffen, mit denen du die Raumgröße änderst.

### Etagen

Wände, Türen, Fenster, Durchbrüche, Boden und Decke haben im Dialog das Feld **Etage** (0 = Erdgeschoss). Etage 1 beginnt auf der Oberkante der Decke über Etage 0, Etage 2 auf der Decke über Etage 1 und so weiter.

**Ansicht › Etage…** öffnet ein Fenster: *Gesamt* zeigt alle Etagen. Mit *Etage n* siehst du nur die Bauteile dieser Etage, und neue Bauteile entstehen auf ihr. Die Decke über der Etage wird ausgeblendet, damit du in den Innenraum siehst. Mit **Andocken** machst du aus der Auswahl eine Leiste neben der Zeichenfläche. Im Layout gilt die Wahl für den aktiven Viewport.

### Boden, Decke, Dach und Treppe

- **Boden / Decke** (**Einfügen › Boden / Decke…**): Gib Art, Dicke und Höhe an und klicke die Eckpunkte wie beim Raum.
- **Dach** (**Einfügen › Dach…**): Gib Dachneigung, Traufhöhe und Etage an. Mit *Spitzes Dach* läuft das Dach bis zum First, sonst gibst du eine Dachhöhe an. Klicke danach die Eckpunkte des Dachumrisses an. Aus einem Rechteck wird ein Walmdach. Mit **Giebelkanten** (Kantennummern, zum Beispiel „2, 4“) erzeugst du ein Satteldach. Das Dach kappt in der 3D-Ansicht die Wände unter sich. Noch nicht enthalten sind Dachüberstand, Gauben und Dachfenster.
- **Treppe** (**Einfügen › Treppe…**): Wähle die Art (gerade, L-förmig, U-förmig oder Wendeltreppe) und gib Laufbreite, Geschosshöhe, Anzahl der Steigungen, Auftritt und Bauweise an. Klicke dann den Antrittspunkt und die Laufrichtung. Optional gibt es Geländer, Wangen, eine Bruchlinie und einen automatischen Deckendurchbruch.

Ein Doppelklick auf Boden, Decke, Dach oder Treppe ändert alle Werte.

### Kabelkanäle

- **Kabelkanal** (**Einfügen › Kabelkanal…**): Gib Breite (in 3D auch Höhe) und die Lage der gezeichneten Linie an und klicke die Punkte nacheinander an. Kabelkanäle liegen auf dem Layer „CD“. In 2D entsteht ein flacher Kanal, in der 3D-Ansicht ein Körper.
- **Schraffur des Kanals:** Im Dialog des Kanals wählst du *Keine*, *Schräg*, *Kreuzschraffur*, *Vollfläche* oder *Halbdurchsichtig*. Die halbdurchsichtige Schraffur füllt den Kanal sehr hell in der Farbe seines Layers, in 2D, in der 3D-Ansicht, im Layout und im PDF. In 3D wirkt nur diese Schraffur. Bei vorhandenen 3D-Kanälen schaltest du sie mit Rechtsklick › *Kabelkanal: halbdurchsichtige Schraffur* ein und aus. In DXF und DWG wird sie nicht geschrieben.
- **Kanäle mit dem Objektfang verbinden (2D und 3D):** Sind Objektfang (F3) und der Modus *Mittelpunkt* an, rastet der Punkt am Ende eines anderen Kanals auf dessen Mitte ein, sobald die Maus auf dem Kanalende ist. Verfehlt das neue Stück die Mitte nur knapp, bleibt es gerade und rastet auf der Mittellinie ein. Mit dem Modus *Lot* setzt du Abzweige gerade auf die Mittellinie. Fängst du den Anfang des gerade gezeichneten Zugs, schließt sich der Rahmen mit bündigen Ecken. Andere Objekte nah an der Maus haben Vorrang.
- **Kabelkanäle verbinden:** Klicke zwei Kanäle nacheinander an. KatieCAD erzeugt das passende Verbindungsstück: Verbinder, Winkel oder T-Stück.
- **Kabelkanal Schaltschrank:** Dasselbe Werkzeug in der Leiste *Schaltschrank* zeichnet die Ecken und Abzweige ohne Überlappung, in 2D und in der 3D-Ansicht. An Ecken läuft der waagerechte Kanal durch, der senkrechte endet an dessen Kante.

## 15. 3D-Ansicht und Schaltschrank

Die 3D-Ansicht zeigt deine Zeichnung als Drahtmodell. Du schaltest sie mit dem Würfel-Symbol, über **3D › 3D-Ansicht ein/aus** oder mit dem Befehl `3D` ein und aus. Deine 2D-Zeichnung liegt dabei flach auf der Grundebene. 2D-Werkzeuge wie Bogen, Ellipse, Spline, Stutzen, Brechen, Versatz und die Elektro-Werkzeuge sind in 3D gesperrt.

### Die Ansicht bewegen

- **Mittlere Maustaste ziehen:** Dreht die Ansicht.
- **Rechte Maustaste ziehen:** Verschiebt die Ansicht.
- **Mausrad:** Zoomt.
- **Doppelklick mit der mittleren Taste:** Zeigt alles.
- **Ansichtswürfel** (oben rechts): Ein Klick auf eine Fläche setzt die Standardansicht (Oben, Vorne, Links …). Der Würfel zeigt immer die tatsächliche Lage der Ansicht (in einer exakten Vorderansicht also nur die Vorderseite); die nicht sichtbaren Seiten erreichst du über das Rechtsklick-Menü oder die Kugeln. Die Ansicht wird dabei exakt auf diese Richtung ausgerichtet. Mit **Rechtsklick** auf den Würfel öffnet sich ein Menü mit allen Ansichten (Oben, Unten, Rechts, Links, Vorne, Hinten) und den vier 45°-Ansichten (isometrisch); die Auswahl springt exakt dorthin. Auf den Ringen sitzt je eine **Kugel** oben, unten, links und rechts: ein Klick darauf bringt dich genau in die Ansicht Oben, Unten, Links bzw. Rechts; die Beschriftung steht wie aufgedruckt auf den Flächen.
- **Ringe am Ansichtswürfel**: Die zwei Ringe um den Würfel drehen die Ansicht: Ziehe am **waagerechten Ring**, um um die senkrechte Achse zu drehen, und am **senkrechten Ring**, um die Ansicht zu kippen; der Ring folgt dem Mauszeiger. Ein einfacher Klick auf einen Ring dreht in Schritten weiter (90° bzw. 45°).
- Die Symbole oben im 3D-Bereich schalten Ansichtswürfel, Perspektive und Raster ein und aus und setzen die isometrische Ansicht.

### Körper erzeugen

Wähle einen Körper (Quader, Zylinder, Kegel, Pyramide, Kugel) in der Leiste oder im Menü **3D**. Klicke zuerst die Fläche an, auf der der Körper stehen soll. Tippe dann die Maße in die Eingabezeile und bestätige mit Enter:

- Quader: `Länge,Breite,Höhe` (zum Beispiel `600,400,200`)
- Zylinder und Kegel: `Radius,Höhe`
- Pyramide: `Ecken,Breite,Tiefe,Höhe`
- Kugel: `Radius`

Du kannst auch eine Fläche in 2D zeichnen (Rechteck, Kreis, geschlossene Polylinie), sie in 3D markieren und den blauen Z-Pfeil nach oben oder unten ziehen. Dann entsteht ein Körper („hochziehen“). Mit dem Werkzeug **Loch / Bohrung** schneidest du Löcher in Körper.

Mit den normalen Zeichenwerkzeugen zeichnest du in 3D direkt auf Flächen: Fahre mit der Maus über einen Körper, die Fläche unter dem Cursor wird blau hervorgehoben, und der erste Klick zeichnet auf dieser Fläche.

### Körper bearbeiten

- **Manipulator:** Markierst du einen Körper, erscheinen die Pfeile X (rot), Y (grün) und Z (blau). Ziehe an einem Pfeil, um den Körper auf dieser Achse zu verschieben. Für einen exakten Abstand tippst du die Zahl, während du den Pfeil hältst, und bestätigst mit Enter.
- **Maße ändern** (Befehl `3DMASS`, oder Doppelklick auf den Körper): Ändert Breite, Tiefe, Höhe oder Radius.
- **Drehen um Achse…** (Befehl `3DDREHEN`) und **Kanten abrunden…** (Befehl `3DABRUNDEN`) stehen im Menü **3D**.
- **Strecken, Verschieben und Kopieren** funktionieren auch in 3D. Verschieben und Kopieren fragen Basispunkt und Zielpunkt ab, beide rasten am Objektfang an Ecken, Kantenmitten und Zentren ein.
- **3D-Block:** Mehrere Körper markieren und **3D › 3D-Block bilden** wählen. Der Block wird als Einheit gewählt und verschoben. *3D-Block auflösen* trennt ihn wieder.
- **3D-Block aus dem Blockbrowser:** Ein Block, der nur aus 3D-Körpern besteht, wird als 3D-Block eingefügt. In der 3D-Ansicht richtet er sich an der Fläche unter dem Mauszeiger aus. Klemmen, SPS-Module und andere Hutschienengeräte rasten von selbst auf einer Hutschiene in der Nähe ein: mittig, aufrecht und direkt neben dem nächsten Gerät. Das geht auch, wenn du vorhandene Blöcke mit der Maus zur Schiene ziehst oder Kopien einfügst. Hohe Geräte wie NH-Sicherungslastschaltleisten rasten bündig neben dem Nachbargerät ein. Schalte den Objektfang (`F3`) aus, um sie frei zu setzen.
- **3D-Körper verschmelzen:** Vereinigt mindestens zwei Körper zu einem. Danach lassen sich die Teile nicht mehr einzeln bearbeiten (Strg+Z stellt sie wieder her).
- **3D-Bemaßung:** Zwei Punkte anklicken (Körperecken rasten ein), dann die Lage der Maßlinie.
- **Verdeckte Kanten ausblenden:** Der Knopf in der 3D-Leiste zeigt die Körper wie ein massives Modell.

### Schaltschrank, Montageplatte und Sammelschiene

In der Leiste *Schaltschrank* und im Menü **3D** findest du fertige Bauteile:

- **Schaltschrank** (Befehl `SCHRANK`): Klicke die Fläche an, auf der er stehen soll. Im Dialog wählst du eine Standardgröße oder freie Maße und legst fest, ob Montageplatte, Rückwand, Tür (mit Griff links oder rechts), Seitenwände und Sockel dazugehören. Die Vorderseite zeigt nach vorn. Mit einem Doppelklick änderst du den Schrank später.
- **Montageplatte** (Befehl `MONTAGEPLATTE`): Eine Platte ohne Schrank. Größe aus der Liste oder frei. Mit einem Doppelklick in der 3D-Ansicht öffnest du sie später wieder und änderst Größe, Dicke und Position. Linke Kante, Unterkante und Rückseite bleiben dabei stehen, die Befestigungslöcher wandern in die neuen Ecken, eigene Bohrungen bleiben.
- **Sammelschiene** (Befehl `SAMMELSCHIENE`): Ein Satz aus ein bis fünf Flachkupfer-Schienen (L1, L2, L3, N, PE) mit einstellbarem Profil, Polabstand und Verlauf.
- **Hutschiene** (Befehl `HUTSCHIENE`): Klicke den oberen und den unteren Kabelkanal an, und KatieCAD setzt die Hutschiene mittig dazwischen.

Montageplatte und Sammelschiene setzt du in zwei Schritten: Erst klickst du die Position (der Einfügepunkt rastet am Objektfang ein), dann fragt ein zweites Fenster Tiefe und Höhe zum Klickpunkt ab.

### 3D im Layout

Klicke im Layout einen Viewport an und schalte dort die 3D-Ansicht ein. Der Viewport zeigt das Modell als Drahtmodell und wird mit Maßstab gedruckt. Aktiviere den Viewport per Doppelklick, dann drehst du ihn mit der mittleren Maustaste. Mit Rechtsklick › *3D-Ansicht in diesem Viewport* wählst du eine Standardansicht und schaltest **Verdeckte Kanten ausblenden** und **Schranktüren ausblenden** für diesen Viewport ein. So zeigst du denselben Schrank mit und ohne Tür, ohne ihn doppelt zu zeichnen. Jeder Viewport hat außerdem ein eigenes Feld **Etage**.

Bemaßt du im Layout Punkte innerhalb eines Viewports, zeigt die Bemaßung den Modellwert (nicht das Papiermaß). Das Maß ist nur dann die echte Länge, wenn die Ansicht genau auf eine Achse ausgerichtet ist. Beim Drehen rastet die Ansicht deshalb bis 4° neben einer Standardrichtung exakt ein.

## 16. Tastenkürzel, Mausaktionen und Befehle

Auf dem Mac nimmst du **Cmd** statt **Strg**. Eine durchsuchbare Gesamtliste aller Tasten, Mausaktionen und Befehle öffnet die Taste **F1** (**Hilfe › Tastenkürzel und Befehle**).

### Tasten

| Taste | Funktion |
|---|---|
| Strg+S | Speichern |
| Strg+Umschalt+S | Speichern unter |
| Strg+P | Drucken |
| Strg+Z / Strg+Y | Rückgängig / Wiederholen |
| Strg+C / Strg+X / Strg+V | Kopieren / Ausschneiden / Einfügen |
| Strg+Umschalt+C | Kopieren mit Basispunkt |
| Strg+D | Duplizieren (mit Versatz) |
| Strg+A | Alles markieren |
| Strg+F | Suchen und Ersetzen |
| Strg+B | Block/Gerät einfügen |
| Strg+1 | Eigenschaften |
| Entf | Auswahl löschen |
| Esc | Abbrechen / Auswahl aufheben |
| F1 | Tastenkürzel und Befehle |
| F2 | Blatt-Eigenschaften |
| F3 | Objektfang ein/aus |
| F4 | Seitenleiste ein-/ausblenden |
| F7 | Raster anzeigen ein/aus |
| F8 | Ortho ein/aus |
| F9 | Rasterfang ein/aus |
| F11 | Vollbild ein/aus |
| G | Alles anzeigen (Zoom Grenzen) |

### Maus

| Aktion | Wirkung |
|---|---|
| Linksklick | Auswählen oder Punkt setzen |
| Linksklick ziehen | Auswahlrahmen (links→rechts: ganz enthalten, rechts→links: berührt) |
| Doppelklick links | Eigenschaften des Objekts |
| Mausrad | Zoomen |
| Rechte oder mittlere Taste ziehen | Ansicht verschieben |
| Rechtsklick | Kontextmenü; beim Zeichnen: Werkzeug beenden |
| Doppelklick Mitte oder Rechts | Alles anzeigen |

### Wichtige Befehle für die Eingabezeile

| Befehl | Funktion |
|---|---|
| `L`, `K`, `REC`, `T` | Linie, Kreis, Rechteck, Text |
| `M`, `KO`, `RO`, `SC`, `MI` | Verschieben, Kopieren, Drehen, Skalieren, Spiegeln |
| `AR`, `STR`, `TR`, `BR` | Reihe, Strecken, Stutzen, Brechen |
| `O`, `F`, `FASE`, `LAENGE` | Versatz, Abrunden, Fase, Länge ändern |
| `MESS`, `DI` | Abstand messen |
| `SUCHEN`, `QS`, `EU` | Suchen und Ersetzen, Schnellauswahl, Eigenschaften übertragen |
| `B`, `I`, `X` | Block erzeugen, einfügen, auflösen |
| `ATTDEF`, `ATTEDIT` | Attribut definieren, bearbeiten |
| `XREF` | Externe Referenzen |
| `ZG`, `G` | Alles anzeigen |
| `U` | Rückgängig |
| `WAND`, `TUER`, `FENSTER`, `RAUM` | Bauwerkzeuge |
| `PIN`, `MASKE`, `KLEMME`, `KABEL`, `QV`, `LEITUNG` | Elektro-Werkzeuge |
| `3D`, `SCHRANK`, `QUADER` | 3D-Ansicht, Schaltschrank, Quader |

## 17. Probleme lösen und häufige Fragen

### Zeichnen und Bearbeiten

- **Ein Punkt trifft nicht genau:** Schalte den Objektfang ein (F3). Alternativ tippst du die Koordinaten in die Eingabezeile.
- **Ein Objekt lässt sich nicht auswählen:** Prüfe, ob sein Layer ausgeblendet ist und ob du das Werkzeug *Auswahl* aktiv hast.
- **Ich habe etwas Falsches gemacht:** Drücke Strg+Z. Im Projekt gilt Rückgängig für jedes Blatt einzeln.

### Elektro

- **„Gerät aus Auswahl erstellen“ meldet, die Maske fehle:** Die Maske muss mit markiert sein. Ziehe den Rahmen von links nach rechts so groß, dass der Text der Maske ganz darin liegt. Steckt die Maske schon in einem eingefügten Block, löse ihn zuerst auf (Befehl `X`).
- **Eine Leitung entsteht nicht:** Die Anschlusspunkte müssen exakt untereinander oder nebeneinander liegen, und ihre Richtungen müssen passen.
- **In den Listen steht „→ L1“ oder Ähnliches:** Der Stromweg endet an einem Querverweis ohne eindeutiges Gegenstück oder an einem Potential wie L1. Das ist so gewollt.
- **Klemmen erscheinen ohne Klemmleiste:** Trage IND an der ersten Klemme der Reihe ein. Die Klemmen rechts davon übernehmen sie.

### Speichern und Dateien

- **Zeichnungsblätter werden beim Blattwechsel automatisch gespeichert.** Mit Strg+S sicherst du das Projekt jederzeit.
- **Eine Datei ist beschädigt oder falsch gespeichert:** Suche neben der Datei nach der Sicherung `<Dateiname>.bak`.
- **Alte Dateien:** Dateien im alten Format (`.cadjson`, `.katieblock`, `.katieprj`) lassen sich weiter öffnen und bearbeiten. Beim Speichern werden sie ins neue Format geschrieben, die alte Datei bleibt als `.bak` erhalten.

### Darstellung

- **Alles ist zu klein (4K-Bildschirm):** Stelle unter **Einstellungen › Oberflächengröße** 150 % oder 200 % ein und starte neu.
- **Auf dem Mac ist die Darstellung fehlerhaft:** Schalte unter **Einstellungen › Scharfe Darstellung (Retina)** den Haken aus und starte neu.
- **Das Fenster macht Probleme (Größe, Position, Vollbild):** KatieCAD zeichnet standardmäßig einen eigenen Fensterrahmen. Schalte unter **Einstellungen › Eigener KatieCAD-Fensterrahmen** den Haken aus und starte neu, dann verwendet KatieCAD den normalen Rahmen deines Systems. Mit dem Haken wechselst du jederzeit zurück.
- **Die 3D-Ansicht ruckelt oder zeigt Fehler:** KatieCAD zeichnet 3D mit der Grafikkarte. Gibt es dabei einen Fehler, schaltet es von selbst auf eine klassische Darstellung um. Du kannst die Grafikkartenzeichnung auch abschalten, indem du KatieCAD mit der Umgebungsvariable `KATIECAD_GPU3D=0` startest.
- **Unter Linux sieht die Menüleiste anders aus:** KatieCAD zeichnet sie dort selbst. Wer die Standardmenüs von Tk möchte, startet mit `KATIECAD_NATIVE_MENU=1`.
- **Vollbild lässt sich nicht beenden:** Drücke F11 oder wähle **Ansicht › Vollbild**.

### Hilfe bei Fehlern

- **Hilfe › Info › Log** öffnet die Log-Datei `katiecad-log.txt` im Standard-Editor. Sie hilft bei Fehlermeldungen. Die Datei der vorherigen Sitzung bleibt als `katiecad-log.txt.old` erhalten.
- Melde Fehler auf GitHub (`Merecete/KatieCAD`) und hänge die Log-Datei an.
