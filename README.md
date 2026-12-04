
   # Gladtidings Help Desk - Ticketing System v2

   **Client-facing ticketing system** — Complete rewrite with authentication, guided intake, and modern UI.

   > **Status:** Phase 0 Foundation (In Progress) — See `UPGRADE_LOG.md` for detailed progress tracking.

   ---

   ## 📋 Key Resources

   | Resource | Link | Description |
   |----------|------|-------------|
   | **v2 Branch** | [`feat/client-ticketing-v2`](https://github.com/Nictitan/gladtidings-softwere.co-ticketing-system/tree/feat/client-ticketing-v2) | Complete Phase 0 foundation code |
   | **Pull Request** | [#PR](https://github.com/Nictitan/gladtidings-softwere.co-ticketing-system/pull/new/feat/client-ticketing-v2) | Review & merge v2 to main |
   | **Upgrade Log** | [`UPGRADE_LOG.md`](UPGRADE_LOG.md) | **Team planning doc** — Architecture decisions, task checklist, requirements matrix, progress tracking |

   > **Team:** Start at `UPGRADE_LOG.md` — it has the architecture decisions, step-by-step implementation plan with checkboxes, requirements tracking matrix, and weekly progress log.

   ---

   ## 🏗️ Architecture Overview

   | Layer | Technology |
   |-------|------------|
   | **Backend** | FastAPI (async) + Python 3.11 |
   | **Database** | PostgreSQL (asyncpg) / SQLite (dev) |
   | **Auth** | FastAPI Users + JWT (roles: client, agent, admin) |
   | **Frontend** | Jinja2 + Tailwind CSS + HTMX + Alpine.js |
   | **Deployment** | Railway + Custom Domain (`support.gladtidings-software.co`) |
   | **Email** | Resend |
   | **File Storage** | Cloudflare R2 |

   ---

   ## 🚀 Quick Start (Development)

   ```bash
   # 1. Clone v2 branch
   git clone -b feat/client-ticketing-v2 https://github.com/Nictitan/gladtidings-softwere.co-ticketing-system.git
   cd gladtidings-softwere.co-ticketing-system

   # 2. Install dependencies (use vendor for offline)
   pip install -r requirements.txt

   # 3. Set up environment
   cp .env.example .env  # Configure DATABASE_URL, JWT_SECRET_KEY, etc.

   # 4. Run
   python -m app.main
 ```

 Access: http://localhost:8000

 ────────────────────────────────────────────────────────────────────────────────

 📁 Project Structure (v2)

 ```
   ticketing-system/
   ├── app/
   │   ├── main.py                 # FastAPI entry point
   │   ├── core/                   # Config, security, database, auth
   │   ├── models/                 # SQLAlchemy models (User, Ticket, IntakeForm)
   │   ├── schemas/                # Pydantic schemas
   │   ├── api/                    # API routes (auth, tickets, intake-forms)
   │   ├── templates/              # Jinja2 templates
   │   │   ├── base.html
   │   │   ├── auth/               # Login, register, password reset
   │   │   ├── client/             # Client portal (my-tickets, intake wizard)
   │   │   └── agent/              # Agent portal (dashboard, ticket management)
   │   └── static/                 # Static assets
   ├── vendor/                     # Offline dependencies (gitignored)
   │   ├── python/                 # Python wheels
   │   └── static/js/              # HTMX, Alpine, Framer Motion, Lucide
   ├── scripts/
   │   └── vendor_deps.sh          # Download all deps for offline dev
   ├── UPGRADE_LOG.md              # Team planning & progress tracking
   ├── requirements.txt            # Python dependencies
   ├── requirements-dev.txt        # Dev dependencies
   └── .env.example                # Environment template
 ```

 ────────────────────────────────────────────────────────────────────────────────

 ✨ Key Features (v2)

 ┌──────────────────────┬────────────────────────────────────────────────────┐
 │ Feature              │ Description                                        │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Role-Based Access    │ Client (schools), Agent (help desk), Admin         │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Guided Intake Wizard │ Structured questioning — no free-form essays       │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Ticket Distribution  │ Claim, assign, round-robin, workload balancing     │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Client Portal        │ My tickets, status tracking, replies, feedback     │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Agent Dashboard      │ Stats, assignments, SLA monitoring, bulk actions   │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Dynamic Intake Forms │ JSON schema-driven, conditional logic, versioning  │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Real-time Updates    │ SSE for live dashboard, HTMX for partial updates   │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Audit Trail          │ Full history of all ticket changes                 │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ Email Notifications  │ Resend integration (status changes, replies, etc.) │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ File Attachments     │ Cloudflare R2 via presigned URLs                   │
 ├──────────────────────┼────────────────────────────────────────────────────┤
 │ PWA Ready            │ Installable, offline-capable                       │
 └──────────────────────┴────────────────────────────────────────────────────┘

 ────────────────────────────────────────────────────────────────────────────────

 🔐 Roles & Access

 ┌────────┬──────────────────────────────────────────────────────────────────────────┐
 │ Role   │ Capabilities                                                             │
 ├────────┼──────────────────────────────────────────────────────────────────────────┤
 │ Client │ Submit tickets via guided wizard, view own tickets, reply, give feedback │
 ├────────┼──────────────────────────────────────────────────────────────────────────┤
 │ Agent  │ Full ticket CRUD, claim/assign, internal notes, workload view, reports   │
 ├────────┼──────────────────────────────────────────────────────────────────────────┤
 │ Admin  │ User management, intake form builder, system settings, audit logs        │
 └────────┴──────────────────────────────────────────────────────────────────────────┘

 ────────────────────────────────────────────────────────────────────────────────

 📊 Phase 0 Progress

 See UPGRADE_LOG.md for detailed checklist and progress tracking.

 ┌───────────────────┬──────────────────────────────────────┬─────────┐
 │ Phase             │ Focus                                │ Status  │
 ├───────────────────┼──────────────────────────────────────┼─────────┤
 │ 0: Foundation     │ Auth, DB, API, Templates             │ 🔄 ~75% │
 ├───────────────────┼──────────────────────────────────────┼─────────┤
 │ 1: Client Portal  │ My tickets, intake wizard, detail    │ ⏳      │
 ├───────────────────┼──────────────────────────────────────┼─────────┤
 │ 2: Guided Intake  │ Dynamic forms, conditional logic     │ ⏳      │
 ├───────────────────┼──────────────────────────────────────┼─────────┤
 │ 3: Agent Tools    │ Distribution, workload, bulk actions │ ⏳      │
 ├───────────────────┼──────────────────────────────────────┼─────────┤
 │ 4: Polish & Scale │ SSE, audit, attachments, tests       │ ⏳      │
 └───────────────────┴──────────────────────────────────────┴─────────┘

 ────────────────────────────────────────────────────────────────────────────────

 🤝 Team Access

 1. Read UPGRADE_LOG.md — Start here for architecture decisions and task assignments
 2. Review PR — feat/client-ticketing-v2 (https://github.com/Nictitan/gladtidings-softwere.co-ticketing-system/pull/new/feat/client-ticketing-v2)
 3. Run locally — Follow Quick Start above
 4. Pick tasks — Update checkboxes in UPGRADE_LOG.md as you complete them

 ────────────────────────────────────────────────────────────────────────────────

 📄 License

 Internal use — Gladtidings Software Ltd
