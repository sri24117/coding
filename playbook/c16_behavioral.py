"""Part XVI - HR & behavioral questions with STAR answers."""

BLOCKS = [
    ("part", "XVI", "HR & Behavioral Questions",
     "Chapter 35 \u2022 Answers drafted from your actual projects. Customize the details, keep the shape."),

    ("h1", "Chapter 35 \u2014 Behavioral Round"),

    ("h2", "35.1 Tell Me About Yourself (90-second script)"),
    ("p", "\u201cI'm a backend engineer with about two-plus years building production APIs in Python \u2014 Django REST, "
     "FastAPI, and Flask \u2014 with MySQL, PostgreSQL, and Redis underneath. A project I'm proud of is the attendance "
     "platform serving 75+ remote locations: I owned the API and the database work \u2014 indexing, connection pooling, "
     "Redis caching \u2014 which brought dashboard latency down about 30%. More recently I've been deep in generative AI: "
     "I built LeadSprint, an LLM-driven lead-nurturing system on FastAPI with LangChain, WhatsApp and Twilio, and I "
     "worked on PRISE 3.0, a multi-tenant AI SaaS with a Next.js/FastAPI/Supabase stack. I'm looking for a backend "
     "role where AI engineering is real product work, not experiments \u2014 which is why this role caught my eye.\u201d"),

    ("h2", "35.2 STAR Stories From Your Projects"),
    ("table",
     ["Question", "Situation / Task", "Action", "Result"],
     [
         ["Biggest technical challenge / performance work",
          "Attendance dashboards were slow at shift peaks across 75 locations",
          "Profiled with query counts + EXPLAIN; added composite indexes, fixed N+1s, cached aggregates in Redis with TTL + write invalidation, added connection pooling",
          "~30% latency drop on P95; DB load visibly down; smooth shift peaks"],
         ["Production incident",
          "Pick a real one: e.g. webhook backlog/duplicate processing during a provider outage",
          "Detected via logs/alarms \u2192 paused consumers \u2192 made handlers idempotent (dedupe by message/payment id) \u2192 replayed safely \u2192 added alerting",
          "No data loss/duplication; runbook written so recurrence is minutes, not hours"],
         ["Multi-tenant security decision (PRISE)",
          "Tenants sharing one schema \u2014 leak risk",
          "Layered enforcement: JWT tenant claim, scoped repositories/permissions, tenant-keyed caches, RLS in Postgres, cross-tenant CI tests",
          "Isolation failures fail closed; zero cross-tenant incidents"],
         ["Conflict / disagreement",
          "Disagreement on stack or design (e.g. SQLite vs Postgres, LangChain vs raw SDK)",
          "Framed as trade-offs, prototyped both briefly, decided on evidence + reversibility",
          "Decision stuck, no hard feelings; can explain what would change your mind"],
         ["Failure & learning",
          "An optimization or feature that didn't work first try (e.g. cache that went stale)",
          "Measured, found wrong invalidation assumptions, fixed TTL/invalidation, added tests",
          "Lesson: cache design = invalidation design; now I write the invalidation story first"],
         ["Leadership / ownership",
          "Owned attendance platform end to end with limited supervision",
          "Broke work into milestones, communicated risks early, wrote docs/runbooks",
          "System ran uneventfully across 75 locations; team could self-serve via docs"],
     ],
     [0.2, 0.28, 0.34, 0.18]),

    ("h2", "35.3 The Standard Set \u2014 How to Answer"),
    ("drill", [
        ("FAQ", "Why are you changing jobs? \u2014 Pull toward growth (AI-first backend work, senior mentorship, product scale), never push against your current team."),
        ("FAQ", "Why this company/role? \u2014 Reference their stack/product specifically; map to your Tier-1/2 strengths."),
        ("FAQ", "Where do you see yourself in 3\u20135 years? \u2014 Senior backend/AI engineer owning systems end to end; depth over titles."),
        ("I", "What's your biggest weakness? \u2014 Real one + system you built to counter it (e.g. over-engineering \u2192 timebox prototypes, measure first)."),
        ("FAQ", "Describe a time you disagreed with a teammate. (Use the conflict STAR above.)"),
        ("I", "How do you handle tight deadlines? \u2014 Scope negotiation: ship the critical path, cut nice-to-haves explicitly, communicate early."),
        ("I", "How do you stay current? \u2014 Building things (LeadSprint), reading release notes/changelogs of your daily tools, focused courses."),
        ("FAQ", "What are your salary expectations? \u2014 Give a researched range, anchor on market data, defer details to offer stage."),
        ("FAQ", "Do you have questions for us? \u2014 Ask about: on-call and incident culture, how AI features are evaluated, team's biggest technical risk, growth path."),
    ]),
    ("box", "Remember this",
     "Every behavioral answer: **under 2 minutes**, one story, your actions in \u201cI\u201d not \u201cwe\u201d, and a result with a "
     "number or a concrete artifact (runbook, test suite, doc).", "tip"),
    ("pb",),
]
