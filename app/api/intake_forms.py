"""Intake Forms API routes."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_client, get_current_agent, get_current_admin
from app.core.database import get_async_session
from app.models.intake_form import IntakeForm, IntakeFormQuestion, IntakeResponse, IntakeFormStatus, QuestionType
from app.models.ticket import Ticket
from app.schemas.intake_form import (
    IntakeFormCreate,
    IntakeFormUpdate,
    IntakeFormResponse,
    IntakeFormListResponse,
    IntakeFormPublishRequest,
    IntakeSubmissionCreate,
    IntakeSubmissionResponse,
    IntakeFormQuestionCreate,
    IntakeFormQuestionResponse,
)

router = APIRouter(prefix="/intake-forms", tags=["Intake Forms"])


# Public: Get active intake form for a product
@router.get("/product/{product}", response_model=IntakeFormResponse, summary="Get active intake form for product")
async def get_intake_form_by_product(
    product: str,
    session: AsyncSession = Depends(get_async_session),
):
    """Get the active (published) intake form for a product (public endpoint)."""
    result = await session.execute(
        select(IntakeForm).options(
            selectinload(IntakeForm.questions)
        ).where(
            IntakeForm.product == product,
            IntakeForm.status == IntakeFormStatus.ACTIVE,
            IntakeForm.is_default == True,
        )
    )
    form = result.scalar_one_or_none()
    
    if not form:
        # Fallback: any active form for this product
        result = await session.execute(
            select(IntakeForm).options(
                selectinload(IntakeForm.questions)
            ).where(
                IntakeForm.product == product,
                IntakeForm.status == IntakeFormStatus.ACTIVE,
            ).order_by(IntakeForm.version.desc())
        )
        form = result.scalar_one_or_none()
    
    if not form:
        raise HTTPException(status_code=404, detail=f"No active intake form for product: {product}")
    
    return form


# Public: Submit intake form (creates ticket)
@router.post("/submit", response_model=IntakeSubmissionResponse, status_code=status.HTTP_201_CREATED, summary="Submit intake form")
async def submit_intake_form(
    submission: IntakeSubmissionCreate,
    session: AsyncSession = Depends(get_async_session),
):
    """Submit intake form responses (public endpoint - creates ticket)."""
    # Get the form
    result = await session.execute(
        select(IntakeForm).where(IntakeForm.id == UUID(submission.form_id))
    )
    form = result.scalar_one_or_none()
    
    if not form:
        raise HTTPException(status_code=404, detail="Intake form not found")
    
    # Create intake response record
    intake_response = IntakeResponse(
        form_id=form.id,
        submitter_name=submission.submitter_name,
        submitter_email=submission.submitter_email,
        submitter_organization=submission.submitter_organization,
        submitter_contact=submission.submitter_contact,
        responses=submission.responses,
        product=form.product,
    )
    
    # Apply priority rules if defined
    if form.priority_rules:
        # Simple rule evaluation (extend as needed)
        for rule in form.priority_rules.get("rules", []):
            if _evaluate_rule(submission.responses, rule):
                intake_response.suggested_priority = rule.get("priority")
                break
    
    session.add(intake_response)
    await session.flush()
    
    # Create ticket from intake
    from app.models.ticket import Ticket, PriorityEnum, StatusEnum, SourceEnum, ProductEnum
    from app.api.tickets import calculate_sla_deadline
    
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    count = await session.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.ticket_number.like(f"TK-{today}%")
        )
    )
    ticket_number = f"TK-{today}-{count + 1:03d}"
    
    # Map product string to enum
    product_enum = ProductEnum(form.product) if form.product in [p.value for p in ProductEnum] else ProductEnum.OTHER
    priority_enum = PriorityEnum(intake_response.suggested_priority) if intake_response.suggested_priority else PriorityEnum.ORDINARY
    
    ticket = Ticket(
        ticket_number=ticket_number,
        source=SourceEnum.INTAKE_WIZARD,
        reporter_name=submission.submitter_name or "Anonymous",
        organization=submission.submitter_organization,
        contact=submission.submitter_email or submission.submitter_contact,
        product=product_enum,
        description=_build_description_from_responses(submission.responses, form.schema),
        priority=priority_enum,
        status=StatusEnum.NEW,
        intake_form_id=form.id,
        intake_responses=submission.responses,
        sla_deadline_at=calculate_sla_deadline(priority_enum, datetime.now(timezone.utc)),
    )
    
    session.add(ticket)
    await session.flush()
    
    # Link intake response to ticket
    intake_response.ticket_id = ticket.id
    
    await session.commit()
    await session.refresh(intake_response)
    
    return intake_response


# Admin/Agent: List all intake forms
@router.get("", response_model=IntakeFormListResponse, summary="List intake forms (admin/agent)")
async def list_intake_forms(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    product: Optional[str] = None,
    status: Optional[IntakeFormStatus] = None,
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """List all intake forms with pagination (agents/admins only)."""
    query = select(IntakeForm).options(selectinload(IntakeForm.questions))
    
    if product:
        query = query.where(IntakeForm.product == product)
    if status:
        query = query.where(IntakeForm.status == status)
    
    query = query.order_by(IntakeForm.product, IntakeForm.version.desc())
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await session.scalar(count_query) or 0
    
    # Pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(query)
    forms = result.scalars().all()
    
    return IntakeFormListResponse(forms=forms, total=total)


# Admin/Agent: Get intake form detail
@router.get("/{form_id}", response_model=IntakeFormResponse, summary="Get intake form detail")
async def get_intake_form(
    form_id: UUID,
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Get intake form with questions (agents/admins only)."""
    result = await session.execute(
        select(IntakeForm).options(selectinload(IntakeForm.questions))
        .where(IntakeForm.id == form_id)
    )
    form = result.scalar_one_or_none()
    
    if not form:
        raise HTTPException(status_code=404, detail="Intake form not found")
    
    return form


