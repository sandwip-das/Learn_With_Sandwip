LEARN WITH SANDWIP
Frontend Architecture, Feature Implementation & UI/UX Specification
Project: Learn With Sandwip
Application Type: Bilingual SaaS Learning Management System (LMS)
Frontend: Next.js, React, TypeScript, Tailwind CSS
Backend: Django REST Framework
Database: PostgreSQL
Languages: Bengali (bn) and English (en)
Design References: W3Schools and Ostad
Development Stage: Phase 1 — Initial MVP

1. PROJECT OBJECTIVE
Build a modern, responsive, bilingual learning platform called Learn With Sandwip.
This platform must not be limited to programming tutorials. It should support multiple academic and professional learning domains, including:
Programming and Software Development
Computer Science
Data Science and Analytics
Artificial Intelligence and Machine Learning
Physics and Applied Physics
Mathematics and Scientific Computing
Nanotechnology and Advanced Technologies
Aviation Science and Aviation Technology
Languages such as English, German and French
Use W3Schools as a reference for learning navigation, structured tutorials and lesson organization.
Use Ostad as a reference for modern course discovery, landing-page presentation and course card design.
Do not directly copy their branding, content, layout or visual identity. Develop an independent design system and recognizable brand identity for Learn With Sandwip.
2. THREE-STEP IMPLEMENTATION APPROACH
The development process must follow these three stages in order.
STEP 01 — DATABASE ARCHITECTURE ALIGNMENT
Before developing the frontend, inspect and understand the existing backend architecture and database relationships.
Relevant data domains include:
User and UserProfile
UserSession
Role and Permission
RolePermission
UserRoleAssignment
Organization and Department
Subject and CourseCategory
Course
Module and Section
Lesson and ContentBlock
MediaAsset and Translation
Enrollment and LearningProgress
Bookmark
Subscription and Transaction
SiteSettings and NavigationItem
AuditLog and ActivityRecord
Requirements:
Do not recreate the database schema inside the frontend.
Treat Django REST Framework as the authoritative data source.
Follow existing backend models, relationships and API contracts.
Support separately managed Bengali and English content.
Keep course hierarchy and content structures dynamic.
Maintain extensibility for future quizzes, assessments, coding playgrounds, subscriptions and certifications.
Never introduce frontend assumptions that contradict the existing backend architecture.
STEP 02 — FEATURE ARCHITECTURE
Organize functionality into independent business modules.
2.1 Public Website
Implement:
Public landing page
Course and subject discovery
Category-based browsing
Course details and free previews
Search and filtering
Promotional banners and offers
Sign-in and registration
Dynamic navigation and footer
2.2 Authentication and Account Management
Support:
Email registration
Mobile registration where supported
Google authentication
Login and logout
Forgot password
Backend-supported OTP verification
User profile and avatar
Device and session management
Account security
Guest, Student and Administrative users must have distinct application states.
2.3 User Dashboard
Every authenticated user must have an individual dashboard.
Student dashboard:
Welcome section
Profile information
Enrolled courses
Current learning progress
Recently accessed lessons
Recent activities
Bookmarks
Account settings
Administrative dashboards must display information and widgets according to the user's effective permissions.
2.4 Learning Management Interface
Use the following hierarchy:
Course → Module → Section → Lesson
Required functionality:
Course overview
Module sidebar
Expandable module navigation
Section navigation
Dynamic lesson renderer
Text and image content
Image captions and positioning
Rich text presentation
Mathematical equation rendering support
Previous and Next lesson navigation
Lesson bookmarking
Reading progress
Course completion status
Design the lesson renderer using extensible content blocks so that Video, Code, Quiz, Exercise and Interactive components can be introduced later without rebuilding the entire learning interface.
2.5 Administrative Workspace
Develop a separate, modern administrative workspace.
Depending on authorization, it should support:
Dashboard
User Management
Role Management
Permission Management
Course Management
Content Management
Site Settings
User Assignments
Security and Sessions
Audit Logs
Reports
Superusers, Administrators, Moderators, Instructors and Teaching Assistants must only access functionality permitted by their effective permissions.
Keep Django Admin as a separate administrative interface, accessible exclusively to the Superuser.
2.6 RBAC and ABAC Integration
All frontend navigation and administrative interfaces must be generated according to backend authorization data.
Rules:
Do not display unauthorized navigation items.
Hide or disable unauthorized actions.
Respect course-, batch- and resource-level access restrictions.
Students may only access their own private information, enrollments and learning progress.
Instructors may manage only assigned courses and modules.
Moderators may manage only assigned courses and batches.
Administrators may access only their authorized administrative functionality.
Superusers have platform-wide administrative access.
Critical requirement: Frontend permission checks are for presentation and interaction control only. All actual authorization must be enforced by the backend.
3. MVP SCOPE — STRICT IMPLEMENTATION BOUNDARY
The initial release must implement only:
Public website and landing page.
Dynamic navigation.
Course and subject catalog.
Course, module, section and lesson hierarchy.
Text-based learning content.
Image integration within lessons.
Bengali and English localization.
Registration, authentication and user profiles.
Role-aware dashboards.
Dynamic backend-driven content rendering.
Basic user and content management interfaces according to permissions.
Do not implement the following in Phase 1:
Online code playground.
Code execution engine.
Coding challenges.
Interactive quizzes and examinations.
Advanced assessment engine.
Payment gateway.
Automated subscription checkout.
Certificate generation.
Prepare appropriate architectural extension points and reusable component structures for these future capabilities, but do not expose or implement them as functional MVP features.
4. UI/UX DESIGN SYSTEM
4.1 Visual Identity
Design direction:
Modern
Minimal
Professional
Elegant
Clean
Premium appearance
Subtle glossy surfaces
Consistent typography and spacing
Strict color restriction:
Do not use blue or blue-based colors anywhere in the application, including buttons, links, backgrounds, borders, gradients, focus states or interactive components.
Recommended color palette:
Primary: Forest Green / Deep Emerald
Secondary: Warm Ivory
Accent: Muted Amber / Soft Gold
Background: Off-white / Warm Neutral
Surface: White
Text: Charcoal / Deep Gray
Success: Accessible Green
Error: Accessible Red
Warning: Warm Amber
Establish consistent design tokens. Avoid excessive gradients, shadows, glass effects and decorative animations.
4.2 Typography and Icons
English typography: Inter or Manrope.
Bengali typography: Noto Sans Bengali or Hind Siliguri.
Integrate Google Fonts.
Use Lucide React as the primary icon library.
Use Font Awesome only when necessary.
Reserve calligraphy-style typography for decorative headings and branding accents, never for regular reading content.
4.3 Responsive Design
Define separate responsive behaviors for Desktop, Tablet and Mobile.
Requirements:
Mobile-friendly navigation.
Responsive course cards.
Collapsible learning sidebar.
Touch-friendly controls.
Responsive administrative tables.
Mobile-friendly forms and dialogs.
No horizontal overflow.
5. PAGE AND LAYOUT ARCHITECTURE
5.1 Public Landing Page
Header:
Organization logo
Platform name and tagline
Dynamic navigation menus
Course search
Language switcher
Sign In / Sign Up
Do not display a Dashboard navigation item to guests.
Hero section:
Platform introduction
Academic subject highlights
Learning benefits
Promotional visual or carousel
Primary call-to-action
Additional sections:
Featured subjects
Course categories
Featured courses
Free learning resources
Promotional banners
Platform introduction
Footer
Do not include unnecessary app-download promotions, Play Store advertisements or mobile application advertisements.
5.2 Authenticated Navigation
After login, provide:
Dashboard
All Courses
Course Search
Paid Courses (when the relevant functionality becomes available)
Upgrade (when subscription functionality becomes available)
Language Switcher
Profile Avatar and Account Menu
Profile menu:
User name
Email or mobile number
Profile
Device Management
Account Settings
Logout
All navigation items must be controlled by backend configuration and effective user permissions.
5.3 Course Catalog
Implement:
Category navigation
Subject filtering
Search
Course cards
Course title
Course image
Short description
Free/Paid classification
Access status
During the MVP, paid courses may display their authorized public previews, but payment and enrollment transaction workflows must not be implemented.
5.4 Learning Page
Desktop layout:
Left: Course navigation sidebar.
Right: Main learning content.
Sidebar:
Course title
Module list
Expandable sections
Current lesson indicator
Completed lesson indicator
Main content:
Breadcrumb navigation
Lesson title
Learning content
Embedded images
Image captions
Previous / Next navigation
Bookmark
The desktop sidebar should generally be approximately 240–280px wide. Do not enforce a fixed 200px width across every screen size.
On mobile devices, the sidebar must operate as a drawer or collapsible navigation panel.
5.5 User Dashboard
Develop a reusable dashboard layout.
Dashboard widgets must change according to the user's role and effective permissions.
Student:
Learning overview
My Courses
Progress
Recent Activities
Bookmarks
Administrative roles:
Relevant overview cards
Authorized management shortcuts
Recent activities
Assigned resources
Never display irrelevant or unauthorized widgets.
5.6 Administrative Workspace
Use a separate sidebar and main content area.
Organize the navigation into logical groups:
Overview
Site Settings
User Management
Role and Permission Management
Course Management
Content Management
Assignment Management
Security and Sessions
Audit and Activity
All navigation groups and submenus must be dynamic. Hide unauthorized sections.
CRUD interfaces must support:
Searchable tables
Filters
Pagination
Create and Edit forms
Detail views
Confirmation dialogs
Validation messages
Status indicators
Activity history
6. DYNAMIC CONTENT ARCHITECTURE
Never hardcode courses, subjects, navigation items, modules, sections or lessons into production frontend components.
Fetch them from the backend.
Create a reusable Content Renderer that renders content according to its block type.
MVP content types:
Heading
Paragraph
Rich Text
Image
Image with Caption
Ordered List
Unordered List
Quote / Note
Mathematical Content where supported
Block ordering, visibility and language must be controlled through backend data.
7. BILINGUAL LOCALIZATION
The entire application must support Bengali and English.
Localization must cover:
Navigation
Buttons
Forms
Validation messages
Notifications
Dashboards
Course titles
Course descriptions
Module and lesson titles
Learning content
Empty states
Error states
Administrative interfaces
Changing the language must update both the interface and corresponding learning content.
Bengali and English content must be independently maintained by the backend. The frontend must request and render content according to the selected locale.
If a translation is missing, handle it explicitly rather than silently displaying content in the wrong language.
8. FRONTEND TECHNICAL ARCHITECTURE
Use:
Next.js with App Router.
React.
TypeScript with strict typing.
Tailwind CSS.
Reusable component architecture.
Appropriate state management.
Server-side rendering where appropriate.
Server-side data fetching for protected and sensitive views.
Client-side interactions for suitable UI operations.
Centralized API service layer.
Typed API responses.
Reusable form validation.
Proper loading and error handling.
Maintain separate layout shells for:
Public Website
Learning Interface
Student Dashboard
Administrative Workspace
Keep business logic in the backend.
Authentication, account security and financial information must use secure server-side processing. Never expose secrets, JWT signing keys or privileged credentials to the browser.
9. UX STATES AND ACCESSIBILITY
Implement the following states for all major pages and components:
Loading state
Skeleton state
Empty state
Error state
Success feedback
Form validation
Confirmation dialogs
Permission-denied state
Responsive behavior
Accessibility requirements:
Semantic HTML
Keyboard navigation
Visible focus indicators
Proper form labels
Sufficient color contrast
Accessible modal and dropdown behavior
10. CONTENT PROTECTION
Where appropriate, implement deterrent controls such as right-click restrictions, text-selection restrictions and visible watermarks.
However, browser screenshots, screen recordings and external capture cannot be completely prevented. Never represent these controls as guaranteed security.
Actual protected-content access must be enforced through backend authorization and protected asset delivery.
11. DEVELOPMENT WORKFLOW
Before implementation:
Inspect the existing project structure.
Review the existing backend API documentation.
Understand the authentication and authorization workflows.
Verify frontend data contracts against the backend and database architecture.
Create a page hierarchy and navigation map.
Define the design system and reusable components.
Prepare a phased MVP implementation plan.
Then implement in this order:
Phase A: Foundation and Design System
Phase B: Public Website
Phase C: Authentication and User Profile
Phase D: Course Catalog
Phase E: Learning Interface
Phase F: Role-aware Dashboard
Phase G: Administrative Workspace
Phase H: Bilingual Integration
Phase I: Responsive Testing and Optimization
Perform functional verification after completing each phase.
12. FINAL QUALITY REQUIREMENTS
Do not create unnecessary features.
Do not create duplicate pages or disconnected CRUD interfaces.
Do not hardcode business data.
Do not use mock data as production content without API integration.
Navigation and learning content must be backend-driven.
Do not break existing backend contracts.
Maintain consistency between user permissions and interface visibility.
Deliver a professional experience on both desktop and mobile.
Prioritize performance, accessibility, maintainability and security.
FINAL OBJECTIVE: Build a clean, modern, responsive, bilingual and scalable frontend for Learn With Sandwip that functions as a complete initial learning platform while remaining architecturally prepared for future LMS expansion.
Begin with project inspection, architecture mapping and an implementation plan. Do not independently implement features outside the approved MVP scope.
Additional Mandatory Instructions: Requirements Gap Analysis, Cybersecurity and System Quality
1. Mandatory Requirements Gap Analysis
Thoroughly review the original project documentation before implementation and conduct a structured Requirements Gap Analysis.
Evaluate:
Missing functional and non-functional requirements.
Database architecture gaps.
Missing relationships, constraints and data integrity rules.
Authentication and authorization weaknesses.
Missing user journeys and edge cases.
Navigation and content management gaps.
Accessibility and responsive design gaps.
Performance, scalability and reliability risks.
Privacy, compliance and operational requirements.
Missing testing and acceptance criteria.
For every identified gap, document:
Gap ID.
Related module.
Identified problem.
Potential impact.
Recommended solution.
Priority: Critical / High / Medium / Low.
Implementation phase: MVP / Phase 2 / Future.
Never silently modify or remove an original requirement.
2. Cybersecurity — Security by Design
Apply Security by Design and Defense in Depth from the beginning.
Application Security
Prevent SQL Injection.
Prevent Cross-Site Scripting (XSS).
Implement CSRF protection.
Protect against Server-Side Request Forgery (SSRF).
Apply secure input validation and output encoding.
Secure file uploads and downloads.
Prevent IDOR and Broken Object Level Authorization (BOLA).
Implement secure error handling.
Configure Content Security Policy (CSP).
Apply secure HTTP headers.
Authentication Security
Support Multi-Factor Authentication (MFA), especially for privileged accounts.
Use strong password hashing.
Protect against brute-force attacks and credential stuffing.
Implement secure password reset and account recovery.
Verify email addresses and phone numbers.
Implement session rotation and expiration.
Revoke sessions after password resets, account suspension or privilege changes.
Detect suspicious login activity.
Require recent authentication for sensitive operations.
Authorization Security
Preserve centralized RBAC + ABAC.
Enforce authorization on every protected backend endpoint.
Enforce object-level and property-level access restrictions.
Deny access by default.
Prevent privilege escalation and unauthorized role delegation.
Prevent IDOR/BOLA and cross-user data exposure.
Validate resource assignments and authorization scopes.
Never rely on frontend visibility or client-side role checks for security.
API Security
Implement rate limiting and request throttling.
Enforce request-size and pagination limits.
Apply strict serializer validation.
Configure secure CORS policies.
Maintain API versioning and endpoint inventories.
Prevent mass-assignment vulnerabilities.
Filter sensitive response fields.
Authenticate and authorize every protected API request.
Apply safe timeout and validation rules to third-party API integrations.
Database and Data Security
Encrypt sensitive data in transit and at rest where appropriate.
Use parameterized queries and the ORM safely.
Apply least-privilege database accounts.
Protect database credentials and encryption keys.
Separate development, staging and production databases.
Define data classification and retention policies.
Prevent accidental exposure of personally identifiable information.
Implement secure backup and recovery procedures.
Test database restoration periodically.
File and Learning Content Security
Validate file type, size and content.
Never trust file extensions or browser-provided MIME types.
Store private files outside publicly accessible directories.
Use authorized, time-limited access to protected files.
Prevent unauthorized access to private lessons and course resources.
Consider malware scanning for uploaded files.
Block executable uploads unless explicitly required.
Sanitize rich text and HTML lesson content appropriately.
Infrastructure and Deployment Security
Enforce HTTPS throughout production.
Configure secure cookies and security headers.
Disable DEBUG in production.
Keep secrets outside source code.
Use environment-specific configurations.
Apply firewall and WAF protection where appropriate.
Keep operating systems, frameworks and dependencies updated.
Use least-privilege deployment and server accounts.
Protect SSH and administrative access.
Separate application, database and storage permissions.
Avoid unnecessarily exposing Django Admin or internal services.
Monitoring and Incident Response
Centralized security event logging.
Failed-login and suspicious-activity monitoring.
Alerts for privileged account and permission changes.
Audit logs protected against unauthorized modification.
Incident response procedures.
Security breach containment and recovery plans.
Backup monitoring and restoration testing.
Vulnerability reporting and remediation workflows.
3. Secure Development and Testing
Use OWASP Top 10:2025, OWASP API Security Top 10:2023 and OWASP ASVS 5.0.0 as security reference standards.
Include:
Static Application Security Testing (SAST).
Dynamic Application Security Testing (DAST).
Dependency and vulnerability scanning.
Secret scanning.
Automated security regression tests.
Authorization and privilege-escalation tests.
File upload and API abuse tests.
Periodic penetration testing before major production releases.
Create a Security Acceptance Checklist. Critical security findings must be resolved before production deployment.
4. Privacy and Data Governance
Add:
Personal data minimization.
Purpose-based data collection.
User consent where required.
Data access and modification history.
Data retention and deletion rules.
Secure data export.
Protection of student records and private profile information.
Appropriate privacy notices and terms of service.
5. Performance, Reliability and Recovery
Evaluate:
Database indexing and query optimization.
Server-side pagination and filtering.
Caching with safe invalidation.
Background task processing where necessary.
Rate limits and resource quotas.
Health checks and monitoring.
Error tracking and structured logging.
Automated backups.
Recovery Point Objective (RPO) and Recovery Time Objective (RTO).
Disaster recovery testing.
6. Additional Recommendations Register
Every feature, security control, database requirement or architectural improvement not explicitly present in the original documentation must be listed separately under:
ADDITIONAL RECOMMENDATIONS — NOT IN ORIGINAL DOCUMENTATION
For each addition, specify:
Recommendation ID and name.
Why it is needed.
Problem or risk it addresses.
Expected benefit.
Priority.
Recommended implementation phase.
Whether it is mandatory or optional.
Clearly distinguish:
Original Requirements.
Additional Recommendations.
Future Enhancements.
Deferred or Out-of-Scope Features.
Never silently add features or change the agreed MVP scope.
7. Implementation Principle
Do not attempt to implement every proposed feature immediately.
First conduct gap analysis, prioritize requirements, define the architecture and implement in controlled phases.
Security-critical controls must be implemented before the affected feature goes live. Avoid unnecessary enterprise infrastructure or microservices unless a measurable requirement justifies them.
The objective is to build a maintainable, secure, scalable and production-ready learning platform—not merely a visually complete website.
