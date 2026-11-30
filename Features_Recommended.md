# Learn With Sandwip — Recommended Features and Implementation Plan

Version 1.0 | Status: Gap-analysis recommendation

## Decision and scope

Use **G_Features.md as the product/functional baseline**, reconciled with LMS_Requirements.md. Its explicit original/recommendation/phase distinctions, role definitions, scoped authorization, content publication, security, privacy and acceptance criteria are substantially more complete than Features.md. Features.md is a useful concise MVP checklist and phase sequence, but should not be treated as complete requirements. This recommendation preserves the MVP boundary: phase-later capabilities remain disabled until approved.

## Coverage and gaps

| Area | Features.md | G_Features.md | Assessment / resolution |
|---|---|---|---|
| MVP definition | Clear focused MVP and out-of-scope list | Explicit release classification and phases | Both useful; G is more traceable, but confirm wording against LMS Requirements and keep the MVP restricted. |
| Roles and workflows | Student/admin emphasis | Guest, student, TA, instructor, moderator, admin, superuser journeys | G better represents all stated actors; add clear invite/onboarding, suspended-user and expired-session journeys. |
| Catalog | Subjects/categories/search | Domains, topics, broad catalog, filtering | G better reflects multi-disciplinary scope; search/filter capabilities must be matched to API support. |
| Learning | Dynamic content, progress, bookmarks | Text/image MVP, access, progress, course/batch support | G has better scope discipline; LMS explicitly lists broader block types, so reconcile renderer types and content API contract. |
| IAM | RBAC/ABAC presentation rules | Centralized deny-by-default authorization process, scoped roles and delegation | G is stronger; backend implementation and tests are required—UI hiding is not authorization. |
| Admin/content | Basic CRUD | User lifecycle, invitations, assignments, review/publish/archive workflow | G fills meaningful workflow gaps; defer bulk operations and advanced governance unless approved. |
| Payments/assessments | Clearly excluded | Business model and staged later functionality | G better preserves premium/assessment requirements while deferring checkout/assessment workflows. |
| Security/operations | Short add-on recommendations | Security-by-design, privacy, test, incident and recovery guidance | G much stronger; turn into verifiable release gates and assign owners. |
| UI requirements | High-level quality rules | Detailed role/empty/error/access criteria | G stronger; add measurable accessibility and browser/device acceptance checks. |

## Recommended release plan

### MVP — implement end-to-end only

1. **Foundation:** Django API contract review, design tokens, bilingual routing and API client, secure session strategy, structured errors, logging/health checks, CI checks, responsive/accessibility baseline.
2. **Public discovery:** backend-configured bilingual navigation, landing/catalog, domains/subjects/categories, search/filter/pagination as supported, course details and only authorized public/free previews.
3. **Account:** register/sign in/out, profile, password recovery and verification only as supported by approved backend workflows; session expiry/revocation and suspended-account behavior.
4. **Learning:** dynamic course hierarchy, translated text/image lesson blocks, protected assets, enrollment/access validation, lesson navigation and persisted progress; bookmarks only if retained as an approved MVP feature.
5. **Role-based workspaces:** student dashboard; minimum instructor/admin screens necessary for real course/content/user workflows; scoped server-side authorization on every protected API and object.
6. **Content operations:** draft/preview/publish/archive only if the backend workflow exists; permission checks and audit events for sensitive changes.
7. **Hardening and release:** authorization regression tests, security headers/CSP, CSRF/CORS/rate-limit configuration appropriate to the auth architecture, upload validation, dependency/secret scans, backup/restore verification, accessibility and responsive tests.

### Phase 2 — explicitly deferred

Payment provider checkout and webhooks; subscription management; quizzes/practice/exams; notifications; bulk user actions; advanced reporting/export; access reviews. Keep public UI/routes and feature flags off until complete end-to-end implementation and security approval.

### Future — do not build during MVP

Code execution/playground, coding challenges, certificates, recommendations, advanced analytics, live-class integrations.

## Gaps / additions to resolve (not new MVP commitments)

| ID | Gap and impact | Recommended action | Priority | Phase |
|---|---|---|---|---|
| FG-01 | Existing API/data contracts are not supplied; proposed UI/database may disagree with actual backend. | Inspect Django models, serializers, endpoint/auth docs; maintain a contract map and resolve mismatches before implementation. | Critical | MVP foundation |
| FG-02 | Multiple role/assignment/policy models can create inconsistent access decisions. | Name the backend authorization source of truth; define grant precedence, deny semantics, delegation and revocation; test every resource scope. | Critical | MVP foundation |
| FG-03 | Password reset, verification, MFA, invitation, account suspension and session-revocation journeys are incomplete in the concise plan. | Define supported identity provider/API flows, abuse protections and user-facing states before building auth UI. | High | MVP (as approved) |
| FG-04 | “Premium” labels/access and enrollment are mentioned, but checkout is excluded. | Specify fail-closed entitlement rule for premium resources and approved MVP enrollment source; do not imply payment is available. | High | MVP access control |
| FG-05 | Course/lesson translation fallback behavior differs across docs. | Define locale selection and fallback per entity in API contract; clearly label missing translation, never silently mix lesson languages. | High | MVP |
| FG-06 | Search, sorting and pagination boundaries are not fully measurable. | Define supported fields, maximum page size, stable ordering and empty/error behavior; use server-side catalog queries. | Medium | MVP |
| FG-07 | Rich text, uploads and private assets carry XSS/file exposure risks. | Define safe content format/sanitization, server-side file validation, private storage and authorization before release. | Critical | MVP |
| FG-08 | Operational acceptance (monitoring, incident response, RPO/RTO and restore evidence) is not a feature-level gate. | Establish production runbook, health/logging/alerting, retention and tested recovery targets before launch. | High | MVP release |
| FG-09 | Accessibility is qualitative. | Set WCAG target and test keyboard, focus, contrast, labels, screen-reader states, Bengali rendering and reduced motion. | Medium | MVP |
| FG-10 | Features can be built as disconnected CRUD screens rather than user outcomes. | Gate release on complete guest-discovery, learner-enrollment/lesson/progress, and authorized staff content journeys. | High | MVP |
| FG-11 | Testing/security gates are aspirational without pass/fail criteria. | Require authorization/IDOR regression tests, dependency/secret scans and resolved critical findings; schedule DAST/penetration testing based on release risk. | High | MVP release |
| FG-12 | Privacy, retention, consent and deletion are not mapped to user-facing workflows. | Define data inventory, notices, retention/deletion/export rules before collecting optional profile data. | High | MVP |

## Acceptance gates

- Guest can browse only public catalog/preview data; private lesson payloads and files are inaccessible directly without authorization.
- A student cannot read or mutate another student's profile, enrollment, progress, bookmark or transaction data.
- Instructor/TA/moderator access is restricted to explicitly assigned resources; administrator permissions are not equivalent to superuser.
- Revoked, expired or suspended access is enforced by backend APIs, not only hidden UI.
- Bengali and English UI and content are independently served; missing content is explicit and predictable.
- Content changes do not require frontend deployments; order, visibility and allowed block type come from backend data.
- MVP has no working checkout, assessment, certificate or code-execution workflow unless separately approved and completed.
- Critical security findings are closed; backups restore successfully; key journeys work on mobile and keyboard.

## Verdict

Choose **G_Features.md** as the canonical functional specification, retaining Features.md's concise phase plan as a useful summary. Reconcile the content-block list and bookmark requirement with LMS_Requirements.md, define premium entitlement without accidentally enabling payment, and validate against the real backend before treating any proposed feature as implementable. Do not expand MVP to every feature listed in G_Features.md.