# Admin: Create intake form
@router.post("", response_model=IntakeFormResponse, status_code=status.HTTP_201_CREATED, summary="Create intake form (admin)")
async def create_intake_form(
    form_data: IntakeFormCreate,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_async_session),
):
    """Create new intake form (admin only)."""
    form = IntakeForm(
        product=form_data.product,
        name=form_data.name,
        description=form_data.description,
        schema=form_data.schema,
        ui_schema=form_data.ui_schema,
        priority_rules=form_data.priority_rules,
        is_default=form_data.is_default,
        require_auth=form_data.require_auth,
        allow_anonymous=form_data.allow_anonymous,
    )
    
    session.add(form)
    await session.flush()
    
    # Add questions if provided
    if form_data.questions:
        for q_data in form_data.questions:
            question = IntakeFormQuestion(
                form_id=form.id,
                question_key=q_data.question_key,
                label=q_data.label,
                help_text=q_data.help_text,
                question_type=q_data.question_type,
                is_required=q_data.is_required,
                order=q_data.order,
                options=q_data.options,
                depends_on=q_data.depends_on,
                show_when=q_data.show_when,
                min_length=q_data.min_length,
                max_length=q_data.max_length,
                pattern=q_data.pattern,
                allowed_types=q_data.allowed_types,
                max_file_size_mb=q_data.max_file_size_mb,
            )
            session.add(question)
    
    await session.commit()
    await session.refresh(form)
    
    return form


# Admin: Update intake form
@router.patch("/{form_id}", response_model=IntakeFormResponse, summary="Update intake form (admin)")
async def update_intake_form(
    form_id: UUID,
    form_data: IntakeFormUpdate,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_async_session),
):
    """Update intake form (admin only)."""
    result = await session.execute(
        select(IntakeForm).options(selectinload(IntakeForm.questions))
        .where(IntakeForm.id == form_id)
    )
    form = result.scalar_one_or_none()
    
    if not form:
        raise HTTPException(status_code=404, detail="Intake form not found")
    
    # Update fields
    update_data = form_data.model_dump(exclude_unset=True, exclude={"questions"})
    for field, value in update_data.items():
        setattr(form, field, value)
    
    form.updated_at = datetime.now(timezone.utc)
    
    # Update questions if provided
    if form_data.questions is not None:
        # Delete existing questions
        for q in form.questions:
            await session.delete(q)
        
        # Add new questions
        for q_data in form_data.questions:
            question = IntakeFormQuestion(
                form_id=form.id,
                question_key=q_data.question_key,
                label=q_data.label,
                help_text=q_data.help_text,
                question_type=q_data.question_type,
                is_required=q_data.is_required,
                order=q_data.order,
                options=q_data.options,
                depends_on=q_data.depends_on,
                show_when=q_data.show_when,
                min_length=q_data.min_length,
                max_length=q_data.max_length,
                pattern=q_data.pattern,
                allowed_types=q_data.allowed_types,
                max_file_size_mb=q_data.max_file_size_mb,
            )
            session.add(question)
    
    await session.commit()
    await session.refresh(form)
    
    return form


# Admin: Publish intake form
@router.post("/{form_id}/publish", response_model=IntakeFormResponse, summary="Publish intake form (admin)")
async def publish_intake_form(
    form_id: UUID,
    publish_data: IntakeFormPublishRequest,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_async_session),
):
    """Publish intake form (admin only)."""
    result = await session.execute(
        select(IntakeForm).where(IntakeForm.id == form_id)
    )
    form = result.scalar_one_or_none()
    
    if not form:
        raise HTTPException(status_code=404, detail="Intake form not found")
    
    if publish_data.version:
        form.version = publish_data.version
    
    form.status = IntakeFormStatus.ACTIVE
    form.published_at = datetime.now(timezone.utc)
    form.updated_at = datetime.now(timezone.utc)
    
    # If this is default, unset other defaults for same product
    if form.is_default:
        await session.execute(
            update(IntakeForm)
            .where(
                IntakeForm.product == form.product,
                IntakeForm.id != form.id,
                IntakeForm.is_default == True
            )
            .values(is_default=False)
        )
    
    await session.commit()
    await session.refresh(form)
    
    return form


# Admin: Archive intake form
@router.post("/{form_id}/archive", response_model=IntakeFormResponse, summary="Archive intake form (admin)")
async def archive_intake_form(
    form_id: UUID,
    admin: User = Depends(get_current_admin),
    session: AsyncSession = Depends(get_async_session),
):
    """Archive intake form (admin only)."""
    result = await session.execute(
        select(IntakeForm).where(IntakeForm.id == form_id)
    )
    form = result.scalar_one_or_none()
    
    if not form:
        raise HTTPException(status_code=404, detail="Intake form not found")
    
    form.status = IntakeFormStatus.ARCHIVED
    form.updated_at = datetime.now(timezone.utc)
    
    await session.commit()
    await session.refresh(form)
    
    return form


# Helper functions
def _evaluate_rule(responses: dict, rule: dict) -> bool:
    """Evaluate a priority rule against responses."""
    conditions = rule.get("conditions", {})
    for key, expected in conditions.items():
        if responses.get(key) != expected:
            return False
    return True


def _build_description_from_responses(responses: dict, schema: dict) -> str:
    """Build human-readable description from intake responses."""
    lines = []
    for key, value in responses.items():
        # Find label from schema
        prop = schema.get("properties", {}).get(key, {})
        label = prop.get("title", key.replace("_", " ").title())
        lines.append(f"{label}: {value}")
    return "\n".join(lines)


# Imports needed
from datetime import datetime, timezone
from sqlalchemy import func, update