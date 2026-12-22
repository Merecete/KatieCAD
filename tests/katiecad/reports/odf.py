# -*- coding: utf-8 -*-
"""
katiecad/reports/odf.py - Minimal OpenDocument writer (.ods spreadsheet, .odt text document)
without any third-party package (zipfile only; NO Tkinter). BSD-3-Clause.

Same input as xlsx.xlsx_schreiben: blaetter = [(name, [(column title, key, right_aligned)],
[row dicts])]. .ods: one sheet per list (bold header row; integers in right-aligned columns are
numbers, everything else text so that '001' stays '001'). .odt: one heading + table per list.
"""
import zipfile
from xml.sax.saxutils import escape

from katiecad.reports.xlsx import blattname, _text, _ZAHL, _XML_STEUER

_NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
       'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
       'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
       'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
       'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
       'xmlns:dc="http://purl.org/dc/elements/1.1/" '
       'xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" '
       'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"')

_STILE = (
    '<office:automatic-styles>'
    '<style:style style:name="kopf" style:family="table-cell">'
    '<style:table-cell-properties fo:background-color="#d9d2e9" fo:border-bottom="0.5pt solid #000000"/>'
    '<style:text-properties fo:font-weight="bold"/></style:style>'
    '<style:style style:name="rechts" style:family="table-cell">'
    '<style:paragraph-properties fo:text-align="end"/></style:style>'
    '<style:style style:name="tkopf" style:family="table-cell">'
    '<style:table-cell-properties fo:background-color="#d9d2e9" fo:border="0.5pt solid #808080" '
    'fo:padding="0.05cm"/><style:text-properties fo:font-weight="bold"/></style:style>'
    '<style:style style:name="tzelle" style:family="table-cell">'
    '<style:table-cell-properties fo:border="0.5pt solid #808080" fo:padding="0.05cm"/></style:style>'
    '<style:style style:name="tab" style:family="table">'
    '<style:table-properties style:width="17cm" table:align="margins"/></style:style>'
    '</office:automatic-styles>')


def _t(w):
    return escape(_XML_STEUER.sub("", w))


def _absaetze(w):
    """Text with line breaks -> <text:p> per line."""
    return "".join("<text:p>%s</text:p>" % _t(z) for z in (w.split("\n") if w else [""]))


def _zeile_ods(werte, spalten, kopf=False):
    z = []
    for w, (_t_, _k, rechts) in zip(werte, spalten):
        if kopf:
            z.append('<table:table-cell table:style-name="kopf" office:value-type="string">'
                     '%s</table:table-cell>' % _absaetze(w))
        elif rechts and _ZAHL.match(w):
            z.append('<table:table-cell table:style-name="rechts" office:value-type="float" '
                     'office:value="%s"><text:p>%s</text:p></table:table-cell>' % (w, w))
        elif w == "":
            z.append("<table:table-cell/>")
        else:
            z.append('<table:table-cell office:value-type="string">%s</table:table-cell>'
                     % _absaetze(w))
    return "<table:table-row>%s</table:table-row>" % "".join(z)


def _werte(spalten, zeilen):
    return [[_text(z.get(k, "")) for _t_, k, _r in spalten] for z in zeilen]


def _paket(pfad, mime, inhalt, titel):
    manifest = ('<?xml version="1.0" encoding="UTF-8"?>'
                '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" '
                'manifest:version="1.2">'
                '<manifest:file-entry manifest:full-path="/" manifest:version="1.2" '
                'manifest:media-type="%s"/>'
                '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
                '<manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/>'
                '</manifest:manifest>' % mime)
    meta = ('<?xml version="1.0" encoding="UTF-8"?><office:document-meta %s office:version="1.2">'
            '<office:meta><dc:title>%s</dc:title><meta:generator>KatieCAD</meta:generator>'
            '</office:meta></office:document-meta>' % (_NS, _t(titel)))
    with zipfile.ZipFile(pfad, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), mime, compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/manifest.xml", manifest, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("meta.xml", meta, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("content.xml", inhalt, compress_type=zipfile.ZIP_DEFLATED)


def ods_schreiben(pfad, blaetter, titel="KatieCAD"):
    """-> the sheet names actually used."""
    if not blaetter:
        raise ValueError("no sheets")
    vergeben, namen, tabs = set(), [], []
    for name, spalten, zeilen in blaetter:
        n = blattname(name, vergeben)
        namen.append(n)
        t = ['<table:table table:name="%s">' % escape(n, {'"': "&quot;"})]
        t.append('<table:table-column table:number-columns-repeated="%d"/>' % max(1, len(spalten)))
        t.append("<table:table-header-rows>%s</table:table-header-rows>"
                 % _zeile_ods([s[0] for s in spalten], spalten, kopf=True))
        t.extend(_zeile_ods(w, spalten) for w in _werte(spalten, zeilen))
        t.append("</table:table>")
        tabs.append("".join(t))
    inhalt = ('<?xml version="1.0" encoding="UTF-8"?><office:document-content %s office:version="1.2">'
              '%s<office:body><office:spreadsheet>%s</office:spreadsheet></office:body>'
              '</office:document-content>' % (_NS, _STILE, "".join(tabs)))
    _paket(pfad, "application/vnd.oasis.opendocument.spreadsheet", inhalt, titel)
    return namen


def odt_schreiben(pfad, blaetter, titel="KatieCAD"):
    """Text document: a heading and a table per list. -> the headings used."""
    if not blaetter:
        raise ValueError("no lists")
    teile = ['<text:h text:outline-level="1">%s</text:h>' % _t(titel)]
    namen = []
    for i, (name, spalten, zeilen) in enumerate(blaetter):
        namen.append(str(name))
        teile.append('<text:h text:outline-level="2">%s</text:h>' % _t(str(name)))
        t = ['<table:table table:name="Tabelle%d" table:style-name="tab">' % (i + 1),
             '<table:table-column table:number-columns-repeated="%d"/>' % max(1, len(spalten)),
             "<table:table-header-rows><table:table-row>"]
        for s in spalten:
            t.append('<table:table-cell table:style-name="tkopf" office:value-type="string">%s'
                     '</table:table-cell>' % _absaetze(s[0]))
        t.append("</table:table-row></table:table-header-rows>")
        for w in _werte(spalten, zeilen):
            t.append("<table:table-row>")
            for v in w:
                t.append('<table:table-cell table:style-name="tzelle" office:value-type="string">'
                         '%s</table:table-cell>' % _absaetze(v))
            t.append("</table:table-row>")
        t.append("</table:table>")
        teile.append("".join(t))
        teile.append("<text:p/>")
    inhalt = ('<?xml version="1.0" encoding="UTF-8"?><office:document-content %s office:version="1.2">'
              '%s<office:body><office:text>%s</office:text></office:body>'
              '</office:document-content>' % (_NS, _STILE, "".join(teile)))
    _paket(pfad, "application/vnd.oasis.opendocument.text", inhalt, titel)
    return namen
