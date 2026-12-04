# -*- coding: utf-8 -*-
"""Схематический аудит DOCX: порядок элементов OOXML, ширины таблиц, секции."""

import glob
import os
import zipfile

from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ORDERS = {
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
              "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
              "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
              "tblPrChange"],
    "trPr": ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter", "cantSplit",
             "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden", "ins", "del",
             "trPrChange"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap",
             "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark", "headers", "cellIns",
             "cellDel", "cellMerge", "tcPrChange"],
    "pPr": ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
            "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
            "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
            "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
            "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
            "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
            "sectPr", "pPrChange"],
}
TWIP_CM = 1440 / 2.54


def audit(path):
    out = ["=" * 70, os.path.basename(path)]
    with zipfile.ZipFile(path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    for tag, order in ORDERS.items():
        idx = {name: i for i, name in enumerate(order)}
        bad = 0
        dup = 0
        for el in root.iter(W + tag):
            names = [c.tag.replace(W, "") for c in el]
            known = [n for n in names if n in idx]
            if known != sorted(known, key=lambda n: idx[n]):
                bad += 1
            if len(known) != len(set(known)):
                dup += 1
        out.append(f"{tag}: out-of-order={bad}, duplicates={dup}")

    # секции
    secs = root.findall(".//" + W + "sectPr")
    sizes = []
    for s in secs:
        pg = s.find(W + "pgSz")
        mar = s.find(W + "pgMar")
        if pg is not None:
            wcm = int(pg.get(W + "w")) / TWIP_CM
            hcm = int(pg.get(W + "h")) / TWIP_CM
            left = int(mar.get(W + "left")) / TWIP_CM if mar is not None else 0
            right = int(mar.get(W + "right")) / TWIP_CM if mar is not None else 0
            sizes.append((round(wcm, 1), round(hcm, 1), round(wcm - left - right, 1)))
    out.append("sections (w,h,usable): " + str(sizes))

    # таблицы
    for i, tbl in enumerate(root.iter(W + "tbl")):
        grid = tbl.find(W + "tblGrid")
        cols = grid.findall(W + "gridCol") if grid is not None else []
        widths = [int(c.get(W + "w")) / TWIP_CM for c in cols if c.get(W + "w")]
        total = sum(widths)
        flag = ""
        if widths and (total > 25.4 or total < 4):
            flag = "  <-- CHECK"
        out.append(f"table {i}: cols={len(widths)}, total={total:.1f}cm, "
                   f"min={min(widths) if widths else 0:.2f}, max={max(widths) if widths else 0:.2f}{flag}")
    return "\n".join(out)


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    res = [audit(p) for p in sorted(glob.glob(os.path.join(base, "deliverables", "*.docx")))]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "layout_report.txt"),
              "w", encoding="utf-8") as f:
        f.write("\n\n".join(res))
    print("written")
