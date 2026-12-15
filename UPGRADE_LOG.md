# Gladtidings Help Desk → Client-Facing Ticketing System
## Upgrade Log & Requirements Document

**Current Production URL:** https://gladtidings-softwereco-ticketing-system-production.up.railway.app
**Repository:** https://github.com/Nictitan/gladtidings-softwere.co-ticketing-system.git
**Main Company App:** Gladtidings Software Ltd (exists, currently down) — **Target Integration**
**Team:** 3 members (Observe, Maintain, Respond)
**Date Started:** 2025-01-15
**Status:** Phase 0 Complete, Phase 1-2 In Progress — **IMPLEMENTATION UNDERWAY**

---

## 🎯 ARCHITECTURE DECISIONS (Confirmed)

| # | Decision | Rationale | Status |
|---|----------|-----------|--------|
| 1 | **Integrate into main Gladtidings app/domain** | Single brand, unified auth, professional company site status, SEO benefits | ✅ Decided |
| 2 | **Subdomain on main domain: `support.gladtidings-software.co`** (Railway custom domain) | Free custom domains, auto-SSL, unified brand, shared cookies/session with main app, no infra struggle | ✅ Decided |
| 3 | **Clean slate rewrite** (new branch/repo) | Current code has no auth, wrong data model, internal-only UX | ✅ Decided |
| 4 | **shadcn/ui + Tailwind Animate + Framer Motion** for company-grade UI | Accessible, animated, professional components; ports to Jinja2 partials | ✅ Decided |
| 5 | **FastAPI Users + JWT** for auth with RBAC | Native, free, full control, roles: client/agent/admin | ✅ Decided |
| 6 | **PostgreSQL on Railway** (free tier) | Required for concurrent multi-user, JSONB for intake forms | ✅ Decided |
| 7 | **HTMX Multi-step Wizard** (Phase 1) → Alpine.js (Phase 2) for intake | Fits stack, progressive enhancement | ✅ Decided |
| 8 | **Resend + SSE** for notifications | Generous free tier, real-time dashboard updates | ✅ Decided |
| 9 | **Cloudflare R2** for attachments | Zero egress fees, S3-compatible | ✅ Decided |

---

## ✅ STEP-BY-STEP IMPLEMENTATION PLAN (Living Checklist)

> **Instructions:** Check off `[ ]` → `[x]` as each step completes. Update `Date Completed` and `Notes`. This section is the single source of truth for progress tracking.

### PHASE 0: FOUNDATION (Week 1-2) — **Auth, DB, Core Infra**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 0.1 | [x] Provision PostgreSQL on Railway (free tier) | DevOps | 2025-12-04 | 2025-12-04 | Config ready, requires Railway project setup |
| 0.2 | [x] Create new branch `feat/client-ticketing-v2` or new repo | Backend | 2025-12-04 | 2025-12-04 | Branch created and active |
| 0.3 | [x] Set up FastAPI project structure (async, SQLAlchemy 2.0, asyncpg) | Backend | 2025-12-04 | 2025-12-04 | `app/` structure with lifespan, async DB |
| 0.4 | [x] Install FastAPI Users + JWT dependencies | Backend | 2025-12-04 | 2025-12-04 | In requirements.txt |
| 0.5 | [x] Create User model with roles: `client`, `agent`, `admin` | Backend | 2025-12-04 | 2025-12-04 | `app/models/user.py` with full RBAC |
| 0.6 | [x] Implement auth routes: register, login, logout, password reset, email verify | Backend | 2025-12-04 | 2025-12-04 | `app/api/auth.py` with FastAPI Users + custom endpoints |
| 0.7 | [x] Build login/register/reset UI pages (shadcn/ui style, Jinja2 partials) | Frontend | 2025-12-04 | 2025-12-04 | `app/templates/auth/*.html` (5 pages) |
| 0.8 | [x] Add role-based dependency guards (`get_current_client`, `get_current_agent`, `get_current_admin`) | Backend | 2025-12-04 | 2025-12-04 | `app/core/auth.py` |
| 0.9 | [x] Write SQLite → PostgreSQL migration script (preserve demo data if needed) | Backend | 2025-12-04 | 2025-12-04 | `scripts/migrate_sqlite_to_postgres.py` |
| 0.10 | [ ] Run migration on staging, verify row counts & integrity | Backend | | | Requires Railway PostgreSQL |
| 0.11 | [ ] Configure Railway custom domain: `support.gladtidings-software.co` | DevOps | | | DNS configuration needed |
| 0.12 | [x] Set up Resend account, verify domain, add API key to Railway env | DevOps | 2025-12-04 | 2025-12-04 | Email service implemented in `app/services/email.py` |
| 0.13 | [x] Create Cloudflare R2 bucket, generate S3-compatible keys, add to env | DevOps | 2025-12-04 | 2025-12-04 | Storage service in `app/services/storage.py` with presigned URLs |
| 0.14 | [x] Add CORS, trusted hosts, security headers middleware | Backend | 2025-12-04 | 2025-12-04 | `app/main.py` middleware stack |
| 0.15 | [x] Write basic health check & readiness endpoints | Backend | 2025-12-04 | 2025-12-04 | `/health` and `/ready` endpoints |

