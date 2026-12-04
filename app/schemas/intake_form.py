"""Intake Form Pydantic schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from app.models.intake_form import IntakeFormStatus, QuestionType


class IntakeFormQuestionBase(BaseModel):
    question_key: str = Field(..., min_length=1, max_length=100)
    label: str = Field(..., min_length=1, max_length=255)
    help_text: Optional[str] = None
    question_type: QuestionType = QuestionType.TEXT
    is_required: bool = True
    order: int = 0
    options: Optional[List[Dict[str, Any]]] = None
    depends_on: Optional[str] = None
    show_when: Optional[Dict[str, Any]] = None
    min_length: Optional[int] = Field(None, ge=0)
    max_length: Optional[int] = Field(None, ge=0)
    pattern: Optional[str] = None
    allowed_types: Optional[List[str]] = None
    max_file_size_mb: Optional[int] = Field(None, ge=1)


class IntakeFormQuestionCreate(IntakeFormQuestionBase):
    pass


class IntakeFormQuestionUpdate(IntakeFormQuestionBase):
    question_key: Optional[str] = Field(None, min_length=1, max_length=100)
    label: Optional[str] = Field(None, min_length=1, max_length=255)


class IntakeFormQuestionResponse(IntakeFormQuestionBase):
    id: str
    form_id: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class IntakeFormBase(BaseModel):
    product: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    schema: Dict[str, Any]
    ui_schema: Optional[Dict[str, Any]] = None
    priority_rules: Optional[Dict[str, Any]] = None
    is_default: bool = False
    require_auth: bool = False
    allow_anonymous: bool = True


class IntakeFormCreate(IntakeFormBase):
    questions: Optional[List[IntakeFormQuestionCreate]] = None


class IntakeFormUpdate(BaseModel):
    product: Optional[str] = Field(None, min_length=1, max_length=100)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    schema: Optional[Dict[str, Any]] = None
    ui_schema: Optional[Dict[str, Any]] = None
    priority_rules: Optional[Dict[str, Any]] = None
    is_default: Optional[bool] = None
    require_auth: Optional[bool] = None
    allow_anonymous: Optional[bool] = None
    status: Optional[IntakeFormStatus] = None
    questions: Optional[List[IntakeFormQuestionCreate]] = None


class IntakeFormResponse(IntakeFormBase):
    id: str
    version: int
    status: IntakeFormStatus
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
    questions: List[IntakeFormQuestionResponse] = []
    
    model_config = ConfigDict(from_attributes=True)


class IntakeFormListResponse(BaseModel):
    forms: List[IntakeFormResponse]
    total: int


class IntakeFormPublishRequest(BaseModel):
    version: Optional[int] = None


class IntakeSubmissionBase(BaseModel):
    form_id: str
    submitter_name: Optional[str] = Field(None, max_length=255)
    submitter_email: Optional[str] = None
    submitter_organization: Optional[str] = Field(None, max_length=255)
    submitter_contact: Optional[str] = Field(None, max_length=255)
    responses: Dict[str, Any]


class IntakeSubmissionCreate(IntakeSubmissionBase):
    pass


class IntakeSubmissionResponse(IntakeSubmissionBase):
    id: str
    ticket_id: Optional[int] = None
    suggested_priority: Optional[str] = None
    product: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class IntakeFormSchema(BaseModel):
    """JSON Schema for intake form."""
    type: str = "object"
    properties: Dict[str, Any]
    required: List[str] = []
    dependencies: Optional[Dict[str, Any]] = None


class IntakeFormUISchema(BaseModel):
    """UI Schema for intake form (layout, conditional logic)."""
    type: str = "object"
    properties: Dict[str, Any]
    conditionals: Optional[List[Dict[str, Any]]] = None