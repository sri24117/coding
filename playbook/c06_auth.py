"""Part VI - JWT/RBAC/Security + Multi-Tenant SaaS."""

BLOCKS = [
    ("part", "VI", "Authentication & Architecture",
     "Chapters 12\u201313 \u2022 JWT and multi-tenancy appear all over your resume \u2014 expect pressure here."),

    # ============================================================ CH 12
    ("h1", "Chapter 12 \u2014 JWT, RBAC & Security"),

    ("h2", "12.1 JWT Structure"),
    ("code", '''header.payload.signature        (three base64url parts, dot-joined)

header    {"alg": "HS256", "typ": "JWT"}
payload   {"sub": "user-42", "tenant_id": 7, "role": "admin",
           "exp": 1730000000}
signature HMACSHA256(base64(header) + "." + base64(payload), secret)'''),
    ("b", [
        "The payload is **encoded, not encrypted** \u2014 never put secrets or sensitive data in claims.",
        "`HS256` = shared secret (simple services); `RS256` = private/public key pair (issuer signs, anyone verifies \u2014 multi-service setups).",
        "Verify **signature, `exp`, `iss`, and `aud`** \u2014 not just signature.",
    ]),

    ("h2", "12.2 Access + Refresh Flow"),
    ("code", '''Login \u2192 server returns:
          access token  (short TTL, e.g. 15 min, memory/header)
          refresh token (long TTL, e.g. 7\u201330 days, stored server-side)

API call with expired access \u2192 401
   \u2192 client POSTs refresh token to /auth/refresh
   \u2192 new access token (rotate the refresh token too)
Logout / compromise \u2192 revoke refresh token server-side'''),
    ("qa", "Why split access and refresh tokens?",
     "Short-lived access tokens limit the blast radius of a leak and stay stateless (fast to verify). The "
     "long-lived refresh token lives server-side, so you can **revoke** sessions \u2014 something a pure stateless JWT "
     "can't do. Rotation on every refresh turns a stolen refresh token into a detectable race."),
    ("qa", "JWTs are stateless \u2014 how do you log a user out everywhere?",
     "You can't kill a signed token early by design. Options: short access TTL + refresh-token revocation list; "
     "a token-version claim per user (bump it to invalidate all old tokens); or a blacklist of revoked `jti`s in "
     "Redis until their natural expiry. I keep access TTLs short (minutes) so this window stays small."),

    ("h2", "12.3 Passwords, RBAC, OAuth"),
    ("b", [
        "**Hash passwords** with bcrypt/argon2 with a cost factor; never MD5/SHA alone; compare in constant time.",
        "**RBAC**: user \u2192 role \u2192 permissions. Enforce in one layer (DRF permissions / FastAPI dependencies), including **object-level** checks (`obj.tenant_id == user.tenant_id`).",
        "**OAuth2** = delegated authorization. Know the flow names: authorization code + PKCE (web/mobile), client credentials (service-to-service). OAuth2 grants access; **OIDC** layers identity on top (the ID token).",
    ]),

    ("h2", "12.4 The Web Vulnerability Set"),
    ("table",
     ["Attack", "How it works", "Defense"],
     [
         ["SQL injection", "Malicious input changes query meaning", "ORM / parameterized queries \u2014 never f-string SQL"],
         ["XSS", "Injected script runs in victims' browsers", "Escape output; CSP headers; `HttpOnly` cookies"],
         ["CSRF", "Cross-site request rides the victim's cookie", "CSRF tokens, SameSite cookies, custom headers"],
         ["Broken auth", "Weak tokens/sessions", "Short TTLs, rotation, MFA, rate-limit login"],
         ["IDOR", "Guessing `/orders/5` of another user", "Object-level permission checks, UUIDs"],
     ],
     [0.18, 0.38, 0.44]),
    ("b", [
        "**Webhook verification**: providers sign payloads (Twilio `X-Twilio-Signature`, Razorpay HMAC-SHA256, GitHub `X-Hub-Signature-256`). Recompute the signature with the shared secret and reject mismatches.",
        "**Secrets**: env vars / AWS SSM / Secrets Manager; never in code or Git; rotate after any leak.",
        "**CORS**: allow specific origins, never `*` with credentials.",
    ]),
    ("pb",),

    # ============================================================ CH 13
    ("h1", "Chapter 13 \u2014 Multi-Tenant SaaS Architecture"),

    ("h2", "13.1 The Three Tenancy Models"),
    ("table",
     ["Model", "Isolation", "Cost", "Operational effort", "Fit"],
     [
         ["Shared DB, shared schema", "Lowest (row-level)", "Cheapest", "Simplest", "Most SaaS, incl. PRISE"],
         ["Shared DB, separate schema per tenant", "Medium", "Medium", "Per-tenant migrations", "Mid-market isolation"],
         ["Database per tenant", "Highest", "Expensive", "Hardest", "Regulated / enterprise"],
     ],
     [0.28, 0.16, 0.13, 0.2, 0.23]),

    ("h2", "13.2 Shared Schema Done Right"),
    ("code", '''Request (JWT carries tenant_id)
   \u2192 resolve tenant \u2192 set request context
   \u2192 EVERY query filtered by tenant_id
      (queryset manager / middleware / RLS policy)
   \u2192 caches keyed tenant:{id}:...
   \u2192 logs & metrics tagged with tenant_id'''),
    ("b", [
        "**Tenant resolution**: subdomain, header, or (my preference) JWT claim verified against the DB.",
        "**Isolation enforcement at multiple layers**: ORM default manager filters by tenant; permissions double-check object ownership; Postgres **Row Level Security** as a final net (this is exactly how Supabase isolates tenants).",
        "**Testing**: integration tests that create two tenants and assert A can't see B's rows \u2014 run in CI.",
        "**Migrations**: one schema = normal migrations; per-schema needs a migration runner per tenant.",
        "**Tenant-aware caching & observability**: key everything by tenant; alert on cross-tenant access attempts.",
    ]),
    ("qa", "How did you prevent one tenant from accessing another tenant's data?",
     "\u201cThree layers. The JWT carries `tenant_id`, validated at auth. A DRF permission / FastAPI dependency checks "
     "object ownership on every object-level access, and the repository layer scopes all queries to the tenant by "
     "default so forgetting a filter fails closed rather than leaking. Caches are keyed per tenant, and we had "
     "cross-tenant tests in CI. On Supabase-backed work, Row Level Security policies enforce the same boundary in "
     "the database itself.\u201d"),
    ("box", "If the interviewer asks this, think like this",
     "Any isolation question \u2192 answer in layers: **identity** (who is this tenant?) \u2192 **enforcement** (where is the "
     "filter applied, and does it fail closed?) \u2192 **verification** (tests + logs that prove it). Interviewers are "
     "listening for the word \u201cfail closed\u201d.", "think"),
    ("pb",),
]