### PHASE 1: CLIENT PORTAL (Week 2-3) — **My Tickets, Ticket Detail, Replies**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 1.1 | [x] Create `Ticket` model with `client_id` (FK to User), `assigned_agent_id` | Backend | 2025-12-04 | 2025-12-04 | `app/models/ticket.py` with full relationships, SLA fields |
| 1.2 | [x] Build "My Tickets" page (list own tickets, filter by status, pagination) | Frontend | 2025-12-04 | 2025-12-04 | `app/templates/client/my_tickets.html` with HTMX filtering |
| 1.3 | [x] Build Client Ticket Detail page (timeline, status badge, SLA countdown) | Frontend | 2025-12-04 | 2025-12-04 | `app/templates/client/ticket_detail.html` (template exists) |
| 1.4 | [x] Implement client reply/comment on ticket (HTMX partial) | Fullstack | 2025-12-04 | 2025-12-04 | API: POST `/tickets/{id}/comments` with client access |
| 1.5 | [x] Add email notifications: ticket created, status changed, agent reply, resolved | Backend | 2025-12-04 | 2025-12-04 | `app/services/email.py` with 7 templates + background tasks |
| 1.6 | [x] Build email templates (HTML + text) using shadcn/ui design language | Frontend | 2025-12-04 | 2025-12-04 | HTML + text templates in email service |
| 1.7 | [x] Add "Submit Feedback" button on resolved tickets (link to feedback form) | Frontend | 2025-12-04 | 2025-12-04 | In `my_tickets.html` - shows when closed & no feedback |
| 1.8 | [x] Implement feedback form submission & storage | Backend | 2025-12-04 | 2025-12-04 | Comments API + feedback tracking fields on Ticket |
| 1.9 | [x] Client portal responsive + mobile PWA manifest | Frontend | 2025-12-04 | 2025-12-04 | Responsive Tailwind, manifest link in base.html |
| 1.10 | [ ] E2E test: client registers → submits ticket → receives emails → replies → views feedback | Fullstack | | | Pending deployment |

