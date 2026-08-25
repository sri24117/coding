"""Part X - Integrations: Twilio/WhatsApp, Razorpay, Solr, Supabase, DSpace."""

BLOCKS = [
    ("part", "X", "Integrations From Your Projects",
     "Chapter 28 \u2022 Short, sharp sections \u2014 asked only when a project gets dug into."),

    ("h1", "Chapter 28 \u2014 Twilio / WhatsApp, Razorpay, Solr, Supabase, DSpace"),

    ("h2", "28.1 Twilio & WhatsApp Business API"),
    ("b", [
        "**Outbound**: POST to Twilio/WhatsApp API with a pre-approved template for business-initiated messages.",
        "**Inbound**: user message \u2192 provider POSTs a **webhook** to your backend \u2192 parse, route, reply.",
        "**Security**: verify `X-Twilio-Signature` (HMAC-SHA1 of the full URL + sorted POST params, keyed with your auth token). Reject mismatches with 403.",
        "**Delivery statuses**: status callbacks (sent/delivered/read/failed) \u2014 persist them; they're your audit trail.",
        "**Reliability**: process webhooks **idempotently** (dedupe by MessageSid) \u2014 providers retry; queue heavy work instead of blocking the webhook response.",
    ]),
    ("qa", "What happens when the Twilio webhook endpoint is down?",
     "Twilio retries with backoff for a bounded window. My consumer stores raw events before processing (so nothing "
     "is lost once we're back), dedupes by MessageSid, and returns 2xx fast \u2014 heavy processing happens async. "
     "If the outage exceeds the retry window, reconciliation jobs catch gaps."),

    ("h2", "28.2 Razorpay"),
    ("code", '''1. Backend creates an Order (amount, currency, receipt)
2. Frontend opens Checkout with order_id
3. User pays \u2192 Razorpay returns razorpay_payment_id + signature
4. Verify: HMAC-SHA256(order_id|payment_id, key_secret) == signature
5. Razorpay also POSTs webhook payment.captured \u2192 verify webhook secret
6. Mark order paid IDEMPOTENTLY (webhook may arrive twice)'''),
    ("b", [
        "Never trust the client-side success callback alone \u2014 **verify server-side** (signature or `GET /payments/{id}`).",
        "Webhook signature check + idempotent handling keyed by payment id.",
        "Store order \u2194 payment mapping and handle refunds/currency precision in the smallest unit (paise).",
    ]),

    ("h2", "28.3 Solr (Full-Text Search)"),
    ("b", [
        "Lucene-based search server: **inverted index** (term \u2192 document ids), not row scans \u2014 that's why full-text search is fast there and slow with `LIKE '%..%'`.",
        "Structure: documents in **cores/collections**; queries via `q=`, filters via `fq=`, faceting for counts.",
        "Workflow: app writes to DB \u2192 sync to Solr (indexing pipeline) \u2192 search UI queries Solr.",
        "**Solr vs SQL**: SQL `LIKE` can't rank relevance, tokenize, stem, or scale to millions of docs. Use SQL for exact structured filters, Solr for search.",
    ]),
    ("qa", "Solr vs LIKE in SQL \u2014 why not just use the database?",
     "`LIKE '%term%'` forces a full scan per query with no ranking or linguistic matching. Solr builds an inverted "
     "index once and answers relevance-ranked queries in milliseconds, with facets and highlighting. Cost: another "
     "system to operate and keep in sync \u2014 that's the trade-off to state."),

    ("h2", "28.4 Supabase"),
    ("b", [
        "Managed **Postgres** + auth + storage + realtime, with a generated API (PostgREST).",
        "Auth issues JWTs; **Row Level Security** policies enforce per-user/per-tenant access inside the database.",
        "Good fit for PRISE-style products: Postgres features (JSONB) with built-in auth and RLS isolation.",
        "Watch-outs: connection limits, long-running transactions, and keeping RLS policies tested like code.",
    ]),

    ("h2", "28.5 DSpace (I-EMeRG E-Library)"),
    ("b", [
        "Open-source **digital repository** platform: communities \u2192 collections \u2192 items \u2192 bundles \u2192 bitstreams (files).",
        "Stack: Postgres for metadata, Solr for search/discovery, persistent identifiers (handles).",
        "Your angle: configuring the repository, metadata schemas, submission workflows, access policies, and Solr-backed search \u2014 enough to explain the architecture honestly.",
    ]),
    ("qa", "What did you actually do on the I-EMeRG E-Library?",
     "Set up and customized DSpace as the institutional repository: defined communities/collections mirroring the "
     "institution's structure, metadata and submission workflows, role-based access to restricted material, and "
     "search via Solr. I can walk through how a submission travels from upload to indexed, discoverable item."),
    ("pb",),
]
