#!/usr/bin/env python3
"""
Build the "Agentic AI Engineering — From Zero to Production" ebook PDF.

Reads guide.md and renders a designed PDF with pure-Python reportlab
(no system dependencies beyond fonts). Layout features:

  * Cover page
  * Table of contents with clickable links + PDF outline bookmarks
  * Part dividers, chapter bands, section headings
  * Fenced code blocks (monospace, page-splitting, wrapped long lines)
  * Markdown tables (styled, repeat header, zebra rows)
  * Callouts, chips, badges, checklists, blockquote closing page
  * Running header (book title + current part/chapter) and page numbers

Usage:  python3 build_pdf.py
Output: Agentic-AI-Engineering-Guide.pdf (same directory)
"""

import os
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, PageBreak, Paragraph, Spacer,
    Table, TableStyle, Flowable, HRFlowable,
)
from reportlab.platypus.tableofcontents import TableOfContents

BASE = Path(__file__).resolve().parent
MD = BASE / "guide.md"
OUT = BASE / "Agentic-AI-Engineering-Guide.pdf"

# --------------------------------------------------------------------------
# Fonts
# --------------------------------------------------------------------------

def find_font_dir():
    candidates = []
    env = os.environ.get("EBOOK_FONTS_DIR")
    if env:
        candidates.append(Path(env))
    candidates += [
        Path.home() / ".venv/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf",
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/dejavu"),
    ]
    for c in candidates:
        if (c / "DejaVuSans.ttf").exists() and (c / "DejaVuSansMono.ttf").exists():
            return c
    raise SystemExit("DejaVu fonts not found. Set EBOOK_FONTS_DIR to a "
                     "directory containing DejaVuSans.ttf and DejaVuSansMono.ttf.")

FD = find_font_dir()

def reg(family, fname):
    pdfmetrics.registerFont(TTFont(family, str(FD / fname)))

reg("DejaVuSans", "DejaVuSans.ttf")
reg("DejaVuSans-Bold", "DejaVuSans-Bold.ttf")
reg("DejaVuSans-Oblique", "DejaVuSans-Oblique.ttf")
reg("DejaVuSans-BoldOblique", "DejaVuSans-BoldOblique.ttf")
reg("DejaVuSansMono", "DejaVuSansMono.ttf")
pdfmetrics.registerFontFamily(
    "DejaVuSans",
    normal="DejaVuSans", bold="DejaVuSans-Bold",
    italic="DejaVuSans-Oblique", boldItalic="DejaVuSans-BoldOblique",
)

SANS = "DejaVuSans"
SANS_B = "DejaVuSans-Bold"
SANS_I = "DejaVuSans-Oblique"
MONO = "DejaVuSansMono"

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------

NAVY      = HexColor("#0e2a47")
NAVY2     = HexColor("#14406e")
BLUE      = HexColor("#205f8f")
ORANGE    = HexColor("#f59e0b")
ORANGE_D  = HexColor("#d97706")
BODY      = HexColor("#1f2937")
GRAY      = HexColor("#64748b")
GRAY2     = HexColor("#94a3b8")
GRAY3     = HexColor("#e5e7eb")
LINE      = HexColor("#d9e2ec")
CODE_BG   = HexColor("#f7f8fa")
CODE_BD   = HexColor("#d3dae3")
CODE_FG   = HexColor("#24292f")
TBL_HDR   = HexColor("#16324f")
TBL_LINE  = HexColor("#cbd5e1")
TBL_ZEBRA = HexColor("#f2f6fa")
GREEN     = HexColor("#15803d")
RED       = HexColor("#b91c1c")
L_BLUE    = HexColor("#dbeafe")

LEVEL_COLORS = {
    1: "#16a34a", 2: "#2563eb", 3: "#ea580c", 4: "#dc2626", 5: "#334155",
}

# --------------------------------------------------------------------------
# Styles
# --------------------------------------------------------------------------

def ps(name, **kw):
    return ParagraphStyle(name, **kw)

