# Learn With Sandwip UI and UX Specification

Version 1.0

Status: Proposed interface specification

Frontend: Next.js, React, TypeScript and Tailwind CSS

Backend integration: Django REST Framework APIs

## 1. Design Objective

Create a professional, modern and responsive learning platform for multiple academic and technology domains.

Use W3Schools as a reference for readable tutorial navigation and structured learning pages.

Use Ostad as a reference for course discovery, landing page presentation and subject-based cards.

Do not copy either product's branding, text, exact layouts or visual identity.

The result must have its own visual language and work for programming, data science, machine learning, mathematics, physics, applied physics, nanotechnology, aviation science, aviation technology and languages.

## 2. Visual Direction

Use a clean, modern and professional design.

Use subtle depth, restrained glossy surfaces, soft shadows and carefully selected gradients.

Do not use blue or blue-based colors anywhere in the interface, including buttons, links, focus states, charts, badges or decorative elements.

Choose a coherent non-blue palette. Suggested direction:

Warm off-white or neutral background.

Charcoal or deep graphite text.

Emerald, forest green or teal-green as a primary accent.

Muted amber or copper as a secondary accent.

Soft neutral borders.

Use color contrast that remains readable in both light and dark contexts if dark mode is introduced later.

Do not overuse gradients, glass effects, animations or decorative calligraphy.

Use Google Fonts with reliable Bengali and Latin coverage. Keep body text highly readable. Use calligraphy only as a small decorative accent, never for navigation, long text or lesson content.

Use Lucide icons or Font Awesome consistently. Do not mix icon styles randomly.

## 3. User Interface States

The interface must distinguish between these states:

Guest experience.

Authenticated student experience.

Instructor and teaching assistant workspace.

Moderator workspace.

Administrator workspace.

Superuser workspace.

A guest must not see a Dashboard menu item.

After sign-in, the user sees navigation and workspace links permitted by their effective permissions.

Different roles must not be implemented as separate unrelated websites. Reuse shared components and layout shells.

## 4. Main Layout Architecture

Use separate layout shells for:

Public website.

Learning experience.

Student dashboard.

Academic workspace.

Administrative workspace.

Superuser settings.

Shared design components must remain consistent across all shells.

## 5. Public Website

### 5.1 Header and Navigation

Place organization logo, platform name and tagline on the left.

Show backend-configured navigation items in the configured order.

Support nested menu items.

Use click interaction for mobile menus. Desktop hover may be supported but must not be the only way to open a menu.

Place course search and Bengali-English language switcher toward the right.

Show Sign In and Register actions for guests.

Do not show Dashboard to guests.

After authentication, show Dashboard and the navigation items allowed by the user's effective permissions.

Navigation must be generated from backend configuration. Do not hardcode subject names or role-specific menu lists in frontend source code.

### 5.2 Secondary Subject Navigation

Place a secondary navigation strip below the main header when configured.

Display active learning domains, subjects or topics in the order received from the backend.

Examples may include Python, JavaScript, Mathematics, Physics, Machine Learning and German.

The examples are not a fixed menu. Administrators must be able to manage the actual items.

On small screens, use a horizontally scrollable strip or an accessible compact menu.

### 5.3 Hero Section

Use a full-width responsive hero section.

Left side:

Platform value proposition.

Short explanation of the multi-domain learning platform.

Key learning benefits.

Primary call to action.

Secondary call to action where appropriate.

Right side:

A controlled image or content carousel.

Use genuine platform-related visuals.

Do not use app download promotions.

The hero must support Bengali and English content.

### 5.4 Featured Learning Areas

Display learning domains as clear cards.

Each card should include an image or illustration, domain title and concise description.

The layout must support very different subjects, not only programming languages.

### 5.5 Featured Courses

Display selected courses using consistent cards.

Each card may show:

Thumbnail.

Course title.

Short description.

Subject or domain.

Level.

Free or premium label.

Instructor where available.

Course action.

Do not show fabricated ratings, student counts or course outcomes.

### 5.6 Additional Landing Sections

Platform introduction.

How learning works.

Featured subjects.

