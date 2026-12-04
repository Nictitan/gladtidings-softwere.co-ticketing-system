"""Main FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import init_db, close_db, engine
from app.api import auth_router, tickets_router, intake_forms_router

settings = get_settings()

templates = Jinja2Templates(directory="app/templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown."""
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Gladtidings Help Desk - Client-Facing Ticketing System",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Security Middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.TRUSTED_HOSTS,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Static files (vendor assets)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/vendor", StaticFiles(directory="vendor"), name="vendor")


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if settings.DEBUG:
        raise
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# Health check endpoints
@app.get("/health", tags=["Health"])
async def health_check():
    """Basic health check - returns 200 if app is running."""
    return {"status": "healthy", "version": settings.APP_VERSION}


@app.get("/ready", tags=["Health"])
async def readiness_check():
    """Readiness check - verifies database connectivity."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={"status": "not ready", "database": "disconnected", "error": str(e)},
        )


# API Routers
app.include_router(auth_router, prefix="/api")
app.include_router(tickets_router, prefix="/api")
app.include_router(intake_forms_router, prefix="/api")


# Web UI Routes (Jinja2 templates) - Client-facing first
@app.get("/", tags=["Web UI"], include_in_schema=False)
async def home(request: Request):
    """Landing page - redirects to intake wizard for clients, dashboard for agents."""
    return templates.TemplateResponse("home.html", {"request": request})


@app.get("/login", tags=["Web UI"], include_in_schema=False)
async def login_page(request: Request):
    """Login page."""
    return templates.TemplateResponse("auth/login.html", {"request": request})


@app.get("/register", tags=["Web UI"], include_in_schema=False)
async def register_page(request: Request):
    """Registration page."""
    return templates.TemplateResponse("auth/register.html", {"request": request})


@app.get("/forgot-password", tags=["Web UI"], include_in_schema=False)
async def forgot_password_page(request: Request):
    """Forgot password page."""
    return templates.TemplateResponse("auth/forgot_password.html", {"request": request})


@app.get("/reset-password", tags=["Web UI"], include_in_schema=False)
async def reset_password_page(request: Request, token: str = ""):
    """Reset password page."""
    return templates.TemplateResponse("auth/reset_password.html", {"request": request, "token": token})


@app.get("/verify-email", tags=["Web UI"], include_in_schema=False)
async def verify_email_page(request: Request, token: str = ""):
    """Email verification page."""
    return templates.TemplateResponse("auth/verify_email.html", {"request": request, "token": token})


# Client portal routes
@app.get("/my-tickets", tags=["Web UI"], include_in_schema=False)
async def my_tickets_page(request: Request):
    """Client's ticket list page."""
    return templates.TemplateResponse("client/my_tickets.html", {"request": request})


@app.get("/tickets/new", tags=["Web UI"], include_in_schema=False)
async def new_ticket_page(request: Request, product: str = ""):
    """New ticket / intake wizard page (client-facing)."""
    return templates.TemplateResponse("client/intake_wizard.html", {"request": request, "product": product})


@app.get("/tickets/{ticket_id}", tags=["Web UI"], include_in_schema=False)
async def ticket_detail_page(request: Request, ticket_id: int):
    """Ticket detail page (client view)."""
    return templates.TemplateResponse("client/ticket_detail.html", {"request": request, "ticket_id": ticket_id})


# Agent portal routes (separate sub-path)
@app.get("/agent", tags=["Web UI"], include_in_schema=False)
async def agent_dashboard(request: Request):
    """Agent dashboard."""
    return templates.TemplateResponse("agent/dashboard.html", {"request": request})


@app.get("/agent/tickets", tags=["Web UI"], include_in_schema=False)
async def agent_tickets(request: Request):
    """Agent ticket list."""
    return templates.TemplateResponse("agent/tickets.html", {"request": request})


@app.get("/agent/tickets/{ticket_id}", tags=["Web UI"], include_in_schema=False)
async def agent_ticket_detail(request: Request, ticket_id: int):
    """Agent ticket detail."""
    return templates.TemplateResponse("agent/ticket_detail.html", {"request": request, "ticket_id": ticket_id})


@app.get("/agent/intake-forms", tags=["Web UI"], include_in_schema=False)
async def agent_intake_forms(request: Request):
    """Agent intake form management."""
    return templates.TemplateResponse("agent/intake_forms.html", {"request": request})


# Admin routes
@app.get("/admin", tags=["Web UI"], include_in_schema=False)
async def admin_dashboard(request: Request):
    """Admin dashboard."""
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )