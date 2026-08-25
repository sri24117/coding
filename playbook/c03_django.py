"""Part III - Django + Django REST Framework."""

BLOCKS = [
    ("part", "III", "Django", "Chapters 4\u20135 \u2022 Your primary framework. Depth expected: high."),

    # ============================================================ CH 4
    ("h1", "Chapter 4 \u2014 Django Fundamentals"),

    ("h2", "4.1 Request Flow Through Django"),
    ("code", '''Request \u2192 WSGI/ASGI server (Gunicorn/Uvicorn)
      \u2192 settings + ROOT_URLCONF
      \u2192 middleware chain (security, session, auth, CORS...)
      \u2192 URL resolver \u2192 view / viewset
      \u2192 (serializer validates) \u2192 ORM \u2192 database
      \u2192 response back up through middleware \u2192 client'''),
    ("qa", "Is Django MVC or MTV?",
     "MTV \u2014 Model (data + ORM), Template (presentation), View (business logic / controller). "
     "The framework itself plays the role of the controller, routing URLs to views."),

    ("h2", "4.2 Project vs App, MTV Pieces"),
    ("table",
     ["Concept", "One-line definition"],
     [
         ["**Project**", "The whole site: settings, root URLconf, deployment unit"],
         ["**App**", "A reusable feature module: models, views, urls, migrations"],
         ["**models.py**", "Tables as classes; `CharField`, `ForeignKey`, `on_delete`"],
         ["**migrations**", "Version-controlled schema changes (`makemigrations` \u2192 `migrate`)"],
         ["**views.py**", "Request handlers; FBVs or CBVs"],
         ["**middleware**", "Global before/after hooks (auth, CSRF, logging)"],
         ["**signals**", "Decoupled events (`post_save`) \u2014 use sparingly; explicit service calls are easier to debug"],
         ["**settings.py**", "Config; split per environment via env vars"],
         ["**static / media**", "static = assets (CSS/JS), media = user uploads; served by Nginx/S3 in prod, never by Django"],
     ],
     [0.22, 0.78]),

    ("h2", "4.3 Models, Migrations, ORM"),
    ("code", '''class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                 related_name="attendances")
    location = models.ForeignKey(Location, on_delete=models.PROTECT)
    check_in = models.DateTimeField(db_index=True)      # index hot column
    status   = models.CharField(max_length=12, choices=STATUS.choices)

    class Meta:
        indexes = [models.Index(fields=["location", "check_in"])]'''),
    ("b", [
        "`makemigrations` writes the migration file; `migrate` applies it. Never hand-edit applied migrations.",
        "`on_delete`: `CASCADE` deletes children, `PROTECT` blocks, `SET_NULL` nulls (field must allow null).",
        "**QuerySets are lazy** \u2014 nothing hits the DB until you iterate, slice, or call `list()`/`count()`/`exists()`. Chaining filters adds no queries.",
        "Use `.only()`/`.defer()` to trim columns, `.values()` for dicts, `.exists()` instead of `len(qs) > 0`.",
        "Raw SQL escape hatch: `Model.objects.raw()` \u2014 rarely needed; prefer extra annotations.",
    ]),
    ("qa", "How does the Django ORM work?",
     "Models map to tables; QuerySets build SQL lazily and compile it on evaluation. Managers return QuerySets; "
     "filters chain. Each model instance tracks state so `.save()` issues UPDATE/INSERT. The trade-off: convenience "
     "can hide query counts \u2014 that's why N+1 bugs are the classic Django performance problem."),

    ("h2", "4.4 Views, Middleware, Auth"),
    ("b", [
        "FBV for simple cases; CBVs (`ListView`, `CreateAPIView`) for standard CRUD; DRF `APIView`/ViewSets for APIs.",
        "Middleware is a stack of callables wrapping every request/response \u2014 order in `MIDDLEWARE` matters.",
        "`django.contrib.auth`: user model, session, permissions; `request.user` is set by `AuthenticationMiddleware`.",
        "Forms: `form.is_valid()` \u2192 `cleaned_data`; DRF serializers are the API equivalent.",
    ]),
    ("qa", "Django signals vs overriding `.save()` vs service layer?",
     "Signals are implicit and global \u2014 good for cross-app reactions (e.g. update a search index), bad for core "
     "business logic because they're invisible in the call stack. For important flows I prefer an explicit service "
     "function so the behavior is greppable and testable."),

    ("h2", "4.5 Rapid Fire \u2014 Django"),
    ("drill", [
        ("B", "What's in `manage.py` vs `django-admin`?"),
        ("FAQ", "What does `python manage.py migrate` actually do?"),
        ("FAQ", "How do you add a non-null field to a table with existing rows?"),
        ("I", "What is `select_for_update()` and when do you use it?"),
        ("I", "How do Django sessions work under the hood?"),
        ("I", "Where is the N+1 problem visible in Django and how do you detect it? (query count, Debug Toolbar)"),
        ("A", "How would you run a data migration safely on a big table?"),
        ("A", "How do you serve media files in production?"),
    ]),
    ("pb",),

    # ============================================================ CH 5
    ("h1", "Chapter 5 \u2014 Django REST Framework"),

    ("h2", "5.1 The DRF Request Pipeline"),
    ("code", '''Request \u2192 Authentication \u2192 Permissions \u2192 Throttling
      \u2192 Serializer.is_valid() \u2192 view logic / ORM
      \u2192 response serialization \u2192 Renderer (JSON) \u2192 client'''),

    ("h2", "5.2 Serializers"),
    ("code", '''class LeadSerializer(serializers.ModelSerializer):
    clinic_name = serializers.CharField(source="clinic.name", read_only=True)

    class Meta:
        model = Lead
        fields = ["id", "name", "phone", "status", "clinic_name"]
        read_only_fields = ["id"]

    def validate_phone(self, value):          # field-level validation
        if not value.startswith("+91"):
            raise serializers.ValidationError("use +91 prefix")
        return value'''),
    ("b", [
        "`ModelSerializer` auto-generates fields + validation from the model.",
        "`serializer.is_valid(raise_exception=True)` \u2192 400 with field errors automatically.",
        "`source`, `SerializerMethodField`, nested serializers (read-only; writes need custom `create/update`).",
        "`partial=True` for PATCH; `many=True` for lists.",
    ]),

    ("h2", "5.3 Views: APIView \u2192 Generics \u2192 ViewSets"),
    ("table",
     ["Level", "Use when", "You write"],
     [
         ["`APIView`", "Custom flows, odd verbs, fine control", "`get()`, `post()` by hand"],
         ["`GenericAPIView` + mixins", "Standard CRUD with tweaks", "queryset, serializer_class"],
         ["`ModelViewSet`", "Full CRUD, fastest to ship", "queryset, serializer_class, permissions"],
         ["`@api_view`", "Tiny function endpoints", "a function"],
     ],
     [0.28, 0.36, 0.36]),
    ("code", '''router = DefaultRouter()
router.register(r"leads", LeadViewSet)        # /leads, /leads/{id} ...

class LeadViewSet(viewsets.ModelViewSet):
    queryset = Lead.objects.select_related("clinic")
    serializer_class = LeadSerializer
    permission_classes = [IsAuthenticated, IsTenantStaff]
    filterset_fields = ["status"]'''),

    ("h2", "5.4 Auth, Permissions, Throttling"),
    ("table",
     ["Auth scheme", "How it works", "Fit"],
     [
         ["SessionAuthentication", "Django session cookie", "Browser-rendered Django"],
         ["TokenAuthentication", "Static token per user", "Simple, but revocation is manual"],
         ["JWT (`simplejwt`)", "Signed access + refresh tokens", "Stateless APIs, mobile/SPA"],
     ],
     [0.26, 0.4, 0.34]),
    ("b", [
        "**Permissions**: `IsAuthenticated`, `DjangoModelPermissions`, or custom `BasePermission.has_request_permission` \u2014 e.g. check `request.user.tenant_id == obj.tenant_id` (tenant isolation!).",
        "**Throttling**: `AnonRateThrottle`, `UserRateThrottle`, custom scopes \u2014 back with Redis cache for multi-worker consistency.",
        "**Filtering**: `django-filter` + `SearchFilter` + `OrderingFilter`.",
        "**Pagination**: `PageNumberPagination` (simple) vs `CursorPagination` (stable under inserts, for feeds).",
        "**Exception handling**: custom `EXCEPTION_HANDLER` to unify error JSON across the API.",
    ]),

    ("h2", "5.5 ORM Performance \u2014 the Interview Favorite"),
    ("qa", "select_related vs prefetch_related?",
     "`select_related` does a **SQL JOIN** \u2014 use it for ForeignKey/OneToOne (forward single-valued relations). "
     "`prefetch_related` runs a **second query** and joins in Python \u2014 use it for ManyToMany and reverse FKs. "
     "Both exist to kill the N+1 problem."),
    ("qa", "Explain the N+1 problem and the fix.",
     "Listing 100 leads and reading `lead.clinic.name` per row = 1 query for leads + 100 queries for clinics. "
     "Fix: `Lead.objects.select_related('clinic')` \u2192 1 joined query. Detect via query count logging or "
     "Debug Toolbar; verify with `connection.queries` in tests."),
    ("b", [
        "`bulk_create` / `bulk_update` for batch writes (watch `batch_size`; `bulk_create` skips signals).",
        "Transactions: `transaction.atomic()`; `select_for_update()` to serialize competing writes.",
        "Indexes: `Meta.indexes` on filter/sort columns; unique constraints for idempotency (`UniqueConstraint`).",
        "Cache read-heavy, slow-changing data in Redis with explicit invalidation on writes.",
    ]),

    ("h2", "5.6 Resume Defense: \u201cReduced API latency by 30%\u201d"),
    ("box", "If the interviewer asks this, think like this",
     "**Measure** (APM/Debug Toolbar: P95 was ~800ms on the attendance summary endpoint) \u2192 **find slow SQL** "
     "(`EXPLAIN` showed full scans + N+1 on location lookups) \u2192 **fix**: composite index on (location_id, check_in), "
     "select_related, serializer field trimming \u2192 **cache** hot aggregates in Redis (TTL 60s, invalidated on write) "
     "\u2192 **benchmark** before/after under realistic load \u2192 **result** ~560ms, \u224830% drop. "
     "Adjust the story to your real numbers \u2014 but keep this exact shape: measure \u2192 diagnose \u2192 fix \u2192 verify.", "think"),
    ("qa", "How did you reduce API latency by 30%?",
     "\u201cI profiled the slowest endpoints first instead of guessing. The attendance dashboard queries were doing "
     "full table scans and N+1 lookups. I added composite indexes matching the WHERE + ORDER BY columns, "
     "applied select_related/prefetch_related, trimmed serializer fields, and cached per-location daily summaries "
     "in Redis with a short TTL plus write-through invalidation. Under load the P95 dropped from ~800ms to ~560ms, "
     "about 30%, and DB CPU fell noticeably.\u201d"),

    ("h2", "5.7 Rapid Fire \u2014 DRF"),
    ("drill", [
        ("B", "What does a Serializer do that a Django Form doesn't?"),
        ("FAQ", "Serializer vs ModelSerializer?"),
        ("FAQ", "How do you make a field read-only?"),
        ("I", "How does `source='*'` behave?"),
        ("FAQ", "APIView vs ViewSet \u2014 when do you pick each?"),
        ("I", "How do routers generate URLs?"),
        ("FAQ", "How do you implement JWT auth in DRF?"),
        ("I", "How would you return different serializers for list vs detail? (`get_serializer_class`)"),
        ("FAQ", "How do you enforce per-object permissions?"),
        ("A", "How do you handle file uploads via DRF at scale?"),
        ("R", "How did you implement multi-tenant permissions in DRF?"),
        ("R", "Where did throttling matter in your projects?"),
    ]),
    ("pb",),
]
