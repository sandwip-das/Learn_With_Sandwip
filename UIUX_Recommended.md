# Learn With Sandwip — Recommended UI/UX Specification

Version 1.0 | Status: Gap-analysis recommendation

## Decision and scope

Use **G_UIUX.md as the UI/UX baseline**, reconciled with LMS_Requirements.md. It provides substantially more concrete page behavior, role workspaces, mobile navigation, catalog/search, accessibility, frontend architecture and security constraints. UIUX.md is a useful compact design-token/page checklist. Neither document can ensure backend security: server authorization and protected file delivery are mandatory. These are recommendations for design/implementation, not authorization to expand MVP.

## Comparison and gaps

| Topic | UIUX.md | G_UIUX.md | Assessment / resolution |
|---|---|---|---|
| Visual identity | Clear palette and no-blue rule | More contextual design guidance | Both align; use one token system and verify actual rendered states including charts/focus. |
| Typography/Bengali | Names fonts and language | Bengali coverage and accessibility emphasis | Both align; test fallback/font loading, line-height and mixed-script wrapping. |
| Public landing | Concise sections | Detailed hero, dynamic secondary subject nav, configurable sections | G offers useful detail; no fabricated claims, ratings or counts. |
| Catalog | Basic filters/cards | Backend search, filter dimensions, server pagination | G is stronger; do not promise filters until API supports them. |
| Learning UI | Full hierarchy and broad block list | Reading-first text/image MVP and safe renderer | Align renderer to LMS MVP types; do not execute arbitrary HTML; clarify translation fallback. |
| Role/admin journeys | Student and admin | Guest, academic staff, moderator, admin and superuser workspaces | G better covers all actors; implement only approved workflows. |
| Architecture/security | Backend-driven and permission-aware | Explicit typed API contracts, secure storage and no frontend authorization | G is stronger; backend is enforcement authority. |
| Accessibility/states | Good general checklist | More detailed forms, dialogs, reduced motion, responsive states | G is stronger but needs measurable acceptance criteria. |

## Recommended user journeys and page map

### Guest
- Public landing → browse/search/filter catalog → course detail → authorized preview → sign-in/register.
- Guest navigation omits dashboard and private routes; all preview content and assets are checked server-side.

### Learner
- Sign in → personal dashboard / continue learning → enrolled course → section/lesson → previous/next, progress and (if approved MVP) bookmark → profile/session settings.
- Empty dashboard guides the learner to catalog. Suspended/expired sessions receive a clear sign-in/access state.

### Instructor / teaching assistant / moderator
- Role-aware workspace → assigned courses/batches only → permitted content or learner views → audited changes where applicable.
- No global or cross-scope controls unless explicitly authorized.

### Administrator / superuser
- Separate admin shell with permission-derived navigation and server-validated actions. Sensitive changes require confirmation; high-risk actions may require recent authentication if backend supports it. Django Admin remains a separately secured superuser surface.

### MVP page inventory

Public: landing, catalog/search, course detail, sign-in/register/recovery (as supported), policy/contact pages where approved.
Learning: course outline, lesson, progress state.
Student: dashboard, courses, profile, sessions/settings.
Staff/admin: minimal user/course/content/assignment/audit interfaces needed for complete authorized workflows.

Keep billing, assessments, certificate and code-execution pages/routes unavailable in MVP; do not display misleading placeholders as working features.

## Design and interaction rules