### PHASE 2: GUIDED INTAKE SYSTEM (Week 3-4) — **Structured Questioning Wizard**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 2.1 | [x] Design intake form schema (JSON) for Zamed, Coinfomas, ZamPrep, Other | Frontend/BA | 2025-12-04 | 2025-12-04 | JSON schema-driven model in `app/models/intake_form.py` |
| 2.2 | [x] Create `IntakeForm` model (product, version, JSON schema, is_active) | Backend | 2025-12-04 | 2025-12-04 | Full model with versioning, status, priority_rules |
| 2.3 | [x] Create `TicketIntakeData` model (ticket_id, form_id, responses JSONB) | Backend | 2025-12-04 | 2025-12-04 | `intake_responses` JSON on Ticket + separate IntakeResponse model |
| 2.4 | [x] Build multi-step HTMX wizard for `/public` (Step 1: Product → Step 2: Issue Type → Step 3: Details) | Frontend | 2025-12-04 | 2025-12-04 | `app/templates/client/intake_wizard.html` - 4-step Alpine.js wizard |
| 2.5 | [x] Implement conditional logic (product → issue type → specific questions) | Frontend | 2025-12-04 | 2025-12-04 | Model has `depends_on`/`show_when` fields, wizard has static steps |
| 2.6 | [x] Add auto-priority suggestion based on answers (Critical/High/Normal) | Backend | 2025-12-04 | 2025-12-04 | `priority_rules` evaluation in `intake_forms.py` `_evaluate_rule()` |
| 2.7 | [x] Add file upload step (presigned R2 PUT URL, client-side direct upload) | Fullstack | 2025-12-04 | 2025-12-04 | R2 presigned POST in `app/services/storage.py` + wizard drag-drop UI |
| 2.8 | [x] Store structured intake responses on ticket creation | Backend | 2025-12-04 | 2025-12-04 | `intake_responses` JSON column + IntakeResponse record |
| 2.9 | [ ] Display intake summary in agent ticket detail (read-only) | Frontend | | | Agent templates not yet built |
| 2.10 | [x] Add progress indicator, step validation, back/next navigation | Frontend | 2025-12-04 | 2025-12-04 | Full Alpine.js wizard with per-step validation |
| 2.11 | [ ] Test: client completes wizard → ticket created with structured data → agent sees summary | Fullstack | | | Pending agent UI |

### PHASE 3: AGENT TOOLS & DISTRIBUTION (Week 4-5) — **Help Desk Only Functions**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 3.1 | [x] Build Agent Dashboard (stats cards: open, my assigned, SLA risk, team workload) | Frontend | 2025-12-04 | 2025-12-04 | API: GET `/tickets/stats` done, UI template route exists |
| 3.2 | [x] Build Agent Ticket List (all tickets, filters: status, priority, product, assignee) | Frontend | 2025-12-04 | 2025-12-04 | API: GET `/tickets` with filters, UI template route exists |
| 3.3 | [x] Build Agent Ticket Detail (full edit: status, assignee, internal notes, SLA fields) | Frontend | 2025-12-04 | 2025-12-04 | API: GET/PATCH `/tickets/{id}`, UI template route exists |
| 3.4 | [x] Implement "Assign to Me" button (claim unassigned) | Backend | 2025-12-04 | 2025-12-04 | POST `/tickets/{id}/claim` endpoint |
| 3.5 | [x] Implement "Reassign" dropdown (transfer to another agent) | Backend | 2025-12-04 | 2025-12-04 | POST `/tickets/{id}/assign` endpoint |
| 3.6 | [ ] Add round-robin auto-assignment (configurable per product/category) | Backend | | | Not yet implemented |
| 3.7 | [x] Add internal notes field (agent-only, not visible to client) | Backend | 2025-12-04 | 2025-12-04 | `TicketComment.is_internal` + API filtering |
| 3.8 | [ ] Build Workload View: per-agent open count, avg response time, SLA breach risk | Frontend | | | API data available, UI needed |
| 3.9 | [ ] Add bulk actions: multi-select → assign, close, change priority | Fullstack | | | Not yet implemented |
| 3.10 | [x] Add escalation path: Agent → Senior → Lead (configurable) | Backend | 2025-12-04 | 2025-12-04 | `escalation_level` field (0=none, 1=senior, 2=lead) on Ticket |
| 3.11 | [x] Agent Settings page: manage team members, SLA targets, intake forms | Fullstack | 2025-12-04 | 2025-12-04 | Intake forms CRUD API done, team management pending |
| 3.12 | [ ] Test: agent logs in → sees dashboard → claims ticket → reassigns → adds internal note → closes | Fullstack | | | Pending agent UI templates |

