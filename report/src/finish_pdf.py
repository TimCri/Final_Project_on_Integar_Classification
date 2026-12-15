#!/usr/bin/env python3
"""Add page numbers and a title to the PDF printed by Chrome."""
import sys

import pymupdf

src, dst = sys.argv[1], sys.argv[2]
doc = pymupdf.open(src)
total = len(doc)
for i, page in enumerate(doc):
    if i:  # no number on the cover
        page.insert_text((page.rect.width / 2 - 25, page.rect.height - 32), f"Page {i + 1} of {total}",
                         fontsize=9, fontname="helv", color=(0.35, 0.35, 0.35))
doc.set_metadata({"title": "COSC 369 Final Project Report: Integer Classification and Professor Schedules"})
doc.save(dst, garbage=3, deflate=True)
print(f"Wrote {dst} ({total} pages)")
