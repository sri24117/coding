#!/usr/bin/env python3
"""Build the Interview Playbook PDF from declarative content blocks."""
import html as _html
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

_FONTDIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DVS", f"{_FONTDIR}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVS-Bold", f"{_FONTDIR}/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVSM", f"{_FONTDIR}/DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont("DVSM-Bold", f"{_FONTDIR}/DejaVuSansMono-Bold.ttf"))
registerFontFamily("DVS", normal="DVS", bold="DVS-Bold",
                   italic="DVS", boldItalic="DVS-Bold")
registerFontFamily("DVSM", normal="DVSM", bold="DVSM-Bold",
                   italic="DVSM", boldItalic="DVSM-Bold")
from reportlab.platypus import (BaseDocTemplate, Frame, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph,
                                Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

PAGE_W, PAGE_H = A4
MARGIN = 44
USABLE = PAGE_W - 2 * MARGIN

# ---------------------------------------------------------------- colors
NAVY = colors.HexColor("#13294B")
BLUE = colors.HexColor("#2563EB")
INK = colors.HexColor("#1E293B")
GRAY = colors.HexColor("#475569")
LIGHT = colors.HexColor("#F1F5F9")
CODEBG = colors.HexColor("#F5F7FA")
CODEBORDER = colors.HexColor("#D7DEE8")
BLUE_BG = colors.HexColor("#EFF6FF")
GREEN_BG = colors.HexColor("#ECFDF5")
AMBER_BG = colors.HexColor("#FFFBEB")
RED_BG = colors.HexColor("#FEF2F2")
GREEN = colors.HexColor("#15803D")
AMBER = colors.HexColor("#B45309")
RED = colors.HexColor("#B91C1C")
WHITE = colors.white

# ---------------------------------------------------------------- styles
def S(name, **kw):
    base = dict(fontName="DVS", fontSize=9.3, leading=13,
                textColor=INK, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)

STYLES = {
    "Part": S("Part", fontName="DVS-Bold", fontSize=21, leading=26,
              textColor=NAVY, spaceBefore=4, spaceAfter=8),
    "PartNo": S("PartNo", fontName="DVS-Bold", fontSize=10, leading=13,
                textColor=BLUE, spaceBefore=0, spaceAfter=2),
    "H1": S("H1", fontName="DVS-Bold", fontSize=15, leading=19,
            textColor=NAVY, spaceBefore=14, spaceAfter=6),
    "H2": S("H2", fontName="DVS-Bold", fontSize=11.5, leading=15,
            textColor=colors.HexColor("#1E40AF"), spaceBefore=11, spaceAfter=4),
    "H3": S("H3", fontName="DVS-Bold", fontSize=10, leading=13.5,
            textColor=INK, spaceBefore=8, spaceAfter=3),
    "Body": S("Body", spaceAfter=5),
    "Bullet": S("Bullet", spaceAfter=2, leftIndent=14, bulletIndent=4),
    "Bullet2": S("Bullet2", spaceAfter=2, leftIndent=28, bulletIndent=18,
                 fontSize=8.8, leading=12.2, textColor=GRAY),
    "Num": S("Num", spaceAfter=2, leftIndent=16, bulletIndent=4),
    "Cell": S("Cell", fontSize=8.4, leading=11.2, spaceAfter=0),
    "CellHead": S("CellHead", fontSize=8.4, leading=11.2, spaceAfter=0,
                  fontName="DVS-Bold", textColor=WHITE),
    "Code": ParagraphStyle("Code", fontName="DVSM", fontSize=7.4,
                           leading=9.6, textColor=colors.HexColor("#16324F"),
                           leftIndent=2, rightIndent=2),
    "BoxTitle": S("BoxTitle", fontName="DVS-Bold", fontSize=8.8,
                  leading=12, spaceAfter=2),
    "BoxBody": S("BoxBody", fontSize=8.6, leading=11.8, spaceAfter=0),
    "TOCTitle": S("TOCTitle", fontName="DVS-Bold", fontSize=19,
                  leading=24, textColor=NAVY, spaceAfter=12),
    "Drill": S("Drill", fontSize=8.6, leading=11.4, spaceAfter=1.5),
}

# ---------------------------------------------------------------- markdown-lite
def md(text: str) -> str:
    """Escape HTML then convert **bold**, *italic*, `code` to RL markup."""
    text = _html.escape(str(text), quote=False)
    # protect `code` spans first
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 2:
            inner = p[1:-1]
            inner = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", inner)
            out.append('<font face="DVSM" size="8">' + inner + "</font>")
        else:
            p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
            p = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", p)
            out.append(p)
    return "".join(out)

# ---------------------------------------------------------------- block render
def render(block):
    kind = block[0]

    if kind == "part":
        num, title, subtitle = block[1], block[2], (block[3] if len(block) > 3 else "")
        fs = [Spacer(1, 10),
              Paragraph(f"PART {num}".upper(), STYLES["PartNo"]),
              Paragraph(md(title), STYLES["Part"]),
              Table([[""]], colWidths=[USABLE], rowHeights=[2.4],
                    style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE),
                                      ("LINEBELOW", (0, 0), (-1, -1), 0, BLUE)]))]
        if subtitle:
            fs.append(Spacer(1, 4))
            fs.append(Paragraph(md(subtitle), S("psub", fontSize=9.5,
                                                leading=13, textColor=GRAY)))
        fs.append(Spacer(1, 8))
        return fs

    if kind == "h1":
        return [Paragraph(md(block[1]), STYLES["H1"]),
                Table([[""]], colWidths=[USABLE], rowHeights=[1.2],
                      style=TableStyle([("BACKGROUND", (0, 0), (-1, -1),
                                         colors.HexColor("#CBD5E1"))])),
                Spacer(1, 4)]
    if kind == "h2":
        return [Paragraph(md(block[1]), STYLES["H2"])]
    if kind == "h3":
        return [Paragraph(md(block[1]), STYLES["H3"])]
    if kind == "p":
        return [Paragraph(md(block[1]), STYLES["Body"])]
    if kind == "b":
        fs = []
        for item in block[1]:
            if isinstance(item, tuple):
                fs.append(Paragraph(md(item[1]), STYLES["Bullet2"],
                                    bulletText="\u2013"))
            else:
                fs.append(Paragraph(md(item), STYLES["Bullet"],
                                    bulletText="\u2022"))
        fs.append(Spacer(1, 3))
        return fs
    if kind == "num":
        fs = []
        for i, item in enumerate(block[1], 1):
            fs.append(Paragraph(md(item), STYLES["Num"], bulletText=f"{i}."))
        fs.append(Spacer(1, 3))
        return fs
    if kind in ("code", "diagram"):
        lines = block[1].rstrip("\n").split("\n")
        pre = Preformatted("\n".join(lines), STYLES["Code"])
        return [Table([[pre]], colWidths=[USABLE],
                      style=TableStyle([
                          ("BACKGROUND", (0, 0), (-1, -1), CODEBG),
                          ("BOX", (0, 0), (-1, -1), 0.6, CODEBORDER),
                          ("TOPPADDING", (0, 0), (-1, -1), 5),
                          ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                          ("LEFTPADDING", (0, 0), (-1, -1), 8),
                          ("RIGHTPADDING", (0, 0), (-1, -1), 6)])),
                Spacer(1, 5)]
    if kind == "table":
        header, rows, widths = block[1], block[2], (block[3] if len(block) > 3 else None)
        data = []
        if header:
            data.append([Paragraph(md(c), STYLES["CellHead"]) for c in header])
        for r in rows:
            data.append([Paragraph(md(c), STYLES["Cell"]) for c in r])
        if widths:
            cw = [USABLE * w for w in widths]
        else:
            n = len(header or rows[0])
            cw = [USABLE / n] * n
        st = [("BACKGROUND", (0, 0), (-1, 0), NAVY),
              ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C7D0DC")),
              ("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("TOPPADDING", (0, 0), (-1, -1), 3.5),
              ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
              ("LEFTPADDING", (0, 0), (-1, -1), 5),
              ("RIGHTPADDING", (0, 0), (-1, -1), 5),
              ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT])]
        if not header:
            st[0] = ("BACKGROUND", (0, 0), (-1, -1), WHITE)
        return [Table(data, colWidths=cw, repeatRows=1 if header else 0,
                      style=TableStyle(st)), Spacer(1, 5)]
    if kind == "qa":
        q, a = block[1], block[2]
        inner = [Paragraph('<font color="#1E40AF"><b>Q: ' + md(q) + "</b></font>",
                           STYLES["BoxBody"]), Spacer(1, 2),
                 Paragraph(md(a), STYLES["BoxBody"])]
        return [Table([[inner]], colWidths=[USABLE],
                      style=TableStyle([
                          ("BACKGROUND", (0, 0), (-1, -1), BLUE_BG),
                          ("LINEBEFORE", (0, 0), (0, -1), 2.6, BLUE),
                          ("TOPPADDING", (0, 0), (-1, -1), 6),
                          ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                          ("LEFTPADDING", (0, 0), (-1, -1), 9),
                          ("RIGHTPADDING", (0, 0), (-1, -1), 7)])),
                Spacer(1, 5)]
    if kind == "box":
        title, body, scheme = block[1], block[2], block[3]
        schemes = {
            "tip": (GREEN_BG, GREEN, "REMEMBER THIS"),
            "trap": (RED_BG, RED, "COMMON TRAP"),
            "think": (AMBER_BG, AMBER, "IF THE INTERVIEWER ASKS THIS, THINK LIKE THIS"),
            "note": (LIGHT, GRAY, "NOTE"),
        }
        bg, fg, default_title = schemes[scheme]
        shown = title or default_title
        inner = [Paragraph('<font color="#%s"><b>%s</b></font>' % (fg.hexval()[2:] if hasattr(fg, "hexval") else "000000", md(shown)), STYLES["BoxTitle"]),
                 Spacer(1, 1.5),
                 Paragraph(md(body), STYLES["BoxBody"])]
        return [Table([[inner]], colWidths=[USABLE],
                      style=TableStyle([
                          ("BACKGROUND", (0, 0), (-1, -1), bg),
                          ("LINEBEFORE", (0, 0), (0, -1), 2.6, fg),
                          ("TOPPADDING", (0, 0), (-1, -1), 6),
                          ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                          ("LEFTPADDING", (0, 0), (-1, -1), 9),
                          ("RIGHTPADDING", (0, 0), (-1, -1), 7)])),
                Spacer(1, 5)]
    if kind == "drill":
        fs = []
        for tag, q in block[1]:
            fs.append(Paragraph('<font color="#B45309"><b>[%s]</b></font> %s' % (tag, md(q)),
                                STYLES["Drill"]))
        fs.append(Spacer(1, 4))
        return fs
    if kind == "pb":
        return [PageBreak()]
    if kind == "sp":
        return [Spacer(1, block[1] if len(block) > 1 else 6)]
    raise ValueError(f"Unknown block kind: {kind}")

