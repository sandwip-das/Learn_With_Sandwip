# Learn With Sandwip — বর্তমান বাস্তবায়ন বনাম রিকোয়ারমেন্ট

**পর্যালোচনার তারিখ:** ১ ডিসেম্বর ২০২৬  
**পর্যালোচনার ভিত্তি:** `LMS_Requirements.md`, `Features.md`, `Features_Recommended.md`, `UIUX.md`, `UIUX_Recommended.md`, `Database.md`, `Database_Recommended.md`; এবং বর্তমান `backend/` ও `frontend/src/` সোর্স।  
**পরিধির সীমা:** এটি সোর্স/কনফিগারেশনভিত্তিক স্থির পর্যালোচনা; প্রতিটি ফিচার চালিয়ে end-to-end গ্রহণযোগ্যতা পরীক্ষা করা হয়নি। তাই “মডেল আছে” মানেই “ব্যবহারযোগ্য ফিচার সম্পন্ন” নয়।

## নির্বাহী সারাংশ

প্রকল্পে একটি উল্লেখযোগ্য **প্রযুক্তিগত ভিত্তি** আছে: Next.js/TypeScript ফ্রন্টএন্ড, Django REST Framework-ভিত্তিক modular-monolith কাঠামো, আটটি backend app, অনেক domain model, migrations, container/configuration, DRF defaults এবং health/schema endpoint। কিন্তু ব্যবহারকারীর দৃষ্টিতে এটি এখনো মূলত **প্রাথমিক foundation/scaffolding**: ফ্রন্টএন্ডে একটি পরিচিতিমূলক home page ও API helper, আর business API route-গুলো প্রায় সবই ফাঁকা। ফলে LMS-এর প্রধান ব্যবহারকারী-যাত্রা—catalog থেকে account, enrollment, lesson, progress, এবং staff/admin workflow—এখনো end-to-end বাস্তবায়িত নয়।

| পরিমাপ | আনুমানিক অবস্থা | ব্যাখ্যা |
|---|---:|---|
| প্রযুক্তিগত/ডোমেইন foundation | 55–65% | app architecture, বহু মডেল, migrations, config ও কিছু security defaults আছে |
| ব্যবহারযোগ্য MVP ফিচার | 10–20% | UI/API workflow অনুপস্থিত; API route-গুলো ফাঁকা |
| সব নথিভুক্ত requirement-এর বাস্তবায়ন | 15–25% | ভবিষ্যৎ/Phase 2 মডেলও আছে, কিন্তু feature হিসেবে চালু নয় |

**সামগ্রিক সিদ্ধান্ত:** পরিকল্পিত স্থাপত্যের সাথে ভিত্তিগত সামঞ্জস্য ভালো; কার্যকরী MVP requirement-এর সাথে সামঞ্জস্য এখনো কম। উপরোক্ত শতাংশগুলো কোড-পর্যালোচনাভিত্তিক আনুমানিক মূল্যায়ন, স্বয়ংক্রিয় coverage metric নয়।

## ক্ষেত্রভিত্তিক মূল্যায়ন

