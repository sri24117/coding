"""Part VII - Docker, Linux, Nginx, AWS, Git."""

BLOCKS = [
    ("part", "VII", "Docker \u2022 Linux \u2022 Nginx \u2022 AWS \u2022 Git",
     "Chapters 14\u201318 \u2022 Working knowledge tier \u2014 practical questions, not trivia."),

    # ============================================================ CH 14
    ("h1", "Chapter 14 \u2014 Docker"),

    ("h2", "14.1 Core Concepts"),
    ("table",
     ["Concept", "One-liner"],
     [
         ["Image", "Immutable template: base OS + deps + your code, built in layers"],
         ["Container", "A running instance of an image \u2014 isolated process with its own fs/network"],
         ["Dockerfile", "Recipe for an image; each instruction = one cacheable layer"],
         ["Volume", "Docker-managed persistent storage, survives container deletion"],
         ["Bind mount", "Host directory mounted in \u2014 dev convenience"],
         ["Network", "Containers on the same network reach each other by service name"],
         ["Compose", "Multi-container definition: api + db + redis in one file"],
     ],
     [0.2, 0.8]),
    ("h2", "14.2 A Production-Grade Dockerfile"),
    ("code", '''# multi-stage: build deps, ship small runtime
FROM python:3.11-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=build /install /usr/local
COPY . .
RUN useradd appuser && chown -R appuser /app
USER appuser
EXPOSE 8000
CMD ["gunicorn", "config.wsgi", "-b", "0.0.0.0:8000", "-w", "4"]'''),
    ("b", [
        "**Layer caching**: copy `requirements.txt` and install deps *before* copying code \u2014 code changes don't reinstall deps.",
        "Run as a **non-root user**; use `-slim` bases; `.dockerignore` keeps images small.",
        "Config via environment variables; secrets via env/orchestration secrets \u2014 never baked into layers.",
    ]),
    ("qa", "COPY vs ADD?",
     "`COPY` copies local files \u2014 predictable, preferred. `ADD` additionally unpacks tar archives and can fetch "
     "URLs, which hides intent. Use COPY unless you need tar extraction."),
    ("qa", "CMD vs ENTRYPOINT?",
     "`ENTRYPOINT` sets the executable that always runs; `CMD` supplies default arguments (or the whole command if "
     "no ENTRYPOINT) and **can be overridden** from the CLI: `docker run image bash`. "
     "Pattern: `ENTRYPOINT [\"python\", \"app.py\"]` + `CMD [\"--port\", \"8000\"]`."),
    ("qa", "Image vs container?",
     "Image = the class (immutable blueprint of layers); container = the instance (running process with state). "
     "Many containers can run from one image; container state dies unless volume-mounted."),

    # ============================================================ CH 15
    ("h1", "Chapter 15 \u2014 Linux for Backend Engineers"),
    ("table",
     ["Goal", "Commands"],
     [
         ["Navigate/inspect", "`ls -la`, `cd`, `pwd`, `cat`, `less`, `find`, `tree`"],
         ["Search", "`grep -rn \"pattern\" .`, `awk '{print $1}'`, `sed 's/a/b/'`"],
         ["Processes", "`ps aux | grep`, `top`/`htop`, `kill -9 PID`"],
         ["Permissions", "`chmod 755`, `chown user:group`, understand `rwx` triples"],
         ["Networking", "`curl -v`, `wget`, `ss -tlnp` (listening ports), `ping`, `ssh`, `scp`"],
         ["Services/logs", "`systemctl status x`, `journalctl -u x -f`, `tail -f app.log`"],
         ["Disk", "`df -h` (filesystems), `du -sh dir` (usage)"],
     ],
     [0.22, 0.78]),
    ("qa", "A service on port 8000 isn't responding. How do you debug?",
     "`systemctl status` / `docker ps` \u2192 is it up? \u2192 `ss -tlnp | grep 8000` \u2192 is anything listening? \u2192 "
     "`journalctl -u app -n 100` / `docker logs` \u2192 crash or exception? \u2192 `curl -v localhost:8000/health` locally, "
     "then check firewall/security groups if local works but remote doesn't. Check memory/CPU with `top`."),

    # ============================================================ CH 16
    ("h1", "Chapter 16 \u2014 Nginx & Production Deployment"),
    ("code", '''Internet \u2192 Nginx (443, TLS, static files, rate limiting)
        \u2192 Gunicorn / Uvicorn (app workers)
        \u2192 Django / FastAPI app
        \u2192 PostgreSQL / Redis'''),
    ("b", [
        "Nginx config: `server` block \u2192 `location / { proxy_pass http://app:8000; }` with `X-Forwarded-*` headers.",
        "**Static/media**: serve directly from Nginx or S3 \u2014 never through the Python app.",
        "**Load balancing**: `upstream` block with several app instances; `least_conn` or round-robin; health checks restart bad targets.",
        "**TLS**: certificate via certbot/Let's Encrypt or ACM; force HTTPS with a 301 redirect block.",
        "Deployment essentials: zero-downtime (rolling workers), env parity, migrations before code swap, health checks for the LB.",
    ]),

    # ============================================================ CH 17
    ("h1", "Chapter 17 \u2014 AWS (Beyond Certification Trivia)"),
    ("table",
     ["Service", "What it is", "Interview angle"],
     [
         ["EC2", "Virtual machines", "Where app servers run; sizing, AMIs, user-data"],
         ["S3", "Object storage", "Media/static/lifecycle policies; presigned URLs for uploads"],
         ["RDS", "Managed relational DB", "Backups, multi-AZ failover, read replicas, parameter groups"],
         ["IAM", "Identity & permissions", "Least-privilege roles; never root keys on servers"],
         ["VPC", "Private network", "Public/private subnets, NAT, security groups vs NACLs"],
         ["Route 53", "DNS", "Alias records, routing policies, health-checked failover"],
         ["CloudWatch", "Metrics + logs + alarms", "How you'd know the API is slow before users do"],
         ["ALB", "Layer-7 load balancer", "Path-based routing, target groups, TLS termination"],
         ["Auto Scaling", "Fleet size follows load", "Scaling policies, warm pools; scale-out vs scale-up"],
         ["Lambda", "Serverless functions", "Event-driven glue; cold starts; not a server replacement"],
     ],
     [0.14, 0.3, 0.56]),
    ("qa", "Design your attendance system on AWS.",
     "ALB in front of an Auto Scaling group of EC2 (or ECS) running the Django API across two AZs; RDS MySQL "
     "multi-AZ with a read replica for dashboard queries; ElastiCache Redis for hot aggregates and rate limiting; "
     "S3 for any uploaded files behind presigned URLs; CloudWatch alarms on 5xx rate, P95 latency, queue depth. "
     "IAM roles per service \u2014 no hardcoded keys."),

    # ============================================================ CH 18
    ("h1", "Chapter 18 \u2014 Git & GitHub"),
    ("table",
     ["Comparison", "Answer"],
     [
         ["**merge vs rebase**", "Merge creates a join commit and preserves history exactly; rebase replays your commits on top of the target branch for a linear history. Never rebase shared/public branches."],
         ["**reset vs revert**", "`reset` moves HEAD back and rewrites history (soft/mixed/hard); `revert` creates a NEW commit that undoes a commit \u2014 safe on shared branches."],
         ["**fetch vs pull**", "`fetch` downloads remote changes only; `pull` = fetch + merge (or fetch + rebase with `--rebase`)."],
         ["**cherry-pick**", "Copy one commit onto the current branch \u2014 targeted hotfixes."],
         ["**stash**", "Temporarily shelf uncommitted work (`stash push` / `stash pop`)."],
     ],
     [0.24, 0.76]),
    ("b", [
        "Good commit hygiene: small, focused commits; imperative messages; PRs reviewed before merge.",
        "Workflow: feature branches + PRs (GitHub flow) or develop/release branches (Git flow) \u2014 know which your team uses and why.",
        "Fixing a broken commit you already pushed: `revert` if shared, amend + force-push only on your own branch.",
    ]),
    ("pb",),
]
