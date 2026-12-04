# Gladtidings Help Desk → Client-Facing Ticketing System
## Upgrade Log & Requirements Document

**Current Production URL:** https://gladtidings-softwereco-ticketing-system-production.up.railway.app
**Repository:** https://github.com/Nictitan/gladtidings-softwere.co-ticketing-system.git
**Main Company App:** Gladtidings Software Ltd (exists, currently down) — **Target Integration**
**Team:** 3 members (Observe, Maintain, Respond)
**Date Started:** 2025-12-04
**Status:** Planning Phase — **DO NOT START IMPLEMENTATION YET till phase 0 is conffirmed done
**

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
| 0.1 | [ ] Provision PostgreSQL on Railway (free tier) | DevOps | | | |
| 0.2 | [ ] Create new branch `feat/client-ticketing-v2` or new repo | Backend | | | |
| 0.3 | [ ] Set up FastAPI project structure (async, SQLAlchemy 2.0, asyncpg) | Backend | | | |
| 0.4 | [ ] Install FastAPI Users + JWT dependencies | Backend | | | |
| 0.5 | [ ] Create User model with roles: `client`, `agent`, `admin` | Backend | | | |
| 0.6 | [ ] Implement auth routes: register, login, logout, password reset, email verify | Backend | | | |
| 0.7 | [ ] Build login/register/reset UI pages (shadcn/ui style, Jinja2 partials) | Frontend | | | |
| 0.8 | [ ] Add role-based dependency guards (`get_current_user`, `require_agent`, `require_admin`) | Backend | | | |
| 0.9 | [ ] Write SQLite → PostgreSQL migration script (preserve demo data if needed) | Backend | | | |
| 0.10 | [ ] Run migration on staging, verify row counts & integrity | Backend | | | |
| 0.11 | [ ] Configure Railway custom domain: `support.gladtidings-software.co` | DevOps | | | |
| 0.12 | [ ] Set up Resend account, verify domain, add API key to Railway env | DevOps | | | |
| 0.13 | [ ] Create Cloudflare R2 bucket, generate S3-compatible keys, add to env | DevOps | | | |
| 0.14 | [ ] Add CORS, trusted hosts, security headers middleware | Backend | | | |
| 0.15 | [ ] Write basic health check & readiness endpoints | Backend | | | |

### PHASE 1: CLIENT PORTAL (Week 2-3) — **My Tickets, Ticket Detail, Replies**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 1.1 | [ ] Create `Ticket` model with `client_id` (FK to User), `assigned_agent_id` | Backend | | | |
| 1.2 | [ ] Build "My Tickets" page (list own tickets, filter by status, pagination) | Frontend | | | |
| 1.3 | [ ] Build Client Ticket Detail page (timeline, status badge, SLA countdown) | Frontend | | | |
| 1.4 | [ ] Implement client reply/comment on ticket (HTMX partial) | Fullstack | | | |
| 1.5 | [ ] Add email notifications: ticket created, status changed, agent reply, resolved | Backend | | | |
| 1.6 | [ ] Build email templates (HTML + text) using shadcn/ui design language | Frontend | | | |
| 1.7 | [ ] Add "Submit Feedback" button on resolved tickets (link to feedback form) | Frontend | | | |
| 1.8 | [ ] Implement feedback form submission & storage | Backend | | | |
| 1.9 | [ ] Client portal responsive + mobile PWA manifest | Frontend | | | |
| 1.10 | [ ] E2E test: client registers → submits ticket → receives emails → replies → views feedback | Fullstack | | | |

