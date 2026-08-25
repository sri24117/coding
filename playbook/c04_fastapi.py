"""Part IV - FastAPI + Flask."""

BLOCKS = [
    ("part", "IV", "FastAPI & Flask", "Chapters 6\u20137 \u2022 Your AI projects run on FastAPI; Deepen AI on Flask."),

    # ============================================================ CH 6
    ("h1", "Chapter 6 \u2014 FastAPI"),

    ("h2", "6.1 What FastAPI Is"),
    ("p", "FastAPI = **Starlette** (ASGI web framework) + **Pydantic** (validation) + type hints, served by "
     "**Uvicorn**. Async-first, with automatic OpenAPI docs."),
    ("code", '''from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

class LeadIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str

@app.post("/leads", status_code=201)
async def create_lead(payload: LeadIn, db = Depends(get_db)):
    lead = await lead_service.create(db, payload)
    return lead'''),

    ("h2", "6.2 Parameters \u2014 Four Kinds"),
    ("table",
     ["Kind", "Declared how", "Example"],
     [
         ["Path", "Type-annotated function arg matching path", "`/leads/{lead_id}` \u2192 `lead_id: int`"],
         ["Query", "Extra args not in path", "`?status=active` \u2192 `status: str = 'active'`"],
         ["Body", "Pydantic model arg", "`payload: LeadIn`"],
         ["Header/Cookie", "`Header()` / `Cookie()`", "`x_tenant: str = Header(...)`"],
     ],
     [0.16, 0.4, 0.44]),
    ("p", "Validation happens **before** your code runs: wrong types \u2192 automatic 422 with field-level detail. "
     "That's the entire point of Pydantic."),

    ("h2", "6.3 Dependency Injection"),
    ("code", '''async def get_db():
    async with async_session() as session:
        yield session          # teardown after response

async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = decode_jwt(token)   # raise HTTPException(401) on failure
    return user

@app.get("/leads")
async def list_leads(user = Depends(get_current_user),
                     db = Depends(get_db)): ...'''),
    ("qa", "How does FastAPI dependency injection work?",
     "Dependencies are declared with `Depends()`. FastAPI resolves them from the function signature \u2014 including "
     "nested dependencies \u2014 per request, and `yield`-dependencies get cleanup after the response. Uses: DB "
     "sessions, current user, permission checks, shared query filters. It's testable because you can override any "
     "dependency (`app.dependency_overrides`) in tests."),

    ("h2", "6.4 sync def vs async def"),
    ("table",
     ["Endpoint type", "Runs on", "Rule"],
     [
         ["`async def`", "The event loop", "Only `await` non-blocking I/O inside \u2014 never call blocking code"],
         ["`def`", "A threadpool (managed by FastAPI)", "Fine for blocking libs (sync ORMs, boto3)"],
     ],
     [0.24, 0.34, 0.42]),
    ("box", "Common trap",
     "A synchronous `requests.get(...)` or a blocking ORM query inside `async def` stalls the **entire event loop** \u2014 "
     "all concurrent requests wait. Either use async clients (httpx, asyncpg) or move it to `def` / `run_in_executor`.", "trap"),

    ("h2", "6.5 Routers, Middleware, Errors, Background Tasks"),
    ("code", '''router = APIRouter(prefix="/leads", tags=["leads"])
app.include_router(router)

@app.middleware("http")
async def add_request_id(request, call_next):
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id()
    return response

@app.exception_handler(TenantNotFound)
async def tenant_not_found(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.post("/webhooks/payment")
async def payment_hook(event: dict, bg: BackgroundTasks):
    bg.add_task(process_payment, event)     # return 200 fast
    return {"received": True}'''),

    ("h2", "6.6 Comparisons You Will Get"),
    ("table",
     ["", "WSGI", "ASGI"],
     [
         ["Model", "One sync worker per request", "Async event loop; many requests per worker"],
         ["Supports", "HTTP sync", "HTTP + WebSockets + async"],
         ["Servers", "Gunicorn + sync workers", "Uvicorn / Hypercorn"],
         ["Frameworks", "Django (classic), Flask", "FastAPI, Starlette, Django 3+ (partial)"],
     ],
     [0.18, 0.41, 0.41]),
    ("table",
     ["", "Django", "FastAPI", "Flask"],
     [
         ["Batteries", "Full (ORM, admin, auth)", "Minimal (bring your ORM)", "Minimal + extensions"],
         ["Async", "Partial", "Native", "2.0 supports async views"],
         ["Validation", "Serializers/forms", "Pydantic (automatic)", "Manual / marshmallow"],
         ["Docs", "Manual", "Auto OpenAPI/Swagger", "Manual / flasgger"],
         ["Best for", "CRUD-heavy apps, admin", "High-concurrency APIs, AI backends", "Small services, prototypes"],
     ],
     [0.16, 0.28, 0.28, 0.28]),
    ("qa", "How would you structure a production FastAPI app?",
     "\u201cRouters per domain (`app/routers/`), Pydantic schemas separate from ORM models (`schemas/`, `models/`), "
     "a `services/` layer for business logic, `core/` for settings (pydantic-settings, env-driven), DI for DB "
     "sessions and auth, structured logging with request ids, an exception handler map, health/readiness endpoints, "
     "and tests with dependency overrides. On Docker: uvicorn workers behind Nginx, plus a worker process for "
     "background tasks.\u201d"),

    ("h2", "6.7 Resume Connections"),
    ("b", [
        "**LeadSprint**: FastAPI served the lead-workflow API + Twilio webhooks; async mattered because each webhook fans out to LLM calls and WhatsApp sends \u2014 lots of I/O wait.",
        "**PRISE 3.0**: FastAPI backend behind a Next.js frontend; Pydantic schemas validated AI outputs before they reached the client.",
        "Be ready for: \u201cWhy FastAPI over Django here?\u201d \u2192 async-first for LLM/API fan-out, lightweight service, auto docs, Pydantic validation of model outputs.",
    ]),
    ("pb",),

    # ============================================================ CH 7
    ("h1", "Chapter 7 \u2014 Flask"),

    ("h2", "7.1 Core Concepts"),
    ("code", '''from flask import Flask, request, jsonify

def create_app(config_name):           # application factory
    app = Flask(__name__)
    app.config.from_object(CONFIGS[config_name])
    db.init_app(app)
    from .api import api_bp
    app.register_blueprint(api_bp, url_prefix="/api")
    return app

@api_bp.post("/annotations")
def create_annotation():
    payload = request.get_json()
    if not payload.get("task_id"):
        return jsonify(error="task_id required"), 400
    ...'''),
    ("b", [
        "**Application factory** (`create_app`) \u2014 creates app per config; essential for tests and multiple environments.",
        "**Blueprints** \u2014 modular route groups (`api_bp`, `admin_bp`), registered with a prefix.",
        "**`request`** context object \u2014 `.get_json()`, `.args`, `.headers`; Flask pushes request/app contexts per request.",
        "**Extensions**: Flask-SQLAlchemy (ORM), Flask-Migrate (Alembic), Flask-Login/JWT, Marshmallow for validation.",
        "Error handling: `@app.errorhandler` + `abort(404)`; production: gunicorn + nginx, same as Django.",
    ]),
    ("qa", "Flask vs Django vs FastAPI \u2014 when do you choose each?",
     "Django when the app is CRUD + admin + auth heavy and you want batteries. Flask when the service is small and "
     "you want full control with minimal magic. FastAPI when performance, async I/O, or strict validation matters \u2014 "
     "my AI backends use FastAPI because LLM integrations are I/O-heavy and Pydantic validates model outputs. "
     "For Deepen AI's annotation tooling Flask was already in the stack and the service was small."),
    ("pb",),
]