| ক্ষেত্র | রিকোয়ারমেন্ট | বর্তমান বাস্তবায়নে দেখা গেছে | মূল্যায়ন |
|---|---|---|---|
| প্রযুক্তিগত স্থাপত্য | Next.js + Django REST, API-ভিত্তিক বিভাজন | frontend/backend আলাদা; backend-এ identity, learning, academic, commerce, finance, platform, analytics, governance app | **ভালো ভিত্তি**, তবে বাস্তব API integration নেই |
| ব্যবহারকারী ও পরিচয় | register/login/logout, profile, recovery, session/security | custom User ও identity/security model, JWT config, password validators, admin bootstrap | **আংশিক foundation**; auth endpoint, serializer/view/service ও frontend flow নেই |
| RBAC/ABAC | role/permission, scoped access, server-side enforcement | RBAC/ABAC/organization মডেল ও migrations আছে; DRF default permission authenticated | **schema আছে, কার্যকর authorization যাচাই করা যায়নি**; domain route/permission classes ফাঁকা |
| Catalog ও course | bilingual domain/subject/category/course discovery, search/filter | learning taxonomy/course মডেল আছে; frontend-এ catalog page নেই | **মডেল-স্তরে আংশিক**, user journey অনুপস্থিত |
| Curriculum/lesson | course → module/section → lesson, translated blocks, navigation | curriculum/content মডেল আছে | **মডেল-স্তরে আংশিক**; retrieval API, renderer, lesson UI নেই |
| Enrollment/progress | enrollment, learner dashboard, persisted progress, bookmark | academic engagement/progress মডেল আছে | **মডেল-স্তরে আংশিক**; API ও UI নেই |
| Assessment | quizzes/questions/attempts (পর্যায়ভেদে) | assessment domain models আছে | **ডেটা কাঠামো আছে, কার্যকর ফিচার নেই**; MVP-তে থাকলে scope পুনর্নিশ্চিত করতে হবে |
| Billing/commerce | entitlement; payment/subscription পরবর্তী পর্যায় | commerce billing/entitlement models আছে | **মডেল আছে; checkout/workflow নেই**; payment UI/API সক্রিয় নয় |
| CMS/navigation/media | dynamic navigation, page/config, secure assets | platform models/routes; media/navigation/CMS entities | **schema foundation**, API/management UI নেই |
| Admin/staff workflows | role-ভিত্তিক dashboards ও scoped user/course/content operations | Django admin URL আছে, superuser-only gate; frontend workspace নেই | **খুব সীমিত**; custom admin/instructor/TA/moderator workflow অনুপস্থিত |
| Analytics/reporting | reports/exports ও role-specific summaries | analytics/reporting models | **মডেল-স্তরে**, route/UI নেই |
| Bilingual UX | বাংলা/ইংরেজি UI ও অনুবাদিত content | frontend-এ locale routing/switching দেখা যায় না; layout/home page এক ভাষার | **প্রায় অনুপস্থিত** |
| Accessibility/responsive design | mobile, keyboard, focus, contrast, WCAG-সদৃশ মান | কেবল ছোট home page; পূর্ণ screen/state নেই বলে নির্ভরযোগ্য মূল্যায়ন অসম্ভব | **প্রমাণ অপর্যাপ্ত; acceptance test দরকার** |
| Security/privacy | deny-by-default, IDOR protection, safe content/files, audit, secrets | password validators, throttling, JWT blacklist app, CSRF/security middleware, audit models | **প্রাথমিক নিয়ন্ত্রণ আছে**; API-level access, file protection, CORS/CSRF/JWT deployment policy ও privacy retention যাচাই বাকি |
| Tests/quality gates | model, workflow, authorization, frontend tests | backend-এ একটি security user-model test দৃশ্যমান; frontend source-এ test suite দৃশ্যমান নয় | **অপর্যাপ্ত**; critical workflow/authorization regression coverage নেই |
| Deployment/operations | production DB, health, backup/restore, monitoring, safe secrets | Docker-সম্পর্কিত ফাইল, health endpoint, SQLite default/PostgreSQL option | **আংশিক**; production readiness/restore ও secret configuration যাচাই বাকি |

## প্রধান প্রমাণ ও তাৎপর্য

1. `frontend/src/app/page.tsx`-এ একটি foundation পরিচিতি-স্ক্রিন; এটি নিজেই “Step 1 Foundation Ready” বলে। catalog, auth, dashboard বা lesson experience এতে নেই।
2. `frontend/src`-এ মাত্র পাঁচটি source file দেখা গেছে: home page, layout, global CSS, API client ও common type। API client সাধারণ `fetch` wrapper; বাস্তব feature-level API calls বা auth/session strategy দেখা যায়নি।
3. backend-এ আটটি domain app এবং উল্লেখযোগ্য model/migration কাঠামো রয়েছে—এটি স্থাপত্যগত অগ্রগতি, কিন্তু route inspection-এ সাতটি domain URL module-এ খালি `urlpatterns`; identity route-এ কেবল future endpoints-এর placeholder comment।
4. `config/urls.py`-এ health, OpenAPI schema/docs এবং app-level prefixes wired; health/schema থাকা functional LMS API সম্পন্ন হওয়ার প্রমাণ নয়।
5. DRF-এ authenticated default, pagination/filter backends এবং throttling কনফিগার করা আছে। তবে route-এ view না থাকায় বাস্তব endpoint-এর authorization, object scope ও data exposure পরীক্ষা করা সম্ভব হয়নি।
6. requirements-এ PostgreSQL বলা হলেও base settings-এ SQLite default; PostgreSQL চালু করতে environment configuration লাগে। ডেভেলপমেন্টে এটি গ্রহণযোগ্য হতে পারে, production deployment config যাচাই জরুরি।

## Requirement সামঞ্জস্য ও ঝুঁকি

