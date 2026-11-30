# Learn With Sandwip — Recommended Database Architecture

Version 1.0 | Status: Gap-analysis recommendation | PostgreSQL / Django ORM

## Decision and scope

Use **G_Database.md as the architectural baseline**, not as a literal schema to implement wholesale. It covers more of LMS_Requirements.md, particularly custom Django identity, batches, scoped access, protected assets, publication lifecycle, invitations, security records, privacy-oriented audit and payment idempotency. Use the simpler Database.md for MVP concepts where it is clearer, but do not implement two competing schemas. The backend Django models and migrations remain authoritative; confirm all details with actual backend/API contracts before migrations.

This is a target design, not approval to activate every table or workflow. Build only MVP entities in the initial release; phase-later models are explicitly identified below.

## Requirements coverage and important gaps

| Area | Existing Database.md | G_Database.md | Assessment / required resolution |
|---|---|---|---|
| Identity and Django compatibility | Basic users/password_hash | Custom Django user, account states, public UUID | G is closer. Define supported login identifiers and custom-user manager; do not assume username is mandatory if requirements only promise email/mobile. |
| RBAC/ABAC and scopes | Generic scope_type/scope_id; no policy evaluation model | Role assignments, resource assignments, policy rules and scope rules | G more complete, but overlapping assignment concepts and polymorphic scopes need precise integrity enforcement. Choose one canonical grant model and document enforcement semantics. |
| Catalog/taxonomy | Subject and category, single course subject/category | Domain, subjects/topics, many-to-many course links | G fits multi-domain and catalog filtering better. Add bilingual domain/subject/topic/category labels; G currently has mostly single-language labels. |
| Curriculum and lesson content | Modules, sections, lessons, independent content-block language | Course sections, translations and blocks per lesson translation | Both broadly fit. Align block types with MVP requirement (heading, paragraph, rich text, image/caption, lists, quote/note, math where supported); G's text/image-only MVP is narrower. |
| Enrollment and progress | Unique user/course; progress unique user/lesson, enrollment link | Batch-aware enrollments, progress unique student/lesson/enrollment | G handles batches and avoids ambiguous enrollment linkage. Add integrity ensuring progress user matches enrollment student and lesson belongs to enrolled course (DB constraints where possible, otherwise transactional service validation). |
| Premium access | Free flag, generic subscription/transactions | Free/premium/mixed, plan pricing, idempotent webhook records | G is much safer for future billing. MVP must not start checkout; access checks still need explicit premium policy and must fail closed. |
| Assets | File path, MIME, public flag | Storage key, digest, scan status, visibility | G is substantially stronger; add safe upload pipeline, storage lifecycle and protected download authorization. |
| Navigation/site content | Items and settings | Menus/audience, translations, configurable pages | G better supports public site; preserve backend-driven dynamic menus and bilingual labels. |
| Audit/security | Generic mutable-looking logs and sessions | Append-only audit events, hashed session/token records, login/MFA/security events | G stronger. Avoid logging secrets/PII; define retention and DB permissions. |
| Integrity | Several relationships but some missing/check constraints | More lifecycle and unique rules, but many cross-record rules remain prose only | Both require explicit checks, indexes and service-level validation for cross-table invariants. |

## Recommended model groups

### MVP: implement only when confirmed by backend contract

- `users` (custom Django user), `user_profiles`, `user_sessions`; optional verification/invitation/MFA records only when those flows are approved and implemented.
- `roles`, `permissions`, `role_permissions`, canonical scoped `user_role_assignments`; `resource_assignments` only if distinct academic assignment semantics are required. Avoid duplicating grants between them.
- `learning_domains`, `subjects`, `subject_topics`, `course_categories`, courses and explicit course-subject/category/topic junctions; translated labels and course translations.
- Course sections/modules, lessons, lesson translations, ordered lesson content blocks and assets.
- Enrollments, lesson progress, bookmarks only if bookmarks remain in the agreed MVP feature list.
- Menus/navigation and translations; site settings/pages only to the extent the public site is backend-managed.
- Append-only audit events for sensitive operations.

