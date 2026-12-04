"""FastAPI Users authentication setup with JWT."""
from typing import Optional
from uuid import UUID
from fastapi import Depends, Request, HTTPException, status
from fastapi_users import FastAPIUsers, BaseUserManager, UUIDIDMixin
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users.db import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_async_session
from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole, UserStatus

settings = get_settings()


class UserManager(UUIDIDMixin, BaseUserManager[User, UUID]):
    """Custom user manager with role-based logic."""
    
    reset_password_token_secret = settings.JWT_SECRET_KEY
    verification_token_secret = settings.JWT_SECRET_KEY
    
    async def on_after_register(self, user: User, request: Optional[Request] = None):
        """Actions after user registration."""
        # Send verification email (implement with Resend later)
        pass
    
    async def on_after_forgot_password(self, user: User, token: str, request: Optional[Request] = None):
        """Actions after forgot password request."""
        # Send reset email (implement with Resend later)
        pass
    
    async def on_after_request_verify(self, user: User, token: str, request: Optional[Request] = None):
        """Actions after verification request."""
        # Send verification email (implement with Resend later)
        pass


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    """Get SQLAlchemy user database."""
    yield SQLAlchemyUserDatabase(session, User)


async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    """Get user manager."""
    yield UserManager(user_db)


# JWT Authentication
bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(
        secret=settings.JWT_SECRET_KEY,
        lifetime_seconds=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)


# FastAPI Users instance
fastapi_users = FastAPIUsers[User, UUID](
    get_user_manager,
    [auth_backend],
)


# Dependency helpers
current_active_user = fastapi_users.current_user(active=True)
current_verified_user = fastapi_users.current_user(active=True, verified=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)


# Role-based dependencies
async def get_current_client(user: User = Depends(current_active_user)) -> User:
    """Require client role."""
    if user.role != UserRole.CLIENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Client access required",
        )
    return user


async def get_current_agent(user: User = Depends(current_active_user)) -> User:
    """Require agent or admin role."""
    if user.role not in (UserRole.AGENT, UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Agent access required",
        )
    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account not active",
        )
    return user


async def get_current_admin(user: User = Depends(current_active_user)) -> User:
    """Require admin role."""
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user


# Optional user (for public pages)
async def get_optional_user(request: Request) -> Optional[User]:
    """Get current user if authenticated, else None."""
    try:
        user = await fastapi_users.current_user(optional=True)(request)
        return user
    except Exception:
        return None