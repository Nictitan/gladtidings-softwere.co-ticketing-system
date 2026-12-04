"""Tickets API routes."""
from datetime import datetime, timezone, timedelta
from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_client, get_current_agent, get_current_admin
from app.core.database import get_async_session
from app.models.ticket import Ticket, TicketComment, Attachment, PriorityEnum, StatusEnum, SourceEnum, ProductEnum
from app.models.user import User, UserRole
from app.schemas.ticket import (
    TicketCreate,
    TicketCreateInternal,
    TicketUpdate,
    TicketStatusUpdate,
    TicketAssignRequest,
    TicketPriorityUpdate,
    TicketResponse,
    TicketDetailResponse,
    TicketListResponse,
    TicketCommentCreate,
    TicketCommentResponse,
    AttachmentResponse,
    SLAConfig,
    TicketStats,
)

router = APIRouter(prefix="/tickets", tags=["Tickets"])


# SLA Configuration
SLA_HOURS = {
    PriorityEnum.CRITICAL: 2,
    PriorityEnum.TECHNICAL: 8,
    PriorityEnum.ORDINARY: 24,
}


def calculate_sla_deadline(priority: PriorityEnum, created_at: datetime) -> datetime:
    """Calculate SLA deadline based on priority."""
    hours = SLA_HOURS.get(priority, 24)
    return created_at + timedelta(hours=hours)


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED, summary="Create ticket (client)")
async def create_ticket(
    ticket_data: TicketCreate,
    client: User = Depends(get_current_client),
    session: AsyncSession = Depends(get_async_session),
):
    """Create a new ticket from client intake."""
    # Generate ticket number
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    count = await session.scalar(
        select(func.count(Ticket.id)).where(
            Ticket.ticket_number.like(f"TK-{today}%")
        )
    )
    ticket_number = f"TK-{today}-{count + 1:03d}"
    
    # Calculate SLA deadline
    sla_deadline = calculate_sla_deadline(ticket_data.priority, datetime.now(timezone.utc))
    
    ticket = Ticket(
        ticket_number=ticket_number,
        source=ticket_data.source,
        reporter_name=ticket_data.reporter_name,
        organization=ticket_data.organization or client.organization,
        contact=ticket_data.contact or client.email,
        product=ticket_data.product,
        description=ticket_data.description,
        priority=ticket_data.priority,
        status=StatusEnum.NEW,
        client_id=client.id,
        sla_deadline_at=sla_deadline,
        intake_form_id=UUID(ticket_data.intake_form_id) if ticket_data.intake_form_id else None,
        intake_responses=ticket_data.intake_responses,
    )
    
    session.add(ticket)
    await session.commit()
    await session.refresh(ticket)
    
    return ticket