BODY_STYLE = dict(
    fontName=SANS, fontSize=9.3, leading=13.8, textColor=BODY,
    alignment=TA_LEFT,
)

S = {
    "body": ps("body", **BODY_STYLE, spaceAfter=5),
    "callout": ps("callout", **BODY_STYLE, backColor="#eef4fb",
                  borderColor="#4a88c7", borderWidth=(2.6, 0, 0, 0),
                  borderPadding=(5, 8, 5, 8), borderRadius=3),
    "chips": ps("chips", **BODY_STYLE, spaceAfter=7),
    "badge": ps("badge", **BODY_STYLE, spaceAfter=6),
    "h1": ps("h1", fontName=SANS_B, fontSize=12.8, leading=16.5,
             textColor=colors.white, backColor=NAVY,
             borderPadding=(7, 10, 7, 10), borderRadius=4,
             spaceBefore=14, spaceAfter=10, keepWithNext=1),
    "h2": ps("h2", fontName=SANS_B, fontSize=11.8, leading=15,
             textColor=NAVY2, spaceBefore=13, spaceAfter=5,
             borderWidth=(0, 0, 0.8, 0), borderColor="#d7e1ec",
             borderPadding=(0, 0, 3, 0), keepWithNext=1),
    "h3": ps("h3", fontName=SANS_B, fontSize=10.4, leading=13.6,
             textColor=BLUE, spaceBefore=9, spaceAfter=3, keepWithNext=1),
    "h4": ps("h4", fontName=SANS_B, fontSize=9.5, leading=12.6,
             textColor=GRAY, spaceBefore=7, spaceAfter=2, keepWithNext=1),
    "li": ps("li", **BODY_STYLE, leftIndent=15, bulletIndent=4,
             spaceAfter=2.5,
             bulletFontName=SANS, bulletFontSize=6.5, bulletColor=GRAY),
    "num": ps("num", **BODY_STYLE, leftIndent=18, bulletIndent=4,
              spaceAfter=2.5,
              bulletFontName=SANS_B, bulletFontSize=9, bulletColor=NAVY),
    "check": ps("check", **BODY_STYLE, leftIndent=16, bulletIndent=4,
                spaceAfter=2,
                bulletFontName=SANS, bulletFontSize=9.5, bulletColor=GRAY2),
    "cell": ps("cell", fontName=SANS, fontSize=8.3, leading=11.2,
               textColor="#334155"),
    "cellh": ps("cellh", fontName=SANS_B, fontSize=8.4, leading=11.4,
                textColor=colors.white),
    "quote": ps("quote", fontName=SANS_I, fontSize=11.4, leading=16.5,
                textColor=NAVY2, alignment=TA_CENTER,
                leftIndent=34, rightIndent=34,
                spaceBefore=14, spaceAfter=70),
    "toc_title": ps("toc_title", fontName=SANS_B, fontSize=17, leading=22,
                    textColor=NAVY, spaceAfter=12),
    "toc0": ps("toc0", fontName=SANS_B, fontSize=10.5, leading=16,
               textColor=NAVY, spaceBefore=8, leftIndent=0),
    "toc1": ps("toc1", fontName=SANS, fontSize=9.2, leading=14,
               textColor=BODY, leftIndent=14, spaceBefore=1),
    "toc2": ps("toc2", fontName=SANS, fontSize=8.6, leading=13,
               textColor=GRAY, leftIndent=30, spaceBefore=1),
}

# --------------------------------------------------------------------------
# Inline markdown -> reportlab mini-markup
# --------------------------------------------------------------------------