- **ডকুমেন্ট বনাম code:** requirements/recommendation নথি বিস্তৃত target architecture বর্ণনা করে; বর্তমান কোডের বড় অংশ model/schema স্তরে। নথিতে উল্লেখিত সব টেবিল/মডেল বাস্তবায়িত ধরে নেওয়া যাবে না, আবার মডেল থাকা মানেই সংশ্লিষ্ট requirement পূরণ নয়।
- **MVP বনাম phase-later:** assessment, commerce/finance ও analytics মডেল foundation পর্যায়েই উপস্থিত। এগুলোকে কার্যকর UI/API হিসেবে প্রকাশ করা হয়নি—এটি ভালো scope containment হতে পারে; তবে canonical MVP scope ও acceptance criteria স্থির করতে হবে।
- **Authorization critical path:** মডেল থাকলেও role grant precedence, scope enforcement, deny-by-default এবং cross-user/object access API-তে প্রমাণিত নয়। ব্যবহারকারীর data বা private course content প্রকাশের আগে এটি release blocker হিসেবে পরীক্ষা করা উচিত।
- **বাংলা ও API contract:** locale routing/fallback, error schema, endpoint/serializer contract, enrollment source ও entitlement আচরণ frontend–backend মিলিয়ে নির্দিষ্ট করা প্রয়োজন।
- **Testing:** বর্তমানে যে সীমিত test evidence দৃশ্যমান, তা core LMS journeys, permissions, API contract বা frontend rendering acceptance সমর্থন করে না।

## অগ্রাধিকারভিত্তিক পরবর্তী কাজ

### P0 — কার্যকরী vertical slice ও নিরাপত্তা
1. MVP scope ও role/user journeys চূড়ান্ত করুন; Features/UIUX/Database recommendation-কে approved scope-এর সাথে মিলিয়ে রাখুন।
2. backend-এ auth/profile API সম্পন্ন করে OpenAPI contract নির্ধারণ করুন; frontend sign-in, session expiry/logout ও profile যুক্ত করুন।
3. একটি সম্পূর্ণ public catalog → course detail → অনুমোদিত enrollment/access → lesson fetch → persisted progress vertical slice তৈরি করুন।
4. প্রতিটি protected endpoint-এ scoped permission ও object-level tests যোগ করুন; অন্য শিক্ষার্থীর profile/enrollment/progress/lesson সরাসরি ID দিয়ে পড়া/লেখা বন্ধ আছে তা যাচাই করুন।
5. বাংলা/ইংরেজি locale, translated content ও missing-translation আচরণ চুক্তিবদ্ধ করে পরীক্ষায় ধরুন।

### P1 — MVP পূর্ণতা ও স্থায়িত্ব
6. learner dashboard এবং অনুমোদিত instructor/admin-এর ন্যূনতম user/course/content workflow যোগ করুন।
7. content blocks allow-list, rich-text sanitization, protected media delivery ও upload validation বাস্তবায়ন করুন।
8. responsive, keyboard, focus, form errors, loading/empty/error states-সহ accessibility/UI acceptance test যোগ করুন।
9. PostgreSQL, deployment secrets, CORS/CSRF/JWT cookie/header strategy, logging, backup/restore-এর production profile যাচাই করুন।

### P2 — অনুমোদিত পরবর্তী পর্যায়
10. কেবল MVP গ্রহণযোগ্যতার পর assessment, notifications, payment/subscription, reports/export ও অন্যান্য deferred workflow আলাদা করে চালু করুন। মডেল বিদ্যমান বলে ফিচারকে স্বয়ংক্রিয়ভাবে MVP-তে নেওয়া উচিত নয়।

## উপসংহার

বর্তমান কাজ **আর্কিটেকচার ও ডেটা-মডেলের প্রস্তুতিতে উল্লেখযোগ্য, কিন্তু ব্যবহারযোগ্য LMS পণ্য হিসেবে প্রাথমিক পর্যায়ে**। সবচেয়ে জরুরি ঘাটতি আরও schema যোগ করা নয়; বিদ্যমান মডেলগুলোর ওপর নিরাপদ, পরীক্ষিত API ও বাস্তব user journey তৈরি করা। MVP অগ্রগতি পরিমাপের উপযুক্ত মানদণ্ড হবে: অনুমোদিত ব্যবহারকারী একটি সম্পূর্ণ course-learning journey শেষ করতে পারেন, অননুমোদিত ব্যবহারকারীর access প্রত্যাখ্যাত হয়, এবং বাংলা/ইংরেজি UI/content নির্ভরযোগ্যভাবে কাজ করে।