@router.get("", response_model=TicketListResponse, summary="List tickets (with filters)")
async def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[StatusEnum] = None,
    priority: Optional[PriorityEnum] = None,
    product: Optional[ProductEnum] = None,
    assigned_agent_id: Optional[UUID] = None,
    client: Optional[User] = Depends(get_current_client),
    agent: Optional[User] = Depends(get_current_agent),
    admin: Optional[User] = Depends(get_current_admin),
    session: AsyncSession = Depends(get_async_session),
):
    """List tickets with pagination and filters. Clients see own tickets; agents see all."""
    # Determine user and access level
    current_user = client or agent or admin
    is_agent = agent is not None or admin is not None
    
    # Build query
    query = select(Ticket).options(
        selectinload(Ticket.client),
        selectinload(Ticket.assigned_agent),
    )
    
    # Client filter: only own tickets
    if client:
        query = query.where(Ticket.client_id == client.id)
    
    # Filters
    if status:
        query = query.where(Ticket.status == status)
    if priority:
        query = query.where(Ticket.priority == priority)
    if product:
        query = query.where(Ticket.product == product)
    if assigned_agent_id and is_agent:
        query = query.where(Ticket.assigned_agent_id == assigned_agent_id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await session.scalar(count_query) or 0
    
    # Pagination
    query = query.order_by(Ticket.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(query)
    tickets = result.scalars().all()
    
    return TicketListResponse(
        tickets=tickets,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/stats", response_model=TicketStats, summary="Get ticket statistics")
async def get_ticket_stats(
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Get ticket statistics (agents only)."""
    # Total counts
    total = await session.scalar(select(func.count(Ticket.id))) or 0
    open_count = await session.scalar(
        select(func.count(Ticket.id)).where(Ticket.status != StatusEnum.CLOSED)
    ) or 0
    closed = await session.scalar(
        select(func.count(Ticket.id)).where(Ticket.status == StatusEnum.CLOSED)
    ) or 0
    
    # By priority
    by_priority = {}
    for priority in PriorityEnum:
        count = await session.scalar(
            select(func.count(Ticket.id)).where(Ticket.priority == priority)
        )
        by_priority[priority.value] = count or 0
    
    # By status
    by_status = {}
    for status_enum in StatusEnum:
        count = await session.scalar(
            select(func.count(Ticket.id)).where(Ticket.status == status_enum)
        )
        by_status[status_enum.value] = count or 0
    
    # By product
    by_product = {}
    for product in ProductEnum:
        count = await session.scalar(
            select(func.count(Ticket.id)).where(Ticket.product == product)
        )
        by_product[product.value] = count or 0
    
    # SLA met percentage
    replied = await session.scalar(
        select(func.count(Ticket.id)).where(Ticket.first_reply_at.is_not(None))
    ) or 0
    sla_met = await session.scalar(
        select(func.count(Ticket.id)).where(
            and_(Ticket.first_reply_at.is_not(None), Ticket.sla_met == True)
        )
    ) or 0
    sla_pct = (sla_met / replied * 100) if replied > 0 else 0
    
    # Avg response time
    avg_response = await session.scalar(
        select(func.avg(
            func.extract('epoch', Ticket.first_reply_at - Ticket.created_at) / 3600
        )).where(Ticket.first_reply_at.is_not(None))
    )
    
    return TicketStats(
        total=total,
        open=open_count,
        closed=closed,
        by_priority=by_priority,
        by_status=by_status,
        by_product=by_product,
        sla_met_percentage=round(sla_pct, 1),
        avg_response_time_hours=round(avg_response, 1) if avg_response else None,
    )


@router.get("/{ticket_id}", response_model=TicketDetailResponse, summary="Get ticket detail")
async def get_ticket(
    ticket_id: int,
    client: Optional[User] = Depends(get_current_client),
    agent: Optional[User] = Depends(get_current_agent),
    admin: Optional[User] = Depends(get_current_admin),
    session: AsyncSession = Depends(get_async_session),
):
    """Get ticket detail with comments, attachments, audit logs."""
    current_user = client or agent or admin
    is_agent = agent is not None or admin is not None
    
    query = select(Ticket).options(
        selectinload(Ticket.client),
        selectinload(Ticket.assigned_agent),
        selectinload(Ticket.comments).selectinload(TicketComment.author),
        selectinload(Ticket.attachments).selectinload(Attachment.uploaded_by),
        selectinload(Ticket.audit_logs).selectinload(AuditLog.user),
    ).where(Ticket.id == ticket_id)
    
    # Client can only see own tickets
    if client:
        query = query.where(Ticket.client_id == client.id)
    
    result = await session.execute(query)
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse, summary="Update ticket")
async def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Update ticket (agents only)."""
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Track changes for audit log
    changes = []
    for field, value in ticket_data.model_dump(exclude_unset=True).items():
        old_value = getattr(ticket, field)
        if old_value != value:
            changes.append({
                "field": field,
                "old_value": str(old_value) if old_value is not None else None,
                "new_value": str(value) if value is not None else None,
            })
            setattr(ticket, field, value)
    
    # Handle status changes
    if "status" in ticket_data.model_dump(exclude_unset=True):
        new_status = ticket_data.status
        if new_status == StatusEnum.IN_PROGRESS and not ticket.first_reply_at:
            ticket.first_reply_at = datetime.now(timezone.utc)
            ticket.sla_met = ticket.first_reply_at <= ticket.sla_deadline_at
        elif new_status == StatusEnum.CLOSED and not ticket.closed_at:
            ticket.closed_at = datetime.now(timezone.utc)
    
    # Handle assignment
    if "assigned_agent_id" in ticket_data.model_dump(exclude_unset=True):
        if ticket_data.assigned_agent_id:
            ticket.assigned_agent_id = UUID(ticket_data.assigned_agent_id)
    
    ticket.updated_at = datetime.now(timezone.utc)
    
    # Add audit logs
    for change in changes:
        audit = AuditLog(
            ticket_id=ticket.id,
            user_id=agent.id,
            action="updated",
            field=change["field"],
            old_value=change["old_value"],
            new_value=change["new_value"],
        )
        session.add(audit)
    
    await session.commit()
    await session.refresh(ticket)
    
    return ticket


@router.patch("/{ticket_id}/status", response_model=TicketResponse, summary="Update ticket status")
async def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Update ticket status (agents only)."""
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    old_status = ticket.status
    ticket.status = status_data.status
    ticket.updated_at = datetime.now(timezone.utc)
    
    # Auto-set timestamps
    if status_data.status == StatusEnum.IN_PROGRESS and not ticket.first_reply_at:
        ticket.first_reply_at = datetime.now(timezone.utc)
        ticket.sla_met = ticket.first_reply_at <= ticket.sla_deadline_at
    elif status_data.status == StatusEnum.CLOSED and not ticket.closed_at:
        ticket.closed_at = datetime.now(timezone.utc)
    
    # Audit log
    audit = AuditLog(
        ticket_id=ticket.id,
        user_id=agent.id,
        action="status_changed",
        field="status",
        old_value=old_status.value,
        new_value=status_data.status.value,
    )
    session.add(audit)
    
    await session.commit()
    await session.refresh(ticket)
    
    return ticket


@router.post("/{ticket_id}/assign", response_model=TicketResponse, summary="Assign ticket to agent")
async def assign_ticket(
    ticket_id: int,
    assign_data: TicketAssignRequest,
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Assign or reassign ticket (agents only)."""
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    old_agent_id = ticket.assigned_agent_id
    if assign_data.assigned_agent_id:
        ticket.assigned_agent_id = UUID(assign_data.assigned_agent_id)
    else:
        # "Assign to me"
        ticket.assigned_agent_id = agent.id
    
    ticket.updated_at = datetime.now(timezone.utc)
    
    # Audit log
    audit = AuditLog(
        ticket_id=ticket.id,
        user_id=agent.id,
        action="assigned",
        field="assigned_agent_id",
        old_value=str(old_agent_id) if old_agent_id else None,
        new_value=str(ticket.assigned_agent_id) if ticket.assigned_agent_id else None,
    )
    session.add(audit)
    
    await session.commit()
    await session.refresh(ticket)
    
    return ticket


@router.post("/{ticket_id}/claim", response_model=TicketResponse, summary="Claim ticket (assign to me)")
async def claim_ticket(
    ticket_id: int,
    agent: User = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Claim unassigned ticket (assign to me)."""
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if ticket.assigned_agent_id:
        raise HTTPException(
            status_code=400,
            detail="Ticket already assigned",
        )
    
    ticket.assigned_agent_id = agent.id
    ticket.updated_at = datetime.now(timezone.utc)
    
    # Auto-move to in progress if new
    if ticket.status == StatusEnum.NEW:
        ticket.status = StatusEnum.IN_PROGRESS
        if not ticket.first_reply_at:
            ticket.first_reply_at = datetime.now(timezone.utc)
            ticket.sla_met = ticket.first_reply_at <= ticket.sla_deadline_at
    
    audit = AuditLog(
        ticket_id=ticket.id,
        user_id=agent.id,
        action="claimed",
        field="assigned_agent_id",
        old_value=None,
        new_value=str(agent.id),
    )
    session.add(audit)
    
    await session.commit()
    await session.refresh(ticket)
    
    return ticket


# Comments
@router.post("/{ticket_id}/comments", response_model=TicketCommentResponse, status_code=status.HTTP_201_CREATED, summary="Add comment")
async def add_comment(
    ticket_id: int,
    comment_data: TicketCommentCreate,
    client: Optional[User] = Depends(get_current_client),
    agent: Optional[User] = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Add comment to ticket."""
    current_user = client or agent
    is_agent = agent is not None
    
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Client can only comment on own tickets
    if client and ticket.client_id != client.id:
        raise HTTPException(status_code=403, detail="Not your ticket")
    
    comment = TicketComment(
        ticket_id=ticket_id,
        author_id=current_user.id,
        content=comment_data.content,
        is_internal=comment_data.is_internal and is_agent,  # Only agents can make internal notes
    )
    
    session.add(comment)
    
    # If client replies and ticket is new, move to in progress
    if client and ticket.status == StatusEnum.NEW:
        ticket.status = StatusEnum.IN_PROGRESS
        if not ticket.first_reply_at:
            ticket.first_reply_at = datetime.now(timezone.utc)
            ticket.sla_met = ticket.first_reply_at <= ticket.sla_deadline_at
    
    ticket.updated_at = datetime.now(timezone.utc)
    
    await session.commit()
    await session.refresh(comment)
    
    return comment


@router.get("/{ticket_id}/comments", response_model=List[TicketCommentResponse], summary="Get ticket comments")
async def get_comments(
    ticket_id: int,
    include_internal: bool = False,
    client: Optional[User] = Depends(get_current_client),
    agent: Optional[User] = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Get ticket comments."""
    current_user = client or agent
    is_agent = agent is not None
    
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Client can only see own tickets
    if client and ticket.client_id != client.id:
        raise HTTPException(status_code=403, detail="Not your ticket")
    
    query = select(TicketComment).options(
        selectinload(TicketComment.author)
    ).where(TicketComment.ticket_id == ticket_id)
    
    # Clients cannot see internal notes
    if client and not is_agent:
        query = query.where(TicketComment.is_internal == False)
    
    query = query.order_by(TicketComment.created_at.asc())
    result = await session.execute(query)
    comments = result.scalars().all()
    
    return comments


# Attachments (placeholder - R2 integration needed)
@router.post("/{ticket_id}/attachments", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED, summary="Upload attachment")
async def upload_attachment(
    ticket_id: int,
    # file: UploadFile = File(...),  # Will implement with R2 presigned URLs
    client: Optional[User] = Depends(get_current_client),
    agent: Optional[User] = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Upload attachment to ticket (R2 presigned URL flow)."""
    raise HTTPException(status_code=501, detail="R2 presigned URL upload not yet implemented")


@router.get("/{ticket_id}/attachments", response_model=List[AttachmentResponse], summary="Get ticket attachments")
async def get_attachments(
    ticket_id: int,
    client: Optional[User] = Depends(get_current_client),
    agent: Optional[User] = Depends(get_current_agent),
    session: AsyncSession = Depends(get_async_session),
):
    """Get ticket attachments."""
    current_user = client or agent
    
    result = await session.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if client and ticket.client_id != client.id:
        raise HTTPException(status_code=403, detail="Not your ticket")
    
    result = await session.execute(
        select(Attachment).options(selectinload(Attachment.uploaded_by))
        .where(Attachment.ticket_id == ticket_id)
        .order_by(Attachment.created_at.desc())
    )
    attachments = result.scalars().all()
    
    return attachments