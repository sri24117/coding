#!/usr/bin/env python3
"""Build `Srikanth-Backend-GenAI-Interview-Playbook.pdf` from the markdown book.

Pure-Python (fpdf2 + DejaVu fonts), no system dependencies, no network.

    python3 tools/make_pdf.py

The renderer handles exactly the markdown the book uses: ATX headings, fenced code
blocks, blockquotes, tables, bullet/numbered lists, horizontal rules, and the two
inline forms used in prose (**bold** and `code`).
"""
from __future__ import annotations

import math
import re
from datetime import date
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Srikanth-Backend-GenAI-Interview-Playbook.pdf"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF, SANS, MONO = "serif", "sans", "mono"

ACCENT = (17, 61, 110)        # deep blue
ACCENT_LIGHT = (52, 108, 168)
CODE_BG = (245, 246, 248)
CODE_RULE = (214, 219, 226)
GREY = (105, 112, 122)
QUOTE_BG = (247, 249, 252)

SOURCES = [
    "00-how-to-use-and-study-plan.md",
    "chapters/01-python-core.md",
    "chapters/02-django-drf.md",
    "chapters/03-fastapi-async-flask.md",
    "chapters/04-databases-caching.md",
    "chapters/05-rest-api-microservices.md",
    "chapters/06-security-multitenancy.md",
    "chapters/07-genai-rag-agents.md",
    "chapters/08-cloud-docker-devops.md",
    "chapters/09-system-design.md",
    "chapters/10-projects-behavioral.md",
]

INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*]+?\*)")
LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def clean_inline(text: str) -> str:
    """Markdown links -> their label; strip characters fpdf would misread."""
    return LINK_RE.sub(r"\1", text)


def plain(text: str) -> str:
    """For contexts rendered without inline formatting (table cells)."""
    return clean_inline(text).replace("**", "").replace("`", "")


CODE_PLACEHOLDER = "\x00%d\x00"
CODE_RE = re.compile(r"`[^`]+`")
EMPH_RE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*)")


def tokens(text: str) -> list[tuple[str, str]]:
    """(style, chunk) pairs with styles '', 'b', 'i', 'c'.

    Code spans are extracted FIRST (a `...` may contain *), then bold/italic are
    applied to the code-free remainder, then code is spliced back in.
    """
    codes: list[str] = []

    def keep(match: re.Match) -> str:
        codes.append(match.group(0)[1:-1])
        return CODE_PLACEHOLDER % (len(codes) - 1)

    no_code = CODE_RE.sub(keep, text)

    out: list[tuple[str, str]] = []
    for part in EMPH_RE.split(no_code):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            style, body = "b", part[2:-2]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            style, body = "i", part[1:-1]
        else:
            style, body = "", part

        for j, piece in enumerate(re.split(CODE_PLACEHOLDER.replace("%d", r"(\d+)"), body)):
            if j % 2 == 1:
                out.append(("c", codes[int(piece)]))
            elif piece:
                out.append((style, piece))
    return out