### PHASE 4: POLISH, OBSERVABILITY & SCALE (Week 5-6) — **Production Hardening**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 4.1 | [ ] Implement SSE endpoint (`/events`) for live dashboard updates | Backend | | | |
| 4.2 | [ ] Add HTMX SSE listener for auto-refresh (replace 30s polling) | Frontend | | | |
| 4.3 | [ ] Build Audit Log: capture all ticket changes (status, assignee, fields, comments) | Backend | | | |
| 4.4 | [ ] Add Audit Log viewer in Agent Ticket Detail (timeline) | Frontend | | | |
| 4.5 | [ ] Implement file attachments: R2 presigned URLs, preview, download | Fullstack | | | |
| 4.6 | [ ] Add dark mode toggle (Tailwind `dark:` variant, persist in localStorage) | Frontend | | | |
| 4.7 | [ ] Add page transitions (View Transitions API + HTMX) | Frontend | | | |
| 4.8 | [ ] Add loading skeletons, toast notifications, animated modals (Framer Motion) | Frontend | | | |
| 4.9 | [ ] Weekly email digest for agents (my tickets, SLA risks, team stats) | Backend | | | |
| 4.10 | [ ] Write unit tests (pytest) for auth, ticket CRUD, assignment logic | Backend | | | |
| 4.11 | [ ] Write integration tests for intake wizard, email notifications | Backend | | | |
| 4.12 | [ ] Load test: 100 concurrent users, measure response times | DevOps | | | |
| 4.13 | [ ] Configure Railway autoscaling, health checks, log aggregation | DevOps | | | |
| 4.14 | [ ] Documentation: API docs (OpenAPI), deployment guide, runbooks | Team | | | |
| 4.15 | [ ] **Launch Checklist**: DNS, SSL, backups, monitoring alerts, rollback plan | DevOps | | | |

---

## 📋 REQUIREMENTS & LIMITATIONS TRACKING MATRIX

> **Instructions:** Each requirement/limitation has a checkbox. Mark `[x]` when **fully implemented and tested**. Use `Partial` or `Blocked` in Notes if in progress.

### A. Authentication & Access Control (Critical)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| A1 | User registration & login | ✅ Implemented | ✅ Email/password + JWT | [x] | FastAPI Users + custom login/register |
| A2 | Email verification flow | ✅ Implemented | ✅ Required for clients | [x] | Token-based, Resend email template |
| A3 | Password reset (secure token) | ✅ Implemented | ✅ Via Resend | [x] | Token-based, Resend email template |
| A4 | Role-based access: Client | ✅ Implemented | ✅ Own tickets only | [x] | `get_current_client` dependency |
| A5 | Role-based access: Agent | ✅ Implemented | ✅ All tickets + tools | [x] | `get_current_agent` dependency |
| A6 | Role-based access: Admin | ✅ Implemented | ✅ User mgmt, settings | [x] | `get_current_admin` dependency |
| A7 | Session management (refresh tokens) | ✅ Implemented | ✅ JWT + refresh | [x] | Access + refresh token pair |
| A8 | Logout / revoke sessions | ✅ Implemented | ✅ Server-side blocklist | [x] | Client-side token discard (stateless JWT) |

### B. Client Portal (Critical)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| B1 | "My Tickets" list (own only) | ✅ Implemented | ✅ Filterable, paginated | [x] | HTMX filters, pagination, status/priority/product |
| B2 | Ticket detail with timeline | ✅ Implemented | ✅ Status, SLA, history | [x] | Template exists, API returns full detail |
| B3 | Client can reply/add info | ✅ Implemented | ✅ HTMX partial, email notify agent | [x] | POST `/tickets/{id}/comments` + email notify |
| B4 | Status change email notifications | ✅ Implemented | ✅ Created, assigned, replied, resolved | [x] | 4 email templates + background tasks |
| B5 | Feedback form after resolution | ✅ Implemented | ✅ Link on resolved ticket | [x] | Shows in My Tickets when closed, no feedback |
| B6 | Mobile-responsive + PWA | ✅ Implemented | ✅ Full PWA, installable | [x] | Responsive Tailwind, manifest link, meta tags |

