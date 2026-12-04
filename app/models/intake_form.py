"""Intake Form model for guided questioning system."""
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
    from app.models.ticket import Ticket
    from app.models.intake_response import IntakeResponse


class IntakeFormStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class QuestionType(str, enum.Enum):
    TEXT = "text"
    TEXTAREA = "textarea"
    SELECT = "select"
    RADIO = "radio"
    CHECKBOX = "checkbox"
    FILE = "file"
    EMAIL = "email"
    PHONE = "phone"
    NUMBER = "number"
    DATE = "date"
    HIDDEN = "hidden"


class IntakeForm(Base):
    """Dynamic intake form definition (JSON schema-driven)."""
    __tablename__ = "intake_forms"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # Zamed, Coinfomas, etc.
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[IntakeFormStatus] = mapped_column(
        SQLEnum(IntakeFormStatus), default=IntakeFormStatus.DRAFT, nullable=False
    )
    
    # JSON Schema for the form
    schema: Mapped[dict] = mapped_column(JSON, nullable=False)
    # UI Schema for conditional logic, layout, etc.
    ui_schema: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Auto-priority mapping rules
    priority_rules: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Settings
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    require_auth: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    allow_anonymous: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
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
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    tickets: Mapped[List["Ticket"]] = relationship(
        "Ticket", 
        foreign_keys="Ticket.intake_form_id",
        back_populates="intake_form",
        lazy="selectin"
    )
    responses: Mapped[List["IntakeResponse"]] = relationship(
        "IntakeResponse",
        back_populates="intake_form",
        lazy="selectin"
    )
    
    __table_args__ = (
        Index("ix_intake_forms_product_status", "product", "status"),
        Index("ix_intake_forms_product_version", "product", "version"),
    )
    
    def __repr__(self) -> str:
        return f"<IntakeForm(id={self.id}, product={self.product}, v{self.version})>"


class IntakeFormQuestion(Base):
    """Individual question within an intake form (for granular querying)."""
    __tablename__ = "intake_form_questions"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    form_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("intake_forms.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_key: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "issue_type", "error_message"
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    help_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    question_type: Mapped[QuestionType] = mapped_column(SQLEnum(QuestionType), default=QuestionType.TEXT, nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Options for select/radio/checkbox
    options: Mapped[Optional[List[dict]]] = mapped_column(JSON, nullable=True)
    
    # Conditional logic
    depends_on: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # question_key this depends on
    show_when: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # {"question_key": "value"}
    
    # Validation
    min_length: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    max_length: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    pattern: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # File upload constraints
    allowed_types: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    max_file_size_mb: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    
    # Relationships
    form: Mapped["IntakeForm"] = relationship("IntakeForm", lazy="selectin")
    
    __table_args__ = (
        Index("ix_intake_questions_form_order", "form_id", "order"),
    )


class IntakeResponse(Base):
    """Submitted intake form responses."""
    __tablename__ = "intake_responses"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    form_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("intake_forms.id"), nullable=False, index=True
    )
    ticket_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("tickets.id", ondelete="SET NULL"), nullable=True, index=True
    )
    
    # Submitter info (if anonymous)
    submitter_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    submitter_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    submitter_organization: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    submitter_contact: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Structured responses
    responses: Mapped[dict] = mapped_column(JSON, nullable=False)
    
    # Computed fields for quick querying
    suggested_priority: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    product: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    
    # Relationships
    form: Mapped["IntakeForm"] = relationship("IntakeForm", back_populates="responses", lazy="selectin")
    ticket: Mapped[Optional["Ticket"]] = relationship("Ticket", lazy="selectin")
    
    __table_args__ = (
        Index("ix_intake_responses_form_created", "form_id", "created_at"),
        Index("ix_intake_responses_ticket", "ticket_id"),
    )