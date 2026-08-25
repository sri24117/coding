"""Intro: how to use the book, priorities, study plan, answer frameworks."""

BLOCKS = [
    ("part", "0", "How to Use This Book", "A handy playbook, not a textbook. Learn it, then practice saying it out loud."),

    ("h1", "The Five Layers"),
    ("p", "Every topic in this book is taught in five layers. Read them in order the first time; revise only layers 4\u20135 before the interview."),
    ("num", [
        "**Layer 1 \u2014 Fundamentals.** Plain-language explanations from first principles.",
        "**Layer 2 \u2014 Interview depth.** What interviewers expect from a 2+ year backend engineer.",
        "**Layer 3 \u2014 Questions & answers.** Basic \u2192 intermediate \u2192 advanced, with ideal answers.",
        "**Layer 4 \u2014 Resume defense.** Questions triggered by *your* resume lines and projects.",
        "**Layer 5 \u2014 Revision.** Cheat sheets, rapid fire, coding/SQL drills, mock prompts.",
    ]),
    ("box", None,
     "Knowing Django and *interviewing well about Django* are two different skills. "
     "For every topic, practice the spoken version out loud \u2014 30 to 60 seconds, no rambling.",
     "note"),

    ("h1", "Priority Tiers \u2014 Where to Spend Your Time"),
    ("p", "Not everything on your resume deserves equal study time. Based on your profile (Python backend + GenAI, ~2\u20133 years), prioritize like this:"),
    ("table",
     ["Tier", "Technologies", "Why"],
     [
         ["**Tier 1 \u2014 must be excellent**", "Python, Django/DRF, FastAPI, HTTP/REST, SQL, MySQL/PostgreSQL, query optimization, Redis, JWT/auth, backend architecture", "Every backend round opens here. A weak answer in these ends interviews early."],
         ["**Tier 2 \u2014 your differentiator**", "Generative AI, LLMs, embeddings, RAG, LangChain, agents, OpenAI APIs, multi-tenant SaaS, system design", "This is what makes you stand out from generic backend candidates."],
         ["**Tier 3 \u2014 working knowledge**", "Docker, Linux, AWS, Git, Nginx, Node.js, JavaScript, Next.js", "Expect practical questions, not deep theory. One day of revision each."],
         ["**Tier 4 \u2014 project-specific**", "Twilio, WhatsApp API, Razorpay, Supabase, Solr, DSpace", "Only asked when the interviewer digs into a specific project."],
     ],
     [0.17, 0.45, 0.38]),
    ("box", None,
     "Don't spend three days on Next.js internals and then miss a Django ORM or SQL indexing question \u2014 "
     "which is far more likely given your resume. Follow the tiers.", "trap"),

    ("h1", "A 14-Day Interview Sprint"),
    ("table",
     ["Days", "Focus", "Output"],
     [
         ["1\u20132", "Python fundamentals + advanced Python (Part I)", "Explain GIL, decorators, async, memory management out loud"],
         ["3", "HTTP & REST (Part II)", "Answer PUT vs PATCH, 401 vs 403, URL \u2192 page journey"],
         ["4\u20135", "Django + DRF, ORM performance (Part III)", "Defend the 30% latency story"],
         ["6", "FastAPI + Flask (Part IV)", "ASGI vs WSGI, DI, FastAPI vs Django"],
         ["7\u20138", "SQL, MySQL, PostgreSQL, Redis (Part V)", "Solve 15 SQL exercises, explain EXPLAIN"],
         ["9", "JWT/security + multi-tenancy (Part VI)", "Draw access/refresh flow, 3 tenancy models"],
         ["10", "Docker/Linux/AWS/Git/Nginx (Part VII) + JS/Node/Next (Part VIII)", "Rapid fire only"],
         ["11\u201312", "GenAI: LLMs, embeddings, RAG, LangChain, agents (Part IX)", "Explain your RAG pipeline end to end"],
         ["13", "System design + integrations (Parts X\u2013XI)", "Design attendance system on paper"],
         ["14", "Projects + resume defense + behavioral (Parts XII\u2013XVI)", "All 6 project pitches, out loud, timed"],
     ],
     [0.08, 0.55, 0.37]),

    ("h1", "How to Answer Any Question"),
    ("h2", "For knowledge questions: W-W-E-T"),
    ("num", [
        "**What** it is \u2014 one clean sentence.",
        "**Why** it exists / why it matters \u2014 the problem it solves.",
        "**Example** \u2014 from your own projects whenever possible.",
        "**Trade-off** \u2014 when you would *not* use it, or its cost. This last part is what separates 2-year engineers from 5-year engineers.",
    ]),
    ("h2", "For experience questions: STAR"),
    ("num", [
        "**Situation** \u2014 one line of context.",
        "**Task** \u2014 what you owned.",
        "**Action** \u2014 the technical steps *you* took (measure \u2192 change \u2192 verify).",
        "**Result** \u2014 with the number from your resume.",
    ]),
    ("box", "Remember this",
     "Never state a number on your resume that you can't reconstruct: what you measured, with which tool, "
     "before/after values, and the method. If you can't reconstruct it, rephrase the claim before the interview.", "tip"),

    ("h1", "The House Style of This Book"),
    ("b", [
        "**Q&A boxes (blue)** \u2014 likely interview questions with model answers.",
        "**Think-like-this boxes (amber)** \u2014 the reasoning chain to run in your head when a question lands.",
        "**Trap boxes (red)** \u2014 answers that sound right but get you rejected.",
        "**Remember-this boxes (green)** \u2014 the one sentence to keep.",
        "**Rapid-fire tags** \u2014 [B] basic, [I] intermediate, [A] advanced, [FAQ] frequently asked, [R] resume-specific.",
    ]),
    ("pb",),
]