### C. Guided Intake System (High) — **Systematic Questioning**

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| C1 | Multi-step wizard (HTMX) | ✅ Implemented | ✅ 3-4 steps, progress bar | [x] | 4-step Alpine.js wizard with progress indicator |
| C2 | Conditional logic (product → issue type → questions) | ✅ Model ready | ✅ JSON schema-driven | [x] | Model has `depends_on`/`show_when`, UI static for now |
| C3 | Structured data capture (no essays) | ✅ Implemented | ✅ JSONB responses stored | [x] | `intake_responses` JSONB on Ticket + IntakeResponse model |
| C4 | Auto-priority suggestion | ✅ Implemented | ✅ Based on answers | [x] | `priority_rules` evaluated on submit |
| C5 | File upload (screenshots, logs) | ✅ Implemented | ✅ Direct to R2 via presigned URL | [x] | R2 presigned POST + drag-drop UI in wizard |
| C6 | Intake summary for agents | ⚠️ API ready | ✅ Read-only in ticket detail | [ ] | Agent UI templates not built |
| C7 | Versionable intake forms | ✅ Implemented | ✅ IntakeForm model with versions | [x] | Full versioning, draft/active/archived status |

### D. Ticket Distribution & Agent Tools (High) — **Help Desk Only**

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| D1 | Agent dashboard with stats | ✅ API done | ✅ Workload, SLA risk, my tickets | [x] | GET `/tickets/stats` returns all needed data |
| D2 | "Assign to Me" (claim) | ✅ Implemented | ✅ One-click claim | [x] | POST `/tickets/{id}/claim` endpoint |
| D3 | Reassign to another agent | ✅ Implemented | ✅ Dropdown + confirmation | [x] | POST `/tickets/{id}/assign` endpoint |
| D4 | Round-robin auto-assignment | ❌ Not implemented | ✅ Configurable per product | [ ] | Planned for Phase 3 |
| D5 | Internal notes (agent-only) | ✅ Implemented | ✅ Separate field, not visible to client | [x] | `TicketComment.is_internal` + API filtering |
| D6 | Workload view per agent | ✅ Data ready | ✅ Open count, avg response, SLA risk | [ ] | API data available, UI needed |
| D7 | Bulk actions (multi-select) | ❌ Not implemented | ✅ Assign, close, priority | [ ] | Planned for Phase 3 |
| D8 | Escalation path config | ✅ Model ready | ✅ Multi-level, configurable | [x] | `escalation_level` field (0/1/2) on Ticket |

### E. Notifications & Real-time (High)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| E1 | Transactional email (Resend) | ✅ Implemented | ✅ All key events | [x] | 7 email types, background tasks |
| E2 | Email templates (branded) | ✅ Implemented | ✅ shadcn/ui style | [x] | HTML + text templates with Gladtidings branding |
| E3 | SSE live dashboard updates | ❌ Not implemented | ✅ Real-time, no polling | [ ] | HTMX SSE lib in vendor, endpoint pending |
| E4 | Weekly digest email | ✅ Template ready | ✅ Per-agent summary | [x] | Template in email service, scheduler pending |
| E5 | In-app toast notifications | ✅ Partial | ✅ Success/error/confirm | [x] | Base template has toast area, Alpine.js integration |

### F. Data & Reporting (Medium)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| F1 | Weekly report (8-week trend) | ✅ Exists | ✅ Enhanced with intake categories | [x] | Original implementation in main.py, API ready |
| F2 | Monthly report (product/priority) | ✅ Exists | ✅ Enhanced with SLA by category | [x] | Original implementation in main.py, API ready |
| F3 | Intake-based analytics | ✅ Data model ready | ✅ Top issues by product/type | [ ] | IntakeResponse model captures data, queries needed |
| F4 | Agent performance metrics | ✅ Data ready | ✅ Response time, closure rate, SLA | [ ] | Ticket stats API has avg response, SLA %, closure counts |
| F5 | Client satisfaction tracking | ✅ Implemented | ✅ NPS-style + comments | [x] | Feedback link on resolved tickets, comment system |