### PHASE 2: GUIDED INTAKE SYSTEM (Week 3-4) — **Structured Questioning Wizard**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 2.1 | [ ] Design intake form schema (JSON) for Zamed, Coinfomas, ZamPrep, Other | Frontend/BA | | | |
| 2.2 | [ ] Create `IntakeForm` model (product, version, JSON schema, is_active) | Backend | | | |
| 2.3 | [ ] Create `TicketIntakeData` model (ticket_id, form_id, responses JSONB) | Backend | | | |
| 2.4 | [ ] Build multi-step HTMX wizard for `/public` (Step 1: Product → Step 2: Issue Type → Step 3: Details) | Frontend | | | |
| 2.5 | [ ] Implement conditional logic (product → issue type → specific questions) | Frontend | | | |
| 2.6 | [ ] Add auto-priority suggestion based on answers (Critical/High/Normal) | Backend | | | |
| 2.7 | [ ] Add file upload step (presigned R2 PUT URL, client-side direct upload) | Fullstack | | | |
| 2.8 | [ ] Store structured intake responses on ticket creation | Backend | | | |
| 2.9 | [ ] Display intake summary in agent ticket detail (read-only) | Frontend | | | |
| 2.10 | [ ] Add progress indicator, step validation, back/next navigation | Frontend | | | |
| 2.11 | [ ] Test: client completes wizard → ticket created with structured data → agent sees summary | Fullstack | | | |

### PHASE 3: AGENT TOOLS & DISTRIBUTION (Week 4-5) — **Help Desk Only Functions**

| # | Task | Owner | Target Date | Date Completed | Notes |
|---|------|-------|-------------|----------------|-------|
| 3.1 | [ ] Build Agent Dashboard (stats cards: open, my assigned, SLA risk, team workload) | Frontend | | | |
| 3.2 | [ ] Build Agent Ticket List (all tickets, filters: status, priority, product, assignee) | Frontend | | | |
| 3.3 | [ ] Build Agent Ticket Detail (full edit: status, assignee, internal notes, SLA fields) | Frontend | | | |
| 3.4 | [ ] Implement "Assign to Me" button (claim unassigned) | Backend | | | |
| 3.5 | [ ] Implement "Reassign" dropdown (transfer to another agent) | Backend | | | |
| 3.6 | [ ] Add round-robin auto-assignment (configurable per product/category) | Backend | | | |
| 3.7 | [ ] Add internal notes field (agent-only, not visible to client) | Backend | | | |
| 3.8 | [ ] Build Workload View: per-agent open count, avg response time, SLA breach risk | Frontend | | | |
| 3.9 | [ ] Add bulk actions: multi-select → assign, close, change priority | Fullstack | | | |
| 3.10 | [ ] Add escalation path: Agent → Senior → Lead (configurable) | Backend | | | |
| 3.11 | [ ] Agent Settings page: manage team members, SLA targets, intake forms | Fullstack | | | |
| 3.12 | [ ] Test: agent logs in → sees dashboard → claims ticket → reassigns → adds internal note → closes | Fullstack | | | |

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
| A1 | User registration & login | ❌ None | ✅ Email/password + JWT | [ ] | |
| A2 | Email verification flow | ❌ None | ✅ Required for clients | [ ] | |
| A3 | Password reset (secure token) | ❌ None | ✅ Via Resend | [ ] | |
| A4 | Role-based access: Client | ❌ None | ✅ Own tickets only | [ ] | |
| A5 | Role-based access: Agent | ❌ None | ✅ All tickets + tools | [ ] | |
| A6 | Role-based access: Admin | ❌ None | ✅ User mgmt, settings | [ ] | |
| A7 | Session management (refresh tokens) | ❌ None | ✅ JWT + refresh | [ ] | |
| A8 | Logout / revoke sessions | ❌ None | ✅ Server-side blocklist | [ ] | |

### B. Client Portal (Critical)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| B1 | "My Tickets" list (own only) | ❌ None | ✅ Filterable, paginated | [ ] | |
| B2 | Ticket detail with timeline | ❌ None | ✅ Status, SLA, history | [ ] | |
| B3 | Client can reply/add info | ❌ None | ✅ HTMX partial, email notify agent | [ ] | |
| B4 | Status change email notifications | ❌ None | ✅ Created, assigned, replied, resolved | [ ] | |
| B5 | Feedback form after resolution | ❌ None | ✅ Link on resolved ticket | [ ] | |
| B6 | Mobile-responsive + PWA | ⚠️ Basic manifest | ✅ Full PWA, installable | [ ] | |