- Preserve independent brand identity; use warm neutral surfaces, charcoal text, green primary action and muted amber accent; no blue-based color in any interactive/data visualization state.
- Define named Tailwind tokens for palette, spacing, typography, radius, elevation and focus; ensure success/error/warning colors meet contrast requirements.
- Use a Latin font plus a Bengali-capable font with resilient local/system fallback. Set document `lang` and text direction correctly; Bengali remains left-to-right.
- Use semantic landmarks, logical headings, 44px-class touch targets where practical, keyboard operable menus/dialogs, visible focus, associated form errors and reduced-motion support.
- Keep lesson reading width around 720–800px; learning sidebar adapts at breakpoints and becomes an accessible drawer on mobile.
- Catalog filters/search and large tables use server-side pagination, stable ordering, visible selected filters and reset behavior. Never download the full catalog to the browser.
- Every data view defines loading, empty, error/retry, not-found, permission-denied, expired-session and success feedback states as applicable.
- Do not fabricate ratings, learner counts, performance metrics or promotional claims. Render configurable promotional sections only when real approved data exists.
- Navigation, course content, translations, order and visibility are backend data; UI permissions improve presentation only.
- Use a typed API service contract; do not invent endpoint or response fields. Avoid insecure browser token storage, arbitrary HTML rendering and exposing private media URLs.

## Gaps and resolution actions

| ID | Gap / risk | Recommendation | Priority | Phase |
|---|---|---|---|---|
| UG-01 | Existing backend API contracts are not included, so proposed routes/fields may be fictitious. | Map each page to actual serializers/endpoints and authentication strategy before implementation. | Critical | Foundation |
| UG-02 | Subject/domain/topic navigation and search filter dimensions may not be available in backend. | Make UI schema-driven and display only API-supported filters; agree catalog query contract. | High | MVP |
| UG-03 | Documents differ on missing-language fallback and permitted content-block types. | Define per-entity locale fallback in API contract; show explicit missing-content state, not silent wrong-language lesson text. | High | MVP |
| UG-04 | Premium content may appear in catalog while checkout is excluded. | Show accurate access status; define approved entitlement/enrollment path and deny unauthorized lesson/API/file requests. | Critical | MVP |
| UG-05 | Rich text/image rendering risks XSS and private-file leakage. | Render allow-listed structured blocks; sanitize any rich text; require protected, authorized asset delivery. | Critical | MVP |
| UG-06 | Responsive/accessibility guidance is not measurable. | Adopt a WCAG 2.2 AA target (recommendation), test keyboard, focus, contrast, zoom/reflow, screen-reader labels and Bengali rendering. | Medium | MVP |
| UG-07 | Role-specific dashboards could imply broad access despite hidden menu. | Load only authorized server data; test direct routes and object access for every role/scope. | Critical | MVP |
| UG-08 | Design references can be over-copied or lead to a programming-only visual. | Use references only for general usability patterns; validate layouts against science, aviation and language course content. | Medium | Design |
| UG-09 | No explicit responsive/browser/device matrix or UI regression gate. | Define supported viewport/browser matrix and test no overflow, readable lessons, tables, dialogs and menus. | Medium | MVP |
| UG-10 | Dynamic landing page and promotions can lead to fake/default data. | Define empty-section behavior and require approved real backend content; no mock values in production. | Medium | MVP |

## Acceptance checklist

- Guest cannot see dashboard or retrieve private lesson data; authenticated users see only permitted navigation and resources.
- Language switch updates UI locale and requests matching translations without changing enrollment/progress.
- Missing translations are handled explicitly and consistently.
- Lesson blocks render only allow-listed types in backend order; images have meaningful alt text and protected assets require authorization.
- Catalog filters and pagination match backend capabilities; empty/error states are useful and recoverable.
- Desktop/tablet/mobile layouts have no page-level horizontal overflow; learning navigation remains operable on keyboard and touch.
- Forms, tables, menus and dialogs have accessible names, labels, focus management and error associations.
- Green/neutral/amber palette is consistent, contrast is checked, and no blue appears in primary, link, focus, chart or status colors.
- Admin actions are visually permission-aware, confirmed when destructive and independently enforced/audited by backend.
- No unfinished checkout, exam, certificate or coding workflow is presented as functional.

## Verdict

Choose **G_UIUX.md** as the canonical UI/UX specification, keeping UIUX.md as a concise token/layout reference. Before implementation, reconcile its text/image-only MVP renderer with LMS_Requirements.md's structured block list, validate available API filters and locale behavior, and add measurable accessibility/responsive test gates. Design must not claim a visible UI control is security enforcement.
