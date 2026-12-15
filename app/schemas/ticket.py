"""Ticket Pydantic schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from app.models.ticket import PriorityEnum, StatusEnum, SourceEnum, ProductEnum


class TicketBase(BaseModel):
    source: SourceEnum = SourceEnum.INTAKE_WIZARD
    reporter_name: str = Field(..., min_length=1, max_length=255)
    organization: Optional[str] = Field(None, max_length=255)
    contact: Optional[str] = Field(None, max_length=255)
    product: ProductEnum
    description: str = Field(..., min_length=10)
    priority: PriorityEnum = PriorityEnum.ORDINARY


class TicketCreate(TicketBase):
    intake_form_id: Optional[str] = None
    intake_responses: Optional[Dict[str, Any]] = None


class TicketCreateInternal(TicketBase):
    """For agent/internal ticket creation."""
    client_id: Optional[str] = None
    assigned_agent_id: Optional[str] = None
    status: StatusEnum = StatusEnum.NEW
    internal_notes: Optional[str] = None


class TicketUpdate(BaseModel):
    status: Optional[StatusEnum] = None
    priority: Optional[PriorityEnum] = None
    assigned_agent_id: Optional[str] = None
    internal_notes: Optional[str] = None
    cause: Optional[str] = None
    escalated_to_board: Optional[bool] = None
    escalation_level: Optional[int] = Field(None, ge=0, le=2)
    faq_written: Optional[bool] = None
    feedback_sent: Optional[bool] = None


class TicketStatusUpdate(BaseModel):
    status: StatusEnum


class TicketAssignRequest(BaseModel):
    assigned_agent_id: Optional[str] = None


class TicketPriorityUpdate(BaseModel):
    priority: PriorityEnum


class TicketResponse(TicketBase):
    id: int
    ticket_number: str
    status: StatusEnum
    source: SourceEnum
    created_at: datetime
    updated_at: datetime
    first_reply_at: Optional[datetime] = None
    sla_deadline_at: Optional[datetime] = None
    sla_met: Optional[bool] = None
    closed_at: Optional[datetime] = None
    cause: Optional[str] = None
    escalated_to_board: bool
    escalated_at: Optional[datetime] = None
    escalation_level: int
    faq_written: bool
    feedback_sent: bool
    feedback_received: bool
    intake_responses: Optional[Dict[str, Any]] = None
    internal_notes: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class TicketDetailResponse(TicketResponse):
    client: Optional['UserMinimal'] = None
    assigned_agent: Optional['UserMinimal'] = None
    comments: List['TicketCommentResponse'] = []
    attachments: List['AttachmentResponse'] = []
    audit_logs: List['AuditLogResponse'] = []


class TicketListResponse(BaseModel):
    tickets: List[TicketResponse]
    total: int
    page: int
    page_size: int


class TicketCommentBase(BaseModel):
    content: str = Field(..., min_length=1)
    is_internal: bool = False


class TicketCommentCreate(TicketCommentBase):
    pass


class TicketCommentResponse(TicketCommentBase):
    id: int
    ticket_id: int
    author_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    author: Optional['UserMinimal'] = None
    
    model_config = ConfigDict(from_attributes=True)


class AttachmentResponse(BaseModel):
    id: str
    ticket_id: int
    filename: str
    content_type: str
    size_bytes: int
    uploaded_by_id: str
    created_at: datetime
    uploaded_by: Optional['UserMinimal'] = None
    
    model_config = ConfigDict(from_attributes=True)


class AuditLogResponse(BaseModel):
    id: str
    ticket_id: int
    user_id: Optional[str] = None
    action: str
    field: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    user: Optional['UserMinimal'] = None
    
    model_config = ConfigDict(from_attributes=True)


class UserMinimal(BaseModel):
    id: str
    email: str
    full_name: Optional[str] = None
    role: str
    avatar_url: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class SLAConfig(BaseModel):
    critical_hours: int = Field(2, ge=1, le=24)
    technical_hours: int = Field(8, ge=1, le=72)
    ordinary_hours: int = Field(24, ge=1, le=168)


class TicketStats(BaseModel):
    total: int
    open: int
    closed: int
    by_priority: Dict[str, int]
    by_status: Dict[str, int]
    by_product: Dict[str, int]
    sla_met_percentage: float
    avg_response_time_hours: Optional[float] = None


# R2 Presigned Upload Schemas
class PresignedUploadRequest(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(..., min_length=1, max_length=100)
    max_size_mb: Optional[int] = Field(10, ge=1, le=100)


class PresignedUploadResponse(BaseModel):
    upload_url: str
    fields: Dict[str, str]
    key: str
    expires_at: datetime