### C. Guided Intake System (High) — **Systematic Questioning**

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| C1 | Multi-step wizard (HTMX) | ⚠️ Free-form only | ✅ 3-4 steps, progress bar | [ ] | |
| C2 | Conditional logic (product → issue type → questions) | ❌ None | ✅ JSON schema-driven | [ ] | |
| C3 | Structured data capture (no essays) | ❌ Free text only | ✅ JSONB responses stored | [ ] | |
| C4 | Auto-priority suggestion | ❌ Manual only | ✅ Based on answers | [ ] | |
| C5 | File upload (screenshots, logs) | ❌ None | ✅ Direct to R2 via presigned URL | [ ] | |
| C6 | Intake summary for agents | ❌ None | ✅ Read-only in ticket detail | [ ] | |
| C7 | Versionable intake forms | ❌ None | ✅ IntakeForm model with versions | [ ] | |

### D. Ticket Distribution & Agent Tools (High) — **Help Desk Only**

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| D1 | Agent dashboard with stats | ⚠️ Basic stats | ✅ Workload, SLA risk, my tickets | [ ] | |
| D2 | "Assign to Me" (claim) | ❌ Manual dropdown | ✅ One-click claim | [ ] | |
| D3 | Reassign to another agent | ❌ Manual dropdown | ✅ Dropdown + confirmation | [ ] | |
| D4 | Round-robin auto-assignment | ❌ None | ✅ Configurable per product | [ ] | |
| D5 | Internal notes (agent-only) | ❌ None | ✅ Separate field, not visible to client | [ ] | |
| D6 | Workload view per agent | ❌ None | ✅ Open count, avg response, SLA risk | [ ] | |
| D7 | Bulk actions (multi-select) | ❌ None | ✅ Assign, close, priority | [ ] | |
| D8 | Escalation path config | ❌ Boolean only | ✅ Multi-level, configurable | [ ] | |

### E. Notifications & Real-time (High)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| E1 | Transactional email (Resend) | ❌ None | ✅ All key events | [ ] | |
| E2 | Email templates (branded) | ❌ None | ✅ shadcn/ui style | [ ] | |
| E3 | SSE live dashboard updates | ❌ 30s polling | ✅ Real-time, no polling | [ ] | |
| E4 | Weekly digest email | ❌ None | ✅ Per-agent summary | [ ] | |
| E5 | In-app toast notifications | ❌ None | ✅ Success/error/confirm | [ ] | |

### F. Data & Reporting (Medium)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| F1 | Weekly report (8-week trend) | ✅ Exists | ✅ Enhanced with intake categories | [ ] | |
| F2 | Monthly report (product/priority) | ✅ Exists | ✅ Enhanced with SLA by category | [ ] | |
| F3 | Intake-based analytics | ❌ None | ✅ Top issues by product/type | [ ] | |
| F4 | Agent performance metrics | ❌ None | ✅ Response time, closure rate, SLA | [ ] | |
| F5 | Client satisfaction tracking | ⚠️ Basic feedback | ✅ NPS-style + comments | [ ] | |

### G. Infrastructure & Operations (Medium)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| G1 | PostgreSQL (not SQLite) | ⚠️ SQLite | ✅ Railway PG, async | [ ] | |
| G2 | Custom domain + auto-SSL | ⚠️ Railway subdomain | ✅ `support.gladtidings-software.co` | [ ] | |
| G3 | File storage (R2) | ❌ None | ✅ Presigned URLs, CDN | [ ] | |
| G4 | Audit logging (all changes) | ❌ None | ✅ Full history, queryable | [ ] | |
| G5 | Health checks & monitoring | ⚠️ Basic | ✅ Railway health, log aggregation | [ ] | |
| G6 | Automated backups | ❌ None | ✅ Daily PG dumps | [ ] | |
| G7 | CI/CD pipeline | ❌ None | ✅ GitHub Actions → Railway | [ ] | |

