"""
SMTP Outreach Module

Handles the composition and dispatch of email campaigns via Gmail SMTP.
Includes functionality for attaching files, preventing duplicate sends,
and automatically reconnecting on server disconnects.
"""

import smtplib
import time
from email.message import EmailMessage

from outreach.gmail_auth import create_smtp_session, reconnect
from outreach.attachment_handler import create_attachment
from logging_module.activity_logger import already_sent_emails, log_send


def send_campaign(
    sender_email: str,
    app_password: str,
    recipients: list[str],
    subject: str,
    body: str,
    attachment_path: str = "",
    delay: int = 3,
    cc_monitor: str = "",
) -> dict:
    """
    Send an email campaign to all recipients.

    Returns a report dict:
        {total, success_count, failed_count, successful: [], failed: []}
    """
    report = {
        "total": 0,
        "success_count": 0,
        "failed_count": 0,
        "successful": [],
        "failed": [],
        "skipped_duplicates": 0,
    }

    if not recipients:
        return report

    # Filter out already-sent emails
    sent_before = already_sent_emails()
    to_send = []
    for r in recipients:
        r = r.strip().lower()
        if r in sent_before:
            report["skipped_duplicates"] += 1
        else:
            to_send.append(r)

    report["total"] = len(to_send)

    if not to_send:
        return report

    # Prepare attachment once
    attachment_part = None
    if attachment_path:
        attachment_part = create_attachment(attachment_path)

    # Connect
    try:
        smtp = create_smtp_session(sender_email, app_password)
    except Exception as e:
        # All fail if we can't even connect
        for r in to_send:
            report["failed"].append(r)
            log_send(r, "failed", subject)
        report["failed_count"] = len(to_send)
        return report

    for receiver in to_send:
        try:
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = sender_email
            msg["To"] = receiver
            if cc_monitor:
                msg["Cc"] = cc_monitor
            msg.set_content(body)

            # Attach presentation
            if attachment_part:
                msg.make_mixed()
                msg.attach(attachment_part)

            # Send with reconnect on disconnect
            try:
                smtp.send_message(msg)
            except smtplib.SMTPServerDisconnected:
                smtp = reconnect(sender_email, app_password)
                smtp.send_message(msg)

            report["success_count"] += 1
            report["successful"].append(receiver)
            log_send(receiver, "sent", subject)

            time.sleep(delay)

        except Exception as e:
            report["failed_count"] += 1
            report["failed"].append(receiver)
            log_send(receiver, "failed", subject)

    # Close connection
    try:
        smtp.quit()
    except Exception:
        pass

    return report
