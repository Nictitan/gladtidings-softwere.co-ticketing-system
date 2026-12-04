"""Ticket model with client/agent relationships and structured intake data."""
import enum
from datetime import datetime, timezone
from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import (
    String,
    Text,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
    Boolean,
    Integer,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.intake_form import IntakeForm


class PriorityEnum(str, enum.Enum):
    CRITICAL = "Critical (users blocked)"
    TECHNICAL = "Technical problem (not working properly)"
    ORDINARY = "Ordinary enquiry"


class StatusEnum(str, enum.Enum):
    NEW = "New"
    IN_PROGRESS = "In progress"
    PARKED = "Parked (waiting for information)"
    ESCALATED = "Escalated"
    CLOSED = "Closed"


class SourceEnum(str, enum.Enum):
    REVIEW_PAGE = "Review page"
    PHONE_CALL = "Phone call"
    WHATSAPP = "WhatsApp"
    EMAIL = "Email"
    INTAKE_WIZARD = "Intake wizard"  # New: structured intake


class ProductEnum(str, enum.Enum):
    ZAMED = "Zamed"
    COINFOMAS = "Coinfomas"
    ZAMPREP = "ZamPrep"
    SOFTWARE_DEV = "Software development"
    WEB_DEV = "Web development"
    NETWORKING = "Computer networking"
    IT_TRAINING = "IT training"
    OTHER = "Other"


class Ticket(Base):
    """Ticket model with full client/agent relationship and intake data."""
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    ticket_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    
    # Core fields
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    # Source & Reporter
    source: Mapped[SourceEnum] = mapped_column(
        SQLEnum(SourceEnum), default=SourceEnum.INTAKE_WIZARD, nullable=False
    )
    reporter_name: Mapped[str] = mapped_column(String(255), nullable=False)
    organization: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    contact: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Product & Description
    product: Mapped[ProductEnum] = mapped_column(SQLEnum(ProductEnum), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Priority & Status
    priority: Mapped[PriorityEnum] = mapped_column(
        SQLEnum(PriorityEnum), default=PriorityEnum.ORDINARY, nullable=False
    )
    status: Mapped[StatusEnum] = mapped_column(
        SQLEnum(StatusEnum), default=StatusEnum.NEW, nullable=False
    )
    
    # Relationships
    client_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    assigned_agent_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    intake_form_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("intake_forms.id"), nullable=True
    )
    
    # SLA Tracking
    first_reply_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    sla_deadline_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    sla_met: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    
    # Resolution
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    cause: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Escalation
    escalated_to_board: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    escalated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    escalation_level: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0=none, 1=senior, 2=lead
    
    # Quality flags
    faq_written: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    feedback_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    feedback_received: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Structured intake data (JSON)
    intake_responses: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Internal notes (agent only)
    internal_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Relationships
    client: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[client_id],
        back_populates="tickets_submitted",
        lazy="selectin"
    )
    assigned_agent: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[assigned_agent_id],
        back_populates="tickets_assigned",
        lazy="selectin"
    )
    intake_form: Mapped[Optional["IntakeForm"]] = relationship(
        "IntakeForm",
        foreign_keys=[intake_form_id],
        lazy="selectin"
    )
    comments: Mapped[List["TicketComment"]] = relationship(
        "TicketComment",
        back_populates="ticket",
        lazy="selectin",
        cascade="all, delete-orphan"
    )
    attachments: Mapped[List["Attachment"]] = relationship(
        "Attachment",
        back_populates="ticket",
        lazy="selectin",
        cascade="all, delete-orphan"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(
        "AuditLog",
        back_populates="ticket",
        lazy="selectin",
        cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        Index("ix_tickets_client_status", "client_id", "status"),
        Index("ix_tickets_agent_status", "assigned_agent_id", "status"),
        Index("ix_tickets_product_priority", "product", "priority"),
        Index("ix_tickets_status_created", "status", "created_at"),
        Index("ix_tickets_sla_deadline", "sla_deadline_at"),
    )
    
    def __repr__(self) -> str:
        return f"<Ticket(id={self.id}, number={self.ticket_number}, status={self.status.value})>"
    
    @property
    def is_open(self) -> bool:
        return self.status != StatusEnum.CLOSED
    
    @property
    def is_overdue(self) -> bool:
        if self.sla_deadline_at and self.status != StatusEnum.CLOSED:
            return datetime.now(timezone.utc) > self.sla_deadline_at
        return False


class TicketComment(Base):
    """Comments on tickets (from clients or agents)."""
    __tablename__ = "ticket_comments"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    author_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_internal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Agent-only notes
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), onupdate=lambda: datetime.now(timezone.utc), nullable=True
    )
    
    # Relationships
    ticket: Mapped["Ticket"] = relationship("Ticket", back_populates="comments", lazy="selectin")
    author: Mapped["User"] = relationship("User", lazy="selectin")
    
    __table_args__ = (
        Index("ix_ticket_comments_ticket_created", "ticket_id", "created_at"),
    )


class Attachment(Base):
    """File attachments on tickets."""
    __tablename__ = "attachments"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    uploaded_by_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    r2_key: Mapped[str] = mapped_column(String(500), nullable=False)  # Object key in R2
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    
    # Relationships
    ticket: Mapped["Ticket"] = relationship("Ticket", back_populates="attachments", lazy="selectin")
    uploaded_by: Mapped["User"] = relationship("User", lazy="selectin")


class AuditLog(Base):
    """Audit trail for all ticket changes."""
    __tablename__ = "audit_logs"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # created, status_changed, assigned, commented, etc.
    field: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    old_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    new_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    
    # Relationships
    ticket: Mapped["Ticket"] = relationship("Ticket", back_populates="audit_logs", lazy="selectin")
    user: Mapped[Optional["User"]] = relationship("User", lazy="selectin")
    
    __table_args__ = (
        Index("ix_audit_logs_ticket_created", "ticket_id", "created_at"),
        Index("ix_audit_logs_user_created", "user_id", "created_at"),
    )