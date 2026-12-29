# KatieCAD – Manual (English)

> Deutsche Version: [ANLEITUNG.md](ANLEITUNG.md) · Versión en español: [USER_GUIDE.es.md](USER_GUIDE.es.md) · Version française : [USER_GUIDE.fr.md](USER_GUIDE.fr.md)

This manual explains step by step how to work with KatieCAD. You can read it from the beginning or open a chapter when you are looking for a particular function. In the program you find it under **Help › User guide**; there you can also search for terms.

## Contents

1. [Welcome to KatieCAD](#1-welcome-to-katiecad)
2. [Quick start: your first drawing](#2-quick-start-your-first-drawing)
3. [The program window](#3-the-program-window)
4. [View, snapping and the input line](#4-view-snapping-and-the-input-line)
5. [Drawing](#5-drawing)
6. [Selecting and editing](#6-selecting-and-editing)
7. [Layers, colours, lines and fonts](#7-layers-colours-lines-and-fonts)
8. [Files: saving, import and export](#8-files-saving-import-and-export)
9. [Projects and sheets](#9-projects-and-sheets)
10. [Layout, title block and printing](#10-layout-title-block-and-printing)
11. [Blocks, attributes and external references](#11-blocks-attributes-and-external-references)
12. [Electrical: drawing circuit diagrams](#12-electrical-drawing-circuit-diagrams)
13. [Creating lists and documentation](#13-creating-lists-and-documentation)
14. [Planning buildings](#14-planning-buildings)
15. [3D view and control cabinet](#15-3d-view-and-control-cabinet)
16. [Keys, mouse actions and commands](#16-keys-mouse-actions-and-commands)
17. [Solving problems and frequently asked questions](#17-solving-problems-and-frequently-asked-questions)

---

## 1. Welcome to KatieCAD

KatieCAD is a CAD program for drawing technical plans. You can use it to draw, for example:

- general 2D drawings with lines, circles, texts and dimensions,
- electrical circuit diagrams with automatic wires, terminal plans, device lists and parts lists,
- building floor plans with walls, doors, windows, rooms, roof and stairs,
- 3D models, for example a control cabinet with mounting plate and busbars.

### The most important terms

- **Drawing:** A file with the extension `.kdraw`. It contains everything you have drawn.
- **Model:** The drawing area in which you draw at full size (1 unit = 1 millimetre unless you set something else).
- **Layout:** The sheet of paper (for example DIN A4 landscape). The drawing frame, the title block and viewports are placed on the layout.
- **Viewport:** A window on the layout that shows a part of the model at a certain scale.
- **Project:** A collection of several drawing sheets that belong together (for example all pages of a circuit diagram). The project file has the extension `.kproj`.
- **Sheet:** A single drawing inside a project.
- **Block:** A reusable group of objects, for example a circuit symbol. You create it once and insert it as often as you like.
- **Layer:** A "transparency" on which objects lie. You can show and hide layers and give each one a colour.

### Language and help

- You set the language under **Settings › Language** (Deutsch, English, Español, Français). It is saved.
- **Help › User guide** opens this manual.
- **Help › Keyboard shortcuts and commands** (key F1) shows all keys, mouse actions and commands in a searchable list.
- **Help › About** shows the version and the licence and, if needed, opens the log file (see chapter 17).

## 2. Quick start: your first drawing

In ten steps you draw a small example and save it. All functions are explained in more detail in the later chapters.

1. **Start the program.** An empty drawing opens.
2. **Draw a rectangle.** Choose the **Rectangle** tool (icon in the toolbar or menu **Insert › Rectangle**). Click two opposite corners in the drawing area.
3. **Draw a line.** Choose the **Line** tool, click the start point and then the end point. **Esc** ends the tool.
4. **Draw precisely.** Switch on **object snap** (key **F3**). When you now click near a corner, the point snaps to it. Alternatively, type coordinates as `x,y` in the input line below the drawing area and confirm with Enter.
5. **Write text.** Choose the **Text** tool, click the place in the drawing and type the text in the dialog.
6. **Dimension.** Choose the **Dimension** tool, click two points and then the place for the dimension line.
7. **Change something.** Choose the **Select** tool, click an object and move it with **Edit › Move (base point)**. With the yellow grips on a selected object you change its size and shape directly.
8. **Undo.** **Ctrl+Z** takes back the last step, **Ctrl+Y** restores it.
9. **Save.** Press **Ctrl+S**. The first time, you choose the folder and the name in the file dialog. The file gets the extension `.kdraw`.
10. **Output as PDF.** Choose **File › Print…** (Ctrl+P), then **Save PDF…**.

On the Mac, use the **Cmd** key instead of **Ctrl**.

## 3. The program window

From top to bottom the window consists of these areas:

- **Menu bar:** File, Project, Edit, Insert, View, Blocks, Electrical, 3D, Settings, Help.
- **Toolbars:** Icons for the most important functions. There is a bar for drawing tools (purple), one for electrical tools (red), one for 3D, and one each for building and control cabinet. If you leave the mouse on an icon for a moment, its name appears. The active tool has a lighter background.
- **Settings for new objects:** In the bar you choose layer, colour, line type, line weight, unit and scale. They apply to everything you draw next.
- **Side bar** (left): In a project it shows the sheet list. **F4** hides and shows it.
- **Drawing area:** This is where you draw. If you have several drawings open, each one has its own tab.
- **Input line** (below the drawing area): This is where you type coordinates and commands.
- **Status bar** (at the bottom): Shows mouse coordinates, zoom, layer and selection, plus a hint about what the active tool expects next. There you also switch object snap, grid and ortho on and off.

### Arranging toolbars

- Drag a bar by the grip ⋮⋮ at its start to the top, bottom, right or left edge of the window. It snaps there.
- A right click on a bar hides it. The same menu shows hidden bars again and restores the default arrangement.
- You also find all settings under **View › Place toolbars (symbols)**.

### Adjusting the appearance

- **Settings › Colour scheme:** Violet (default), Black or Light. The change takes effect immediately.
- **Settings › Model background… / Layout background…:** Background colour of the drawing area. It applies to your program, not to the drawing file.
- **Settings › Grid colour…:** Colour of the grid.
- **Settings › Interface size:** If everything looks too small on a high-resolution screen (4K), choose 150 % or 200 % here. The change takes effect after a restart.
- **View › Full screen** (key F11): Hides the title bar and the taskbar.

### Connecting an assistant (MCP)

An AI assistant such as Claude can work in your open drawing: you see live how it draws, moves or deletes things, creates a project with several sheets, inserts symbols from the library and builds circuit diagrams. It can also check the diagram itself (project check, open connections, connection, device and terminal lists). Every change can be undone with **Ctrl+Z**.

1. Tick **Settings › MCP interface**. KatieCAD then shows you the connection details.
2. Connect your assistant. For Claude Code the finished command is in the clipboard. For Claude Desktop you enter the bridge `tools/katiecad_mcp_bridge.py` (the path is in the connection details).
3. You can open the connection details again at any time under **Settings › MCP connection details…**.

The interface can only be reached from your own computer and is protected by a secret token. Do not share the token, because anyone who knows it can change your drawing. With the tick off, nothing runs.

## 4. View, snapping and the input line

### Navigating with the mouse

- **Mouse wheel:** Zooms towards the mouse pointer.
- **Hold the right mouse button and drag:** Pans the view. A short right click opens the context menu.
- **Double click with the middle or right button** (or key **G**): Shows the whole drawing (zoom extents).

### Drawing precisely: snap, grid and ortho

You switch these aids on and off in the status bar or with a key:

- **Object snap (F3):** The pointer snaps to end points, mid points, circle centres, intersections, quadrant points, perpendicular points and the nearest point of an object. In 3D it applies to body corners, edge midpoints and centres.
- **Show grid (F7):** Shows a dot or line grid.
- **Grid snap (F9):** The pointer snaps to the grid points.
- **Ortho (F8):** Restricts lines and cable ducts to horizontal and vertical, also in the 3D view.

### The input line

The input line is below the drawing area. It is always ready for typing as long as no other input field is active.

- **Coordinates:** Type `x,y` (for example `100,50`) and confirm with Enter. With `@dx,dy` you enter a point relative to the last point.
- **Commands:** Type the short command and confirm with Enter. Common commands are:
  - `L` line, `CIRCLE` circle, `REC` rectangle, `T` text
  - `M` move, `CO` copy, `RO` rotate, `AR` array, `STR` stretch
  - `TR` trim, `BR` break, `O` offset, `F` fillet
  - `ZG` zoom extents, `U` undo
  - `B` create block, `I` insert block, `X` explode block

You see all commands with their short forms under **Help › Keyboard shortcuts and commands**. The commands also exist in German.

### Cancelling and finishing

- **Esc** cancels the current operation and switches back to the **Select** tool. For wall, room, floor/ceiling, roof and cable duct, the first Esc only discards the input you have started. Only the second Esc switches back to Select.
- **Enter** in the empty input line or a **right click** finishes a tool such as polyline, wall or room.

## 5. Drawing

Choose a tool in the toolbar or in the **Insert** menu. Then you click points in the drawing or type coordinates in the input line. The hint in the status bar tells you what the tool expects next.

### Line, polyline, circle, arc

- **Line:** Click the start point and the end point. The tool stays active, so you can draw the next line right away. Esc ends it.
- **Polyline:** Click several points one after the other. Enter or right click ends it. A click on the start point closes it.
- **Circle:** Click the centre, then click the radius or type it in the input line.
- **Arc:** In the toolbar you choose the type. With **Center-Start-End** (default) you click the centre, the start point (it determines the radius) and the end point; the direction follows the mouse. With **3 points** you click the start point, a point on the arc and the end point.

### Rectangle, ellipse, spline

- **Rectangle:** Click two opposite corners.
- **Ellipse:** Specify the centre, the end of the first axis and then the length of the second semi-axis.
- **Spline:** Place control points one after the other. The curve runs smoothly through all points. Enter or right click ends it, a click on the start point closes it.

### Text

Choose the **Text** tool, click the place and enter the text in the dialog. There you also set text height, angle and font. A double click on an existing text opens the dialog again.

### Dimensioning

The menu **Insert › Dimension** contains:

- **Linear dimension:** Click two points, then the position of the dimension line.
- **Radius dimension** and **Diameter dimension:** Click a circle or arc, then the position of the dimension text.
- **Chain dimension:** Like the linear dimension. After that one click per further point is enough, and each new dimension starts at the last point.
- **Angle dimension (3 points):** Vertex, point on the first leg, point on the second leg, then the position of the dimension arc.
- **Angle dimension (2 lines):** Click both lines, then place the dimension arc.

With a double click on a dimension you change the displayed text, the text height, the font, the arrow shape and the decimal places. In the field *Displayed text* you can write your own text. The character `<>` stands for the measured value there. *Restore measured value* shows the real value again.

### Hatching

Choose **Insert › Hatch selection**, then pattern, spacing and angle. Then click inside an enclosed area: KatieCAD finds the smallest area around the click point and hatches it. You can click several areas one after the other. Esc or right click ends the tool. If a closed outline is already selected, it is hatched instead.

### Inserting pictures and logos

- **Picture:** With **File › Import…** you insert a photo or a graphic (PNG, JPG, BMP, GIF, TIFF). The picture is stored in the drawing; afterwards you no longer need the original file. You change the size at the yellow corner grip. Moving, rotating and mirroring work as with other objects.
- **Logo field:** With **Insert › Logo field** you draw a frame with two corner points. A double click on the frame opens a file dialog; the chosen picture is fitted in, the aspect ratio is kept. You change size and position like those of a rectangle. On the screen the frame is very thin, and it is not printed.

## 6. Selecting and editing

### Selecting objects

With the **Select** tool you mark objects:

- **Click** an object to select it. Further clicks add objects to the selection.
- **Drag a window:** If you drag from left to right, only objects that lie completely inside the window are selected. If you drag from right to left, all objects that the window touches are selected.
- **Ctrl+A** selects everything. **Esc** clears the selection.
- **Edit › Quick select** (command `QSELECT`) selects all objects with a given object type, layer, colour or line type. Several conditions apply together.

Selected objects show yellow grips. If you drag a grip, you change the object directly. For lines, object snap and ortho work while doing so. A double click on an object opens its edit dialog.

### Move, copy, rotate

First select the objects. Then you find everything in the **Edit** menu and in the right-click menu:

- **Move (base point):** Click a base point on the object and then the target point. You can also type a distance.
- **Copy:** Like move, but the original stays. **Copy with base point** and **Copy precisely** place several copies one after the other; Esc ends.
- **Duplicate** (Ctrl+D): Creates a copy with a small offset.
- **Rotate…:** Click a base point, then specify the angle.
- **Scale** (command `SCALE` or `SC`): Click a base point, enter the factor (for example `2` or `0.5`). Blocks are scaled with their size. Electrical elements with a fixed size (junctions, cross references, masks, terminals) keep their size and only move to the new position.
- **Mirror** (command `MIRROR` or `MI`): Click two points of the mirror axis, then decide whether the originals are deleted. Texts stay readable.
- **Array…:** Creates many copies in a regular pattern.
- **Cut, copy, paste:** Ctrl+X, Ctrl+C, Ctrl+V. The clipboard also works between sheets.

The **manipulator** (Edit › Manipulator on/off, command `MANIP`) shows a set of axes on the selection. Click the red X arrow or the green Y arrow and the object moves only along that axis. You can also type the distance. The yellow square moves freely.

### Changing shapes

- **Stretch** (command `STR`): Drag a window from right to left over the points that are to be moved. Then click base point and target point. If you have already selected the objects with such a window, it continues directly with the base point.
- **Trim** (command `TR`): Objects selected beforehand are the cutting edges; without a selection, all visible objects are. Then click the piece that is to be removed. Enter, right click or Esc ends.
- **Break** (command `BR`): Click the object at the first break point, then click the second break point. The piece in between is removed.
- **Offset** (commands `OFFSET` or `O`): Enter the distance, click the object, then click the side on which the parallel copy is to be created. This works with lines, circles, arcs, rectangles and polylines.
- **Change length** (command `LENGTHEN`): Click the line near the end that is to change. Then click the new end or type `+5` (lengthen by 5), `-5` (shorten by 5) or `=50` (set the length to 50).
- **Fillet** (command `FILLET` or `F`) and **Chamfer** (command `CHAMFER`): Enter the radius or distance, then click two lines. You can also click a rectangle or a polyline: a click on a corner treats only this corner, a click on an edge treats all corners. If the rounding is not possible (for example with parallel lines), KatieCAD tells you.
- **Align:** Under **Edit › Align** there is **Align at two points** (as in AutoCAD) as well as aligning several objects to the left, right, top or bottom edge or to the centre.

### Changing properties

- **Properties** (Ctrl+1 or **Edit › Properties…**): Opens a window for the current selection with layer, colour, line type and line weight, and for texts also text height, angle and font. Different values show as *VARIES*. A change applies immediately to all selected objects.
- **Match properties** (command `MA`): First click the source object, then the target objects one after the other. Layer, colour, line type and line weight are transferred, for texts also height and font.
- **Draw order:** What lies on top of what you set under **Edit › Draw order** (Bring to front, Forward one, Backward one, Send to back).

### Find, replace and measure

- **Find and replace** (Ctrl+F): Enter the search text and the new text and choose the scope: *Current sheet*, *Whole project* or *Selection only*. KatieCAD lists all hits with sheet, object type and field. A double click on a hit jumps to the object. Texts, dimension texts, cross references, masks, terminals, cables, pins and block attributes are searched. *Replace selection* changes only the marked lines, *Replace all* changes all. Changes in the open sheet can be taken back with Ctrl+Z; changes in other sheets are saved immediately (KatieCAD asks first).
- **Measure** (commands `MEASURE` or `DI`): Click two points. The status bar shows distance, dX, dY and angle. Esc ends.

### Undo and redo

**Ctrl+Z** takes back the last step, **Ctrl+Y** restores it. In a project this applies to each sheet separately.

## 7. Layers, colours, lines and fonts

### Layers

A layer is a level on which objects lie. Layers help you keep an overview: you can hide layers and give each one a colour and a line weight.

- **Manage layers:** The **Layers…** button in the toolbar opens the layer window. There you create layers, rename them and set colour and weight.
- **Change the layer of an object:** Select objects and choose another layer in the layer list of the toolbar. The current layer for new objects stays unchanged.
- **Purge:** The *Purge* button in the layer window deletes all layers that no object uses. Layer 0 and the current layer stay. KatieCAD asks first and shows a list.
- **Take over layers:** *Take over from file…* copies the layers with colour and weight from another drawing or a project.
- **Template:** *Save as template* remembers all layers of the current drawing for new drawings. *Reset template* restores the standard layers. Existing files are never changed by this.

### Colour and line weight

- In the toolbar you set colour, line type and line weight for new objects.
- **By layer:** If colour or weight is set to *By layer*, new objects take the value of the layer. If the layer colour changes, all objects on it change with it. This is the default setting.
- **Colour picker:** Wherever you choose a colour, the KatieCAD colour picker opens. It has three tabs: **RAL** (RAL Classic palette, entry of the four-digit RAL number), **Colour field** (hue, saturation, brightness, hex value or red/green/blue) and **ACI** (AutoCAD colour index 1 to 255). The RAL values are screen approximations.

### Fonts

- By default the usual fonts of your computer are available.
- **Standard lettering:** The fonts **ISO** and **ISO italic** are built into KatieCAD (stroke font modelled on ISO 3098). They look the same on every computer and in the PDF and do not have to be installed anywhere.
- **Your own fonts:** Under **Settings › Manage fonts…** you choose additional fonts that are installed on your computer. They then appear in the font list. In the PDF they are embedded.
- **DXF export of the ISO font** (Settings): *As text* writes normal DXF text with the text style ISO, which stays editable in other programs. *As lines* looks the same everywhere, but it is no longer text.

## 8. Files: saving, import and export

### The file dialog

KatieCAD has its own file dialog that looks the same on all systems. On the left are the places (Home, Desktop, drives), in the middle the folder list. A double click opens a folder or a file. At the top is the path line: you can type a path there and jump to it with Enter. The arrow ↑ goes to the parent folder. At the bottom you choose file name and file type. *New folder* creates a folder. If a file with that name already exists when saving, KatieCAD asks before replacing it.

### Open and save

- **File › New:** Opens an empty drawing in a new tab. If a project is open, KatieCAD closes it after asking.
- **File › Open…:** Opens `.kdraw`, but also `.dwg` and `.dxf` as a drawing of its own. You can also open a file with a double click in the file explorer.
- **File › Save** (Ctrl+S): Saves. If the drawing has no file yet, you are asked for the name. In a project, Ctrl+S saves the whole project.
- **File › Save as…** (Ctrl+Shift+S): Saves under a new name. You can choose `.kdraw`, `.dxf` or `.dwg`. After that, Ctrl+S continues to save in this format.

Note on DXF and DWG: These formats know neither KatieCAD block definitions with attributes nor layouts in the KatieCAD sense. What they cannot contain is lost when saving in that format. KatieCAD shows you what was affected. That is why you should also save the complete drawing as `.kdraw`.

### Backups

- **File › Keep backup file (.bak)** (on by default): When saving, the previous version stays next to the file as `<filename>.bak`. To get it back, copy the `.bak` file and remove the ending `.bak`.
- **File › Autosave…:** Stores a backup at an adjustable interval (default 10 minutes, 0 = off) if there are unsaved changes. The original file is never touched. After a crash, KatieCAD asks at the next start whether the backup should be restored. Then save it under a name.

### Importing

**File › Import…** inserts content into the **current** drawing:

- **DWG and DXF:** KatieCAD asks whether the file is to be opened as a new drawing or inserted into the current one. Afterwards the view zooms to the drawing. The model space goes into the model area, every layout (paper space) is taken over as its own layout with paper size and viewports; a file that contains only layouts is opened too. 3D faces (3DFACE, MESH) become 3D bodies, connected faces one body. DWG import works without any extra program. If a DWG file is not read cleanly, save it in the source program as DXF or as a newer DWG (R2013 or R2018).
- **.kdraw:** Objects, layers and block definitions with their attributes are taken over. Block names that already exist stay unchanged.
- **PDF:** One page of the PDF is read as vector geometry, not as a picture. You choose the page and a scale factor (1 = paper size; for a 1:50 plot you enter 50). Layers from the PDF become KatieCAD layers. Scanned pictures, hatch patterns and dashed line types are not taken over.
- **Pictures:** See chapter 5.

### Exporting

- **File › Export…:** Writes the drawing as DXF, DWG or `.kdraw`. The open drawing keeps its own file. For DXF and DWG a dialog asks what is exported: the **model area**, one or more **layouts**, or both. Layouts are written as real paper-space layouts (sheet size, frame, texts; viewports are stored as geometry as when printing), 3D bodies as MESH (DXF) or 3DFACE (DWG).
- **DWG export:** Works without any extra program. If the drawing contains 3D bodies or layouts, KatieCAD writes format R2000 (AC1015), because only that one holds 3D faces and a paper space; otherwise R2018. A DWG can carry one layout in paper space; KatieCAD places further layouts as sheets next to the model and tells you after the export. The writer does not know all element types: ellipses, splines and arc polylines are taken over as lines and arcs, hatches only as an outline. After the export KatieCAD shows what was affected. For important hand-ins also export as DXF and check it in the target program.
- **Export project as DWG / DXF…** (Project menu): Places all sheets side by side in one file, as when printing.
- **PDF and paper output:** See chapter 10.
- **Lists:** See chapter 13.

## 9. Projects and sheets

A **project** combines several drawing sheets. It consists of a folder with a project file (`.kproj`), one file per sheet and a folder `Bloecke` for block files. The sheet files are always named `<sheet number>_<sheet name>.kdraw`. If you rename, move, delete or duplicate a sheet, KatieCAD renames the files automatically and adjusts references (XREFs) between the sheets.

### Creating and opening a project

Everything is in the **Project** menu:

- **Create project…:** Choose name and location. The first sheet is created.
- **Open project… / Save project / Close project / Rename project… / Delete project…**
- **Project properties…:** Here you enter plant, customer, order number, drawing number, company, drawn/checked by, date, revision and the revision table. You also choose the **company logo**. This data appears automatically in the title blocks of all sheets.
- **Match file names in project:** Renames files of older projects according to the scheme `<sheet number>_<sheet name>.kdraw`.

### Working with sheets

- In the **side bar** you change the sheet with one click. The current sheet is saved automatically.
- **New sheet** and **Duplicate sheet…** are in the Project menu.
- **Sheet properties** (key F2, double click on a sheet or right click › *Sheet properties…*): Here you enter sheet name, **installation location** (for example "Distribution UV1"), the **type of sheet** (circuit diagram, rack view, overview, layout or custom text) and a description. Installation location, type and description appear in the title block and in the table of contents.
- With **Ctrl** or **Shift** + click you select several sheets. You move them with the arrow keys or delete them with "−".
- Below the sheet list you set what appears when you change sheets: *Last used*, always the *Model area* or always the *Layout area*.

### Working without a project

You can also use a single drawing without a project (**File** menu). Everything in this manual applies there too; only project functions such as sheet list, documentation and project check do not exist.

## 10. Layout, title block and printing

### Model and layout

In the **model** (menu **View › Model**) you draw at full size. The **layout** (**View › Layout**) is the sheet of paper on which you assemble the drawing for printing.

- **Place viewport** (**Insert › Place viewport**): Creates a viewport on the layout that shows a part of the model at its own scale. A double click on the viewport activates it; then you can zoom and pan inside it. A double click outside leaves it again.
- A sheet can have **several layouts** (for example A0 and A1).
- A viewport can also show a **3D view** (see chapter 15).

### Frame and title block

**Insert › Frame + title block…** places the sheet border and the title block from a template on the layout. The fields of the title block (page, number of pages, sheet name, project name, date, scale, format, customer, drawn by, revisions …) fill in automatically.

**In a project:**

- The data comes from **Project › Project properties…** and from the sheet properties.
- The sheet format follows the chosen layout format.

**Without a project:**

- You can fill in all fields by hand. Double click the title block or choose right click › *Edit attributes*. Only sheet format and scale stay automatic.
- When inserting, date and page get a start value once. You can change both.
- If you later open the same sheet through a project, the project fields are overwritten with the project values again. Fields that do not come from the project stay.

### Company logo

The supplied title blocks have a frame for your logo in the *Company* field.

- **Single drawing:** Double click the frame, then choose the picture in the file dialog. A right click on the title block offers *Choose logo* and *Remove logo*. You can also set the logo in the **Attributes** dialog of the title block (double click the title block) in the row *Company logo* with *Choose picture …* or *Remove*. In a project that row only shows a note that the logo comes from the project properties.
- **Project:** Choose the logo once under **Project › Project properties… › Company logo**. It then applies automatically to all sheets and report pages with such a title block. In a project, a double click on the frame opens the project properties.

Title blocks that you inserted before this function do not have a logo frame yet. In that case insert the title block again with **Frame + title block…**.

### Your own title block templates

Title blocks are normal drawings (`.kdraw`) in the folder `title_blocks`. With **Insert › Save drawing as title block template…** you create a new template from a drawing. The zero point of the template is the lower right corner of the sheet border. The field names are listed in `title_blocks/README.md`. **Help › Check title block fields…** shows which fields a title block knows.

### Printing and PDF

- **File › Print…** (Ctrl+P) prints the current sheet, **Project › Print project…** several sheets into one file. In the dialog you choose:
  - **Layout** (sheet, scale as in the viewports) or **Model** (fit to sheet).
  - The **sheet format**.
  - **Black & white** (recommended) or **Color** (with the layer colours).
  - Whether the **viewport frames** are printed too.
- Then you click **Preview**, **Save PDF…** or **Print**.
- If a sheet has several layouts, each layout goes onto a page of its own. Empty layouts are left out.
- In the PDF the KatieCAD layers are PDF layers. In a PDF program you can show and hide them.

## 11. Blocks, attributes and external references

### Blocks

A **block** is a group of objects that you insert several times as one unit. Everything about it is in the **Blocks** menu.

- **Create block** (command `B`): Select objects, enter `B`, click the base point, choose name and location. The base point is the insertion point later.
- **Insert block/device** (command `I`, Ctrl+B): Opens the block browser. With a double click on a block you place it in the drawing.
- **Explode block** (command `X`): Breaks a block into its individual parts again.
- **Save block/device to file / Load block/device from file:** Blocks are normal `.kdraw` files.

With **View › Block browser bar** (or the button *Dock as bar*) you dock the block browser on the left or right of the drawing area. The browser also shows the supplied symbol library with the basic symbols for circuit diagrams (contacts, pushbuttons, fuses, circuit breakers, coils, motors, measuring instruments …) and the folder `Bloecke` of your project.

With *Add folder…* you add more folders to the block browser. With *Remove folder* (button in the dialog or right click on the folder, also in the bar) you take them off the list again. The files on the disk are kept. This works for whole folders you added yourself; the symbol library, your own blocks and the project blocks always stay in the list. If you later save a block in a removed folder, the folder appears again.

You can also open a block as a drawing and edit it (File › Open). The zero point of the drawing is then the insertion point of the block. Save writes the block file again.

Texts in blocks are never upside down. If a block is rotated so that a text would be upside down, KatieCAD turns the text back and keeps it readable.

### Attributes

An **attribute** is a text field in the block whose value can be different for each inserted block (for example the device designation).

1. Draw the symbol and add the attributes with **Blocks › Define attribute…** (command `ATTDEF`).
2. Select symbol and attributes together and create the block.
3. When inserting, KatieCAD asks for the values.
4. Later you change them with **Blocks › Edit attributes…** (command `ATTEDIT`) or with a double click on the block.

### Variants

A block can have several **variants**, for example a socket in four orientations.

1. Create the block with the first variant.
2. Draw the further variant and select it.
3. Choose **Blocks › Add variant to block…**, click the base point, choose the block file and enter a variant name.

When inserting and later in the edit dialog you choose the variant in the **Variant** field at the top. Attribute values are kept when you switch.

### External references (XREF)

With a **reference** you place another drawing underneath the current one, for example a floor plan under an installation plan, without copying it. If the source file changes, the reference updates by itself.

Open **Blocks › External references (XREF)…**. There you find:

- **Add…:** Choose a file (`.kdraw`, `.dxf` or `.dwg`) and click the insertion point.
- **On / Off:** Switches the reference on or off (also by double click on the row).
- **Update:** Reads the file again.
- **Change path…:** Points to another file, for example after moving it. If the file is missing, the window says "File missing".
- **Remove:** Deletes the reference.

The reference is only displayed and not edited, but object snap snaps to it. It also appears in DXF, DWG and PDF. If the source file contains 3D bodies, they appear in the 3D view at the place of the reference. The menu **3D › External reference (XREF3D)…** inserts a reference directly in the 3D view.

## 12. Electrical: drawing circuit diagrams

All electrical tools are in the **Electrical** menu and in the red toolbar. Electrical objects automatically land on layers of their own: **E_DEVICES** (devices), **E_LINES** (wires, junctions, cross references), **E_CABLE** (cables), **E_CLAMPS** (terminals) and **E_PIN** (single pins).

### The building blocks

- **Pin** (`PIN`): A connection point with a label (for example `1`, `2`, `A1`). Wires end here.
- **Device mask** (`MASKE`): The labelling field of a device with the fields **IND** (device designation, for example `K1`), **MAN** (manufacturer), **TYP** (type) and **PER** (name). The field **REF** fills in by itself.
- **Junction** (`VERBINDUNG`): A corner, a T-junction or a crossing. In the dialog you tick the directions (north, west, east, south) in which a wire is connected (at least two). With "With dot" the junction is electrically connected. A crossing without a dot is just a crossover.
- **Cross reference** (`QV`): An arrow that carries a current path on to another sheet. The same text means: belongs together.
- **Terminal** (`KLEMME`): A terminal block terminal with two connections (top and bottom) and the fields IND (terminal strip), MAN, TYP, PER and NUM (number).
- **Cable** (`KABEL`): A horizontal line with a label. Where a vertical wire crosses it, a core mark (L1, L2, L3, N, PE …) appears automatically.
- **Coordinate grid** (`FELD`): A column-and-row grid of the sheet so that references can be given as "sheet/column/row". In the dialog you choose DIN A4, DIN A3 or your own values.
- **Function text** (`FTEXT`): A multi-line text that describes what the devices and terminals behind its insertion point are for. A device or terminal belongs to the nearest function text on the same sheet that lies to its left or directly above it. The text appears in the device list and in the terminal plan in the column *Function*.

In the dialogs of devices, terminals and cables you can untick **show** for every text field. Then the text does not appear in the drawing but is kept for the lists. You can move the labels freely at the yellow grip. *Reset text positions* in the right-click menu restores the default position.

### Using ready-made symbols

In the block browser (**Blocks › Insert block/device…**, command `I`) you find the symbol library. A double click inserts a symbol. Mask and pins are already prepared. When inserting, KatieCAD asks for designation (IND), manufacturer (MAN), type (TYP), name (PER) and the pin names.

### Creating your own device

1. Draw the symbol with lines, rectangles and so on and place the **pins** on it.
2. Place a **device mask** next to it. Choose the kind: **main device** (for example a coil) or **auxiliary device** (for example an auxiliary contact).
3. Select symbol, pins and mask **together**. The selection window must also contain the text of the mask completely.
4. Choose **Electrical › Create device from selection…**, click the base point and give it a name.
5. Insert the device with **Insert block/device** (command `I`) or **Load block/device from file…**.

Devices with the **same designation (IND)** belong together: The main device shows the sheets of all auxiliary devices in REF, an auxiliary device shows the main device. So you can have, for example, a coil `K1` on sheet 3 and its contacts `K1` on sheets 5 and 6. Each device may contain only one mask. For devices with several contacts you create each contact as an auxiliary device of its own.

### Wires

- **Automatic:** If two connection points (pins, junctions, terminals, cross references) lie exactly on a horizontal or vertical line and their directions match, the red wire is created by itself. It disappears when you remove one of the points.
- **By hand:** Choose the **Wire** tool (`LEITUNG`) and click two connections one after the other.
- **Interrupting a wire:** If you place a pin, a device, a terminal or a junction on an existing wire, the wire is interrupted there and connected.
- **Protective conductor:** If a point of a connected wire network is labelled **PE** or **PEN**, all automatic wires of this network are drawn: dashed for PE, dash-dot for PEN.
- A double click on a junction changes directions and dot.

If a wire is not created, check that the connection points lie exactly one below the other or next to each other. With object snap (F3) switched on you hit them exactly.

### Cross references across several sheets

At the end of a wire place a **cross reference** (type *outgoing* or *incoming*, direction, text for example `L1`) and on the other sheet one with the same text. The target (sheet/column/row) appears automatically.

- **Chain over several sheets:** With the same name an outgoing arrow points to the incoming arrow of the next sheet and an incoming one to the outgoing one of the previous sheet. So `L1` runs from sheet 1 via 2 and 3 to 4 without your having to write `L1.1`, `L1.2` ….
- **Handover / external:** Cross references that deliberately stay without a counterpart (for example a supply) you mark in the cross reference dialog with *Handover / external*. They do not appear in the project check.
- **Texts:** Designation and target have separately adjustable heights and can be moved at the yellow grip.

### Placing terminals and cables

- **Terminals:** Place the terminals next to each other. **NUM** counts up by itself the next time. You only have to enter the terminal strip (IND) at the first terminal of a row; the terminals to its right take it over. Under *Appearance* you choose a circle or a rectangle with a number. Rectangles at a spacing of 5 mm form a flush terminal strip.
- **Cables:** Place the cable with two clicks (start, end) across the vertical wires. CAB is the identifier of the cable (for example `W1`). The end can be extended at the grip.

### Single-pole representation

If you draw the same device once multi-pole (circuit diagram) and once single-pole (for example distribution plan), tick **Single-pole representation** in the dialog of the single-pole symbol. A symbol marked like this is not counted in lists, net, cross references and project check. Give the single-pole symbol the same designation (IND) as the multi-pole one. In the field **Number of poles** you enter for example `3` or `3+N`; it stands above the designation.

A device that is drawn only single-pole appears in no list, unless you tick **Evaluate single-pole representation** in the documentation dialog. If you draw the same device multi-pole and single-pole, leave this box unticked, otherwise it appears twice.

### Contact mirror

In the device dialog you choose under *Appearance*: reference list, contact mirror to the right of the symbol or (for relays) below it. KatieCAD determines the contacts from the auxiliary parts with the same designation. It recognises normally open, normally closed and changeover contacts from the pin labels (13/14, 21/22, 11/12/14 …). You move the contact mirror at the yellow grip.

### Checking the project

**Project › Check project…** examines all sheets for common errors: duplicate main devices and cables, auxiliary parts without a main device, duplicate terminals, cross references without a counterpart, with more than two occurrences or the same arrow type, and open terminal connections. A double click on a finding jumps to the place.

## 13. Creating lists and documentation

### Creating documentation

**Project › Create / update documentation…** automatically creates sheets in the project from your circuit diagrams, in DIN A4 or DIN A3:

- **Cover sheet** and **table of contents** (in front of the drawing sheets).
- **Device list**, **terminal plan** and **cable plan** (behind them).
- **PLC list:** The I/O list of all PLC modules. Every block with the attribute `SPS` = `DI`, `DO`, `AI` or `AO` counts as a PLC module (the symbols from "10 PLC" have it).
- Further lists that you switch on in the dialog: **connection list**, **parts list**, **cross reference list**, **potential overview**, **connector overview**, **label list** and **revision overview**.

In the dialog you choose the sheets you want, the title block template, the font of the documents (default Arial, selectable for example ISO) and the sheet format. The report sheets are created completely anew on every run. Changes that you make in them by hand are lost. Your own drawing sheets stay unchanged. The project data (plant, customer, company …) are changed only under **Project › Project properties…**; the dialog uses them for the cover sheet and title blocks.

### Where does the data come from?

The lists are created from the masks (IND, MAN, TYP, PER), the terminals, the cables and the wires between them. Locations are given as sheet/column/row. In the lists the columns are called: *ID* (IND), *Manufacturer* (MAN), *Type designation* (TYP) and *Rating* (PER).

- **Manufacturer (MAN):** Appears in the device list, terminal plan, cable plan and parts list. In the parts list the MAN field of the device applies first; if it is missing, the manufacturer from the parts catalogue.
- **Parts catalogue** (**Project › Parts catalogue…**): Here you assign manufacturer, order number and description to each TYP. *Take over types from drawing* enters all TYP values found; you only add the details. The parts list takes them over automatically.
- **Installation location:** The column *Installation location* appears in the device, terminal and cable lists as soon as at least one sheet has an installation location. The same designations at different installation locations count as different devices.
- **Function:** The column *Function* comes from the function texts.

### Numbering devices automatically

**Project › Number devices automatically** (command `AUTONUM`) assigns designations to devices that only have a prefix (`-K` or `K?`): `-K1`, `-K2` … The numbers continue after the highest one already assigned. Numbers that have already been assigned never change. You choose whether the whole project or only the current sheet is numbered.

### The terminal plan

- Each terminal strip (per installation location) starts on a sheet of its own. Long strips continue on following sheets.
- The columns are: terminal strip, installation location, type, connection top, terminal (NUM), bridge, connection bottom and sheet/column/row.
- Terminals of the same strip that you connect directly at the top or bottom count as a **bridge**. The column *Bridge* appears only if there is at least one bridge.
- If a terminal is connected to a potential bar (for example PE or N), only the potential name appears under "Connection".

### Exporting lists

**Project › Export lists…** saves lists outside KatieCAD. You choose the lists you want (the number in brackets is the number of rows) and in the save window the file format:

- **Excel** (`.xlsx`): One worksheet per list.
- **OpenDocument spreadsheet** (`.ods`): For LibreOffice, one sheet per list.
- **OpenDocument text** (`.odt`): A text document with a heading and a table per list.
- **CSV:** One file per list, semicolon-separated, UTF-8.

You need neither Excel nor an extra library for this.

### Adjusting the columns of the lists

Copy `report_templates/geraete.example.json` and rename the copy to `geraete.json`, `klemmen.json`, `kabel.json` or `inhalt.json`. Then you can change columns. More about this is in `report_templates/README.md`.

## 14. Planning buildings

The building tools are in the **Insert** menu and in the **Building** toolbar. They work in the 2D floor plan and partly directly in the 3D view as well.

### Walls

1. Choose **Insert › Wall (building)…**.
2. Enter the **wall thickness** and the **position of the drawn line** (wall centre, left or right edge) as well as the **wall height** (default 2500 mm).
3. Click the corner points one after the other. You can also type coordinates or length and angle.
4. Enter or right click ends the wall. A click on the start point (or typing `S`) closes a room.

Walls lie on a level of their own called "Wände" (walls). A double click on a wall opens its properties: thickness, position of the line, height and **hatching** (none, diagonal 45°, cross or solid).

- **Join walls:** Choose **Join walls**, then click two walls one after the other. They are joined at their nearest ends into one wall with a clean mitred corner. Alternatively select two walls and choose right click › *Join walls*.
- **Close wall:** Click the same wall a second time (or right click › *Close wall*).
- **T-junction:** If a wall ends at another one, it is extended or shortened to its centre line.
- If walls touch or overlap, they automatically form a common outline.
- With **Esc** you discard the wall you have started.

### Doors, windows and openings

- **Door in wall / Window in wall:** A properties window appears first; its values apply to all following clicks. Then you click on the wall. The object aligns itself with direction and thickness of the wall, and a door cuts the gap in the wall.
- **Door models:** Single leaf, double door, double door with larger leaf, roller shutter and sliding door.
- **Wall opening:** Like a window, only without a glass pane.
- You can select, move, copy, mirror, rotate and delete doors and windows like all objects. With the end grips you change the width.
- A double click opens the properties: width, height, for windows the height above floor, for doors the ticks *Hinge on the other side* and *Door opens to the other side of the wall*.

### Rooms

Choose **Insert › Room** and click the corners of the room one after the other (also L- or U-shaped, best with object snap on the inner corners of the walls). A click on the first point or Enter closes the room. Then you enter room number and name. KatieCAD calculates the **area in m²** automatically. Only the lettering is visible. A click on the lettering shows the box with corner grips with which you change the size of the room.

### Storeys

Walls, doors, windows, openings, floor and ceiling have the field **Storey** in their dialog (0 = ground floor). Storey 1 starts at the top of the ceiling above storey 0, storey 2 at the ceiling above storey 1 and so on.

**View › Storey…** opens a window: *All* shows all storeys. With *Storey n* you see only the components of this storey, and new components are created on it. The ceiling above the storey is hidden so that you can see into the interior. With **Dock** you turn the selection into a bar next to the drawing area. In the layout the choice applies to the active viewport.

### Floor, ceiling, roof and stairs

- **Floor / ceiling** (**Insert › Floor / ceiling…**): Enter type, thickness and height and click the corner points as with a room.
- **Roof** (**Insert › Roof…**): Enter roof pitch, eaves height and storey. With *Pointed roof* the roof runs up to the ridge; otherwise you enter a roof height. Then click the corner points of the roof outline. A rectangle becomes a hipped roof. With **gable edges** (edge numbers, for example "2, 4") you create a gable roof. In the 3D view the roof cuts off the walls below it. Not yet included are roof overhang, dormers and roof windows.
- **Stairs** (**Insert › Stairs…**): Choose the type (straight, L-shaped, U-shaped or spiral) and enter stair width, storey height, number of risers, tread and construction. Then click the starting point and the direction of the flight. Optional are railings, stringers, a break line and an automatic opening in the ceiling.

A double click on floor, ceiling, roof or stairs changes all values.

### Cable ducts

- **Cable duct** (**Insert › Cable duct…**): Enter width (in 3D also height) and the position of the drawn line and click the points one after the other. Cable ducts lie on the layer "CD". In 2D a flat duct is created, in the 3D view a body.
- **Duct hatch:** In the duct dialog you choose *None*, *Diagonal*, *Cross hatch*, *Solid fill* or *Translucent*. The translucent hatch fills the duct very lightly in the colour of its layer, in 2D, in the 3D view, in the layout and in the PDF. In 3D only this hatch has an effect. For existing 3D ducts, switch it on and off with a right click › *Cable duct: translucent hatch*. It is not written to DXF and DWG.
- **Connecting ducts with the object snap (2D and 3D):** If object snap (F3) and the mode *Midpoint* are on, the point snaps to the middle of the end of another duct as soon as the mouse is on that end. If the new piece would only just miss the middle, it stays straight and snaps to the centre line. With the mode *Perpendicular* you place branches straight on the centre line. If you snap to the start of the run you are drawing, the frame closes with flush corners. Other objects close to the mouse take precedence.
- **Join cable ducts:** Click two ducts one after the other. KatieCAD creates the matching connecting piece: connector, elbow or T-piece.
- **Cable duct, cabinet:** The same tool in the *Control cabinet* bar draws the corners and branches without overlap, in 2D and in the 3D view. At corners the horizontal duct runs through, the vertical one ends at its edge.

## 15. 3D view and control cabinet

The 3D view shows your drawing as a wireframe. You switch it on and off with the cube icon, with **3D › 3D view on/off** or with the command `3D`. Your 2D drawing lies flat on the ground plane. 2D tools such as arc, ellipse, spline, trim, break, offset and the electrical tools are locked in 3D.

### Moving the view

- **Drag with the middle mouse button:** Rotates the view.
- **Drag with the right mouse button:** Pans the view.
- **Mouse wheel:** Zooms.
- **Double click with the middle button:** Shows everything.
- **View cube** (top right): A click on a face sets the standard view (Top, Front, Left …). The cube always shows the actual orientation of the view (in an exact front view only the front face), the faces not shown are reached via the right-click menu or the balls. The view is aligned exactly to that direction. A **right click** on the cube opens a menu with all views (Top, Bottom, Right, Left, Front, Back) and the four 45° (isometric) views; your choice jumps there exactly. Each ring carries a **ball** at the top, bottom, left and right: a click on it takes you exactly to the Top, Bottom, Left or Right view; the names are printed on the faces.
- **Rings of the view cube**: The two rings around the cube turn the view: drag the **horizontal ring** to turn around the vertical axis and the **vertical ring** to tilt the view; the ring follows the mouse pointer. A plain click on a ring turns in steps (90° or 45°).
- The icons at the top of the 3D area switch view cube, perspective and grid on and off and set the isometric view.

### Creating bodies

Choose a body (box, cylinder, cone, pyramid, sphere) in the bar or in the **3D** menu. First click the face on which the body is to stand. Then type the dimensions in the input line and confirm with Enter:

- Box: `length,width,height` (for example `600,400,200`)
- Cylinder and cone: `radius,height`
- Pyramid: `corners,width,depth,height`
- Sphere: `radius`

You can also draw a shape in 2D (rectangle, circle, closed polyline), select it in 3D and drag the blue Z arrow up or down. This creates a body ("pulling up"). With the **Hole / bore** tool you cut holes into bodies.

With the normal drawing tools you draw directly on faces in 3D: Move the mouse over a body, the face under the cursor is highlighted in blue, and the first click draws on this face.

### Editing bodies

- **Manipulator:** If you select a body, the arrows X (red), Y (green) and Z (blue) appear. Drag an arrow to move the body along this axis. For an exact distance, type the number while you hold the arrow and confirm with Enter.
- **Change size** (command `3DMASS`, or double click on the body): Changes width, depth, height or radius.
- **Rotate about axis…** (command `3DROTATE`) and **Round edges…** (command `3DFILLET`) are in the **3D** menu.
- **Stretch, move and copy** also work in 3D. Move and copy ask for base point and target point; both snap with object snap to corners, edge midpoints and centres.
- **3D block:** Select several bodies and choose **3D › Make 3D block**. The block is selected and moved as one unit. *Dissolve 3D block* separates it again.
- **3D block from the block browser:** A block made of 3D bodies only is inserted as a 3D block. In the 3D view it aligns itself with the face under the mouse pointer. Terminal blocks, PLC modules and other rail-mounted devices snap to a DIN rail nearby by themselves: centred, upright and right next to the neighbouring device. This also works when you drag existing blocks to the rail with the mouse or paste copies. Tall devices such as NH fuse switch strips snap flush beside the neighbouring device. Switch object snap (`F3`) off to place them freely.
- **Merge 3D bodies:** Joins at least two bodies into one. Afterwards the parts can no longer be edited individually (Ctrl+Z restores them).
- **3D dimension:** Click two points (body corners snap), then the position of the dimension line.
- **Hide hidden edges:** The button in the 3D bar shows the bodies like a solid model.

### Control cabinet, mounting plate and busbar

In the *Control cabinet* bar and in the **3D** menu you find ready-made components:

- **Control cabinet** (command `CABINET`): Click the face on which it is to stand. In the dialog you choose a standard size or free dimensions and decide whether mounting plate, rear wall, door (with handle left or right), side walls and plinth belong to it. The front points forward. With a double click you change the cabinet later.
- **Mounting plate** (command `MOUNTINGPLATE`): A plate without a cabinet. Size from the list or free. With a double click in the 3D view you open it again later and change size, thickness and position. The left edge, the lower edge and the rear stay in place, the fixing holes move to the new corners, your own bores stay.
- **Busbar** (command `BUSBAR`): A set of one to five flat copper bars (L1, L2, L3, N, PE) with adjustable profile, pole spacing and direction.
- **DIN rail** (command `DINRAIL`): Click the upper and the lower cable duct, and KatieCAD places the DIN rail centred between them.

You place mounting plate and busbar in two steps: First you click the position (the insertion point snaps with object snap), then a second window asks for depth and height relative to the click point.

### 3D in the layout

In the layout, click a viewport and switch on the 3D view there. The viewport shows the model as a wireframe and is printed to scale. Activate the viewport with a double click, then rotate it with the middle mouse button. With right click › *3D view in this viewport* you choose a standard view and switch **Hide hidden edges** and **Hide cabinet doors** on for this viewport. This way you show the same cabinet with and without a door without drawing it twice. Each viewport also has a field **Storey** of its own.

If you dimension points inside a viewport in the layout, the dimension shows the model value (not the paper measure). The value is the real length only if the view is aligned exactly to an axis. When rotating, the view therefore snaps exactly to a standard direction up to 4° away from it.

## 16. Keys, mouse actions and commands

On the Mac use **Cmd** instead of **Ctrl**. A searchable complete list of all keys, mouse actions and commands is opened by the key **F1** (**Help › Keyboard shortcuts and commands**).

### Keys

| Key | Function |
|---|---|
| Ctrl+S | Save |
| Ctrl+Shift+S | Save as |
| Ctrl+P | Print |
| Ctrl+Z / Ctrl+Y | Undo / Redo |
| Ctrl+C / Ctrl+X / Ctrl+V | Copy / Cut / Paste |
| Ctrl+Shift+C | Copy with base point |
| Ctrl+D | Duplicate (with offset) |
| Ctrl+A | Select all |
| Ctrl+F | Find and replace |
| Ctrl+B | Insert block/device |
| Ctrl+1 | Properties |
| Del | Delete selection |
| Esc | Cancel / clear selection |
| F1 | Keyboard shortcuts and commands |
| F2 | Sheet properties |
| F3 | Object snap on/off |
| F4 | Show/hide side bar |
| F7 | Show grid on/off |
| F8 | Ortho on/off |
| F9 | Grid snap on/off |
| F11 | Full screen on/off |
| G | Show everything (zoom extents) |

### Mouse

| Action | Effect |
|---|---|
| Left click | Select or pick a point |
| Left drag | Selection window (left→right: completely inside, right→left: touching) |
| Double click left | Properties of the object |
| Mouse wheel | Zoom |
| Drag with right or middle button | Pan the view |
| Right click | Context menu; while drawing: finish tool |
| Double click middle or right | Show everything |

### Important commands for the input line

| Command | Function |
|---|---|
| `L`, `CIRCLE`, `REC`, `T` | Line, circle, rectangle, text |
| `M`, `CO`, `RO`, `SC`, `MI` | Move, copy, rotate, scale, mirror |
| `AR`, `STR`, `TR`, `BR` | Array, stretch, trim, break |
| `O`, `F`, `CHAMFER`, `LENGTHEN` | Offset, fillet, chamfer, change length |
| `MEASURE`, `DI` | Measure distance |
| `FIND`, `QSELECT`, `MA` | Find and replace, quick select, match properties |
| `B`, `I`, `X` | Create, insert, explode block |
| `ATTDEF`, `ATTEDIT` | Define, edit attribute |
| `XREF` | External references |
| `ZG`, `G` | Show everything |
| `U` | Undo |
| `WALL`, `DOOR`, `WINDOW`, `ROOM` | Building tools |
| `PIN`, `MASKE`, `KLEMME`, `KABEL`, `QV`, `LEITUNG` | Electrical tools |
| `3D`, `CABINET`, `BOX` | 3D view, control cabinet, box |

## 17. Solving problems and frequently asked questions

### Drawing and editing

- **A point does not hit exactly:** Switch on object snap (F3). Alternatively type the coordinates in the input line.
- **An object cannot be selected:** Check whether its layer is hidden and whether the *Select* tool is active.
- **I did something wrong:** Press Ctrl+Z. In a project, undo applies to each sheet separately.

### Electrical

- **"Create device from selection" says the mask is missing:** The mask must be selected too. Drag the window from left to right large enough for the text of the mask to lie completely inside. If the mask is already part of an inserted block, explode the block first (command `X`).
- **A wire is not created:** The connection points must lie exactly one below the other or next to each other, and their directions must match.
- **The lists show "→ L1" or similar:** The current path ends at a cross reference without a clear counterpart or at a potential such as L1. That is intended.
- **Terminals appear without a terminal strip:** Enter IND at the first terminal of the row. The terminals to its right take it over.

### Saving and files

- **Drawing sheets are saved automatically when you change sheets.** With Ctrl+S you can save the project at any time.
- **A file is damaged or was saved wrongly:** Look next to the file for the backup `<filename>.bak`.
- **Old files:** Files in the old format (`.cadjson`, `.katieblock`, `.katieprj`) can still be opened and edited. When saving they are written in the new format; the old file stays as `.bak`.

### Display

- **Everything is too small (4K screen):** Under **Settings › Interface size** choose 150 % or 200 % and restart.
- **The display is wrong on the Mac:** Untick **Settings › Sharp display (Retina)** and restart.
- **The window causes problems (size, position, full screen):** By default KatieCAD draws its own window frame. Untick **Settings › Own KatieCAD window frame** and restart; KatieCAD then uses the normal frame of your system. Tick it again to switch back at any time.
- **The 3D view is jerky or shows errors:** KatieCAD draws 3D with the graphics card. If an error occurs, it switches to a classic display by itself. You can also switch off graphics card drawing by starting KatieCAD with the environment variable `KATIECAD_GPU3D=0`.
- **The menu bar looks different on Linux:** KatieCAD draws it itself there. If you want the standard Tk menus, start with `KATIECAD_NATIVE_MENU=1`.
- **Full screen cannot be left:** Press F11 or choose **View › Full screen**.

### Help with errors

- **Help › About › Log** opens the log file `katiecad-log.txt` in the default editor. It helps with error messages. The file of the previous session is kept as `katiecad-log.txt.old`.
- Report errors on GitHub (`Merecete/KatieCAD`) and attach the log file.
