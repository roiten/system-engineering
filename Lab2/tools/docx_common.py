# -*- coding: utf-8 -*-
"""Общие помощники оформления DOCX (ГОСТ-подобный стиль)."""

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Times New Roman"
BODY_SIZE = 14
TABLE_SIZE = 9


def _set_run_font(run, size=None, bold=None, italic=None, name=FONT):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def _set_style_font(style, size, bold=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)


def _field(paragraph, instr, placeholder=""):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    fld.set(qn("w:dirty"), "true")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = placeholder
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(fld)
    run._r.append(it)
    run._r.append(sep)
    run._r.append(t)
    run._r.append(end)
    return run


def _cell_shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.insert_element_before(shd, "w:noWrap", "w:tcMar", "w:textDirection",
                                "w:tcFitText", "w:vAlign", "w:hideMark")


def _repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.insert_element_before(el, "w:tblCellSpacing", "w:jc", "w:hidden",
                                "w:ins", "w:del", "w:trPrChange")


def _cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def _table_layout_fixed(table):
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)


def _cell_margins(table, left=60, right=60, top=20, bottom=20):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, val in (("w:top", top), ("w:left", left), ("w:bottom", bottom), ("w:right", right)):
        el = OxmlElement(tag)
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tbl_pr.insert_element_before(mar, "w:tblLook", "w:tblCaption", "w:tblDescription",
                                 "w:tblPrChange")


