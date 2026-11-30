# Learn With Sandwip Feature Specification

Version 1.0

Status: Proposed functional specification

## 1. Product Overview

Learn With Sandwip is a bilingual learning platform for multiple academic and technology domains.

It is not limited to programming tutorials. The platform may contain programming, computer science, data science, machine learning, mathematics, physics, applied physics, nanotechnology, aviation science, aviation technology and foreign languages.

The platform uses a SaaS business model with public learning content, registered users, free and premium learning access, courses, batches, assessments and subscription capability.

## 2. Requirement Classification

Every requirement must be marked as one of the following:

Original requirement: Explicitly stated in the supplied project documentation.

Additional recommendation: Proposed after identifying a product, security, usability or operational gap.

MVP: Required for the first usable release.

Phase 2: Approved functionality to add after the MVP is stable.

Future: A planned extension that must not delay the MVP.

The original requirements must not be silently removed. A feature may be deferred by phase, but its status must remain visible.

## 3. User Types and Access

The platform supports these system roles:

Guest

Student

Teaching Assistant

Instructor

Moderator

Administrator

Superuser

Custom roles may be created by authorized superusers.

A user may have multiple roles only when explicitly authorized.

Effective permissions must be determined by centralized RBAC and ABAC. Frontend visibility is not an authorization mechanism.

### Guest

Browse public pages.

Browse published courses and subjects.

View free lessons and permitted previews.

Search the public catalog.

Register and sign in.

Cannot access private lessons, student dashboards or administration.

### Student

Access the personal dashboard.

View active enrollments.

Open lessons allowed by enrollment and content access rules.

Track learning progress.

Manage permitted profile fields.

View personal transaction history when the payment module is enabled.

Participate in quizzes and examinations when those modules are enabled.

Cannot access another learner's profile, progress, submissions or transactions.

### Teaching Assistant

Access assigned courses and batches.

View assigned student information according to permissions.

Assist instructors with academic support.

Access only assigned resources.

### Instructor

Manage assigned courses, sections and lessons.

Create and edit authorized learning content.

Manage authorized assessments when enabled.

View assigned students and progress.

Publish content only when explicitly permitted.

### Moderator

Coordinate assigned courses and batches.

Monitor enrollment and learning progress.

Manage permitted academic operations.

Cannot access unrelated batches or private records outside the assigned scope.

### Administrator

Manage authorized users, courses, categories, batches and operations.

View permitted reports.

Manage only the permissions delegated to the administrator.

Does not automatically receive superuser privileges.

### Superuser

Manage system-level configuration, roles, permissions and security policies.

Provision other privileged administrators.

Access Django Admin and infrastructure controls only through secured privileged access.

Superuser accounts must be provisioned through a controlled bootstrap process, never public registration.

## 4. Functional Modules

### 4.1 Public Website

Landing page.

Organization logo, name and tagline.

Dynamic navigation.

Dynamic subject and topic navigation.

Search.

Language switcher for Bengali and English.

Hero section.

Featured learning areas.

Featured courses.

Course cards.

Free learning content.

Premium course discovery.

Sign-in and registration entry points.

Footer with required policy and contact links.

Do not add app download or Play Store promotions because the platform has no mobile app requirement.

### 4.2 Learning Catalog

Learning domains.

Subjects.

Subject topics.

Course categories.

Courses.

Course descriptions.

Course levels.

Course instructors.

Course sections or modules.

Lessons.

Free and premium access labels.

Course publication status.

Course search and filtering.

Catalog content must be database-driven. Do not hardcode Python, JavaScript or other subjects into the frontend.

The structure must support non-programming disciplines.

### 4.3 Bilingual Content

Support Bengali and English interface localization.

Support Bengali and English course titles, descriptions and lesson content.

Each language version must be independently editable.

If a translation is unavailable, show a defined fallback language without duplicating the underlying course or lesson.

Changing the interface language must not silently change the learner's course enrollment or progress.

### 4.4 Learning Experience

Course overview.

Course section navigation.

Lesson reading view.

Previous and next lesson navigation.

Lesson completion tracking.

Progress overview.

Responsive reading experience.

Text and image content renderer for MVP.

The renderer must be driven by structured content blocks, not one custom page per course or subject.

### 4.5 User Management

User overview dashboard.

Create and edit users.

