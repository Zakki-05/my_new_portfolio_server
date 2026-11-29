"""Contact form endpoint with email notification."""
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security import has_prompt_injection, sanitize_text
from app.schemas import ContactRequest, ContactResponse

router = APIRouter()
logger = logging.getLogger(__name__)


async def _store_message(db: AsyncSession | None, data: ContactRequest) -> None:
    """Persist message to DB if available."""
    if db is None:
        return
    try:
        from app.models import ContactMessage
        msg = ContactMessage(
            name=data.name,
            email=data.email,
            subject=data.subject,
            inquiry_type=data.inquiry_type.value,
            message=data.message,
            delivery_status="pending",
        )
        db.add(msg)
        await db.commit()
    except Exception as e:
        logger.warning("Could not store contact message: %s", e)


def _send_email(data: ContactRequest) -> bool:
    """Send email notification via SMTP. Returns True on success."""
    if not all([settings.smtp_host, settings.smtp_username, settings.smtp_password]):
        logger.info("SMTP not configured — skipping email send")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"[Portfolio Contact] {data.subject}"
        msg["From"] = settings.smtp_username
        msg["To"] = settings.contact_recipient_email
        msg["Reply-To"] = data.email

        body = f"""
New contact form submission from your portfolio.

Name: {data.name}
Email: {data.email}
Inquiry Type: {data.inquiry_type.value}
Subject: {data.subject}

Message:
{data.message}
        """.strip()

        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            if settings.smtp_use_tls:
                server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
            server.sendmail(settings.smtp_username, settings.contact_recipient_email, msg.as_string())

        return True
    except Exception as e:
        logger.error("Email send failed: %s", e)
        return False


@router.post("/contact", response_model=ContactResponse, summary="Submit contact form")
async def submit_contact(
    data: ContactRequest,
    db: AsyncSession | None = Depends(get_db),
):
    # Sanitise inputs
    data.name = sanitize_text(data.name, 100)
    data.subject = sanitize_text(data.subject, 200)
    data.message = sanitize_text(data.message, 5000)

    # Check for injection in message
    if has_prompt_injection(data.message):
        return ContactResponse(success=False, message="Your message could not be processed. Please try again.")

    # Store in DB
    await _store_message(db, data)

    # Send email
    sent = _send_email(data)

    if sent:
        return ContactResponse(success=True, message="Message sent successfully! I'll get back to you soon.")
    else:
        # Still return success — message is stored; email may come from DB later
        return ContactResponse(
            success=True,
            message="Message received! Email notification may be delayed — you can also reach me directly at zakkiadnan05@gmail.com",
        )
