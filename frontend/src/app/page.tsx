import { BookOpen, ShieldCheck, Layers } from "lucide-react";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center px-6 py-16">
      <div className="rounded-2xl border border-border-subtle bg-white p-8 shadow-sm md:p-12">
        <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-primary-200 bg-primary-50 px-3 py-1 text-xs font-semibold text-primary-800">
          <Layers className="h-3.5 w-3.5" />
          Step 1 Foundation Ready
        </div>
        <h1 className="text-3xl font-bold tracking-tight text-ink md:text-4xl">
          Learn With Sandwip
        </h1>
        <p className="mt-3 max-w-2xl text-base leading-relaxed text-ink-muted">
          Bilingual multi-domain LMS foundation initialized with an independent
          Next.js App Router frontend and an 8-app Django REST Framework modular
          monolith backend.
        </p>

        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          <div className="rounded-xl border border-border-subtle bg-ivory-50 p-5">
            <BookOpen className="h-5 w-5 text-primary-700" />
            <h2 className="mt-3 text-sm font-semibold text-ink">
              Dynamic Bilingual Catalog
            </h2>
            <p className="mt-1 text-xs leading-relaxed text-ink-muted">
              Prepared for backend-driven domains, subjects, and structured lesson blocks (bn / en).
            </p>
          </div>
          <div className="rounded-xl border border-border-subtle bg-ivory-50 p-5">
            <ShieldCheck className="h-5 w-5 text-accent-600" />
            <h2 className="mt-3 text-sm font-semibold text-ink">
              Decoupled Server Architecture
            </h2>
            <p className="mt-1 text-xs leading-relaxed text-ink-muted">
              Containerized independently from the Django REST API server for separate-server deployment.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