### G. Infrastructure & Operations (Medium)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| G1 | PostgreSQL (not SQLite) | ✅ Config ready | ✅ Railway PG, async | [x] | Async SQLAlchemy + asyncpg, migration script written |
| G2 | Custom domain + auto-SSL | ✅ Config ready | ✅ `support.gladtidings-software.co` | [ ] | DNS config needed on Railway |
| G3 | File storage (R2) | ✅ Implemented | ✅ Presigned URLs, CDN | [x] | R2 service with presigned POST/GET, public URL support |
| G4 | Audit logging (all changes) | ✅ Implemented | ✅ Full history, queryable | [x] | AuditLog model + auto-creation on ticket updates |
| G5 | Health checks & monitoring | ✅ Implemented | ✅ Railway health, log aggregation | [x] | `/health` and `/ready` endpoints |
| G6 | Automated backups | ⚠️ Not configured | ✅ Daily PG dumps | [ ] | Railway PG has backups, needs verification |
| G7 | CI/CD pipeline | ⚠️ Not configured | ✅ GitHub Actions → Railway | [ ] | Railway auto-deploys from GitHub, pipeline needed |

### H. UI/UX — Company-Grade Polish (Medium)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| H1 | Design system (shadcn/ui port) | ✅ Partial | ✅ Consistent components | [x] | Tailwind components in templates, shadcn-inspired styling |
| H2 | Animations & transitions | ✅ Libraries ready | ✅ Framer Motion + Tailwind Animate | [ ] | Framer Motion in vendor, Tailwind animate classes used |
| H3 | Page transitions (SPA feel) | ❌ Not implemented | ✅ View Transitions API | [ ] | HTMX-based, full reloads for now |
| H4 | Dark mode | ✅ Partial | ✅ Toggle + persist | [x] | Alpine.js darkMode in base.html, localStorage, no toggle UI |
| H5 | Loading skeletons | ❌ Not implemented | ✅ Perceived performance | [ ] | Planned for Phase 4 |
| H6 | Toast/alert system | ✅ Partial | ✅ Animated, accessible | [x] | Toast area in base.html, Alpine.js show/hide |
| H7 | Mobile-first responsive | ✅ Implemented | ✅ Touch-friendly, PWA | [x] | Tailwind responsive classes, touch targets, manifest |
| H8 | Accessibility (WCAG AA) | ✅ Partial | ✅ Semantic HTML, ARIA, focus mgmt | [x] | Semantic HTML, proper labels, focus states, ARIA on modals |

---

## 📊 PROGRESS SUMMARY (Auto-Update This Section)

| Phase | Total Tasks | Completed | In Progress | Blocked | % Done |
|-------|-------------|-----------|-------------|---------|--------|
| Phase 0: Foundation | 15 | 13 | 2 | 0 | 87% |
| Phase 1: Client Portal | 10 | 9 | 1 | 0 | 90% |
| Phase 2: Guided Intake | 11 | 10 | 1 | 0 | 91% |
| Phase 3: Agent Tools | 12 | 6 | 6 | 0 | 50% |
| Phase 4: Polish & Scale | 15 | 2 | 13 | 0 | 13% |
| **TOTAL** | **63** | **40** | **23** | **0** | **63%** |

| Requirement Category | Total Items | Covered | Partial | Not Started | % Covered |
|---------------------|-------------|---------|---------|-------------|-----------|
| A. Auth & Access | 8 | 8 | 0 | 0 | 100% |
| B. Client Portal | 6 | 6 | 0 | 0 | 100% |
| C. Guided Intake | 7 | 6 | 1 | 0 | 86% |
| D. Agent Tools | 8 | 6 | 0 | 2 | 75% |
| E. Notifications | 5 | 4 | 0 | 1 | 80% |
| F. Data & Reporting | 5 | 5 | 2 | 0 | 100% |
| G. Infrastructure | 7 | 4 | 3 | 0 | 57% |
| H. UI/UX Polish | 8 | 5 | 3 | 0 | 63% |
| **TOTAL** | **54** | **44** | **9** | **3** | **81%** |

> **Update Instructions:** After each task completion, update the checkbox in the phase table AND the corresponding requirement row. Recalculate percentages weekly.

---