Search and filter users.

View user details.

Activate, deactivate, suspend and archive accounts.

Manage invitations.

Manage user assignments.

Review user activity.

Revoke active sessions.

Bulk user operations where approved.

Permanent deletion must be restricted and must preserve academic, financial and audit history according to retention policy.

### 4.6 Role and Permission Management

System roles.

Custom roles.

Permission registry.

Role-permission matrix.

Multiple role assignments under controlled policies.

Scoped role assignments.

Effective permission viewer.

Role history.

Temporary assignments.

Delegated administration.

Sensitive permission approval workflow where required.

### 4.7 RBAC and ABAC

RBAC grants permissions through roles.

ABAC evaluates user, resource, action and relevant environment attributes.

Authorization flow:

Authenticate the user.

Check account status.

Resolve active role assignments.

Check the required permission.

Load resource attributes.

Evaluate scope and ABAC conditions.

Apply explicit deny rules.

Return allow, deny or step-up authentication.

Every protected API must enforce authorization on the backend.

Missing or unknown attributes must never automatically grant access.

### 4.8 Course and Batch Management

Create and edit courses.

Manage course categories and subjects.

Create course sections and lessons.

Create batches.

Assign instructors to courses or modules.

Assign moderators and teaching assistants to batches.

Enroll students.

Set enrollment start and expiry dates.

Manage publication and archival status.

All assignments must have scope, status, creator and validity dates where applicable.

### 4.9 Content Management

Create and edit bilingual course content.

Manage ordered text and image blocks.

Upload course thumbnails and lesson images.

Preview content before publication.

Draft, review, publish, unpublish and archive content.

Validate image dimensions, file type and file size.

Use protected file delivery for private content.

Do not execute arbitrary HTML or scripts from lesson content.

### 4.10 Learning Progress

Record lesson start and completion.

Track last access time.

Show enrolled courses and progress.

Allow authorized staff to view progress for assigned learners.

Derive course progress from lesson progress unless a measured requirement justifies a rebuildable aggregate.

### 4.11 Assessments

The original requirements include quizzes, exercises and examinations.

Support assessment types such as quiz, practice and exam.

Require authentication to participate.

Support bilingual instructions and questions.

Support multiple question types in a later assessment release.

Record attempts, answers, scores and review history.

Enforce availability windows and attempt limits.

Do not activate assessment workflows in the first release if the agreed MVP is limited to text and image lessons.

### 4.12 Subscription and Payment

The business model includes free and premium content with subscription access.

Support subscription plans.

Support billing periods and currency-specific prices.

Support active, pending, cancelled, expired and failed states.

Record payment transactions.

Process payment provider callbacks securely.

Use idempotency to prevent duplicate payment processing.

Do not store card numbers, CVV or banking credentials.

Payment checkout may be deferred from MVP, but the access model must be designed to support premium content.

### 4.13 Notifications

In-app notifications.

Optional email notifications.

Account verification.

Invitation.

Password change.

Security alert.

Role or permission change.

Course and batch assignment.

Enrollment and subscription events.

### 4.14 Dynamic Navigation and Site Configuration

Manage menus from the backend.

Support separate guest and authenticated navigation.

Support role-aware administrative navigation.

Manage menu order and nested items.

Support Bengali and English labels.

Show menu items only when the user has the relevant access, while still enforcing authorization on the backend.

### 4.15 Reports and Exports

User reports.

Course and enrollment reports.

Learning progress reports.

Assessment reports when enabled.

Transaction reports when payment is enabled.

CSV or Excel export where authorized.

PDF and DOCX generation where required.

Large exports should run as background tasks rather than blocking web requests.

## 5. MVP and Release Phases

### MVP

Public landing page.

Bengali and English interface.

Dynamic navigation.

Learning domains, subjects and course catalog.

Course detail pages.

User registration and sign-in.

Centralized IAM with backend-enforced RBAC and ABAC.

User profile.

Student dashboard.

Instructor and administrator workspaces at the minimum required level.

Course, section and lesson management.

Text and image lesson renderer.

Free and premium content access rules.

Enrollment.

Lesson progress.

Basic audit logging.

Responsive UI.

Core security controls.

### Phase 2

Subscription checkout.

Payment provider integration.

Quizzes and practice exercises.

Examinations.

