"""Part V - SQL, MySQL, PostgreSQL, Redis."""

BLOCKS = [
    ("part", "V", "Databases & Caching",
     "Chapters 8\u201311 \u2022 Your resume claims real optimization work here. Expect depth."),

    # ============================================================ CH 8
    ("h1", "Chapter 8 \u2014 SQL Fundamentals"),

    ("h2", "8.1 Logical Execution Order"),
    ("code", '''FROM / JOIN \u2192 WHERE \u2192 GROUP BY \u2192 HAVING \u2192 SELECT \u2192 DISTINCT \u2192 ORDER BY \u2192 LIMIT'''),
    ("p", "Why this matters: you can't use a SELECT alias in WHERE, and HAVING filters **after** grouping "
     "while WHERE filters **before**."),

    ("h2", "8.2 JOINs"),
    ("table",
     ["Join", "Returns"],
     [
         ["INNER", "Only matching rows on both sides"],
         ["LEFT", "All left rows + matches (NULL when no match)"],
         ["RIGHT", "All right rows + matches"],
         ["FULL OUTER", "All rows both sides (not in MySQL)"],
         ["CROSS", "Cartesian product \u2014 usually a bug"],
     ],
     [0.2, 0.8]),

    ("h2", "8.3 GROUP BY, HAVING, CTEs, Window Functions"),
    ("code", '''-- CTE: named subquery, readable, reusable
WITH daily AS (
    SELECT location_id, DATE(check_in) AS day, COUNT(*) AS entries
    FROM attendance GROUP BY 1, 2
)
SELECT location_id, AVG(entries) FROM daily GROUP BY 1;

-- Window: aggregate without collapsing rows
SELECT employee_id, check_in,
       ROW_NUMBER() OVER (PARTITION BY employee_id
                          ORDER BY check_in) AS rn
FROM attendance;'''),
    ("table",
     ["Function", "Behavior on ties"],
     [
         ["`ROW_NUMBER()`", "Unique sequence \u2014 1,2,3,4"],
         ["`RANK()`", "Skips \u2014 1,2,2,4"],
         ["`DENSE_RANK()`", "No skip \u2014 1,2,2,3"],
         ["`SUM(...) OVER (...)`", "Running total across partition order"],
     ],
     [0.3, 0.7]),

    ("h2", "8.4 Transactions, Normalization"),
    ("b", [
        "**ACID**: Atomicity (all-or-nothing), Consistency, Isolation (concurrent txns don't interfere), Durability (committed = saved).",
        "**Normalization**: 1NF no repeating groups \u2192 2NF no partial key dependency \u2192 3NF no transitive dependency. Denormalize deliberately for read speed, never by accident.",
        "Anomalies without normalization: update one clinic's name in 10,000 rows and miss some.",
    ]),
    ("qa", "WHERE vs HAVING?",
     "WHERE filters rows **before** grouping (can't use aggregates); HAVING filters **groups after** aggregation. "
     "`WHERE status='active' GROUP BY location HAVING COUNT(*) > 100`."),

    # ============================================================ CH 9
    ("h1", "Chapter 9 \u2014 MySQL"),

    ("h2", "9.1 How InnoDB Indexes Work"),
    ("b", [
        "Indexes are **B-trees**: balanced trees giving O(log n) lookup, and \u2014 critically \u2014 ordered ranges.",
        "**Clustered index**: InnoDB stores the table *by* the primary key. Secondary indexes store the PK value, so a lookup is index \u2192 PK \u2192 row (\u201cbookmark lookup\u201d).",
        "**Composite indexes** obey the **leftmost prefix rule**: `INDEX(a, b)` serves queries on `a`, `a AND b`, and `ORDER BY b` when `a` is fixed \u2014 but NOT queries on `b` alone.",
        "**Covering index**: all columns the query needs live in the index \u2192 no table lookup (`Using index` in EXPLAIN).",
        "**Cardinality** = number of distinct values; put equality/high-selectivity columns first, range columns last.",
    ]),
    ("qa", "INDEX(user_id, created_at) vs INDEX(created_at, user_id) \u2014 why does order matter?",
     "For \u201call of user 42's rows, newest first\u201d \u2014 `WHERE user_id=42 ORDER BY created_at DESC` \u2014 "
     "`(user_id, created_at)` is perfect: equality on the first column, then walk the second already sorted, no filesort. "
     "`(created_at, user_id)` can't jump to one user \u2014 user_id is scattered across the date ordering \u2014 so it scans "
     "and filters. Rule: **equality columns first, then the range/sort column**."),
    ("h2", "9.2 Reading EXPLAIN"),
    ("table",
     ["Column", "What to check"],
     [
         ["`type`", "ALL = full scan (bad); index; range; ref; const (great)"],
         ["`key`", "Which index was actually used \u2014 NULL means none"],
         ["`rows`", "Estimated rows examined \u2014 should shrink after adding indexes"],
         ["`Extra`", "`Using filesort` / `Using temporary` = red flags; `Using index` = covering"],
     ],
     [0.16, 0.84]),
    ("h2", "9.3 Isolation, Locks, Deadlocks"),
    ("table",
     ["Level", "Phenomena allowed", "Notes"],
     [
         ["READ UNCOMMITTED", "Dirty reads", "Rarely used"],
         ["READ COMMITTED", "Non-repeatable reads", "Postgres default"],
         ["REPEATABLE READ", "Phantoms possible", "**MySQL/InnoDB default**"],
         ["SERIALIZABLE", "None", "Slowest"],
     ],
     [0.3, 0.32, 0.38]),
    ("b", [
        "InnoDB uses row locks (MVCC for reads); `SELECT ... FOR UPDATE` locks rows inside a transaction.",
        "**Deadlock**: two transactions wait on each other's locks; InnoDB detects and kills one \u2014 retry on deadlock in the app.",
        "Keep transactions **short**: no HTTP calls or long loops between BEGIN and COMMIT.",
    ]),
    ("h2", "9.4 Connection Pooling & Resume Claims"),
    ("p", "Each DB connection costs memory (~MB) and a handshake. A pool (PgBouncer / SQLAlchemy `pool_size` / "
     "`CONN_MAX_AGE` in Django) keeps warm connections reused across requests. Size it to roughly the number of DB "
     "cores \u00d7 2, not \u201cas many as workers\u201d."),
    ("box", "If the interviewer asks this, think like this",
     "\u201cHow did you get 25\u201330% performance improvements in MySQL?\u201d \u2192 chain: identified slow queries with the slow "
     "query log + EXPLAIN \u2192 added composite/covering indexes matching real WHERE/ORDER BY patterns \u2192 rewrote "
     "hot queries (pagination via keyset instead of OFFSET) \u2192 enabled connection pooling so bursts from 75 locations "
     "didn't storm the server \u2192 measured before/after. Name the tool, the change, and the number.", "think"),

    # ============================================================ CH 10
    ("h1", "Chapter 10 \u2014 PostgreSQL"),

    ("h2", "10.1 Postgres vs MySQL"),
    ("table",
     ["", "PostgreSQL", "MySQL (InnoDB)"],
     [
         ["Default isolation", "READ COMMITTED", "REPEATABLE READ"],
         ["Concurrency", "MVCC (multi-version rows)", "MVCC + gap locks"],
         ["JSON", "`JSONB` \u2014 binary, GIN-indexable", "`JSON` \u2014 text-stored"],
         ["Advanced types", "arrays, hstore, ranges, full-text", "Limited"],
         ["Typical pick", "Complex data, Supabase ecosystem", "Simple high-volume CRUD"],
     ],
     [0.2, 0.4, 0.4]),
    ("h2", "10.2 MVCC in Two Sentences"),
    ("p", "Readers never block writers: each row has versions tagged with transaction ids; a transaction sees the "
     "snapshot that was current when it started. Old versions are cleaned by **VACUUM** \u2014 if autovacuum lags, the "
     "table bloats."),
    ("h2", "10.3 Index Types"),
    ("table",
     ["Type", "Use for"],
     [
         ["B-tree", "Default; equality + range + ORDER BY"],
         ["GIN", "JSONB containment, arrays, full-text search"],
         ["GiST", "Geometry, range types, nearest-neighbor"],
         ["BRIN", "Huge naturally-ordered tables (timestamps by insertion)"],
         ["Partial / expression", "`WHERE active`, `LOWER(email)`"],
     ],
     [0.24, 0.76]),
    ("h2", "10.4 EXPLAIN ANALYZE"),
    ("code", '''EXPLAIN ANALYZE
SELECT * FROM attendance
WHERE location_id = 9 AND check_in >= NOW() - INTERVAL '1 day';
-- look for: Seq Scan (bad on big tables), Index Scan/Bitmap (good),
-- actual rows vs estimated rows, total time'''),
    ("p", "Connect to **Supabase / PRISE**: PRISE 3.0's Postgres stores structured AI outputs as JSONB, queried with "
     "`->>` and GIN-indexed containment \u2014 a good concrete example of Postgres features doing real work."),

    # ============================================================ CH 11
    ("h1", "Chapter 11 \u2014 Redis & Caching"),

    ("h2", "11.1 What Redis Is"),
    ("p", "An **in-memory** key-value store: sub-millisecond reads, rich data structures, TTL support. "
     "Uses: cache, sessions, rate limiting, queues, locks, pub/sub."),
    ("table",
     ["Structure", "Example use"],
     [
         ["String", "Cached JSON blob, counters (`INCR`)"],
         ["Hash", "Object fields (`HSET user:9 name ...`)"],
         ["List", "Queues (`LPUSH`/`BRPOP`), recent activity"],
         ["Set", "Dedup, \u201cwho's online\u201d"],
         ["Sorted set (ZSET)", "Leaderboards, delayed jobs by score"],
     ],
     [0.26, 0.74]),

    ("h2", "11.2 Caching Patterns"),
    ("code", '''Cache-aside (most common):
Request \u2192 check Redis \u2192 HIT \u2192 return
                       \u2192 MISS \u2192 query MySQL \u2192 write to Redis (TTL) \u2192 return

Write-through:    every write updates DB + cache together
Cache invalidation: delete key on write, or rely on short TTL'''),
    ("b", [
        "**TTL** everywhere \u2014 no key should live forever without a reason.",
        "**Eviction** when memory is full: `allkeys-lru` (common), `volatile-lru`, `noeviction` (writes fail \u2014 deliberate).",
        "**Stampede**: hot key expires \u2192 500 requests rebuild it at once. Fix: per-request lock (`SETNX`), early refresh, or jittered TTLs.",
        "Tenant-aware keys: `tenant:{id}:config` \u2014 never share cached data across tenants.",
    ]),
    ("qa", "What happens if Redis goes down?",
     "Design for it: the cache is an optimization, not a source of truth \u2014 the app falls back to the database "
     "(load spikes, so the DB needs headroom), requests stay correct but slower. Mitigations: Redis persistence "
     "(RDB/AOF) or replication/sentinel for fast failover, circuit-break the cache client so timeouts don't cascade, "
     "and keep session fallbacks (JWT is stateless, so auth survives). Rate limits may briefly fail open or closed \u2014 "
     "decide which is acceptable in advance."),
    ("qa", "How would you rate-limit with Redis?",
     "Per key `api:user:{id}`, `INCR` + `EXPIRE` on first hit for a fixed window; a sliding window via sorted sets "
     "(timestamp scores, `ZREMRANGEBYSCORE`, `ZCARD`) for smoother limits. Return 429 with `Retry-After` when over."),
    ("pb",),
]