Featured courses.

Free learning resources.

Premium learning overview.

Instructor or content highlights when data exists.

Footer with contact, privacy, terms and other approved links.

The landing page must remain content-driven and configurable.

## 6. Course Catalog and Search

Create an All Courses page.

Provide search by course title and relevant metadata.

Provide filters for domain, subject, category, level, language and access type where supported.

Use server-side pagination and filtering for large catalogs.

Keep filter state visible and easy to reset.

Provide useful empty states.

Course cards must link to the correct course detail page.

Do not implement a large client-side catalog that downloads every course record.

## 7. Course Detail Page

Show course title and description.

Show subject, domain and level.

Show instructor information when available.

Show course outline.

Show free preview and premium access indicators.

Show enrollment or subscription action according to the access rules.

Do not expose private lesson content in page source or public API responses.

## 8. Learning Interface

The learning interface should prioritize reading and navigation.

Recommended desktop layout:

Left sidebar: course sections and lessons.

Center: lesson content.

Optional right panel: table of contents or learning resources, only when useful.

Top area: course title, progress and lesson navigation.

On mobile, the sidebar becomes a drawer or collapsible navigation panel.

### Lesson Renderer

Render lesson content from backend content blocks.

MVP block types:

Text.

Image.

Each block must preserve its configured order.

Text must support Bengali and English.

Images need meaningful alt text.

Do not render arbitrary unsafe HTML.

Future block types such as video, code examples, downloadable files and interactive exercises must be added through controlled renderer components.

### Lesson Controls

Previous lesson.

Next lesson.

Mark complete where permitted.

Course outline.

Progress indicator.

Return to course.

The controls must reflect actual enrollment and access permissions.

## 9. Student Dashboard

Show a clear summary of the learner's activity.

Recommended sections:

Continue learning.

My courses.

Recently accessed lessons.

Learning progress.

Upcoming assessments when enabled.

Subscription status when enabled.

Notifications.

Profile shortcut.

Do not fill the dashboard with charts that have no meaningful data.

A new student should see a useful empty state and a clear route to browse courses.

## 10. Instructor and Teaching Assistant Workspace

Show assigned courses and batches.

Show lesson and content management links allowed by permissions.

Show student lists only for assigned resources.

Show pending review tasks when assessment features are enabled.

Show relevant course progress.

Do not show global administrative controls unless explicitly authorized.

## 11. Moderator Workspace

Show assigned batches.

Show assigned courses.

Show enrollment and progress summaries.

Show permitted student information.

Provide filters and server-side pagination.

Do not expose unrelated batches or private student records.

## 12. Administrative Workspace

Use a structured dashboard layout with a left navigation sidebar.

Administrative modules may include:

Overview.

User Management.

Role Management.

Permission Management.

Course Management.

Subject and Category Management.

Batch Management.

Enrollment Management.

Content Management.

Assignments.

Security and Sessions.

Audit Logs.

Reports.

Site Navigation.

Site Content.

The actual menu must be generated from backend permissions.

### User Management Interface

Searchable user table.

Server-side filters.

Account status.

Role summary.

User detail page.

Profile and account security tabs.

Role assignment controls.

Session revocation controls.

Account suspension and activation actions.

Use confirmation dialogs for destructive or security-sensitive actions.

### Role and Permission Interface

Role list.

Role detail.

Permission matrix.

Effective permission viewer.

Role assignment history.

Scope assignment controls.

Show the difference between role permissions and resource-level access.

Never imply that a hidden menu is a security control.

### Course and Content Administration

Course list.

Course editor.

Subject and category selection.

Section editor.

Lesson editor.

Bengali and English content tabs.

Ordered content block editor.

Preview before publishing.

Draft, review, publish and archive states.

Provide clear warnings when a translation is missing.

## 13. Superuser Workspace

Keep system-level configuration separate from ordinary administrative tasks.

Include only authorized controls for:

System roles.

Global permissions.

Authorization policies.

Security configuration.

Privileged account management.

Audit review.

Django Admin access information where applicable.

Require additional confirmation and recent authentication for high-risk operations.

