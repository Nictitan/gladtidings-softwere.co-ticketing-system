"""Authentication API routes."""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import Authenticator
from fastapi_users.exceptions import UserAlreadyExists
from fastapi_users.router import ErrorCode
from pydantic import EmailStr

from app.core.auth import (
    fastapi_users,
    get_current_client,
    get_current_agent,
    get_current_admin,
    UserManager,
)
from app.core.database import get_async_session
from app.core.security import hash_password, create_token_pair, decode_token
from app.models.user import User, UserRole, UserStatus
from app.schemas.user import (
    UserResponse,
    UserCreate,
    UserUpdateMe,
    TokenPair,
    LoginRequest,
    RegisterRequest,
    PasswordResetRequest,
    PasswordResetConfirm,
    EmailVerificationRequest,
    ChangePasswordRequest,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# Include FastAPI Users routers
router.include_router(
    fastapi_users.get_auth_router(fastapi_users.authenticator),
    prefix="/jwt",
    tags=["Authentication"],
)

router.include_router(
    fastapi_users.get_register_router(UserResponse, UserCreate),
    tags=["Authentication"],
)

router.include_router(
    fastapi_users.get_reset_password_router(),
    tags=["Authentication"],
)

router.include_router(
    fastapi_users.get_verify_router(UserResponse),
    tags=["Authentication"],
)

router.include_router(
    fastapi_users.get_users_router(UserResponse, UserUpdateMe),
    prefix="/users",
    tags=["Users"],
)


# Custom login endpoint (returns both access + refresh tokens)
@router.post("/login", response_model=TokenPair, summary="Login with email/password")
async def login(
    credentials: LoginRequest,
    user_manager: UserManager = Depends(fastapi_users.get_user_manager),
):
    """Authenticate user and return token pair."""
    user = await user_manager.authenticate(credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )
    
    # Update last login
    user.last_login_at = datetime.now(timezone.utc)
    await user_manager.update(user)
    
    return create_token_pair(str(user.id), user.email, user.role.value)


# Custom register endpoint (client-facing)
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Register new client")
async def register(
    user_data: RegisterRequest,
    user_manager: UserManager = Depends(fastapi_users.get_user_manager),
):
    """Register a new client (public endpoint)."""
    try:
        user = await user_manager.create(
            UserCreate(
                email=user_data.email,
                password=user_data.password,
                full_name=user_data.full_name,
                organization=user_data.organization,
                phone=user_data.phone,
                role=UserRole.CLIENT,
            )
        )
        return user
    except UserAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )


# Password change (authenticated)
@router.post("/change-password", summary="Change password")
async def change_password(
    request: ChangePasswordRequest,
    user: User = Depends(fastapi_users.current_user(active=True)),
    user_manager: UserManager = Depends(fastapi_users.get_user_manager),
):
    """Change password for authenticated user."""
    if not verify_password(request.current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    
    await user_manager.change_password(user, request.new_password)
    return {"message": "Password changed successfully"}


# Get current user profile
@router.get("/me", response_model=UserResponse, summary="Get current user profile")
async def get_me(user: User = Depends(fastapi_users.current_user(active=True))):
    """Get current authenticated user's profile."""
    return user


# Update current user profile
@router.patch("/me", response_model=UserResponse, summary="Update current user profile")
async def update_me(
    user_data: UserUpdateMe,
    user: User = Depends(fastapi_users.current_user(active=True)),
    user_manager: UserManager = Depends(fastapi_users.get_user_manager),
):
    """Update current user's profile (limited fields)."""
    update_data = user_data.model_dump(exclude_unset=True)
    return await user_manager.update(user, update_data)


# Refresh token endpoint
@router.post("/refresh", response_model=TokenPair, summary="Refresh access token")
async def refresh_token(
    request: Request,
    user_manager: UserManager = Depends(fastapi_users.get_user_manager),
):
    """Refresh access token using refresh token."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
        )
    
    refresh_token = auth_header.split(" ")[1]
    payload = decode_token(refresh_token)
    
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    user_id = payload.get("sub")
    user = await user_manager.get(UUID(user_id))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    
    return create_token_pair(str(user.id), user.email, user.role.value)


# Logout (client-side token invalidation)
@router.post("/logout", summary="Logout")
async def logout(response: Response):
    """Logout - client should discard tokens."""
    return {"message": "Logged out successfully"}


# Admin-only: create agent
@router.post("/users/agents", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Create agent (admin only)")
async def create_agent(
    user_data: UserCreate,
    admin: User = Depends(get_current_admin),
    user_manager: UserManager = Depends(fastapi_users.get_user_manager),
):
    """Create a new agent (admin only)."""
    if user_data.role not in (UserRole.AGENT, UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only create agent or admin users",
        )
    
    try:
        user = await user_manager.create(user_data)
        return user
    except UserAlreadyExists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )


# Import at top level to avoid circular imports
from datetime import datetime, timezone
from uuid import UUID