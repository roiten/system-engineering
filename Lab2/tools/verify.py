# -*- coding: utf-8 -*-
"""Проверка сгенерированных DOCX: структура, счётчики, запрещённые маркеры."""

import glob
import os
import sys

from docx import Document

BAD = ["StH-06", "UR-0", "UR-1", "None", "nan", "{{", "}}"]
FORBIDDEN = ["TODO", "FIXME"]


def check(path):
    doc = Document(path)
    lines = []
    lines.append("=" * 80)
    lines.append(os.path.basename(path))
    lines.append("sections: %d, tables: %d, paragraphs: %d" %
                 (len(doc.sections), len(doc.tables), len(doc.paragraphs)))
    texts = []
    for p in doc.paragraphs:
        if p.text.strip():
            texts.append(p.text)
    heads = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
    lines.append("headings: %d" % len(heads))
    for h in heads:
        lines.append("  - " + h)
    table_rows = []
    for i, t in enumerate(doc.tables):
        table_rows.append((i, len(t.rows), len(t.columns)))
        for row in t.rows:
            for c in row.cells:
                texts.append(c.text)
    lines.append("table sizes (idx, rows, cols): " + str(table_rows))
    body = "\n".join(texts)
    for bad in BAD + FORBIDDEN:
        if bad in body:
            lines.append("!! FOUND: " + bad)
    lines.append("chars: %d" % len(body))
    return "\n".join(lines)


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "deliverables", "*.docx")))
    out = []
    for p in paths:
        out.append(check(p))
    target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_report.txt")
    with open(target, "w", encoding="utf-8") as f:
        f.write("\n\n".join(out))
    print(target)
