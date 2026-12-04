"""User model with roles: client, agent, admin."""
import enum
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base


class UserRole(str, enum.Enum):
    """User roles in the system."""
    CLIENT = "client"       # Schools/institutions submitting tickets
    AGENT = "agent"         # Help desk team members
    ADMIN = "admin"         # System administrators


class UserStatus(str, enum.Enum):
    """User account status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_VERIFICATION = "pending_verification"
    SUSPENDED = "suspended"


class User(Base):
    """User model with role-based access control."""
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole), default=UserRole.CLIENT, nullable=False, index=True
    )
    status: Mapped[UserStatus] = mapped_column(
        SQLEnum(UserStatus), default=UserStatus.PENDING_VERIFICATION, nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Profile info (for clients)
    organization: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # School/institution
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Agent-specific
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    max_tickets: Mapped[Optional[int]] = mapped_column(nullable=True)  # For workload balancing
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        onupdate=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_activity_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Email verification
    verification_token: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    verification_token_expires: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Password reset
    reset_token: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    reset_token_expires: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    tickets_submitted: Mapped[List["Ticket"]] = relationship(
        "Ticket", 
        foreign_keys="Ticket.client_id",
        back_populates="client",
        lazy="selectin"
    )
    tickets_assigned: Mapped[List["Ticket"]] = relationship(
        "Ticket",
        foreign_keys="Ticket.assigned_agent_id", 
        back_populates="assigned_agent",
        lazy="selectin"
    )
    
    __table_args__ = (
        Index("ix_users_email_role", "email", "role"),
        Index("ix_users_status_role", "status", "role"),
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, role={self.role.value})>"
    
    @property
    def is_client(self) -> bool:
        return self.role == UserRole.CLIENT
    
    @property
    def is_agent(self) -> bool:
        return self.role in (UserRole.AGENT, UserRole.ADMIN)
    
    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN
    
    @property
    def can_access_agent_panel(self) -> bool:
        return self.is_agent and self.status == UserStatus.ACTIVE
    
    @property
    def display_name(self) -> str:
        return self.full_name or self.email.split("@")[0]


# Forward reference for Ticket relationship
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.ticket import Ticket