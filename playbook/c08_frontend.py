"""Part VIII - JavaScript, Node.js, Next.js (working knowledge tier)."""

BLOCKS = [
    ("part", "VIII", "JavaScript \u2022 Node.js \u2022 Next.js",
     "Chapters 19\u201321 \u2022 Enough to defend Unity Fund and PRISE's frontend \u2014 don't over-study this tier."),

    # ============================================================ CH 19
    ("h1", "Chapter 19 \u2014 JavaScript Fundamentals"),
    ("table",
     ["Keyword", "Scope", "Reassign", "Notes"],
     [
         ["`var`", "Function", "Yes", "Hoisted, legacy \u2014 avoid"],
         ["`let`", "Block", "Yes", "Default for variables"],
         ["`const`", "Block", "**No** (binding)", "Objects it points to are still mutable"],
     ],
     [0.16, 0.22, 0.22, 0.4]),
    ("code", '''// closures: inner fn keeps access to outer scope
function makeCounter() {
  let n = 0;
  return () => ++n;
}

// promises & async/await
async function loadLead(id) {
  try {
    const res = await fetch(`/api/leads/${id}`);
    if (!res.ok) throw new Error(res.status);
    return res.json();
  } catch (e) { /* handle */ }
}

const { name, ...rest } = lead;            // destructuring
const scores = leads.map(l => l.score).filter(s => s > 50);'''),
    ("qa", "Explain the JS event loop.",
     "JS runs one call stack on one thread. Async work (timers, fetch) is delegated to the runtime; when it "
     "finishes, its callback waits in the **task queue** (microtask queue for promises, which drains before macrotasks). "
     "The loop pushes the next callback when the stack is empty. That's why a long synchronous loop freezes the UI \u2014 "
     "same lesson as Python's GIL/blocking code."),

    # ============================================================ CH 20
    ("h1", "Chapter 20 \u2014 Node.js"),
    ("b", [
        "**V8** executes JS; **libuv** provides the event loop + async I/O (thread pool for file/DNS ops).",
        "Node is single-threaded for JS code \u2014 great for I/O-heavy services, bad for CPU-heavy ones (same story as Python asyncio).",
        "**Express**: routers, middleware chain `app.use((req, res, next) => ...)`, `req.body` via `express.json()`.",
        "Error handling: `try/catch` in async handlers or a central error middleware (`(err, req, res, next)`).",
        "Auth is the same shape as Python: JWT verification middleware \u2192 attach `req.user` \u2192 per-route guards.",
        "DB access via ORMs (Prisma/Sequelize) or drivers; parameterized queries always.",
    ]),
    ("qa", "Why is Node fast for APIs if it's single-threaded?",
     "Because API work is mostly waiting \u2014 on DBs, HTTP calls, sockets. The event loop keeps serving other requests "
     "while each wait happens, so one process holds thousands of connections. CPU-bound work breaks the illusion \u2014 "
     "you offload it to workers or another service."),

    # ============================================================ CH 21
    ("h1", "Chapter 21 \u2014 React & Next.js"),
    ("table",
     ["Concept", "One-liner"],
     [
         ["Component", "Function returning UI; re-renders when props/state change"],
         ["Props", "Inputs passed down, read-only"],
         ["State (`useState`)", "Component-owned data; setting it triggers re-render"],
         ["`useEffect`", "Runs after render \u2014 fetches, subscriptions; cleanup fn avoids leaks"],
         ["Routing (Next)", "File-based: `app/leads/page.tsx` = `/leads`; `[id]` = dynamic segment"],
     ],
     [0.24, 0.76]),
    ("table",
     ["Rendering", "Where/when", "Use for"],
     [
         ["CSR", "Browser, after JS loads", "Dashboards behind login"],
         ["SSR", "Server, per request", "Personalized pages, fresh data"],
         ["SSG", "Build time", "Marketing pages, docs"],
         ["Server Components", "Render on server, no client JS", "Data-heavy views (Next.js default)"],
     ],
     [0.22, 0.3, 0.48]),
    ("qa", "How does PRISE's Next.js frontend talk to your FastAPI backend?",
     "The frontend calls the backend API with fetch (Bearer token from auth). For browser requests I keep URLs "
     "relative and proxy `/api` to FastAPI so there's no CORS pain and no hardcoded hosts \u2014 same pattern as a "
     "reverse proxy in production."),
    ("pb",),
]