Do not expose infrastructure secrets in the UI.

## 14. Forms and Interaction Design

Use labels above fields.

Explain required fields.

Show validation close to the relevant field.

Preserve user input after validation errors.

Disable duplicate submission while a request is processing.

Use clear success and failure feedback.

Use confirmation dialogs for irreversible or sensitive operations.

Use accessible dropdowns, dialogs, tables and menus.

Do not use a modal for every workflow. Use dedicated pages for complex user, role, course and content editing.

## 15. Responsive Design

Design for desktop, tablet and mobile.

Use responsive grids.

Keep tables usable on mobile through horizontal scrolling or a deliberate card layout.

Make lesson text comfortable to read on small screens.

Keep navigation accessible.

Ensure controls have touch-friendly dimensions.

Avoid horizontal page overflow.

## 16. Accessibility

Use semantic HTML.

Support keyboard navigation.

Provide visible focus indicators.

Use accessible names for icon-only buttons.

Maintain sufficient contrast.

Provide alt text for meaningful images.

Use correct heading hierarchy.

Associate form labels and error messages with their controls.

Respect reduced-motion preferences.

Ensure Bengali characters and line heights render correctly.

## 17. Loading, Empty and Error States

Every data-driven page must include:

Loading state.

Empty state.

Error state.

Retry behavior where appropriate.

Permission-denied state.

Not-found state.

Expired-session handling.

Do not show blank screens when an API request fails.

Do not display fake sample statistics as if they were live production data.

## 18. Frontend Architecture Rules

Use reusable components and layout shells.

Keep API communication in a dedicated service layer.

Use TypeScript types that match documented backend API contracts.

Do not invent API endpoints or response fields.

Do not put authorization business logic in React components.

Use frontend permission information only to control presentation.

The backend remains the authority for authentication and authorization.

Use appropriate state management for shared state. Avoid global state for data that can remain local to a page.

Use server-side data fetching where appropriate.

Use pagination and filtering APIs for large datasets.

Avoid unnecessary client-side rendering and large bundles.

## 19. Security Requirements in the Interface

Do not store authentication secrets in insecure browser storage.

Use the backend's approved secure session or token strategy.

Handle session expiration.

Clear protected client state after logout.

Do not expose private lesson data before authorization.

Do not trust route guards as the only protection.

Avoid rendering untrusted HTML.

Do not expose internal database IDs where public identifiers are available.

Do not place secrets in environment variables prefixed for public browser exposure.

## 20. Additional Recommendations Register

AR-UX-01: A reusable design token system. This keeps colors, spacing, typography and component states consistent.

AR-UX-02: Separate layout shells for public, learning and administrative experiences. This prevents one overloaded layout from serving every workflow.

AR-UX-03: A content block renderer. This allows new subjects and lessons to be published without custom frontend pages.

AR-UX-04: Accessibility checks in design review. This reduces usability barriers.

AR-UX-05: Empty, loading, error and permission-denied states for every data-driven workflow.

AR-UX-06: Role-aware navigation backed by server permissions. This improves usability without replacing backend security.

AR-UX-07: Search and catalog filters driven by backend data. This supports the platform's multi-domain scope.

## 21. UI Acceptance Checklist

Guest users do not see Dashboard.

Authenticated users see only permitted navigation items.

The language switcher changes the interface language.

Course and lesson translations are displayed correctly.

Navigation and catalog content are backend-driven.

The interface supports non-programming subjects.

Private lessons are not exposed to unauthorized users.

Lesson content follows the configured block order.

The learning interface is readable on mobile.

Administrative actions are permission-aware and auditable.

No blue-based color appears in the interface.

No app download or Play Store promotion is displayed.

Loading, empty, error and access-denied states are implemented.

Keyboard navigation and accessible labels work.

## 22. Final Design Rule

Build the interface around real user journeys, not a collection of attractive but disconnected pages.

Prioritize clarity, reading comfort, discoverability, accessibility and consistent behavior.

Use the original requirements as the baseline. Mark every new interface feature as an additional recommendation and obtain approval before expanding the MVP scope.
