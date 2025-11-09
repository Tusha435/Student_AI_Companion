"""
Parent Notification Service
Sends email and SMS notifications to parents for crisis events
Implements requirement #12: Parent notification without child's knowledge
"""

from typing import Optional
import aiosmtplib
from email.message import EmailMessage
from app.config import get_settings
from app.models.chat import CrisisEvent
from loguru import logger


class ParentNotificationService:
    """Service for notifying parents about crisis events"""

    def __init__(self):
        self.settings = get_settings()

    async def send_email_notification(
        self,
        to_email: str,
        subject: str,
        body: str
    ) -> bool:
        """
        Send email notification to parent

        Args:
            to_email: Parent's email address
            subject: Email subject
            body: Email body content

        Returns:
            Success status
        """
        if not self.settings.smtp_username or not self.settings.smtp_password:
            logger.warning("SMTP credentials not configured - email not sent")
            return False

        try:
            message = EmailMessage()
            message["From"] = self.settings.notification_from_email
            message["To"] = to_email
            message["Subject"] = subject
            message.set_content(body)

            # Send email
            await aiosmtplib.send(
                message,
                hostname=self.settings.smtp_host,
                port=self.settings.smtp_port,
                username=self.settings.smtp_username,
                password=self.settings.smtp_password,
                start_tls=True
            )

            logger.info(f"Email notification sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return False

    async def send_sms_notification(
        self,
        to_phone: str,
        message: str
    ) -> bool:
        """
        Send SMS notification using Twilio

        Args:
            to_phone: Parent's phone number (with country code)
            message: SMS message content

        Returns:
            Success status
        """
        if not self.settings.twilio_account_sid or not self.settings.twilio_auth_token:
            logger.warning("Twilio credentials not configured - SMS not sent")
            return False

        try:
            from twilio.rest import Client

            client = Client(
                self.settings.twilio_account_sid,
                self.settings.twilio_auth_token
            )

            client.messages.create(
                body=message,
                from_=self.settings.twilio_phone_number,
                to=to_phone
            )

            logger.info(f"SMS notification sent to {to_phone}")
            return True

        except Exception as e:
            logger.error(f"Failed to send SMS notification: {e}")
            return False

    async def notify_parent_crisis(
        self,
        parent_email: Optional[str],
        parent_phone: Optional[str],
        student_name: str,
        crisis_event: CrisisEvent,
        notification_message: str
    ) -> bool:
        """
        Notify parent about crisis event via email and/or SMS

        Args:
            parent_email: Parent's email (optional)
            parent_phone: Parent's phone (optional)
            student_name: Student's name
            crisis_event: Crisis event details
            notification_message: Pre-formatted notification message

        Returns:
            Success status (true if at least one notification sent)
        """
        email_sent = False
        sms_sent = False

        # Send email if available
        if parent_email:
            subject = f"URGENT: Safety Alert for {student_name}"
            email_sent = await self.send_email_notification(
                to_email=parent_email,
                subject=subject,
                body=notification_message
            )

        # Send SMS if available (shorter version)
        if parent_phone:
            sms_message = f"URGENT: Safety alert for {student_name}. Please check in immediately. Crisis helplines: Childline 1098, Vandrevala 1860-2662-345. Email sent with details."
            sms_sent = await self.send_sms_notification(
                to_phone=parent_phone,
                message=sms_message
            )

        # Update crisis event
        if email_sent or sms_sent:
            crisis_event.parent_notified = True
            from datetime import datetime
            crisis_event.notification_sent_at = datetime.now()
            logger.info(f"Parent notified for crisis event {crisis_event.event_id}")
            return True
        else:
            logger.warning(f"Failed to notify parent for crisis event {crisis_event.event_id}")
            return False

    async def send_weekly_report(
        self,
        parent_email: str,
        student_name: str,
        report_content: str
    ) -> bool:
        """
        Send weekly mood/behavior report to parent

        Args:
            parent_email: Parent's email
            student_name: Student's name
            report_content: Report content

        Returns:
            Success status
        """
        subject = f"Weekly Progress Report for {student_name}"

        return await self.send_email_notification(
            to_email=parent_email,
            subject=subject,
            body=report_content
        )


# Singleton instance
parent_notifier = ParentNotificationService()
