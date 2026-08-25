"""Part XI - System Design."""

BLOCKS = [
    ("part", "XI", "System Design",
     "Chapter 29 \u2022 Essential at your level. Show a method, not just an answer."),

    ("h1", "Chapter 29 \u2014 System Design"),

    ("h2", "29.1 The Method (run this every time)"),
    ("num", [
        "**Clarify requirements** (1\u20132 min): users, scale, consistency needs, latency targets.",
        "**Back-of-envelope**: DAU \u00d7 actions \u2192 requests/sec; storage = records \u00d7 size.",
        "**API design**: list 4\u20136 endpoints with methods and payloads.",
        "**Data model**: tables/collections + which store (SQL vs cache vs object store).",
        "**High-level diagram**: client \u2192 LB \u2192 service \u2192 data layer; add queue for async work.",
        "**Scale & failure**: caching, indexes, replicas, queues, hotspots, what breaks at 10\u00d7.",
    ]),

    ("h2", "29.2 Deep Dive: Attendance System (your project)"),
    ("code", '''75+ remote locations (bursts at start/end of shift)
        \u2192 Load Balancer
        \u2192 Django REST API (stateless, horizontally scaled)
           \u2192 Redis: hot aggregates, rate limits, idempotency keys
           \u2192 MySQL: primary DB (composite indexes, pooling)
        \u2192 async workers: reports, notifications
        \u2192 logging / monitoring (per-location dashboards)'''),
    ("b", [
        "**Concurrency**: 1,000+ daily entries, spiky \u2014 bursts are handled by stateless workers + connection pooling; duplicate attempts blocked by a unique constraint (employee, date, type) \u2192 race-safe.",
        "**Caching**: per-location daily summaries in Redis (short TTL + invalidate on write) \u2014 dashboards stop hammering MySQL.",
        "**Offline-ish locations**: client retries with idempotency keys so flaky networks don't double-record.",
        "**Failure modes**: Redis down \u2192 fall back to DB; DB down \u2192 buffer entries in a queue; explain both.",
        "**Scaling story**: read replica for dashboards; partition by month if the table grows; add locations without code changes (tenant-style config).",
    ]),
    ("box", "If the interviewer asks this, think like this",
     "Any \u201chow does it handle X?\u201d \u2192 name the **mechanism** (pool, cache, queue, constraint), the **failure mode** "
     "(what breaks first), and the **observable signal** (metric/alarm that tells you). Mechanism + failure + signal "
     "is the senior-sounding shape.", "think"),

    ("h2", "29.3 Six Quick Designs"),
    ("h3", "URL shortener"),
    ("p", "POST long URL \u2192 base62 id (autoincrement or hash) stored in SQL with TTL \u2192 302 redirect. "
     "Cache hot mappings in Redis; counters table for analytics. Key talk: collisions, 301 vs 302, abuse."),
    ("h3", "Notification system"),
    ("p", "API \u2192 queue (fan-out decoupled) \u2192 channel workers (email/SMS/push) with provider retries, "
     "per-user dedupe + preferences, delivery status table. Key talk: backpressure, exactly-once-ish delivery."),
    ("h3", "WhatsApp messaging system"),
    ("p", "Client \u2192 API \u2192 message store + queue \u2192 WhatsApp provider \u2192 status webhooks update state; "
     "inbound webhooks routed to bots/agents. Key talk: ordering per conversation, webhook idempotency, template rules."),
    ("h3", "Multi-tenant SaaS"),
    ("p", "Shared schema + `tenant_id` everywhere \u2192 resolution via JWT \u2192 tenant-aware caching, quotas, "
     "and RLS as the last line. Key talk: isolation layers, noisy-neighbor mitigation (rate limits, quotas)."),
    ("h3", "Media storage platform"),
    ("p", "Uploads go client \u2192 S3 via **presigned URLs** (app never streams bytes); metadata in SQL; "
     "async workers generate thumbnails; CDN serves reads. Key talk: large-file handling, access control."),
    ("h3", "AI / RAG application"),
    ("p", "Ingest: upload \u2192 queue \u2192 chunk + embed \u2192 vector store with tenant metadata. "
     "Query: embed \u2192 retrieve \u2192 rerank \u2192 LLM with grounding \u2192 validated response. "
     "Key talk: cost control, evals, hallucination guards \u2014 this is your home turf, make it excellent."),

    ("h2", "29.4 Scaling Cheat Sheet"),
    ("table",
     ["Symptom", "Reach for"],
     [
         ["Same query, many times", "Cache (Redis) + TTL/invalidation"],
         ["Slow queries on big tables", "Indexes (EXPLAIN), pagination rewrite, read replica"],
         ["Connection storms", "Connection pooler"],
         ["Bursty work (emails, embeddings)", "Queue + workers, backpressure"],
         ["Single server ceiling", "Stateless app + LB + auto scaling"],
         ["Reads >> writes", "Read replicas, CDN, denormalized views"],
         ["Hotspots (one tenant)", "Per-tenant rate limits, quotas, sharding later"],
     ],
     [0.4, 0.6]),
    ("pb",),
]