### Phase 2 / future, not MVP workflows

Batches (only if approved for release), assessments and attempts, plans/prices/subscriptions/payment transactions/webhook events, notifications, certificates, coding exercises/submissions, access reviews and detailed authorization decision logging.

## Required schema rules before implementation

1. Use bigint identity internal keys and UUID `public_id` for externally exposed resources; never treat opaque IDs as authorization. Keep uniqueness and case/normalization rules consistent with Django.
2. Use explicit status CHECK constraints, valid lifecycle transitions in services, `created_at`/`updated_at` UTC timestamps, and archival instead of destructive deletion for academic, financial and audit history.
3. Enforce unique language per translated entity and valid language codes (`bn`, `en`); define fallback behavior in API contract without silently substituting wrong-language lesson text.
4. Content block type is allow-listed; require text for text-like blocks and an asset for image blocks; sanitize rich text and never execute arbitrary HTML/script.
5. Add foreign-key indexes based on real joins, unique constraints for junctions, order uniqueness where editor semantics require it, and partial indexes only for measured common queries.
6. Validate cross-table facts transactionally: assigned department belongs to organization; batch belongs to course; progress student owns enrollment and lesson is within course; role grantor may delegate the requested permission; course/lesson assignment scope is coherent.
7. Resolve enrollment uniqueness intentionally: one active enrollment per student/course/batch (including NULL-batch semantics via a partial/expression index or service transaction). Avoid a blanket unique that blocks legitimate re-enrollment history.
8. Define asset access (`public` vs private), digest, actual file-content validation, size limits, malware scan status and time-limited authorized delivery. Keep private blobs outside public paths.
9. Payment records must use decimal amounts, immutable historical price references, provider event deduplication and idempotency keys; never store card data or provider secrets.
10. Audit records must be append-only for application roles and exclude passwords, tokens, MFA secrets and unnecessary sensitive values. Set retention/deletion and backup restoration policy.
11. Specify deletion behavior explicitly for every FK; avoid broad cascade that erases financial, academic or audit evidence.
12. Keep JSONB for genuinely variable snapshots only, not roles, permissions, translations, course structure or answers.

## Gaps to close in G_Database.md before adopting

- It presents many proposed entities as an extensive target but does not clearly separate mandatory MVP schema from deferred schema in each section; use the grouping above.
- Multiple authorization structures (`user_role_assignments`, `resource_assignments`, `authorization_policies`, `permission_scope_rules`) risk contradictory sources of truth. Define precedence, explicit deny behavior, scope combination, delegation and revocation before implementation.
- `module_id` references `course_sections` while the document describes course sections as modules; settle naming/hierarchy and whether requirements need both module and section levels.
- Domain/topic/category and translation labels are not consistently bilingual; add translation tables or explicitly define locale-neutral codes and translated display records.
- Conditional uniqueness with nullable scope and batch fields, active assignment uniqueness, and same-course/same-user checks need PostgreSQL-specific constraints or transactional service enforcement; prose alone is not integrity enforcement.
- `course_sections` has title/description directly, unlike bilingual course/lesson translations. Normalize it with section translations.
- Lesson progress references enrollment but does not specify all consistency constraints or course aggregation rules.
- Notification body snapshots may contain sensitive data; define retention and avoid duplicate sensitive content.
- `access_reviews` is a large governance feature and not in MVP; defer.
- Confirm all fields, auth approach, and endpoints against actual Django code/API before committing to schema. This architecture document cannot establish existing implementation compatibility by itself.

## Verdict

Adopt **G_Database.md as the source for a carefully scoped target**, with the above corrections. Database.md is simpler and more MVP-sized but omits or under-specifies several explicit requirements: domain/topic taxonomy, batch/scoped assignments, robust account lifecycle, protected uploads, assessment structure and secure/idempotent payment readiness. Do not implement G_Database.md verbatim; first normalize its grant model, translations and cross-table invariants, then create Django migrations in approved phases.
