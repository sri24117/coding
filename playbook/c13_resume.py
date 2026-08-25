"""Part XIII - Resume defense, line by line."""

BLOCKS = [
    ("part", "XIII", "Resume Defense",
     "Chapter 31 \u2022 Every claim gets interrogated. Reconstruct each number or rephrase the claim."),

    ("h1", "Chapter 31 \u2014 Defending Your Resume Line by Line"),
    ("p", "Interviewers pick the lines with numbers. For each one below: know what you measured, with what tool, "
     "the before/after values, and the exact mechanism. Practice the answers out loud."),

    ("h2", "Claim: \u201cSupporting 1,000+ daily concurrent entries across 75+ remote locations\u201d"),
    ("drill", [
        ("R", "How did you measure concurrency \u2014 1,000 concurrent requests, or 1,000 entries per day? (define it precisely: entries/day with peaks of N requests/sec at shift start)"),
        ("R", "What was peak RPS and how do you know? (access logs / monitoring; keep the number ready)"),
        ("R", "How many app workers handled the peak? (gunicorn workers \u00d7 threads; back-of-envelope per-request time)"),
        ("R", "How did you handle race conditions on the same employee checking in twice? (unique constraint + idempotent API)"),
        ("R", "How did you prevent duplicate attendance? (constraint (employee, date, type); retries safe by design)"),
        ("R", "What happens when one location's network flaps mid-submission? (client retry with idempotency key; no double-counting)"),
    ]),

    ("h2", "Claim: \u201cReduced API latency by 30%\u201d"),
    ("drill", [
        ("R", "What was latency before and after \u2014 and which percentile? (P95: ~800ms \u2192 ~560ms; adjust to your real numbers)"),
        ("R", "Did you look at P50/P95/P99 differently? (P95 moved most \u2014 tail was slow queries)"),
        ("R", "How did you identify the bottleneck? (query counts + EXPLAIN + timing logs / APM \u2014 not guessing)"),
        ("R", "Which SQL queries changed, exactly? (dashboard summary query; location joins; pagination rewrite)"),
        ("R", "Which indexes did you create and why those column orders? (equality first, range/sort second \u2014 Chapter 9)"),
        ("R", "What did Redis cache, with what TTL, and how was it invalidated? (per-location daily summaries, 60s TTL, invalidated on write)"),
        ("R", "How did you benchmark before/after? (same payload set, load test, repeated runs)"),
        ("A", "If the interviewer challenges the number: stay with the method. \u201cI measured X with tool Y; happy to walk through the benchmark.\u201d"),
    ]),

    ("h2", "Claim: \u201cOptimized MySQL schemas, advanced indexing, connection pooling \u2014 25\u201330% improvement\u201d"),
    ("drill", [
        ("R", "Improvement in what \u2014 latency, throughput, or DB load? (pick one primary metric; know the others)"),
        ("R", "What did EXPLAIN show before vs after? (type ALL \u2192 ref/range; rows examined dropped from N to M)"),
        ("R", "What pooling did you use and what size? (app-level pool; size vs max_connections math)"),
        ("R", "Which schema change mattered most? (be specific: index, denormalized counter, or query rewrite)"),
    ]),

    ("h2", "Claim: \u201cMulti-tenant architecture / RBAC / JWT\u201d (PRISE and other work)"),
    ("drill", [
        ("R", "Which tenancy model and why that one? (shared schema: cost + ops simplicity; isolation enforced in code + RLS)"),
        ("R", "How would one tenant try to access another's data, and where does it fail? (walk the layers; \u201cfails closed\u201d)"),
        ("R", "What's in the JWT and what's deliberately NOT in it? (id, tenant_id, role; no PII/secrets)"),
        ("R", "How do you revoke access immediately? (refresh-token revocation / token version bump)"),
    ]),

    ("h2", "Claim: \u201cGenerative AI workflows with LangChain, OpenAI/Gemini\u201d"),
    ("drill", [
        ("R", "Draw your RAG pipeline on the whiteboard. (Chapter 25 \u2014 practice until it's automatic)"),
        ("R", "How did you evaluate it? (golden question set, retrieval recall, faithfulness \u2014 name numbers)"),
        ("R", "What's your prompt engineering workflow? (versioned prompts, eval before/after, no vibes-based changes)"),
        ("R", "When did you choose NOT to use an LLM? (rule-based routing / templated messages \u2014 cost + determinism)"),
    ]),

    ("h2", "Numbers You Should Know Cold"),
    ("table",
     ["Metric", "Prepare"],
     [
         ["Attendance peak RPS", "Number + how you measured (logs/APM)"],
         ["Latency before/after (P50/P95)", "Exact ms values, endpoint names"],
         ["Index list you added", "Names + column order + which query each served"],
         ["Pool size & DB max_connections", "The math connecting them"],
         ["Redis TTLs & hit rate", "Per cache key family"],
         ["RAG eval numbers", "Question count, retrieval recall, answer quality before/after"],
         ["Worker counts", "Gunicorn/Uvicorn workers per instance, instance count"],
     ],
     [0.38, 0.62]),
    ("box", "Remember this",
     "It is completely fine to say: \u201cThe number on my resume came from a load test I ran in staging against "
     "production-like data; here's how I measured it.\u201d What gets candidates rejected is a number they can't "
     "explain \u2014 not a modest one.", "tip"),
    ("pb",),
]