### H. UI/UX — Company-Grade Polish (Medium)

| # | Requirement / Limitation | Current State | Target State | Done | Notes |
|---|--------------------------|---------------|--------------|------|-------|
| H1 | Design system (shadcn/ui port) | ⚠️ Custom Tailwind | ✅ Consistent components | [ ] | |
| H2 | Animations & transitions | ❌ None | ✅ Framer Motion + Tailwind Animate | [ ] | |
| H3 | Page transitions (SPA feel) | ❌ Full reloads | ✅ View Transitions API | [ ] | |
| H4 | Dark mode | ❌ None | ✅ Toggle + persist | [ ] | |
| H5 | Loading skeletons | ❌ None | ✅ Perceived performance | [ ] | |
| H6 | Toast/alert system | ❌ None | ✅ Animated, accessible | [ ] | |
| H7 | Mobile-first responsive | ⚠️ Basic | ✅ Touch-friendly, PWA | [ ] | |
| H8 | Accessibility (WCAG AA) | ⚠️ Partial | ✅ Semantic HTML, ARIA, focus mgmt | [ ] | |

---

## 📊 PROGRESS SUMMARY (Auto-Update This Section)

| Phase | Total Tasks | Completed | In Progress | Blocked | % Done |
|-------|-------------|-----------|-------------|---------|--------|
| Phase 0: Foundation | 15 | 0 | 0 | 0 | 0% |
| Phase 1: Client Portal | 10 | 0 | 0 | 0 | 0% |
| Phase 2: Guided Intake | 11 | 0 | 0 | 0 | 0% |
| Phase 3: Agent Tools | 12 | 0 | 0 | 0 | 0% |
| Phase 4: Polish & Scale | 15 | 0 | 0 | 0 | 0% |
| **TOTAL** | **63** | **0** | **0** | **0** | **0%** |

| Requirement Category | Total Items | Covered | Partial | Not Started | % Covered |
|---------------------|-------------|---------|---------|-------------|-----------|
| A. Auth & Access | 8 | 0 | 0 | 8 | 0% |
| B. Client Portal | 6 | 0 | 0 | 6 | 0% |
| C. Guided Intake | 7 | 0 | 0 | 7 | 0% |
| D. Agent Tools | 8 | 0 | 0 | 8 | 0% |
| E. Notifications | 5 | 0 | 0 | 5 | 0% |
| F. Data & Reporting | 5 | 0 | 0 | 5 | 0% |
| G. Infrastructure | 7 | 0 | 0 | 7 | 0% |
| H. UI/UX Polish | 8 | 0 | 0 | 8 | 0% |
| **TOTAL** | **54** | **0** | **0** | **54** | **0%** |

> **Update Instructions:** After each task completion, update the checkbox in the phase table AND the corresponding requirement row. Recalculate percentages weekly.

---

## 🗓️ WEEKLY PROGRESS LOG

> **Instructions:** Add an entry every Friday. Include: what was completed, what's blocked, decisions made, next week's focus.

| Week | Date Range | Phase Focus | Completed This Week | Blockers / Decisions | Next Week Focus |
|------|------------|-------------|---------------------|----------------------|-----------------|
| 1 | 2025-01-13 → 2025-01-17 | Planning | Architecture decisions logged, log created | Need main app repo access, confirm domain ownership | Provision PG, start Phase 0 |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |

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

**Last Updated:** 2025-12-04 (Initial creation with architecture decisions)

**Next Review:** Team planning meeting — assign Phase 0 tasks, confirm main app integration details.
