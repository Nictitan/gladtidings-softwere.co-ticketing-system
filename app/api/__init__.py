"""API package - exports all API routers."""
from app.api.auth import router as auth_router
from app.api.tickets import router as tickets_router
from app.api.intake_forms import router as intake_forms_router

__all__ = [
    "auth_router",
    "tickets_router",
    "intake_forms_router",
]