Notifications.

Bulk user operations.

Advanced reports and exports.

Advanced access reviews.

### Future

Online coding playground.

Coding challenges and isolated code execution.

Certificates.

Advanced analytics.

Recommendations and personalized learning paths.

Live classes or external learning integrations if separately approved.

## 6. Cybersecurity Requirements

Security is a cross-cutting requirement, not a separate optional module.

### Authentication

Strong password hashing.

Secure password reset.

Email and phone verification.

MFA for privileged users.

Brute-force and credential-stuffing protection.

Session rotation and revocation.

Account enumeration protection.

### Authorization

Backend enforcement for every protected endpoint.

Object-level and property-level access checks.

Default deny.

Scoped course, batch and module access.

Privilege escalation prevention.

Audit sensitive changes.

### Application and API

SQL injection prevention.

XSS prevention.

CSRF protection where applicable.

SSRF protection.

IDOR and BOLA prevention.

Secure CORS configuration.

Rate limiting.

Request size limits.

Safe error responses.

Content Security Policy and secure HTTP headers.

### File Security

Validate actual file type and size.

Use private storage for protected files.

Use time-limited authorized file access.

Scan uploaded files where practical.

Prevent executable uploads unless specifically required.

### Data and Infrastructure

HTTPS.

Secrets outside source code.

Least-privilege database access.

Encrypted backups.

Separate development, staging and production.

Dependency and vulnerability updates.

Security monitoring.

Incident response plan.

Backup restoration tests.

SAST, DAST and penetration testing before major production releases.

Use OWASP Top 10, OWASP API Security Top 10 and OWASP ASVS as verification references.

## 7. Privacy and Data Governance

Collect only data required for a clear purpose.

Define retention periods for personal and security data.

Protect student profile, progress, assessment and transaction records.

Provide appropriate privacy notice and terms.

Restrict exports of personal data.

Do not expose private data through public APIs or search results.

## 8. Non-Functional Requirements

### Performance

Server-side pagination for large lists.

Database indexes based on query patterns.

Avoid N+1 queries.

Use caching only with reliable invalidation.

Use background jobs for heavy reports and notifications.

### Scalability

Use a modular monolith initially.

Keep module boundaries clear.

Avoid premature microservices.

Support future growth in users, courses, lessons and audit history.

### Reliability

Use transactions for multi-step operations.

Use idempotency for payment callbacks.

Handle failures without partial privilege or enrollment changes.

Monitor application and database health.

### Accessibility

Semantic HTML.

Keyboard navigation.

Visible focus states.

Accessible form labels and errors.

Adequate color contrast.

Responsive layouts.

Support Bengali text rendering.

## 9. Acceptance Criteria

Guest users cannot access private lessons.

Students cannot access another student's private information.

Instructors cannot access courses outside their assignments.

Moderators cannot access unassigned batches.

Suspended users lose protected access and active sessions.

Role revocation takes effect promptly.

Frontend route hiding is never the only access control.

Sensitive role and permission changes generate audit events.

Premium content cannot be retrieved through an unauthorized direct API or file URL.

Bengali and English versions display correctly.

Course and lesson content can be managed without frontend code changes.

The MVP does not expose unfinished future-phase modules.

## 10. Additional Recommendations Register

AR-F-01: Explicit product release gates. This prevents unfinished modules from appearing in production navigation.

AR-F-02: Content review and publication workflow. This reduces accidental publication of incomplete lessons.

AR-F-03: Search indexing and filtering strategy. This supports a broad multi-domain catalog.

AR-F-04: Privacy notice and data retention policy. This closes a governance gap.

AR-F-05: Security incident response workflow. This makes operational security actionable.

AR-F-06: Security testing gates in CI/CD. This reduces the risk of deploying known vulnerabilities.

AR-F-07: Course feedback and bookmarks. Useful learner features, but optional for MVP.

AR-F-08: Accessibility acceptance checklist. This ensures the platform is usable beyond visual design quality.

## 11. Implementation Rule

Implement the MVP first and validate it with real user journeys.

Do not build disconnected CRUD screens.

Build complete workflows across catalog, enrollment, content, learning progress and IAM.

Do not enable future features merely because database tables or navigation placeholders exist.

Every feature must have a clear owner, permission model, API contract, user journey, failure state and acceptance test.