class Playbook(FPDF):
    chapter_title = ""

    # ---------------------------------------------------------------- chrome
    def header(self) -> None:
        if self.page_no() <= 2:
            return
        self.set_font(SANS, size=8)
        self.set_text_color(*GREY)
        self.set_y(8)
        self.cell(0, 5, clean_inline(self.chapter_title), align="L")
        self.cell(0, 5, "Srikanth Pendem  ·  Backend + GenAI", align="R",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(*CODE_RULE)
        self.set_line_width(0.2)
        self.line(self.l_margin, 15, self.w - self.r_margin, 15)
        self.set_y(self.t_margin)

    def footer(self) -> None:
        self.set_y(-14)
        self.set_font(SANS, size=8)
        self.set_text_color(*GREY)
        self.cell(0, 5, "The Backend + GenAI Interview Playbook", align="L")
        self.cell(0, 5, f"{self.page_no()} / {{nb}}", align="R")

    # ------------------------------------------------------------ primitives
    def content_width(self) -> float:
        return self.w - self.l_margin - self.r_margin

    def ensure_space(self, needed: float) -> None:
        if self.get_y() + needed > self.page_break_trigger:
            self.add_page()

    def rich(self, text: str, size: float = 10.2, leading: float = 5.0,
             indent: float = 0.0, color: tuple = (28, 30, 34),
             font: str = SERIF) -> None:
        """Render a prose paragraph with inline **bold** and `code`."""
        self.set_text_color(*color)
        self.set_x(self.l_margin + indent)
        width = self.content_width() - indent
        for style, chunk in tokens(clean_inline(text)):
            if style == "b":
                self.set_font(font, "B", size)
            elif style == "i":
                self.set_font(font, "I", size)
            elif style == "c":
                self.set_font(MONO, "", size - 0.7)
                self.set_text_color(140, 32, 62)
            else:
                self.set_font(font, "", size)
                self.set_text_color(*color)
            # wrap manually so mixed fonts stay on one flow
            words = chunk.split(" ")
            for i, word in enumerate(words):
                piece = word if i == len(words) - 1 else word + " "
                if self.get_x() + self.get_string_width(piece) > self.l_margin + width + indent:
                    self.ln(leading)
                    self.set_x(self.l_margin + indent)
                self.write(leading, piece)
        self.ln(leading)
        self.set_text_color(*color)

    def para_block(self, text: str, **kw) -> None:
        self.ensure_space(12)
        self.rich(text, **kw)
        self.set_y(self.get_y() + 1.6)

    def code(self, lines: list[str], lang: str = "") -> None:
        self.set_font(MONO, "", 7.9)
        line_h = 3.9
        pad = 2.2
        width = self.content_width()
        usable = width - 2 * pad

        wrapped: list[str] = []
        for raw in lines:
            raw = raw.replace("\t", "    ").rstrip()
            if not raw:
                wrapped.append("")
                continue
            current = ""
            for ch in raw:
                if self.get_string_width(current + ch) > usable:
                    wrapped.append(current)
                    current = "    " + ch          # continuation indent
                else:
                    current += ch
            wrapped.append(current)

        self.ensure_space(line_h * 2 + 6)
        start_y = self.get_y()
        if lang:
            self.set_font(MONO, "", 6.6)
            self.set_text_color(*GREY)
            self.set_fill_color(*CODE_BG)
            self.cell(width, 4.0, f"  {lang}", fill=True,
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font(MONO, "", 7.9)
        for line in wrapped:
            if self.get_y() + line_h > self.page_break_trigger:
                self.add_page()
            self.set_fill_color(*CODE_BG)
            self.set_text_color(24, 28, 34)
            self.cell(width, line_h, "  " + line, fill=True,
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        end_y = self.get_y()
        self.set_draw_color(*CODE_RULE)
        self.set_line_width(0.25)
        self.line(self.l_margin, start_y, self.l_margin, end_y)
        self.set_y(end_y + 2.4)

    def quote(self, lines: list[str]) -> None:
        text = " ".join(l.strip() for l in lines)
        self.ensure_space(14)
        start_y = self.get_y()
        self.set_fill_color(*QUOTE_BG)
        self.rich(text, size=9.6, leading=4.7, indent=6, color=(58, 64, 74), font=SERIF)
        end_y = self.get_y()
        self.set_fill_color(*ACCENT_LIGHT)
        self.rect(self.l_margin + 1, start_y, 1.1, max(end_y - start_y - 2, 3), style="F")
        self.set_y(end_y + 1.0)

    def bullets(self, items: list[tuple[int, str]], ordered: bool = False) -> None:
        counters: dict[int, int] = {}
        for level, text in items:
            counters[level] = counters.get(level, 0) + 1
            for deeper in [k for k in counters if k > level]:
                counters.pop(deeper, None)
            indent = 4.0 + level * 5.0
            marker = f"{counters[level]}." if ordered else ("•" if level == 0 else "–")
            self.ensure_space(8)
            x0 = self.l_margin + indent
            self.set_font(SERIF, "", 10.2)
            self.set_text_color(*ACCENT)
            self.set_xy(x0, self.get_y())
            self.write(5.0, marker + "  ")
            inline_x = self.get_x()
            self.set_x(inline_x)
            self.rich_at(text, x=inline_x, indent_to=inline_x, size=10.2, leading=5.0)
            self.set_y(self.get_y() + 1.0)

    def rich_at(self, text: str, x: float, indent_to: float,
                size: float = 10.2, leading: float = 5.0) -> None:
        """Rich text that wraps back to a specific x (used for list items)."""
        self.set_text_color(28, 30, 34)
        right = self.l_margin + self.content_width()
        for style, chunk in tokens(clean_inline(text)):
            if style == "b":
                self.set_font(SERIF, "B", size)
            elif style == "i":
                self.set_font(SERIF, "I", size)
            elif style == "c":
                self.set_font(MONO, "", size - 0.7)
                self.set_text_color(140, 32, 62)
            else:
                self.set_font(SERIF, "", size)
                self.set_text_color(28, 30, 34)
            words = chunk.split(" ")
            for i, word in enumerate(words):
                piece = word if i == len(words) - 1 else word + " "
                if self.get_x() + self.get_string_width(piece) > right:
                    self.ln(leading)
                    self.set_x(indent_to)
                self.write(leading, piece)
        self.ln(leading)

    def table(self, rows: list[list[str]]) -> None:
        header, body = rows[0], rows[1:]
        n = len(header)
        # column widths proportional to content, bounded
        maxw = [max(len(plain(c)) for c in col) for col in zip(*rows)]
        total = sum(maxw) or 1
        min_col = 26 if n <= 3 else 18
        widths = [max(self.content_width() * (w / total), min_col) for w in maxw]
        scale = self.content_width() / sum(widths)
        widths = [w * scale for w in widths]

        line_h = 4.4
        self.ensure_space(line_h * 3 + 6)

        def draw_row(cells: list[str], bold: bool, fill: bool) -> None:
            y0 = self.get_y()
            self.set_font(SANS, "B" if bold else "", 8.6)
            heights = []
            for i, cell in enumerate(cells):
                text = plain(cell)
                chars_per_line = max(int(widths[i] / (self.get_string_width("n") or 1)), 4)
                lines_needed = max(1, math.ceil(len(text) / chars_per_line))
                heights.append(lines_needed * line_h)
            row_h = max(heights)
            if y0 + row_h > self.page_break_trigger:
                self.add_page()
                y0 = self.get_y()
            if fill:
                self.set_fill_color(233, 238, 245)
                self.rect(self.l_margin, y0, self.content_width(), row_h, style="F")
            self.set_text_color(28, 30, 34)
            x = self.l_margin
            for i, cell in enumerate(cells):
                self.set_xy(x + 1.5, y0 + 1.0)
                self.multi_cell(widths[i] - 3, line_h, plain(cell), align="L")
                x += widths[i]
            self.set_y(y0 + row_h)
            self.set_draw_color(*CODE_RULE)
            self.set_line_width(0.2)
            self.line(self.l_margin, self.get_y(), self.l_margin + self.content_width(),
                      self.get_y())
            self.set_y(self.get_y() + 1.2)

        draw_row(header, bold=True, fill=True)
        for row in body:
            draw_row(row, bold=False, fill=False)
        self.set_y(self.get_y() + 1.5)

    # ------------------------------------------------------------- headings
    def chapter(self, title: str, subtitle: str) -> None:
        self.chapter_title = title
        self.start_section(title, level=0)
        self.add_page()
        self.set_y(max(self.get_y(), 24))
        self.set_font(SANS, "B", 19)
        self.set_text_color(*ACCENT)
        self.multi_cell(self.content_width(), 9, clean_inline(title))
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.7)
        y = self.get_y() + 2
        self.line(self.l_margin, y, self.l_margin + 46, y)
        self.set_y(y + 5)
        if subtitle:
            self.set_font(SERIF, "I", 10.4)
            self.set_text_color(*GREY)
            self.multi_cell(self.content_width(), 5, clean_inline(subtitle))
            self.set_y(self.get_y() + 4)
        self.set_text_color(28, 30, 34)

    def heading(self, text: str, level: int) -> None:
        text = clean_inline(text)
        if level == 3:
            self.start_section(text, level=1)
            self.ensure_space(34)
            self.set_y(self.get_y() + 3.0)
            self.set_font(SANS, "B", 11.0)
            self.set_text_color(*ACCENT)
            self.multi_cell(self.content_width(), 5.4, text)
            self.set_y(self.get_y() + 1.4)
        elif level == 2:
            self.ensure_space(26)
            self.set_y(self.get_y() + 3.4)
            self.set_font(SANS, "B", 13.0)
            self.set_text_color(*ACCENT_LIGHT)
            self.multi_cell(self.content_width(), 6.4, text)
            self.set_y(self.get_y() + 1.6)
        else:
            self.ensure_space(18)
            self.set_y(self.get_y() + 1.6)
            self.set_font(SANS, "B", 10.2)
            self.set_text_color(28, 30, 34)
            self.multi_cell(self.content_width(), 5.2, text)
            self.set_y(self.get_y() + 1.0)
        self.set_text_color(28, 30, 34)

    def rule(self) -> None:
        self.set_y(self.get_y() + 2)
        self.set_draw_color(*CODE_RULE)
        self.set_line_width(0.2)
        y = self.get_y()
        self.line(self.l_margin, y, self.l_margin + self.content_width(), y)
        self.set_y(y + 3)


# ------------------------------------------------------------------ front matter
def cover(pdf: Playbook) -> None:
    pdf.add_page()
    pdf.set_y(52)
    pdf.set_font(SANS, "B", 11)
    pdf.set_text_color(*ACCENT_LIGHT)
    pdf.cell(0, 6, "MOCK EXAM PREP SERIES  ·  VOLUME 1", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font(SANS, "B", 30)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(pdf.content_width(), 13, "The Backend +\nGenAI Interview\nPlaybook")
    pdf.set_y(pdf.get_y() + 6)
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(1.0)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + 70, pdf.get_y())
    pdf.set_y(pdf.get_y() + 10)
    pdf.set_font(SERIF, "", 12.5)
    pdf.set_text_color(28, 30, 34)
    pdf.multi_cell(pdf.content_width(), 6.4,
                   "100 interview-ready challenge questions with answers, "
                   "analogies and code — built line by line from one resume.")
    pdf.set_y(pdf.get_y() + 14)
    pdf.set_font(SANS, "", 10.5)
    pdf.set_text_color(*GREY)
    for line in ["SRIKANTH PENDEM",
                 "Python Backend  ·  Generative AI Engineer",
                 "FastAPI · Django · Flask · PostgreSQL · MySQL · Redis",
                 "RAG · LangChain · Agentic AI · AWS · Docker · Multi-tenant SaaS"]:
        pdf.cell(0, 6, line, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(-40)
    pdf.set_font(SANS, "", 8.6)
    pdf.set_text_color(*GREY)
    pdf.multi_cell(pdf.content_width(), 5,
                   f"Compiled {date.today():%d %B %Y}  ·  "
                   "Every question has: what it tests, the answer to say aloud, "
                   "an analogy, code, and the follow-up.",
                   align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


TOC_PAGES = 4


def toc_page(pdf: Playbook, outline) -> None:
    start_page = pdf.page_no()
    pdf.set_font(SANS, "B", 15)
    pdf.set_text_color(*ACCENT)
    pdf.cell(0, 9, "Contents", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(pdf.get_y() + 2)
    for section in outline:
        level = section.level
        if level == 0:
            pdf.set_font(SANS, "B", 9.6)
            pdf.set_text_color(*ACCENT)
            indent = 0
        else:
            pdf.set_font(SERIF, "", 8.8)
            pdf.set_text_color(60, 64, 72)
            indent = 6
        if pdf.get_y() > pdf.page_break_trigger:
            pdf.add_page()
        x = pdf.l_margin + indent
        pdf.set_x(x)
        # dot leader + page number on the right
        title = section.name
        max_w = pdf.content_width() - indent - 12
        while pdf.get_string_width(title) > max_w and len(title) > 12:
            title = title[:-2]
        pdf.write(4.9, title)
        dots = max(2, int((pdf.l_margin + pdf.content_width() - 8 - pdf.get_x()) /
                          pdf.get_string_width(".")))
        pdf.set_text_color(180, 185, 192)
        pdf.write(4.9, " " + "." * dots + " ")
        pdf.set_text_color(*ACCENT if level == 0 else (60, 64, 72))
        pdf.write(4.9, str(section.page_number))
        pdf.ln(5.4)

    # fpdf2 requires the ToC to occupy exactly the reserved number of pages
    while pdf.page_no() < start_page + TOC_PAGES - 1:
        pdf.add_page()


# ------------------------------------------------------------------ markdown
def render_markdown(pdf: Playbook, text: str, first_chapter_title: str) -> None:
    lines = text.splitlines()
    i = 0
    chapter_opened = False
    pending_subtitle: list[str] = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # fenced code -------------------------------------------------------
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            block: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            pdf.code(block, lang)
            continue

        # tables ------------------------------------------------------------
        if stripped.startswith("|") and i + 1 < len(lines) and \
                re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            rows = [[c.strip() for c in stripped.strip("|").split("|")]]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            pdf.table(rows)
            continue

        # headings ----------------------------------------------------------
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level, text_ = len(m.group(1)), m.group(2).strip()
            if level == 1:
                # collect the italic subtitle line that follows
                j = i + 1
                subtitle_lines: list[str] = []
                while j < len(lines) and (not lines[j].strip() or
                                          lines[j].strip().startswith("###") or
                                          lines[j].strip().startswith(">")):
                    if lines[j].strip().startswith("###"):
                        subtitle_lines.append(lines[j].strip().lstrip("# ").strip())
                    j += 1
                    if subtitle_lines:
                        break
                title = clean_inline(text_)
                pdf.chapter(title, subtitle_lines[0] if subtitle_lines else "")
                chapter_opened = True
            elif level == 2 and not chapter_opened:
                pdf.chapter(first_chapter_title, "")
                chapter_opened = True
                pdf.heading(text_, 2)
            else:
                pdf.heading(text_, level)
            i += 1
            continue

        # horizontal rule ----------------------------------------------------
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", stripped):
            pdf.rule()
            i += 1
            continue

        # blockquote ---------------------------------------------------------
        if stripped.startswith(">"):
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            pdf.quote([q for q in quote_lines if q])
            continue

        # lists --------------------------------------------------------------
        if re.match(r"^\s*[-*]\s+", line) or re.match(r"^\s*\d+\.\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.\s+", line))
            items: list[tuple[int, str]] = []
            while i < len(lines) and (re.match(r"^\s*[-*]\s+", lines[i]) or
                                      re.match(r"^\s*\d+\.\s+", lines[i])):
                raw = lines[i]
                indent = len(raw) - len(raw.lstrip())
                body = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", raw)
                items.append((min(indent // 2, 3), body))
                i += 1
            pdf.bullets(items, ordered=ordered)
            continue

        # blank --------------------------------------------------------------
        if not stripped:
            i += 1
            continue

        # paragraph ----------------------------------------------------------
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(("#", ">", "|", "```", "- ", "* "))
                    or re.match(r"^\d+\.\s", nxt) or re.match(r"^-{3,}$", nxt)):
                break
            para.append(nxt)
            i += 1
        pdf.para_block(" ".join(para))


def main() -> None:
    pdf = Playbook(format="A4")
    pdf.set_margins(18, 20, 18)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.alias_nb_pages()
    pdf.set_title("The Backend + GenAI Interview Playbook — 100 Questions")
    pdf.set_author("Srikanth Pendem")
    pdf.set_subject("Mock interview prep: Python backend, FastAPI/Django, SQL, "
                    "security, RAG/LLM, AWS, system design")

    for family, regular, bold in [
        (SERIF, "DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf"),
        (SANS, "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
        (MONO, "DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf"),
    ]:
        pdf.add_font(family, "", str(FONT_DIR / regular))
        pdf.add_font(family, "B", str(FONT_DIR / bold))
        pdf.add_font(family, "I", str(FONT_DIR / regular))
        pdf.add_font(family, "BI", str(FONT_DIR / bold))

    cover(pdf)
    pdf.add_page()
    pdf.insert_toc_placeholder(toc_page, pages=TOC_PAGES)

    for name in SOURCES:
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        title = path.stem.replace("-", " ").title()
        render_markdown(pdf, text, title)

    pdf.output(str(OUT))
    print(f"wrote {OUT}")
    print(f"pages: {pdf.page_no()}")


if __name__ == "__main__":
    main()
