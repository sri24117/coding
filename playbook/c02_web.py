"""Part II - HTTP, REST APIs & Web Fundamentals."""

BLOCKS = [
    ("part", "II", "Web & API Engineering",
     "Chapter 3 \u2022 Every Django/FastAPI/Flask question eventually reduces to HTTP."),

    ("h1", "Chapter 3 \u2014 HTTP, REST APIs & Web Fundamentals"),

    ("h2", "3.1 The Request/Response Lifecycle"),
    ("code", '''Browser \u2192 DNS lookup \u2192 TCP handshake (+ TLS) \u2192 HTTP request
   \u2192 (proxy / load balancer) \u2192 web server \u2192 framework
   \u2192 middleware \u2192 view/handler \u2192 ORM \u2192 database
   \u2192 response: status line + headers + body \u2192 browser'''),
    ("qa", "What happens after you type a URL into the browser?",
     "DNS resolves the domain to an IP \u2192 TCP (and TLS for https) connection to the server \u2192 "
     "the browser sends an HTTP GET with headers (Host, Accept, cookies) \u2192 the request passes a load "
     "balancer/reverse proxy into the app, through middleware to the view \u2192 the view queries the DB, "
     "renders or serializes data \u2192 the server responds with status + headers (Set-Cookie, Cache-Control) "
     "+ body \u2192 the browser parses HTML, fetches assets, renders."),

    ("h2", "3.2 Methods"),
    ("table",
     ["Method", "Purpose", "Safe", "Idempotent"],
     [
         ["GET", "Read a resource", "Yes", "Yes"],
         ["POST", "Create / non-idempotent action", "No", "**No**"],
         ["PUT", "Full replace (create at known URL)", "No", "**Yes**"],
         ["PATCH", "Partial update", "No", "No (can be)"],
         ["DELETE", "Remove", "No", "**Yes**"],
     ],
     [0.14, 0.4, 0.18, 0.28]),
    ("p", "**Idempotent** = same result no matter how many times you repeat it. PUT/DELETE are idempotent, "
     "POST is not \u2014 which is why payment APIs use idempotency keys with POST."),
    ("qa", "PUT vs PATCH?",
     "PUT replaces the **entire** resource \u2014 missing fields get wiped or reset. PATCH updates only the "
     "sent fields. Example: PUT on `/leads/5` with only `{\"name\"}` would clear the phone; PATCH with "
     "`{\"phone\": ...}` touches only the phone. In DRF: PUT maps to `serializer = LeadSerializer(instance, data=request.data)` "
     "(full), PATCH passes `partial=True`."),
    ("qa", "POST vs PUT?",
     "POST creates under a **collection** (`POST /leads` \u2014 server chooses the id, not idempotent). "
     "PUT targets a **known URL** (`PUT /leads/42` \u2014 client names the resource, idempotent)."),

    ("h2", "3.3 Status Codes You Must Know"),
    ("table",
     ["Code", "Meaning", "When you return it"],
     [
         ["200 / 201 / 204", "OK / Created / No Content", "success; 201 on create; 204 on delete"],
         ["301 / 302", "Permanent / temporary redirect", "URL moves; auth redirects"],
         ["400", "Bad request", "Validation error"],
         ["401", "Unauthorized", "Missing/invalid/expired token \u2014 \u201cwho are you?\u201d"],
         ["403", "Forbidden", "Authenticated but not allowed \u2014 \u201cI know you, but no\u201d"],
         ["404", "Not found", "Resource doesn't exist (or hide existence for security)"],
         ["409", "Conflict", "Duplicate email, version conflict"],
         ["422", "Unprocessable entity", "Valid syntax, semantic error (FastAPI validation)"],
         ["429", "Too many requests", "Rate limit hit; include `Retry-After`"],
         ["500 / 502 / 503", "Server error / bad gateway / unavailable", "Crash / upstream dead / maintenance"],
     ],
     [0.2, 0.34, 0.46]),
    ("qa", "401 vs 403?",
     "**401** = authentication failed or missing (\u201cprove who you are\u201d). **403** = authentication "
     "succeeded but the user lacks permission (\u201cyou're not allowed\u201d). In DRF: no/invalid credentials \u2192 401; "
     "valid user without permission \u2192 403."),

    ("h2", "3.4 Headers, Cookies, Sessions"),
    ("b", [
        "**Request headers**: `Authorization: Bearer <jwt>`, `Content-Type: application/json`, `Accept`, `X-Request-ID`.",
        "**Response headers**: `Set-Cookie`, `Cache-Control`, `Content-Type`, CORS headers.",
        "**Cookie**: small value stored by the browser, sent automatically with every request to that domain.",
        "**Session**: server-side state keyed by a session id kept in a cookie. Server stores the data (DB/Redis), cookie stores only the id.",
        "**Secure cookie flags**: `HttpOnly` (JS can't read it \u2192 XSS defense), `Secure` (HTTPS only), `SameSite=Lax/Strict` (CSRF defense).",
    ]),
    ("qa", "Authentication vs authorization?",
     "**Authentication (AuthN)** = who you are (login, token check). **Authorization (AuthZ)** = what you may do "
     "(roles, permissions). Order matters: authenticate first, then authorize on every request \u2014 not just at login."),

    ("h2", "3.5 REST Principles"),
    ("b", [
        "**Resources as URLs** (`/clinics/9/leads`), actions via HTTP methods.",
        "**Statelessness**: every request carries all info needed (the token). Server keeps no per-client session \u2192 easy horizontal scaling.",
        "**Uniform interface**, meaningful status codes, JSON bodies.",
        "**Pagination** (`?page=2&page_size=50` or cursor-based for large/active tables), **filtering** (`?status=active`), **sorting** (`?ordering=-created_at`).",
        "**Versioning**: URL (`/v1/`), header, or media-type \u2014 pick one and be consistent.",
        "**Rate limiting** per token/IP with 429 + `Retry-After`; enforced at gateway (Nginx, API GW) or Redis counters.",
    ]),
    ("qa", "What makes an API RESTful?",
     "Resources identified by URLs, HTTP methods used with their real semantics, stateless requests, "
     "representation in JSON, proper status codes, and hypermedia-ish discoverability in spirit. "
     "Pragmatic test: can I guess an endpoint's behavior from its method + path alone?"),

    ("h2", "3.6 CORS and CSRF"),
    ("qa", "Explain CORS.",
     "Browsers block JS requests to a different origin by default (same-origin policy). CORS is the server "
     "opting in: the browser sends a preflight `OPTIONS` (or the response carries headers) and the server replies "
     "`Access-Control-Allow-Origin: https://app.example.com`, allowed methods/headers. If the frontend can't call "
     "your API from another domain, fix these headers \u2014 don't disable browser security."),
    ("qa", "Explain CSRF and how to prevent it.",
     "If auth rides on cookies, an attacker site can trick the browser into sending an authenticated request "
     "(form POST) to your API. Defenses: CSRF tokens (Django middleware), `SameSite` cookies, requiring a custom "
     "header like `X-Requested-With` (browsers won't send it cross-origin without CORS approval), or using "
     "Bearer tokens in `Authorization` instead of cookies."),

    ("h2", "3.7 Gateways, Proxies, Webhooks"),
    ("b", [
        "**Reverse proxy (Nginx)** sits in front: TLS termination, static files, load balancing, buffering, rate limiting.",
        "**API gateway** adds auth, quotas, routing per service \u2014 common in microservice setups.",
        "**Webhook** = \u201cdon't call us, we'll call you\u201d: the provider POSTs events (payment captured, WhatsApp message) to your URL. Always **verify the signature** and process **idempotently** (webhooks get redelivered).",
    ]),
    ("table",
     ["", "REST", "GraphQL", "RPC/gRPC"],
     [
         ["Data shape", "Fixed per endpoint", "Client requests exact fields", "Method calls"],
         ["Over/under-fetching", "Common", "Solved", "N/A"],
         ["Caching", "Easy (HTTP)", "Harder", "Harder"],
         ["Best for", "Public APIs, CRUD", "Flexible UIs, mobile", "Internal service-to-service"],
     ],
     [0.22, 0.26, 0.26, 0.26]),

    ("h2", "3.8 Rapid Fire \u2014 HTTP & REST"),
    ("drill", [
        ("B", "Is HTTP stateful or stateless?"),
        ("B", "What does `Content-Type: application/json` mean?"),
        ("FAQ", "GET vs POST beyond \u201cread vs write\u201d? (caching, bookmarking, body)"),
        ("FAQ", "What is idempotency? Which methods are idempotent?"),
        ("I", "What is a 304 response and how does caching produce it?"),
        ("I", "How would you design pagination for a feed with millions of rows? (cursor)"),
        ("FAQ", "What is CORS? What is a preflight request?"),
        ("FAQ", "Cookie vs token (JWT) authentication \u2014 trade-offs?"),
        ("I", "How do you version an API without breaking clients?"),
        ("A", "How would you make a webhook consumer idempotent?"),
        ("I", "What headers would you inspect to debug a 415 error?"),
        ("R", "Your attendance API receives bursts from 75 locations \u2014 which HTTP features help? (rate limiting, 429, retries, idempotency keys)"),
    ]),
    ("pb",),
]