# ---------------------------------------------------------------- document
class Doc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            name = flowable.style.name
            if name == "Part":
                text = flowable.getPlainText()
                self.notify("TOCEntry", (0, text, self.page))
            elif name == "H1":
                text = flowable.getPlainText()
                self.notify("TOCEntry", (1, text, self.page))


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFillColor(BLUE)
    canvas.rect(0, PAGE_H - 14, PAGE_W, 14, fill=1, stroke=0)
    canvas.rect(0, 0, PAGE_W, 14, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#3B82F6"))
    canvas.rect(MARGIN, PAGE_H - 190, 64, 3, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#93C5FD"))
    canvas.setFont("DVS-Bold", 12)
    canvas.drawString(MARGIN, PAGE_H - 160, "SRIKANTH PENDEM")
    canvas.setFillColor(WHITE)
    canvas.setFont("DVS-Bold", 30)
    canvas.drawString(MARGIN, PAGE_H - 232, "Backend + Generative AI")
    canvas.drawString(MARGIN, PAGE_H - 268, "Interview Playbook")
    canvas.setFillColor(colors.HexColor("#BFDBFE"))
    canvas.setFont("DVS", 11.5)
    y = PAGE_H - 310
    for line in ["Python  \u2022  Django / DRF  \u2022  FastAPI  \u2022  SQL",
                  "System Design  \u2022  GenAI  \u2022  RAG  \u2022  LangChain",
                  "Docker  \u2022  AWS  \u2022  Git  \u2022  Your Projects"]:
        canvas.drawString(MARGIN, y, line)
        y -= 18
    canvas.setFillColor(colors.HexColor("#60A5FA"))
    canvas.setFont("DVS-Bold", 10)
    canvas.drawString(MARGIN, y - 16, "2+ YEARS BACKEND ENGINEERING \u2014 THE HANDY EDITION")
    # bottom box
    canvas.setStrokeColor(colors.HexColor("#3B82F6"))
    canvas.setLineWidth(0.8)
    canvas.roundRect(MARGIN, 60, USABLE, 110, 6, fill=0, stroke=1)
    canvas.setFillColor(colors.HexColor("#DBEAFE"))
    canvas.setFont("DVS", 9.5)
    notes = ["Fundamentals \u2192 Interview depth \u2192 Q&A \u2192 Resume defense \u2192 Revision.",
             "Every claim on your resume has a technical defense inside.",
             "Short explanations, diagrams, tables \u2014 built to revise, not to shelve."]
    y = 148
    for n in notes:
        canvas.drawString(MARGIN + 14, y, "\u2022  " + n)
        y -= 24
    canvas.restoreState()


def later_pages(canvas, doc):
    canvas.saveState()
    page = canvas.getPageNumber()
    if page == 1:
        canvas.restoreState()
        cover_page(canvas, doc)
        return
    if page > 1:
        canvas.setStrokeColor(colors.HexColor("#D7DEE8"))
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN, 34, PAGE_W - MARGIN, 34)
        canvas.setFillColor(GRAY)
        canvas.setFont("DVS", 7.5)
        canvas.drawString(MARGIN, 23,
                          "Srikant Pendem \u2014 Backend + GenAI Interview Playbook")
        canvas.drawRightString(PAGE_W - MARGIN, 23, str(page))
    canvas.restoreState()


def build(blocks, out_path):
    doc = Doc(out_path, pagesize=A4,
              leftMargin=MARGIN, rightMargin=MARGIN,
              topMargin=46, bottomMargin=48,
              title="Backend + Generative AI Interview Playbook",
              author="Srikanth Pendem")
    frame = Frame(MARGIN, 48, USABLE, PAGE_H - 46 - 48, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame],
                                       onPage=later_pages)])

    story = [PageBreak()]  # page 1 = cover (drawn by cover_page overlay)
    story.append(Paragraph("Contents", STYLES["TOCTitle"]))
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle("TOC0", fontName="Helvetica-Bold", fontSize=10.5,
                       leading=16, textColor=NAVY, leftIndent=0),
        ParagraphStyle("TOC1", fontName="Helvetica", fontSize=9,
                       leading=13.5, textColor=INK, leftIndent=16),
    ]
    story.append(toc)
    story.append(PageBreak())

    for b in blocks:
        story.extend(render(b))

    # render twice: multiBuild resolves TOC page numbers; cover overlay on page 1
    doc.multiBuild(story)


def main():
    from content import BLOCKS
    build(BLOCKS, "Interview-Playbook-Srikant-Pendem.pdf")
    print("PDF built.")


if __name__ == "__main__":
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