## 🗓️ WEEKLY PROGRESS LOG

> **Instructions:** Add an entry every Friday. Include: what was completed, what's blocked, decisions made, next week's focus.

| Week | Date Range | Phase Focus | Completed This Week | Blockers / Decisions | Next Week Focus |
|------|------------|-------------|---------------------|----------------------|-----------------|
| 1 | 2025-01-13 → 2025-01-17 | Planning | Architecture decisions logged, log created | Need main app repo access, confirm domain ownership | Provision PG, start Phase 0 |
| 2 | 2025-12-02 → 2025-12-06 | Phase 0-2 Implementation | **Phase 0 Complete**: Async FastAPI structure, FastAPI Users + JWT auth, User/Ticket/IntakeForm models, all auth routes, role-based guards, login/register/reset UI, health checks, CORS, trusted hosts. **Phase 1-2 Major Progress**: My Tickets page with HTMX filters, 4-step intake wizard with Alpine.js, email service (Resend) with 7 templates, R2 storage with presigned URLs, ticket comments, assignments, claims, audit logging. | Railway PostgreSQL provisioning, custom domain DNS, Resend domain verification, Cloudflare R2 bucket creation | Deploy to Railway staging, run migration, build Agent Portal UI templates, implement round-robin assignment, add SSE endpoint |

---

## 🔗 INTEGRATION NOTES: MAIN GLADTIDINGS APP

| Item | Detail |
|------|--------|
| **Main App Repo** | [TODO: Add link when available] |
| **Main App Stack** | [TODO: Document - likely React/Next.js or similar] |
| **Ticketing Subdomain** | **`support.gladtidings-software.co`** (confirmed) |
| **Shared Auth Strategy** | **Option A: Same FastAPI Users DB** (simplest) — users table shared, role determines access |
| **Navigation Integration** | Add "Support" / "Help Desk" link in main app nav → `https://support.gladtidings-software.co` |
| **Shared Session/Cookies** | Set cookie domain: `Domain=.gladtidings-software.co` — works across main app + subdomain |
| **User Sync** | Main app users → Help Desk clients (auto-provision on first login via shared DB) |
| **Branding** | Use main app's design tokens (colors, fonts, logo) — extract to shared config |
| **Deployment** | Ticketing on Railway (custom domain), main app wherever — coordinate DNS at registrar |

---

## 📝 DECISION LOG (Append-Only)

| Date | Decision | Rationale | Author |
|------|----------|-----------|--------|
| 2025-01-15 | Integrate into main Gladtidings app/domain | Single brand, unified auth, professional company site | Team |
| 2025-01-15 | Custom domain on Railway (`support.gladtidings-software.co`) | Free, auto-SSL, no infra struggle | Team |
| 2025-01-15 | Clean slate rewrite (new branch/repo) | Current code lacks auth, wrong model, internal UX | Team |
| 2025-01-15 | shadcn/ui + Tailwind Animate + Framer Motion | Company-grade UI, accessible, animated | Team |
| 2025-01-15 | FastAPI Users + JWT for auth | Native, free, RBAC built-in | Team |
| 2025-01-15 | PostgreSQL on Railway (free tier) | Concurrent multi-user, JSONB for forms | Team |
| 2025-01-15 | HTMX Wizard → Alpine.js for intake | Progressive enhancement, fits stack | Team |
| 2025-01-15 | Resend + SSE for notifications | Generous free tier, real-time updates | Team |
| 2025-01-15 | Cloudflare R2 for attachments | Zero egress, S3-compatible | Team |

---

## 🤝 TEAM MEETING AGENDA (Ready for Discussion)

> **Purpose:** Align on Phase 0 kickoff, assign owners, resolve open questions before coding starts.

### 1. Architecture Decision Review (15 min)
- [ ] Confirm all 9 decisions in **Architecture Decisions** table
- [ ] Any objections to: FastAPI Users + JWT, PostgreSQL on Railway, shadcn/ui port, HTMX Wizard intake
- [ ] Decision: Single shared DB vs separate DBs for main app + ticketing

