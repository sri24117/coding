# coding

## Agentic AI Engineering — From Zero to Production (eBook)

A readable PDF ebook of **The Pareto Guide: 20% of Knowledge That Delivers 80% of Results** — a mentor-led journey through agentic AI engineering.

| File | Purpose |
|------|---------|
| `ebook/Agentic-AI-Engineering-Guide.pdf` | The finished 59-page PDF ebook (cover, clickable TOC, bookmarks) |
| `ebook/guide.md` | The markdown source |
| `ebook/build_pdf.py` | Reproducible build script (pure-Python reportlab, no system deps) |

### Contents

14 parts · 17 chapters — foundations, Python for AI, Pydantic, LLM engineering,
plain-Python agents, LangChain, RAG, LangGraph, tools, memory,
human-in-the-loop, multi-agent systems, production engineering, evaluation &
security, product thinking — plus cheat sheets and 30/60/90-day study plans.

### Rebuilding the PDF

```bash
python3 -m venv .venv
.venv/bin/pip install reportlab
.venv/bin/python ebook/build_pdf.py
```

The build requires the DejaVu font family (TTF). Set `EBOOK_FONTS_DIR` to a
directory containing `DejaVuSans.ttf`, `DejaVuSans-Bold.ttf`,
`DejaVuSans-Oblique.ttf`, and `DejaVuSansMono.ttf` if they are not auto-detected.