class Builder:
    """Обёртка над Document с учётом ГОСТ-оформления и счётчиками таблиц/рисунков."""

    def __init__(self, title_block_lines):
        self.doc = Document()
        self.tables = 0
        self.figures = 0
        self._setup_page()
        self._setup_styles()
        self._setup_footer()
        self._title_block(title_block_lines)

    # ------------------------------------------------------------------ setup
    def _setup_page(self):
        for s in self.doc.sections:
            s.page_width = Cm(21.0)
            s.page_height = Cm(29.7)
            s.orientation = WD_ORIENT.PORTRAIT
            s.left_margin = Cm(3.0)
            s.right_margin = Cm(1.5)
            s.top_margin = Cm(2.0)
            s.bottom_margin = Cm(2.0)

    def _setup_styles(self):
        st = self.doc.styles["Normal"]
        _set_style_font(st, BODY_SIZE)
        pf = st.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.first_line_indent = Cm(1.25)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        for name, before, after in (("Heading 1", 12, 6), ("Heading 2", 10, 4), ("Heading 3", 8, 4)):
            hs = self.doc.styles[name]
            _set_style_font(hs, BODY_SIZE, bold=True)
            hs.font.color.rgb = None
            hs.paragraph_format.first_line_indent = Cm(1.25)
            hs.paragraph_format.space_before = Pt(before)
            hs.paragraph_format.space_after = Pt(after)
            hs.paragraph_format.line_spacing = 1.5
            hs.paragraph_format.keep_with_next = True
            hs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    def _setup_footer(self):
        section = self.doc.sections[0]
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        run = _field(p, "PAGE", "1")
        _set_run_font(run, size=12)

    def _title_block(self, lines):
        for i, (text, size, bold) in enumerate(lines):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(0 if i else 0)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(text)
            _set_run_font(r, size=size, bold=bold)
        # линия-разделитель
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(10)
        pPr = p._p.get_or_add_pPr()
        borders = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "8")
        bottom.set(qn("w:space"), "1")
        bottom.set(qn("w:color"), "000000")
        borders.append(bottom)
        pPr.insert_element_before(borders, "w:shd", "w:tabs", "w:suppressAutoHyphens",
                                  "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                                  "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
                                  "w:bidi", "w:adjustRightInd", "w:snapToGrid",
                                  "w:spacing", "w:ind", "w:contextualSpacing",
                                  "w:mirrorIndents", "w:suppressOverlap", "w:jc",
                                  "w:textDirection", "w:textAlignment",
                                  "w:textboxTightWrap", "w:outlineLvl", "w:divId",
                                  "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")

    # ------------------------------------------------------------------ text
    def usable_width_cm(self):
        s = self.doc.sections[-1]
        return (s.page_width - s.left_margin - s.right_margin) / 360000.0

    def h1(self, text):
        p = self.doc.add_paragraph(style="Heading 1")
        r = p.add_run(text)
        _set_run_font(r, size=BODY_SIZE, bold=True)
        return p

    def h2(self, text):
        p = self.doc.add_paragraph(style="Heading 2")
        r = p.add_run(text)
        _set_run_font(r, size=BODY_SIZE, bold=True)
        return p

    def h3(self, text):
        p = self.doc.add_paragraph(style="Heading 3")
        r = p.add_run(text)
        _set_run_font(r, size=BODY_SIZE, bold=True)
        return p

    def p(self, text="", bold=False, italic=False, align=None, indent=True,
          size=None, space_before=0, space_after=0, keep=False):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.keep_with_next = keep
        if align is not None:
            p.alignment = align
        if text:
            r = p.add_run(text)
            _set_run_font(r, size=size, bold=bold, italic=italic)
        return p

    def pr(self, parts, indent=True, align=None, space_before=0, space_after=0):
        """Абзац из набора (текст, bold) фрагментов."""
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        if align is not None:
            p.alignment = align
        for text, bold in parts:
            r = p.add_run(text)
            _set_run_font(r, bold=bold)
        return p

    def bullet(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25)
        p.paragraph_format.left_indent = Cm(0)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run("– " + text)
        _set_run_font(r)
        return p

    def numbered(self, items):
        for i, text in enumerate(items, 1):
            p = self.doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(1.25)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            r = p.add_run(f"{i}. {text}")
            _set_run_font(r)

    def caption(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(text)
        _set_run_font(r, size=12)

    def note(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        _set_run_font(r, size=10, italic=True)

    # ------------------------------------------------------------------ table
    def table(self, headers, rows, widths, caption=None, font_size=TABLE_SIZE,
              center_cols=None, header_size=None, first_col_bold=False,
              header_fill="D9D9D9", row_height=None):
        if caption:
            self.tables += 1
            self.caption(f"Таблица {self.tables} — {caption}")
        center_cols = set(center_cols or [])
        n_cols = len(headers)
        table = self.doc.add_table(rows=1, cols=n_cols)
        table.style = "Table Grid"
        table.alignment = 1  # center
        table.autofit = False
        _cell_margins(table)
        total = self.usable_width_cm()
        k = total / sum(widths) if sum(widths) else 1.0
        widths = [w * k for w in widths]
        for i, w in enumerate(widths):
            table.columns[i].width = Cm(w)

        hdr = table.rows[0]
        _cant_split(hdr)
        _repeat_header(hdr)
        for i, text in enumerate(headers):
            cell = hdr.cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _cell_shade(cell, header_fill)
            para = cell.paragraphs[0]
            para.paragraph_format.first_line_indent = Cm(0)
            para.paragraph_format.line_spacing = 1.0
            para.paragraph_format.space_before = Pt(0)
            para.paragraph_format.space_after = Pt(0)
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = para.add_run(str(text))
            _set_run_font(r, size=header_size or font_size, bold=True)

        for row_data in rows:
            row = table.add_row()
            _cant_split(row)
            if row_height:
                row.height = Cm(row_height)
            for i, val in enumerate(row_data):
                cell = row.cells[i]
                cell.width = Cm(widths[i])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                text = "" if val is None else str(val)
                lines = text.split("\n")
                for j, line in enumerate(lines):
                    para = cell.paragraphs[0] if j == 0 else cell.add_paragraph()
                    para.paragraph_format.first_line_indent = Cm(0)
                    para.paragraph_format.line_spacing = 1.0
                    para.paragraph_format.space_before = Pt(0)
                    para.paragraph_format.space_after = Pt(0)
                    para.alignment = (WD_ALIGN_PARAGRAPH.CENTER if i in center_cols
                                      else WD_ALIGN_PARAGRAPH.LEFT)
                    r = para.add_run(line)
                    _set_run_font(r, size=font_size, bold=(first_col_bold and i == 0))
        self.p("", indent=False, space_after=4)
        return table

    def kv_table(self, pairs, caption=None, widths=(5.0, 12.0), font_size=10):
        if caption:
            self.tables += 1
            self.caption(f"Таблица {self.tables} — {caption}")
        table = self.doc.add_table(rows=0, cols=2)
        table.style = "Table Grid"
        table.autofit = False
        _cell_margins(table, left=80, right=80, top=30, bottom=30)
        total = self.usable_width_cm()
        k = total / sum(widths)
        widths = [w * k for w in widths]
        for i, w in enumerate(widths):
            table.columns[i].width = Cm(w)
        for key, val in pairs:
            row = table.add_row()
            _cant_split(row)
            c0, c1 = row.cells
            c0.width, c1.width = Cm(widths[0]), Cm(widths[1])
            c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _cell_shade(c0, "EFEFEF")
            p0 = c0.paragraphs[0]
            p0.paragraph_format.first_line_indent = Cm(0)
            p0.paragraph_format.line_spacing = 1.0
            p0.paragraph_format.space_after = Pt(0)
            r0 = p0.add_run(str(key))
            _set_run_font(r0, size=font_size, bold=True)
            for j, line in enumerate(str(val).split("\n")):
                p1 = c1.paragraphs[0] if j == 0 else c1.add_paragraph()
                p1.paragraph_format.first_line_indent = Cm(0)
                p1.paragraph_format.line_spacing = 1.0
                p1.paragraph_format.space_after = Pt(0)
                r1 = p1.add_run(line)
                _set_run_font(r1, size=font_size)
        self.p("", indent=False, space_after=4)
        return table

    # ------------------------------------------------------------------ misc
    def figure(self, path, width_cm, caption=None):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.add_run().add_picture(path, width=Cm(width_cm))
        if caption:
            self.figures += 1
            cp = self.doc.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.first_line_indent = Cm(0)
            cp.paragraph_format.space_after = Pt(8)
            r = cp.add_run(f"Рисунок {self.figures} — {caption}")
            _set_run_font(r, size=12)

    def pagebreak(self):
        self.doc.add_page_break()

    def landscape(self):
        s = self.doc.add_section(WD_SECTION.NEW_PAGE)
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width = Cm(29.7)
        s.page_height = Cm(21.0)
        s.left_margin = Cm(3.0)
        s.right_margin = Cm(1.5)
        s.top_margin = Cm(1.5)
        s.bottom_margin = Cm(1.5)
        return s

    def portrait(self):
        s = self.doc.add_section(WD_SECTION.NEW_PAGE)
        s.orientation = WD_ORIENT.PORTRAIT
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.left_margin = Cm(3.0)
        s.right_margin = Cm(1.5)
        s.top_margin = Cm(2.0)
        s.bottom_margin = Cm(2.0)
        return s

    def toc(self):
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(6)
        run = _field(p, 'TOC \\o "1-2" \\h \\z \\u',
                     "Оглавление: обновите поле (Ctrl+A, затем F9).")
        _set_run_font(run, size=12)

    def save(self, path):
        self.doc.save(path)
