"""Part I - Python Fundamentals + Advanced Python."""

BLOCKS = [
    ("part", "I", "Python Backend Foundations",
     "Chapters 1\u20132 \u2022 The tier-1 core. Every round starts here."),

    # ============================================================ CH 1
    ("h1", "Chapter 1 \u2014 Python Fundamentals"),

    ("h2", "1.1 The Core Data Structures"),
    ("table",
     ["Type", "Ordered", "Mutable", "Duplicates", "Use when"],
     [
         ["`list`", "Yes", "Yes", "Yes", "General sequence you modify"],
         ["`tuple`", "Yes", "**No**", "Yes", "Fixed record (e.g. `(lat, lng)`), dict keys, safe returns"],
         ["`set`", "No", "Yes", "No", "Membership tests, dedup, set math"],
         ["`dict`", "Yes (3.7+)", "Yes", "Keys: no", "Lookup by key \u2014 O(1) average"],
     ],
     [0.12, 0.12, 0.12, 0.14, 0.5]),
    ("p", "**Mutable** objects can change in place (`lst.append(x)` keeps the same object id). "
     "**Immutable** objects (`str`, `int`, `tuple`, `frozenset`) cannot \u2014 any \u201cchange\u201d creates a new object. "
     "This distinction drives a huge share of Python interview questions."),
    ("code", '''nums = [1, 2, 3]
nums.append(4)          # same object, mutated in place

t = (1, 2, 3)
# t[0] = 9              # TypeError: tuples are immutable

s = {1, 2, 2, 3}        # {1, 2, 3} - duplicates removed
d = {"user_id": 42}
d.get("name", "anon")   # 'anon' - safe lookup without KeyError'''),

    ("h2", "1.2 Comprehensions"),
    ("code", '''squares   = [x * x for x in range(10)]
evens     = [x for x in range(20) if x % 2 == 0]
mapping   = {u.id: u.name for u in users}          # dict comp
unique    = {tag.lower() for tag in tags}           # set comp
gen       = (x * x for x in range(10))              # generator expr'''),
    ("box", None,
     "Prefer comprehensions over `map/filter` when they stay on one line. "
     "If a comprehension needs more than one `for` or an `if/else`, write a normal loop \u2014 readability wins interviews.", "tip"),

    ("h2", "1.3 Functions, *args, **kwargs, Scope"),
    ("code", '''def log(level, *messages, **meta):
    # level    -> positional arg
    # messages -> tuple of extra positional args
    # meta     -> dict of keyword args
    for m in messages:
        print(level, m, meta)

log("INFO", "started", "listening", port=8000)'''),
    ("p", "**Scope follows LEGB**: Local \u2192 Enclosing (nested functions) \u2192 Global \u2192 Built-in. "
     "`global x` and `nonlocal x` rebind names in outer scopes \u2014 avoid them; pass values as arguments instead."),
    ("box", "Common trap",
     "**Mutable default arguments.** `def add(item, bucket=[])` creates the list **once** at function "
     "definition, so it accumulates across calls. Correct: `def add(item, bucket=None): bucket = bucket or []`. "
     "This is asked constantly.", "trap"),

    ("h2", "1.4 Decorators"),
    ("p", "A decorator is a function that takes a function and returns a wrapped function. It runs at definition time."),
    ("code", '''import functools, time

def timed(fn):
    @functools.wraps(fn)              # keeps fn.__name__, docstring
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        print(f"{fn.__name__} took {time.perf_counter() - start:.3f}s")
        return result
    return wrapper

@timed
def slow(): ...
# @timed is exactly: slow = timed(slow)'''),
    ("p", "Real-world uses you can cite: DRF's `@api_view`, Flask's `@app.route`, `@login_required`, "
     "`@cache`, retry decorators, auth checks."),

    ("h2", "1.5 Iterators, Generators, yield"),
    ("p", "An **iterator** is any object with `__next__`. A **generator** is a function using `yield` \u2014 "
     "it produces one value at a time and suspends, keeping memory flat instead of building a full list."),
    ("code", '''def read_large_file(path):
    with open(path) as f:
        for line in f:
            yield line.strip()          # one line in memory at a time

for line in read_large_file("10gb.csv"):
    process(line)'''),
    ("box", None, "Use generators for large datasets, streaming responses, and infinite sequences. "
     "Use a list when you need length, indexing, or multiple passes.", "tip"),

    ("h2", "1.6 OOP in One Screen"),
    ("b", [
        "**Encapsulation** \u2014 data + methods together; `_internal` by convention, `__private` triggers name mangling.",
        "**Inheritance** \u2014 `class Dog(Animal)`. Python supports multiple inheritance; method resolution follows the C3 linearization (MRO \u2014 check `Cls.__mro__`).",
        "**Polymorphism** \u2014 same interface, different behavior; Python is duck-typed: \u201cif it quacks like a duck\u201d.",
        "**Abstraction** \u2014 `abc.ABC` + `@abstractmethod` to force subclasses to implement methods.",
    ]),
    ("table",
     ["Magic method", "Triggered by"],
     [
         ["`__init__`, `__repr__`, `__str__`", "construction, debug display, readable display"],
         ["`__len__`, `__getitem__`, `__iter__`", "`len()`, `obj[i]`, `for x in obj`"],
         ["`__eq__`, `__lt__`", "`==`, sorting"],
         ["`__enter__`, `__exit__`", "`with` statements (context managers)"],
         ["`__call__`", "`obj()` \u2014 making objects callable"],
     ],
     [0.4, 0.6]),
    ("code", '''from dataclasses import dataclass
from contextlib import contextmanager

@dataclass
class Lead:
    name: str
    score: int = 0          # __init__, __repr__, __eq__ generated

@contextmanager
def db_transaction(conn):
    try:
        yield conn            # body of the `with` runs here
        conn.commit()
    except Exception:
        conn.rollback()
        raise'''),

    ("h2", "1.7 Exceptions"),
    ("code", '''try:
    lead = get_lead(lead_id)
except LeadNotFound:            # catch specific, not Exception
    raise APIError(404, "lead not found")
except Exception:
    logger.exception("unexpected")   # logs traceback
    raise
else:
    notify(lead)                # runs only if no exception
finally:
    release_lock()              # always runs'''),
    ("p", "Design rule: define domain exceptions (`PaymentFailed`, `TenantNotFound`) and translate them "
     "to HTTP responses in one place (DRF/FastAPI exception handler), not scattered across views."),

    ("h2", "1.8 The Classic Comparisons"),
    ("table",
     ["Question", "Answer in one line"],
     [
         ["`is` vs `==`", "`==` compares **values**; `is` compares **identity** (same object in memory). `a is None` is the only idiomatic use."],
         ["Shallow vs deep copy", "`copy.copy` copies the container but shares inner objects; `copy.deepcopy` recursively copies everything."],
         ["`list` vs `tuple`", "Mutable vs immutable; tuples are faster, hashable (usable as dict keys), and signal \u201cthis is a fixed record\u201d."],
         ["Generator vs list", "Generator streams one item at a time (O(1) memory); list holds everything (O(n) memory) but supports indexing/len."],
         ["`str` vs `repr`", "`str` = readable for users; `repr` = unambiguous for developers."],
         ["`append` vs `extend`", "`append` adds one element; `extend` adds each element of an iterable."],
     ],
     [0.28, 0.72]),

    ("h2", "1.9 Memory Management, GC, and the GIL"),
    ("b", [
        "**Reference counting** \u2014 every object counts references; at zero it's freed immediately.",
        "**Garbage collector** \u2014 a generational GC (3 generations) that finds **reference cycles** (`a \u2192 b \u2192 a`) which refcounting can't free.",
        "**Interning** \u2014 small ints and some strings are cached/reused.",
        "**GIL** \u2014 a mutex in CPython letting only one thread execute Python bytecode at a time. It protects internal refcounts, but means CPU-bound threads don't run in parallel.",
        "I/O-bound threads still help: the GIL is **released during I/O** (network, disk).",
    ]),
    ("table",
     ["Workload", "Use", "Why"],
     [
         ["I/O-bound (HTTP calls, DB queries)", "`threading` / `asyncio`", "GIL released during I/O; one core juggles many waits"],
         ["CPU-bound (parsing, math, ML preproc)", "`multiprocessing`", "Separate processes = separate GILs and memory"],
         ["Many network connections (web server)", "`asyncio`", "Thousands of coroutines, minimal overhead"],
     ],
     [0.36, 0.26, 0.38]),
    ("qa", "Explain async/await and the event loop.",
     "`async def` defines a **coroutine**. The **event loop** runs on one thread and executes coroutines; "
     "whenever a coroutine hits `await` on I/O, it suspends and the loop runs something else. "
     "You get high concurrency for I/O-bound work without thread overhead. `await` is only legal inside `async def`; "
     "`asyncio.gather` runs several coroutines concurrently."),
    ("code", '''import asyncio

async def fetch(url):
    await asyncio.sleep(1)      # imagine an HTTP call
    return url

async def main():
    results = await asyncio.gather(fetch("a"), fetch("b"), fetch("c"))
    # 3 calls, ~1 second total, one thread

asyncio.run(main())'''),

    ("h2", "1.10 Module Hygiene"),
    ("b", [
        "`__init__.py` marks a directory as a package; `__name__ == '__main__'` guards script-only code.",
        "Virtual environments (`python -m venv .venv`) isolate dependencies per project \u2014 never install web-app deps globally.",
        "Pin versions (`requirements.txt` / `poetry.lock`) so production builds are reproducible.",
        "Type hints (`def score(lead: Lead) -> int:`) + `dataclasses`/Pydantic make APIs self-documenting and let tools catch bugs.",
    ]),

    ("h2", "1.11 Rapid Fire \u2014 Python Fundamentals"),
    ("drill", [
        ("B", "What is PEP 8?"),
        ("B", "Difference between `range` in Python 2 vs 3?"),
        ("B", "How do you reverse a string? (`s[::-1]`)"),
        ("FAQ", "Why are tuples hashable but lists are not?"),
        ("FAQ", "What does `enumerate` return?"),
        ("I", "What is the output of `[x for x in range(3)] * 2` and why?"),
        ("I", "Why does `{} == {}` return True but `{} is {}` return False?"),
        ("I", "What does `zip()` do? What about `itertools`?"),
        ("FAQ", "Explain `*args` and `**kwargs`."),
        ("FAQ", "What is a lambda? When is it appropriate?"),
        ("I", "What is the walrus operator `:=`?"),
        ("I", "How are dict keys hashed? Why must keys be immutable?"),
        ("A", "Explain the MRO with a diamond inheritance example."),
        ("A", "What is `__slots__` and when does it help?"),
        ("FAQ", "What is the difference between `@staticmethod` and `@classmethod`?"),
        ("A", "How does `functools.lru_cache` work? What must arguments be?"),
    ]),
    ("pb",),

    # ============================================================ CH 2
    ("h1", "Chapter 2 \u2014 Advanced Python for Backend Engineers"),

    ("h2", "2.1 Choosing a Concurrency Model"),
    ("p", "This is the single most asked advanced-Python topic. Memorize the decision path:"),
    ("code", '''Is the task waiting on something external (DB, HTTP, disk)?
\u251c\u2500\u2500 YES \u2192 I/O-bound
\u2502        \u251c\u2500\u2500 thousands of connections \u2192 asyncio
\u2502        \u2514\u2500\u2500 blocking libraries only \u2192 threads
\u2514\u2500\u2500 NO \u2192 CPU-bound \u2192 multiprocessing (or C extensions / Celery workers)'''),
    ("qa", "Why does FastAPI perform well?",
     "Run the chain, don't recite marketing: **ASGI** \u2192 an **async event loop** (Uvicorn) \u2192 "
     "**non-blocking I/O** means one worker holds hundreds of open requests \u2192 combined with Pydantic "
     "validation in compiled code (pydantic-core), you get high throughput per machine. "
     "Then add the caveat: async only helps if *your* code doesn't block \u2014 a synchronous ORM call inside "
     "`async def` stalls the whole loop."),

    ("h2", "2.2 asyncio in Practice"),
    ("code", '''import asyncio, httpx

async def enrich(lead_ids):
    async with httpx.AsyncClient(timeout=5) as client:
        tasks = [client.get(f"/api/leads/{i}") for i in lead_ids]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
    return [r for r in responses if not isinstance(r, Exception)]'''),
    ("b", [
        "`asyncio.create_task` schedules immediately; `await` waits for completion.",
        "Use `asyncio.wait_for(coro, timeout=5)` to bound external calls.",
        "`return_exceptions=True` prevents one failure from cancelling the batch.",
        "Blocking code in an async app: `loop.run_in_executor(None, sync_fn)` (thread pool) \u2014 this is what FastAPI does automatically for `def` endpoints.",
    ]),

    ("h2", "2.3 Production Hygiene: Logging, Config, Errors"),
    ("code", '''import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)   # one logger per module
logger.exception("lead %s failed", lead_id)   # includes traceback'''),
    ("b", [
        "Log **structured context** (request id, tenant id, user id) \u2014 that's what makes incidents debuggable.",
        "Settings via environment variables (12-factor), never hardcoded secrets. `.env` locally, secret manager/AWS SSM in prod.",
        "Fail fast at startup on missing config; fail gracefully per-request at runtime.",
        "Custom exception hierarchy + one place that maps exceptions to HTTP status codes.",
    ]),

    ("h2", "2.4 Clean Architecture Concepts"),
    ("table",
     ["SOLID", "Meaning", "Backend example"],
     [
         ["**S**ingle responsibility", "One module, one reason to change", "View validates HTTP; service holds business rules; repo touches DB"],
         ["**O**pen/closed", "Extend without modifying", "Swap SMS/WhatsApp notifier behind an interface"],
         ["**L**iskov substitution", "Subtypes usable as base type", "Any `CacheBackend` impl works where interface expected"],
         ["**I**nterface segregation", "Small focused interfaces", "`Notifier.send()` not a 10-method god interface"],
         ["**D**ependency inversion", "Depend on abstractions", "Service receives a `LeadRepository`, not a MySQL client"],
     ],
     [0.2, 0.3, 0.5]),
    ("p", "**Dependency injection** = pass dependencies in, don't construct them inside. FastAPI's `Depends()` "
     "is DI built into the framework; in Django you pass repositories/services explicitly or via simple factories."),
    ("code", '''# Repository pattern in 10 lines
class LeadRepository:
    def __init__(self, db): self.db = db
    def get(self, lead_id): return self.db.query(Lead).get(lead_id)

class LeadService:
    def __init__(self, repo, notifier):       # injected, testable
        self.repo, self.notifier = repo, notifier
    def assign(self, lead_id, agent_id):
        lead = self.repo.get(lead_id)
        lead.agent_id = agent_id
        self.notifier.send(agent_id, "new lead")'''),

    ("h2", "2.5 Caching, Background Jobs, Performance"),
    ("b", [
        "**Caching layers**: in-process (LRU dict) \u2192 shared (Redis) \u2192 CDN. Decide TTL and invalidation *before* adding the cache.",
        "**Background jobs** (Celery/RQ/arq): email/SMS sending, report generation, embedding creation \u2014 anything slower than ~200ms shouldn't block the request.",
        "**Measure first**: Django Debug Toolbar / `django-silk`, `EXPLAIN`, `time.perf_counter`, APM. Optimize the measured bottleneck, not the guess.",
        "**API performance checklist**: fewer queries (select/prefetch_related) \u2192 better queries (indexes) \u2192 connection pooling \u2192 cache \u2192 paginate \u2192 only then add workers/machines.",
    ]),
    ("qa", "How would you find why an endpoint is slow?",
     "Reproduce with the real payload \u2192 instrument it (timing logs / APM / Django Debug Toolbar) \u2192 "
     "check the number of SQL queries and their plans (`EXPLAIN`) \u2192 fix N+1s and add indexes \u2192 "
     "verify connection pooling and cache hit rate \u2192 re-benchmark before/after. "
     "The answer interviewers want is the *method*, not a lucky guess."),

    ("h2", "2.6 Rapid Fire \u2014 Advanced Python"),
    ("drill", [
        ("FAQ", "GIL in one sentence?"),
        ("FAQ", "Threads vs processes vs asyncio \u2014 when each?"),
        ("I", "What does `concurrent.futures.ThreadPoolExecutor` do?"),
        ("A", "What happens if you call a blocking function inside `async def`?"),
        ("I", "How do you pass configuration into a Python app in production?"),
        ("FAQ", "How do you structure logging in a service?"),
        ("I", "What is a race condition? Give a backend example."),
        ("A", "How would you make a Python script idempotent when retried?"),
        ("I", "What is Celery? When do you need it?"),
        ("A", "How does Python's garbage collector handle cycles?"),
    ]),
    ("pb",),
]