def inline(s: str) -> str:
    s = (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    # knowledge-classification chips
    s = s.replace("**CORE 20%**",
                  '<font backColor="#15803d" color="white" size="7.2"><b>CORE 20%</b></font>')
    s = s.replace("**PRODUCTION DEPTH**",
                  '<font backColor="#1d4ed8" color="white" size="7.2"><b>PRODUCTION DEPTH</b></font>')
    s = s.replace("**ADVANCED**",
                  '<font backColor="#6b7280" color="white" size="7.2"><b>ADVANCED</b></font>')
    # source tags
    s = re.sub(r"`\[(SOURCE|ADDITIONAL|INFERENCE)\]`",
               r'<font backColor="#e2e8f0" color="#334155" size="7.2">[\1]</font>', s)
    # symbols
    s = s.replace("✅", '<font color="#15803d"><b>✓</b></font>')
    s = s.replace("❌", '<font color="#b91c1c"><b>✗</b></font>')
    # bold
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    # inline code
    s = re.sub(r"`([^`\n]+)`",
               r'<font face="DejaVuSansMono" size="8" color="#9a3412" backColor="#f1f5f9">\1</font>', s)
    # italic (single asterisks that are not part of ** )
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", s)
    return s

def plain(text: str) -> str:
    return re.sub(r"[*`]", "", text).strip()

# --------------------------------------------------------------------------
# Custom flowables
# --------------------------------------------------------------------------

class CodeBlock(Flowable):
    """Monospace block that wraps long lines and splits across pages."""

    def __init__(self, lines, maxw):
        super().__init__()
        self.size = 7.9
        self.leading = 10.4
        self.pad_x = 9
        self.pad_y = 6
        self.maxw = maxw
        self._no_top = False
        self._no_bottom = False
        self._src = list(lines)
        self._wrap_to(maxw - 2 * self.pad_x)
        self.spaceBefore = 5
        self.spaceAfter = 8

    def _wrap_to(self, w):
        out = []
        for ln in self._src:
            ln = ln.rstrip()
            if not ln:
                out.append("")
                continue
            while stringWidth(ln, MONO, self.size) > w and len(ln) > 1:
                cut = len(ln)
                while cut > 1 and stringWidth(ln[:cut], MONO, self.size) > w:
                    cut -= 1
                out.append(ln[:cut])
                ln = ln[cut:]
            out.append(ln)
        self._lines = out

    def wrap(self, aw, ah):
        self.width = min(self.maxw, aw)
        self.height = len(self._lines) * self.leading + 2 * self.pad_y
        return self.width, self.height

    def split(self, aw, ah):
        # ah already excludes this flowable's spaceBefore
        n = int((ah - 2 * self.pad_y + 0.001) // self.leading)
        if n < 1:
            return []  # not even one line fits -> move to next frame
        while n > 1 and n * self.leading + 2 * self.pad_y > ah + 1e-6:
            n -= 1
        if n >= len(self._lines):
            return [self]
        b1 = CodeBlock(self._lines[:n], self.maxw)
        b2 = CodeBlock(self._lines[n:], self.maxw)
        b1._no_bottom = True
        b2._no_top = True
        b1.spaceBefore = 0
        b1.spaceAfter = 0
        b2.spaceBefore = 0
        b2.spaceAfter = self.spaceAfter
        return [b1, b2]

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(CODE_BG)
        c.rect(0, 0, self.width, self.height, stroke=0, fill=1)
        c.setStrokeColor(CODE_BD)
        c.setLineWidth(0.7)
        if not self._no_top:
            c.line(0, self.height, self.width, self.height)
        if not self._no_bottom:
            c.line(0, 0, self.width, 0)
        c.line(0, 0, 0, self.height)
        c.line(self.width, 0, self.width, self.height)
        c.setFillColor(CODE_FG)
        c.setFont(MONO, self.size)
        ascent = pdfmetrics.getAscent(MONO, self.size)
        ty = self.height - self.pad_y - ascent
        for i, ln in enumerate(self._lines):
            c.drawString(self.pad_x, ty - i * self.leading, ln)
        c.restoreState()


class PartDivider(Flowable):
    """Full-width navy band marking the start of a part."""

    keepWithNext = 1

    def __init__(self, label, title, maxw, toc_text):
        super().__init__()
        self.label = label
        self.title = title
        self.maxw = maxw
        self._toc = (0, toc_text)
        self._chapter = title
        self.height = 88
        self.spaceBefore = 0
        self.spaceAfter = 12

    def wrap(self, aw, ah):
        self.width = min(self.maxw, aw)
        return self.width, self.height

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        c.saveState()
        c.setFillColor(NAVY)
        c.roundRect(0, 4, w, h - 4, 4, stroke=0, fill=1)
        c.setFillColor(ORANGE)
        c.rect(0, 4, 5, h - 4, stroke=0, fill=1)
        c.setFillColor(ORANGE)
        c.setFont(SANS_B, 9)
        c.drawString(18, h - 26, self.label)
        c.setFillColor(colors.white)
        c.setFont(SANS_B, 15.5)
        c.drawString(18, h - 52, self.title)
        c.setFillColor(HexColor("#7fa6cc"))
        c.setFont(SANS, 8)
        c.drawRightString(w - 18, h - 40, "AGENTIC AI ENGINEERING")
        c.restoreState()


# --------------------------------------------------------------------------
# Page decoration
# --------------------------------------------------------------------------

PAGE_W, PAGE_H = A4
LM = RM = 52
TM = 66
BM = 52
CONTENT_W = PAGE_W - LM - RM

def cover_page(canv, doc):
    W, H = A4
    canv.saveState()
    canv.setFillColor(NAVY)
    canv.rect(0, 0, W, H, stroke=0, fill=1)
    # decorative lines
    canv.setStrokeColor(HexColor("#1b3d63"))
    canv.setLineWidth(1)
    canv.line(LM, H - 118, W - RM, H - 118)
    canv.line(LM, 152, W - RM, 152)
    # orange accent bar
    canv.setFillColor(ORANGE)
    canv.rect(LM, H - 288, 5, 190, stroke=0, fill=1)

    cx = W / 2
    canv.setFillColor(HexColor("#7fb3e8"))
    canv.setFont(SANS_B, 9)
    canv.drawCentredString(cx, H - 140, "T H E   P A R E T O   G U I D E")

    canv.setFillColor(colors.white)
    canv.setFont(SANS_B, 33)
    canv.drawCentredString(cx, H - 200, "AGENTIC AI")
    canv.drawCentredString(cx, H - 248, "ENGINEERING")

    canv.setFillColor(ORANGE)
    canv.setFont(SANS_B, 12)
    canv.drawCentredString(cx, H - 296, "FROM ZERO TO PRODUCTION")

    canv.setStrokeColor(HexColor("#2c5580"))
    canv.setLineWidth(0.8)
    canv.line(cx - 110, H - 324, cx + 110, H - 324)

    canv.setFillColor(HexColor("#cfe0f2"))
    canv.setFont(SANS_I, 11.5)
    canv.drawCentredString(cx, H - 352,
                           "20% of Knowledge That Delivers 80% of Results")

    # level chips
    labels = ["LEVEL 1", "LEVEL 2", "LEVEL 3", "LEVEL 4", "LEVEL 5"]
    n = len(labels)
    step = 64
    x0 = cx - (n - 1) * step / 2
    y = H - 470
    canv.setFont(SANS_B, 8)
    for i, lab in enumerate(labels):
        x = x0 + i * step
        canv.setFillColor(HexColor(LEVEL_COLORS[i + 1]))
        canv.circle(x, y, 7, stroke=0, fill=1)
        canv.setFillColor(HexColor("#9db8d6"))
        canv.drawCentredString(x, y - 16, lab)

    # bottom meta
    canv.setFillColor(HexColor("#7fb3e8"))
    canv.setFont(SANS_B, 9.5)
    canv.drawCentredString(cx, 222, "A MENTOR-LED JOURNEY")
    canv.setFillColor(HexColor("#9db8d6"))
    canv.setFont(SANS, 9)
    canv.drawCentredString(cx, 198, "Build  ·  Break  ·  Fix  ·  Deploy  ·  Explain")
    canv.setFont(SANS, 8)
    canv.drawCentredString(cx, 176, "14 Parts  ·  17 Chapters  ·  Cheat Sheets & Study Plans")
    canv.restoreState()


def draw_page(canv, doc):
    """Single page handler: cover on page 1, header/footer elsewhere."""
    if doc.page == 1:
        cover_page(canv, doc)
        return
    W, H = A4
    canv.saveState()
    canv.setStrokeColor(LINE)
    canv.setLineWidth(0.8)
    canv.line(LM, H - 44, W - RM, H - 44)
    canv.setFillColor(GRAY)
    canv.setFont(SANS, 7)
    canv.drawString(LM, H - 36, "AGENTIC AI ENGINEERING  —  FROM ZERO TO PRODUCTION")
    if getattr(doc, "_current", ""):
        canv.drawRightString(W - RM, H - 36, doc._current)
    canv.setFillColor(GRAY2)
    canv.setFont(SANS, 8)
    canv.drawCentredString(W / 2, 30, "·  %d  ·" % doc.page)
    canv.restoreState()


# --------------------------------------------------------------------------
# Document template
# --------------------------------------------------------------------------

class EbookDoc(BaseDocTemplate):

    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)
        self._bk = 0
        self._current = ""

    def handle_documentBegin(self):
        super().handle_documentBegin()
        # reset per pass so TOC entries (incl. bookmark keys) are identical
        self._bk = 0
        self._current = ""

    def afterFlowable(self, fl):
        toc = getattr(fl, "_toc", None)
        if toc:
            level, text = toc
            key = "bk%d" % self._bk
            self._bk += 1
            self.notify("TOCEntry", (level, text, self.page, key))
            self.canv.bookmarkPage(key)
            # outline: parts and top-level chapters at 0, sections at 1
            self.canv.addOutlineEntry(text, key, max(0, level - 1), 0)
        ch = getattr(fl, "_chapter", None)
        if ch:
            self._current = ch


# --------------------------------------------------------------------------
# Markdown -> story
# --------------------------------------------------------------------------

BADGE_RE = re.compile(r"^-\s*[🟢🔵🟠🔴⚫]\s+LEVEL\s+(\d)\s*(?:—|–|-)?\s*(.*)$")
PART_RE = re.compile(r"^PART\s+(\d+)\s*—\s*(.*)$")

def build_story(md: str) -> list:
    lines = md.split("\n")
    # Skip the duplicated title block (cover page renders it)
    def drop_blank():
        while lines and not lines[0].strip():
            lines.pop(0)
    drop_blank()
    if lines and lines[0].startswith("# "):
        lines.pop(0)
    drop_blank()
    if lines and lines[0].startswith("## "):
        lines.pop(0)
    drop_blank()
    if lines and lines[0].strip() == "---":
        lines.pop(0)
    drop_blank()

    story = []
    para = []                      # paragraph buffer
    pending_callout = False
    list_mode = None               # 'bullet' | 'num' | 'check'
    list_items = []                # (text, continuation)
    list_cont = []                 # current item continuation lines

    def flush_para():
        nonlocal para, pending_callout
        if not para:
            return
        text = " ".join(para)
        style = S["callout"] if pending_callout else S["body"]
        p = Paragraph(inline(text), style)
        story.append(p)
        para = []
        pending_callout = False

    def flush_list():
        nonlocal list_mode, list_items
        if not list_items:
            return
        for idx, (text, cont) in enumerate(list_items, 1):
            body = inline(text)
            if cont:
                body += "<br/>" + inline(" ".join(cont))
            if list_mode == "bullet":
                p = Paragraph(body, S["li"], bulletText="●")
            elif list_mode == "check":
                p = Paragraph(body, S["check"], bulletText="☐")
            else:  # numbered
                p = Paragraph(body, S["num"], bulletText=f"{idx}.")
            story.append(p)
        list_items = []
        list_mode = None

    def start_list(mode, text):
        nonlocal list_mode, list_items, list_cont
        if list_mode != mode:
            flush_list()
            list_mode = mode
        list_cont = []
        list_items.append((text, list_cont))

    def add_h(level, text, style, toc_level):
        flush_para()
        flush_list()
        p = Paragraph(inline(text), style)
        if toc_level is not None:
            p._toc = (toc_level, plain(text))
        if toc_level is not None:
            p._chapter = plain(text)
        story.append(p)

    i = 0
    n = len(lines)
    while i < n:
        raw = lines[i]
        line = raw.rstrip()

        # fenced code block
        if line.strip().startswith("```"):
            flush_para()
            flush_list()
            code = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code.append(lines[i].replace("✅", "✓").replace("❌", "✗"))
                i += 1
            story.append(CodeBlock(code, CONTENT_W))
            i += 1
            continue

        if not line.strip():
            flush_para()
            flush_list()
            i += 1
            continue

        if line.strip() == "---":
            flush_para()
            flush_list()
            story.append(Spacer(1, 5))
            i += 1
            continue

        # table
        if line.lstrip().startswith("|") and i + 1 < n \
                and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            flush_para()
            flush_list()
            rows = []
            while i < n and lines[i].lstrip().startswith("|") and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            header, body = rows[0], rows[1:]
            ncols = len(header)
            # column widths from content
            widths = []
            for c in range(ncols):
                w = 0
                for row in rows:
                    if c < len(row):
                        w = max(w, stringWidth(plain(row[c]), SANS, 8.3))
                widths.append(w + 14)
            total = sum(widths)
            if total > CONTENT_W:
                widths = [w * CONTENT_W / total for w in widths]
            else:
                extra = (CONTENT_W - total) / ncols
                widths = [w + extra for w in widths]
            data = [[Paragraph(inline(h), S["cellh"]) for h in header]]
            for row in body:
                data.append([Paragraph(inline(c), S["cell"]) for c in row])
            t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
            tbl_style = [
                ("BACKGROUND", (0, 0), (-1, 0), TBL_HDR),
                ("GRID", (0, 0), (-1, -1), 0.5, TBL_LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ]
            for r in range(1, len(data)):
                if r % 2 == 0:
                    tbl_style.append(("BACKGROUND", (0, r), (-1, r), TBL_ZEBRA))
            t.setStyle(TableStyle(tbl_style))
            t.spaceBefore = 6
            t.spaceAfter = 8
            story.append(t)
            continue

        # headings
        if line.startswith("#### "):
            add_h(4, line[5:].strip(), S["h4"], None)
            i += 1
            continue
        if line.startswith("### "):
            text = line[4:].strip()
            flush_para()
            flush_list()
            p = Paragraph(inline(text), S["h3"])
            story.append(p)
            pending_callout = (text == "Why This Matters")
            i += 1
            continue
        if line.startswith("## "):
            add_h(2, line[3:].strip(), S["h2"], 2)
            i += 1
            continue
        if line.startswith("# "):
            text = line[2:].strip()
            m = PART_RE.match(text)
            flush_para()
            flush_list()
            if m:
                num, title = m.group(1), m.group(2).strip()
                story.append(PageBreak())
                story.append(PartDivider(f"PART {num}", title, CONTENT_W,
                                         f"Part {num} — {title}"))
            elif text == "FINAL DELIVERABLES":
                story.append(PageBreak())
                story.append(PartDivider("★", "FINAL DELIVERABLES", CONTENT_W,
                                         "Final Deliverables"))
            else:
                p = Paragraph(inline(text), S["h1"])
                p._toc = (1, plain(text))
                p._chapter = plain(text)
                story.append(p)
            i += 1
            continue

        # blockquote (closing quote)
        if line.startswith("> "):
            flush_para()
            flush_list()
            text = " ".join(x.strip()[2:] for x in [line] if x.strip().startswith("> "))
            text = text.replace("**", "")
            story.append(Spacer(1, 30))
            story.append(HRFlowable(width="28%", thickness=1.2,
                                    color=HexColor("#f0c36a"), hAlign="CENTER"))
            story.append(Paragraph(f"<i>{inline(text)}</i>", S["quote"]))
            i += 1
            continue

        # level badges
        m = BADGE_RE.match(line)
        if m:
            flush_para()
            flush_list()
            lvl = int(m.group(1))
            color = LEVEL_COLORS[lvl]
            desc = m.group(2).strip()
            p = Paragraph(
                f'<font color="{color}" size="9"><b>●</b></font>  '
                f'<font backColor="{color}" color="white" size="8"><b>LEVEL {lvl}</b></font>'
                f'  <font color="#334155" size="9"><b>{desc}</b></font>',
                S["badge"])
            story.append(p)
            i += 1
            continue

        # checkboxes
        if line.startswith("- [ ]"):
            start_list("check", line[len("- [ ]"):].strip())
            i += 1
            continue

        # bullet list
        m = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m:
            start_list("bullet", m.group(1).strip())
            i += 1
            continue

        # numbered list
        m = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if m:
            start_list("num", m.group(1).strip())
            i += 1
            continue

        # indented continuation of a list item
        if list_mode and line.startswith("  ") and list_items:
            list_cont.append(line.strip())
            i += 1
            continue

        # ordinary paragraph text
        para.append(line.strip())
        i += 1

    flush_para()
    flush_list()
    return story


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

def glyph_check(story):
    """Warn about characters missing from all embedded fonts.

    Checks the *rendered* content (code block lines, plain paragraph text,
    table cell text) — i.e. after emoji -> symbol conversion.
    """
    try:
        from fontTools.ttLib import TTFont as FT
        cmaps = {}
        for f in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSansMono.ttf"):
            cmaps[f] = FT(str(FD / f)).getBestCmap()
        texts = []
        for fl in story:
            if isinstance(fl, CodeBlock):
                texts.extend(fl._src)
            elif isinstance(fl, Paragraph):
                texts.append(fl.getPlainText())
            elif isinstance(fl, Table):
                for row in fl._cellvalues:
                    for cell in row:
                        if isinstance(cell, Paragraph):
                            texts.append(cell.getPlainText())
        missing = set()
        for t in texts:
            for ch in t:
                if ord(ch) < 128:
                    continue
                if not any(ord(ch) in cm for cm in cmaps.values()):
                    missing.add(ch)
        if missing:
            print("WARNING: glyphs missing from fonts:", " ".join(sorted(missing)))
        else:
            print("Glyph check: OK")
    except Exception as e:  # non-fatal
        print(f"Glyph check skipped: {e}")


def main():
    if not MD.exists():
        sys.exit(f"{MD} not found")
    md = MD.read_text(encoding="utf-8")

    story = build_story(md)
    glyph_check(story)

    toc = TableOfContents(
        levelStyles=[S["toc0"], S["toc1"], S["toc2"]],
        dotsMinLevel=1,
        rightColumnWidth=64,
    )

    front = [
        Spacer(1, 1),
        PageBreak(),
        Paragraph("CONTENTS", S["toc_title"]),
        Spacer(1, 6),
        toc,
        PageBreak(),
    ]

    doc = EbookDoc(
        str(OUT),
        pagesize=A4,
        leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
        title="Agentic AI Engineering — From Zero to Production",
        author="The Pareto Guide",
        subject="A mentor-led guide to building AI agents, from foundations "
                "to production engineering",
        creator="Arena ebook builder (reportlab)",
        pageCompression=1,
    )
    frame = Frame(LM, BM, CONTENT_W, PAGE_H - TM - BM,
                  id="main", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="book", frames=[frame], onPage=draw_page)])

    doc.multiBuild(front + story)

    pages = doc.page
    print(f"Built {OUT.name}: {pages} pages")
    print(f"  size: {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
