"""pptxgenjs 4.0.1 writes an extra <a:pPr> before every run of a multi-run paragraph (invalid XML).
Keep only the first <a:pPr> in each <a:p> of every slide. Usage: python fix_ppr.py deck.pptx"""
import shutil
import sys
import zipfile

from lxml import etree

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
src = sys.argv[1]
tmp = src + ".tmp"
removed = 0
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename.startswith("ppt/slides/slide") and item.filename.endswith(".xml"):
            root = etree.fromstring(data)
            for p in root.iter(f"{{{A}}}p"):
                pprs = p.findall(f"{{{A}}}pPr")
                for extra in pprs[1:]:
                    p.remove(extra)
                    removed += 1
                if pprs and p.index(pprs[0]) != 0:          # pPr must be the first child
                    p.remove(pprs[0])
                    p.insert(0, pprs[0])
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        zout.writestr(item, data)
shutil.move(tmp, src)
print(f"removed {removed} duplicate pPr")
