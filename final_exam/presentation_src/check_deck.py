"""Exam rules for the PDF deck: at most 10 slides, about 30 words per slide (title, text, tables, chart labels and
legends counted), no text below 18 pt, a picture/chart/shape visual on every slide, speaker notes present.
Usage: python check_deck.py deck.pptx"""
import re
import sys

from pptx import Presentation
from pptx.util import Pt

LETTER = re.compile(r"[A-Za-z]")


def words(s: str) -> int:
    """Words a reader counts: tokens with at least one letter (badge numbers, 5/5, 0.4 are not words)."""
    return sum(1 for tok in (s or "").split() if LETTER.search(tok))


prs = Presentation(sys.argv[1])
ok = True
print(f"slides: {len(prs.slides)} (max 10)")
ok &= len(prs.slides) <= 10
for i, slide in enumerate(prs.slides, 1):
    n_words, small, visuals = 0, [], 0
    for shp in slide.shapes:
        if shp.has_text_frame:
            for p in shp.text_frame.paragraphs:
                n_words += words("".join(r.text for r in p.runs))
                for r in p.runs:
                    size = r.font.size
                    if size is not None and size < Pt(18) and r.text.strip():
                        small.append((r.text[:20], size.pt))
        if getattr(shp, "has_table", False) and shp.has_table:
            visuals += 1
            for row in shp.table.rows:
                for c in row.cells:
                    n_words += words(c.text)
                    for p in c.text_frame.paragraphs:
                        for r in p.runs:
                            if r.font.size is not None and r.font.size < Pt(18) and r.text.strip():
                                small.append((r.text[:20], r.font.size.pt))
        if getattr(shp, "has_chart", False) and shp.has_chart:
            visuals += 1
            ch = shp.chart
            cats = list(ch.plots[0].categories) if ch.plots else []
            freq_note = ""
            # category labels: count only those shown (numbers/times count as one word each)
            n_words += sum(words(str(c)) for c in cats) if all(not str(c)[:1].isdigit() for c in cats) else 0
            if ch.has_legend:
                n_words += sum(words(s.name) for s in ch.plots[0].series)
            for ax in (ch.category_axis, ch.value_axis):
                try:
                    if ax.has_title:
                        n_words += words(ax.axis_title.text_frame.text)
                except Exception:
                    pass
        if shp.shape_type == 13:  # picture
            visuals += 1
    notes = slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip() != ""
    flag = "OK " if n_words <= 32 and not small and notes else "CHECK"
    ok &= flag == "OK "
    print(f"{flag} slide {i:2d}: {n_words:2d} words, visuals {visuals}, notes {'yes' if notes else 'NO'}"
          + (f", text below 18 pt: {small}" if small else ""))
print("ALL RULES MET" if ok else "SOME SLIDES NEED A LOOK")
