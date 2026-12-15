"""Email service using Resend."""
import os
import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass

import httpx

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


@dataclass
class EmailTemplate:
    """Email template with subject and body."""
    subject: str
    html_body: str
    text_body: str


class ResendEmailService:
    """Resend email service for transactional emails."""
    
    def __init__(self):
        self.api_key = settings.RESEND_API_KEY
        self.from_email = settings.EMAIL_FROM
        self.from_name = settings.EMAIL_FROM_NAME
        self.base_url = "https://api.resend.com"
        self._client: Optional[httpx.AsyncClient] = None
    
    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=30.0,
            )
        return self._client
    
    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def send_email(
        self,
        to: List[str],
        subject: str,
        html_body: str,
        text_body: Optional[str] = None,
        reply_to: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send an email via Resend API."""
        if not self.api_key:
            logger.warning("RESEND_API_KEY not configured, skipping email send")
            return {"success": False, "error": "Email service not configured"}
        
        payload = {
            "from": f"{self.from_name} <{self.from_email}>",
            "to": to,
            "subject": subject,
            "html": html_body,
        }
        
        if text_body:
            payload["text"] = text_body
        if reply_to:
            payload["reply_to"] = reply_to
        
        try:
            response = await self.client.post("/emails", json=payload)
            response.raise_for_status()
            result = response.json()
            logger.info(f"Email sent successfully: {result.get('id')}")
            return {"success": True, "id": result.get("id")}
        except httpx.HTTPStatusError as e:
            logger.error(f"Resend API error: {e.response.status_code} - {e.response.text}")
            return {"success": False, "error": f"API error: {e.response.status_code}", "details": e.response.text}
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return {"success": False, "error": str(e)}


# Global email service instance
email_service = ResendEmailService()


# --- Template Functions ---

def render_template(template_name: str, context: Dict[str, Any]) -> EmailTemplate:
    """Render email template with context."""
    templates = {
        "ticket_created": _ticket_created_template,
        "ticket_assigned": _ticket_assigned_template,
        "ticket_status_changed": _ticket_status_changed_template,
        "ticket_replied": _ticket_replied_template,
        "ticket_resolved": _ticket_resolved_template,
        "password_reset": _password_reset_template,
        "email_verification": _email_verification_template,
        "weekly_digest": _weekly_digest_template,
    }
    
    if template_name not in templates:
        raise ValueError(f"Unknown template: {template_name}")
    
    return templates[template_name](context)


def _ticket_created_template(ctx: Dict[str, Any]) -> EmailTemplate:
    ticket_number = ctx.get("ticket_number", "N/A")
    product = ctx.get("product", "N/A")
    priority = ctx.get("priority", "N/A")
    description = ctx.get("description", "")
    portal_url = ctx.get("portal_url", "")
    
    subject = f"Ticket Created: {ticket_number} - {product}"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">🎫 New Ticket Created</h1>
            <p style="color: #bfdbfe; margin: 10px 0 0;">Your support request has been received</p>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <div style="background: #f3f4f6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <h2 style="margin: 0 0 16px; font-size: 18px; color: #111827;">Ticket Details</h2>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr><td style="padding: 8px 0; color: #6b7280; font-weight: 500;">Ticket Number</td><td style="padding: 8px 0; font-weight: 600; font-family: monospace;">{ticket_number}</td></tr>
                    <tr><td style="padding: 8px 0; color: #6b7280; font-weight: 500;">Product</td><td style="padding: 8px 0;">{product}</td></tr>
                    <tr><td style="padding: 8px 0; color: #6b7280; font-weight: 500;">Priority</td><td style="padding: 8px 0;"><span style="background: #dbeafe; color: #1e40af; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600;">{priority}</span></td></tr>
                </table>
            </div>
            
            <div style="margin-bottom: 20px;">
                <h3 style="margin: 0 0 8px; font-size: 16px; color: #111827;">Description</h3>
                <p style="margin: 0; background: #f9fafb; padding: 16px; border-radius: 8px; white-space: pre-wrap;">{description}</p>
            </div>
            
            <div style="text-align: center; margin-top: 30px;">
                <a href="{portal_url}/tickets/{ctx.get('ticket_id', '')}" style="display: inline-block; background: #1e40af; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">View Ticket</a>
            </div>
            
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">
                Gladtidings Help Desk · <a href="{portal_url}" style="color: #1e40af;">support.gladtidings-software.co</a>
            </p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    New Ticket Created: {ticket_number}
    
    Product: {product}
    Priority: {priority}
    
    Description:
    {description}
    
    View your ticket: {portal_url}/tickets/{ctx.get('ticket_id', '')}
    
    ---
    Gladtidings Help Desk
    {portal_url}
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _ticket_assigned_template(ctx: Dict[str, Any]) -> EmailTemplate:
    ticket_number = ctx.get("ticket_number", "N/A")
    agent_name = ctx.get("agent_name", "Support Team")
    portal_url = ctx.get("portal_url", "")
    ticket_id = ctx.get("ticket_id", "")
    
    subject = f"Ticket Assigned: {ticket_number}"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #059669 0%, #10b981 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">✅ Ticket Assigned</h1>
            <p style="color: #a7f3d0; margin: 10px 0 0;">An agent has been assigned to your ticket</p>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 16px;">Your ticket <strong style="font-family: monospace;">{ticket_number}</strong> has been assigned to <strong>{agent_name}</strong>.</p>
            <p style="margin: 0 0 24px;">They will review your request and respond within the SLA timeframe for your ticket's priority level.</p>
            <div style="text-align: center;">
                <a href="{portal_url}/tickets/{ticket_id}" style="display: inline-block; background: #059669; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">View Ticket</a>
            </div>
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    Ticket Assigned: {ticket_number}
    
    Your ticket has been assigned to {agent_name}.
    View ticket: {portal_url}/tickets/{ticket_id}
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _ticket_status_changed_template(ctx: Dict[str, Any]) -> EmailTemplate:
    ticket_number = ctx.get("ticket_number", "N/A")
    old_status = ctx.get("old_status", "")
    new_status = ctx.get("new_status", "")
    portal_url = ctx.get("portal_url", "")
    ticket_id = ctx.get("ticket_id", "")
    
    status_colors = {
        "New": "#6b7280",
        "In progress": "#3b82f6",
        "Parked (waiting for information)": "#f59e0b",
        "Escalated": "#8b5cf6",
        "Closed": "#10b981",
    }
    color = status_colors.get(new_status, "#6b7280")
    
    subject = f"Ticket Status Update: {ticket_number} → {new_status}"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, {color} 0%, {color}dd 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">📋 Status Update</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 10px 0 0;">Your ticket status has changed</p>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 16px;">Ticket <strong style="font-family: monospace;">{ticket_number}</strong> status changed:</p>
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 24px; flex-wrap: wrap;">
                <span style="background: #f3f4f6; color: #6b7280; padding: 6px 12px; border-radius: 20px; font-size: 14px;">{old_status}</span>
                <span style="color: #9ca3af;">→</span>
                <span style="background: {color}20; color: {color}; padding: 6px 12px; border-radius: 20px; font-size: 14px; font-weight: 600;">{new_status}</span>
            </div>
            <div style="text-align: center;">
                <a href="{portal_url}/tickets/{ticket_id}" style="display: inline-block; background: {color}; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">View Ticket</a>
            </div>
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    Ticket Status Update: {ticket_number}
    
    Status changed from {old_status} to {new_status}.
    View ticket: {portal_url}/tickets/{ticket_id}
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _ticket_replied_template(ctx: Dict[str, Any]) -> EmailTemplate:
    ticket_number = ctx.get("ticket_number", "N/A")
    author_name = ctx.get("author_name", "Support Team")
    author_role = ctx.get("author_role", "agent")
    content = ctx.get("content", "")
    portal_url = ctx.get("portal_url", "")
    ticket_id = ctx.get("ticket_id", "")
    is_internal = ctx.get("is_internal", False)
    
    if is_internal:
        return EmailTemplate(subject="", html_body="", text_body="")  # Don't send for internal notes
    
    role_label = "Agent" if author_role == "agent" else "You"
    
    subject = f"New Reply on Ticket: {ticket_number}"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">💬 New Reply</h1>
            <p style="color: #bfdbfe; margin: 10px 0 0;">{role_label} replied to your ticket</p>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 16px;"><strong>{author_name}</strong> replied to ticket <strong style="font-family: monospace;">{ticket_number}</strong>:</p>
            <div style="background: #f9fafb; border-left: 4px solid #1e40af; padding: 16px; margin-bottom: 24px; border-radius: 0 8px 8px 0;">
                <p style="margin: 0; white-space: pre-wrap;">{content}</p>
            </div>
            <div style="text-align: center;">
                <a href="{portal_url}/tickets/{ticket_id}" style="display: inline-block; background: #1e40af; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">View Reply</a>
            </div>
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    New Reply on Ticket: {ticket_number}
    
    {author_name} replied:
    {content}
    
    View reply: {portal_url}/tickets/{ticket_id}
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _ticket_resolved_template(ctx: Dict[str, Any]) -> EmailTemplate:
    ticket_number = ctx.get("ticket_number", "N/A")
    cause = ctx.get("cause", "")
    portal_url = ctx.get("portal_url", "")
    ticket_id = ctx.get("ticket_id", "")
    feedback_url = ctx.get("feedback_url", "")
    
    subject = f"Ticket Resolved: {ticket_number}"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #059669 0%, #10b981 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">✅ Ticket Resolved</h1>
            <p style="color: #a7f3d0; margin: 10px 0 0;">Your issue has been resolved</p>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 16px;">Ticket <strong style="font-family: monospace;">{ticket_number}</strong> has been marked as resolved.</p>
            
            <div style="background: #f0fdf4; border-radius: 8px; padding: 20px; margin-bottom: 24px;">
                <h3 style="margin: 0 0 12px; font-size: 16px; color: #166534;">Resolution</h3>
                <p style="margin: 0; white-space: pre-wrap;">{cause}</p>
            </div>
            
            <div style="text-align: center; margin-bottom: 16px;">
                <a href="{portal_url}/tickets/{ticket_id}" style="display: inline-block; background: #059669; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600; margin-right: 12px;">View Ticket</a>
                <a href="{feedback_url}" style="display: inline-block; background: white; color: #059669; border: 2px solid #059669; padding: 12px 24px; border-radius: 8px; text-decoration: none; font-weight: 600;">Give Feedback</a>
            </div>
            
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    Ticket Resolved: {ticket_number}
    
    Resolution:
    {cause}
    
    View ticket: {portal_url}/tickets/{ticket_id}
    Give feedback: {feedback_url}
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _password_reset_template(ctx: Dict[str, Any]) -> EmailTemplate:
    reset_url = ctx.get("reset_url", "")
    user_name = ctx.get("user_name", "User")
    
    subject = "Reset Your Password - Gladtidings Help Desk"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">🔐 Password Reset</h1>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 16px;">Hi {user_name},</p>
            <p style="margin: 0 0 24px;">You requested a password reset. Click the button below to create a new password:</p>
            <div style="text-align: center; margin-bottom: 24px;">
                <a href="{reset_url}" style="display: inline-block; background: #1e40af; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">Reset Password</a>
            </div>
            <p style="margin: 0 0 16px; color: #6b7280; font-size: 14px;">This link expires in 1 hour. If you didn't request this, please ignore this email.</p>
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    Password Reset
    
    Hi {user_name},
    
    You requested a password reset. Visit this link to create a new password:
    {reset_url}
    
    This link expires in 1 hour. If you didn't request this, please ignore this email.
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _email_verification_template(ctx: Dict[str, Any]) -> EmailTemplate:
    verify_url = ctx.get("verify_url", "")
    user_name = ctx.get("user_name", "User")
    
    subject = "Verify Your Email - Gladtidings Help Desk"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">✉️ Verify Your Email</h1>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 16px;">Hi {user_name},</p>
            <p style="margin: 0 0 24px;">Welcome to Gladtidings Help Desk! Please verify your email address to activate your account:</p>
            <div style="text-align: center; margin-bottom: 24px;">
                <a href="{verify_url}" style="display: inline-block; background: #1e40af; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">Verify Email</a>
            </div>
            <p style="margin: 0 0 16px; color: #6b7280; font-size: 14px;">This link expires in 24 hours.</p>
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    Verify Your Email
    
    Hi {user_name},
    
    Welcome to Gladtidings Help Desk! Please verify your email address:
    {verify_url}
    
    This link expires in 24 hours.
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


def _weekly_digest_template(ctx: Dict[str, Any]) -> EmailTemplate:
    agent_name = ctx.get("agent_name", "Agent")
    stats = ctx.get("stats", {})
    portal_url = ctx.get("portal_url", "")
    
    subject = f"Weekly Digest - {stats.get('week_start', 'This Week')}"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1f2937; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); padding: 30px; border-radius: 12px 12px 0 0;">
            <h1 style="color: white; margin: 0; font-size: 24px;">📊 Weekly Digest</h1>
            <p style="color: #bfdbfe; margin: 10px 0 0;">Week of {stats.get('week_start', 'N/A')}</p>
        </div>
        <div style="background: white; border: 1px solid #e5e7eb; border-top: none; padding: 30px; border-radius: 0 0 12px 12px;">
            <p style="margin: 0 0 24px;">Hi {agent_name}, here's your weekly summary:</p>
            
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; margin-bottom: 24px;">
                <div style="background: #f3f4f6; border-radius: 8px; padding: 20px; text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #1e40af;">{stats.get('open_tickets', 0)}</div>
                    <div style="color: #6b7280; font-size: 14px;">Open Tickets</div>
                </div>
                <div style="background: #f3f4f6; border-radius: 8px; padding: 20px; text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #059669;">{stats.get('closed_tickets', 0)}</div>
                    <div style="color: #6b7280; font-size: 14px;">Closed This Week</div>
                </div>
                <div style="background: #f3f4f6; border-radius: 8px; padding: 20px; text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #f59e0b;">{stats.get('sla_risk', 0)}</div>
                    <div style="color: #6b7280; font-size: 14px;">SLA at Risk</div>
                </div>
                <div style="background: #f3f4f6; border-radius: 8px; padding: 20px; text-align: center;">
                    <div style="font-size: 32px; font-weight: 700; color: #8b5cf6;">{stats.get('avg_response_hours', 0)}h</div>
                    <div style="color: #6b7280; font-size: 14px;">Avg Response Time</div>
                </div>
            </div>
            
            <div style="text-align: center;">
                <a href="{portal_url}/agent" style="display: inline-block; background: #1e40af; color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: 600;">View Dashboard</a>
            </div>
            
            <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
            <p style="margin: 0; color: #9ca3af; font-size: 14px; text-align: center;">Gladtidings Help Desk</p>
        </div>
    </body>
    </html>
    """
    
    text = f"""
    Weekly Digest - Week of {stats.get('week_start', 'N/A')}
    
    Hi {agent_name},
    
    Open Tickets: {stats.get('open_tickets', 0)}
    Closed This Week: {stats.get('closed_tickets', 0)}
    SLA at Risk: {stats.get('sla_risk', 0)}
    Avg Response Time: {stats.get('avg_response_hours', 0)}h
    
    View Dashboard: {portal_url}/agent
    
    ---
    Gladtidings Help Desk
    """
    
    return EmailTemplate(subject=subject, html_body=html, text_body=text)


# --- High-level send functions ---

async def send_ticket_created_email(
    to_email: str,
    ticket_number: str,
    product: str,
    priority: str,
    description: str,
    ticket_id: int,
    portal_url: str,
) -> Dict[str, Any]:
    """Send ticket created notification to client."""
    ctx = {
        "ticket_number": ticket_number,
        "product": product,
        "priority": priority,
        "description": description,
        "ticket_id": ticket_id,
        "portal_url": portal_url,
    }
    template = render_template("ticket_created", ctx)
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_ticket_assigned_email(
    to_email: str,
    ticket_number: str,
    agent_name: str,
    ticket_id: int,
    portal_url: str,
) -> Dict[str, Any]:
    """Send ticket assigned notification to client."""
    ctx = {
        "ticket_number": ticket_number,
        "agent_name": agent_name,
        "ticket_id": ticket_id,
        "portal_url": portal_url,
    }
    template = render_template("ticket_assigned", ctx)
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_ticket_status_changed_email(
    to_email: str,
    ticket_number: str,
    old_status: str,
    new_status: str,
    ticket_id: int,
    portal_url: str,
) -> Dict[str, Any]:
    """Send status change notification to client."""
    ctx = {
        "ticket_number": ticket_number,
        "old_status": old_status,
        "new_status": new_status,
        "ticket_id": ticket_id,
        "portal_url": portal_url,
    }
    template = render_template("ticket_status_changed", ctx)
    if not template.subject:  # Internal note
        return {"success": True, "skipped": True}
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_ticket_replied_email(
    to_email: str,
    ticket_number: str,
    author_name: str,
    author_role: str,
    content: str,
    ticket_id: int,
    portal_url: str,
    is_internal: bool = False,
) -> Dict[str, Any]:
    """Send new reply notification to client."""
    ctx = {
        "ticket_number": ticket_number,
        "author_name": author_name,
        "author_role": author_role,
        "content": content,
        "ticket_id": ticket_id,
        "portal_url": portal_url,
        "is_internal": is_internal,
    }
    template = render_template("ticket_replied", ctx)
    if not template.subject:  # Internal note
        return {"success": True, "skipped": True}
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_ticket_resolved_email(
    to_email: str,
    ticket_number: str,
    cause: str,
    ticket_id: int,
    portal_url: str,
    feedback_url: str,
) -> Dict[str, Any]:
    """Send ticket resolved notification with feedback link."""
    ctx = {
        "ticket_number": ticket_number,
        "cause": cause,
        "ticket_id": ticket_id,
        "portal_url": portal_url,
        "feedback_url": feedback_url,
    }
    template = render_template("ticket_resolved", ctx)
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_password_reset_email(
    to_email: str,
    user_name: str,
    reset_url: str,
) -> Dict[str, Any]:
    """Send password reset email."""
    ctx = {"user_name": user_name, "reset_url": reset_url}
    template = render_template("password_reset", ctx)
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_email_verification_email(
    to_email: str,
    user_name: str,
    verify_url: str,
) -> Dict[str, Any]:
    """Send email verification email."""
    ctx = {"user_name": user_name, "verify_url": verify_url}
    template = render_template("email_verification", ctx)
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)


async def send_weekly_digest_email(
    to_email: str,
    agent_name: str,
    stats: Dict[str, Any],
    portal_url: str,
) -> Dict[str, Any]:
    """Send weekly digest to agent."""
    ctx = {"agent_name": agent_name, "stats": stats, "portal_url": portal_url}
    template = render_template("weekly_digest", ctx)
    return await email_service.send_email([to_email], template.subject, template.html_body, template.text_body)
