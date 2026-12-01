# Learn With Sandwip

A bilingual, multi-domain learning platform built with Next.js, Django REST Framework, and PostgreSQL.

## Local container development

Frontend and backend are intentionally independent Compose projects so they can run on separate servers. PostgreSQL and SQLite services can run side by side during local backend development, but Django writes to exactly one database at a time; this is not automatic replication.

### Backend

1. Copy `backend/.env.example` to `backend/.env` and change development secrets before sharing or deploying.
2. Copy only the non-secret template as a starting point. Compose requires a `SECRET_KEY` in `backend/.env`; use a strong local value. Set a non-default `POSTGRES_PASSWORD` as well. From `backend/`, start the development API and PostgreSQL service:

   ```powershell
   docker compose up --build
   ```

   The backend defaults to SQLite at `/app/data/db.sqlite3` in a persistent Docker volume. PostgreSQL runs alongside at `localhost:5433`, with its own persistent volume.
3. To use PostgreSQL for the Django API, set `DATABASE_ENGINE=postgresql` in `backend/.env`. PostgreSQL is already running; recreate the backend:

   ```powershell
   docker compose up --build --force-recreate backend
   ```

   Django runs migrations against the selected database. Existing SQLite data is not copied to PostgreSQL; use an explicit export/import procedure and verify it before switching databases.
4. Stop services with `docker compose down`. Named volumes persist. `docker compose down -v` deletes database and media data; do not use it unless you intend to erase them.

Redis and Celery remain optional until needed: start them with `docker compose --profile async up --build`.

### Frontend

1. Copy `frontend/.env.example` to `frontend/.env`.
2. Set `NEXT_PUBLIC_API_BASE_URL` to the backend URL reachable by users' browsers. For local development, `http://localhost:8000/api/v1` is appropriate; for a separate server, use its public HTTPS URL.
3. From `frontend/`, run `docker compose up --build`. The service publishes port 3000.

### Backend API additions

Public catalog discovery is available at `GET /api/v1/learning/taxonomy/`; published CMS pages and public navigation are read at `/api/v1/platform/cms/` and `/api/v1/platform/navigation/`. Authenticated learners can submit lesson feedback at `/api/v1/academic/lessons/{lesson_public_id}/feedback/` and list only their own entries at `/api/v1/academic/me/feedback/`. Feedback requires an active enrollment, and ratings are limited to 1–5. Public CMS and catalog APIs exclude unpublished records and unsafe assets. Staff course metadata list/create/read/update/delete is available under `/api/v1/platform/staff/courses/` and requires the `course.manage` permission; results and detail access are limited to courses created by or assigned to the authenticated staff member. Lesson-level authoring, report generation, audit queries, payment processing, and code execution remain unavailable until their authorization/workflow/integration requirements are implemented. Authenticated users can read and mark their own in-app notifications at `/api/v1/platform/me/notifications/`. Commerce exposes public subscription plan/pricing discovery and owner-scoped subscription and entitlement reads; subscription cancellation schedules end-of-period cancellation but does not charge or refund. Analytics exposes an aggregate dashboard only to users with the global `analytics.read` grant and owner-scoped export-job status reads. Celery Beat schedules queued email delivery and cleanup of expired identity/export records; configure SMTP and Redis before enabling async workers.

### Production

Use `backend/docker-compose.production.yml` with real, externally managed secrets, PostgreSQL, `DEBUG=False`, and the correct `ALLOWED_HOSTS`. Deploy frontend and backend separately behind HTTPS/reverse-proxy infrastructure. The development Compose files use Django's development server and are not production deployment files.