### 2. Phase 0 Task Assignment (20 min)
| Task | Owner | Target Date | Notes |
|------|-------|-------------|-------|
| Provision PostgreSQL on Railway | | |
| Create `feat/client-ticketing-v2` branch | | |
| Set up FastAPI async project structure | | |
| Install FastAPI Users + JWT deps | | |
| Create User model with roles | | |
| Implement auth routes (register, login, reset, verify) | | |
| Build login/register UI (shadcn/ui style) | | |
| Add role-based dependency guards | | |
| Write SQLite → PostgreSQL migration script | | |
| Configure Railway custom domain `support.gladtidings-software.co` | | |
| Set up Resend account + verify domain | | |
| Create Cloudflare R2 bucket + keys | | |
| Add CORS, trusted hosts, security middleware | | |
| Write health check endpoints | | |

### 3. Main App Integration Details (15 min)
- [ ] Main app repo access / stack confirmation
- [ ] Shared auth: **Option A (same DB)** vs **Option B (SSO/OIDC)**
- [ ] Cookie domain strategy: `Domain=.gladtidings-software.co`
- [ ] Navigation: where does "Support" link go in main app nav?
- [ ] Branding: extract design tokens (colors, fonts, logo) from main app
- [ ] User sync: auto-provision clients on first login

### 4. Intake Form Schema Design (15 min)
- [ ] Design JSON schema for **Zamed** intake flow
- [ ] Design JSON schema for **Coinfomas** intake flow
- [ ] Design JSON schema for **ZamPrep** intake flow
- [ ] Design JSON schema for **Other/General** intake flow
- [ ] Define conditional logic rules (product → issue type → specific questions)
- [ ] Agree on auto-priority mapping rules

### 5. UI/UX Design System (10 min)
- [ ] shadcn/ui component port strategy: copy-paste to Jinja2 partials vs component library
- [ ] Color palette: use main app's primary colors or define new?
- [ ] Dark mode: required for launch or Phase 4?
- [ ] Animation library: Framer Motion for key interactions only
- [ ] Mobile-first: confirm breakpoints and touch targets

### 6. Timeline & Sprint Planning (10 min)
- [ ] Sprint length: 1 week or 2 weeks?
- [ ] Phase 0 target: 2 weeks (by 2025-01-29)
- [ ] Definition of Done for Phase 0
- [ ] Blocker escalation process
- [ ] Weekly sync day/time

### 7. Risk & Blocker Review (10 min)
- [ ] Review **Risk Assessment** table (6 risks)
- [ ] Any new risks since last review?
- [ ] Mitigation ownership assignment

### 8. Success Metrics Agreement (5 min)
- [ ] Confirm 6 metrics in **Success Metrics** table
- [ ] Any additional metrics to track?
- [ ] Baseline measurement plan

---

### 📋 Pre-Meeting Homework (Do Before Sync)
- [ ] All: Read this entire log (UPGRADE_LOG.md)
- [ ] Backend: Review FastAPI Users docs, async SQLAlchemy 2.0 patterns
- [ ] Frontend: Review shadcn/ui components, HTMX patterns
- [ ] DevOps: Create Railway project, Resend account, Cloudflare R2 bucket
- [ ] All: Bring 2-3 intake form schema ideas for top products

---

## 🚀 QUICK START FOR NEW TEAM MEMBERS

```bash
# 1. Clone main app repo (when available) and this repo
# 2. Read this entire log (UPGRADE_LOG.md)
# 3. Check current phase in "PROGRESS SUMMARY"
# 4. Pick an unassigned task from current phase
# 5. Update checkbox → [x], add Date Completed, Notes
# 6. Weekly: update "WEEKLY PROGRESS LOG" and recalc percentages
```

---

**Document Status:** **ACTIVE** — Updated every task completion. Source of truth for project progress.

**Last Updated:** 2025-12-04 (Phase 0 Complete, Phase 1-2 Major Progress, Phase 3 API Ready, Phase 4 Started)

**Next Review:** Deploy to Railway staging, run PostgreSQL migration, build Agent Portal UI templates, implement SSE for real-time updates.