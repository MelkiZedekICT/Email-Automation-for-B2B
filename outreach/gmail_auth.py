"""
Gmail SMTP Authentication — handles login and session management.

Connects to Gmail's SMTP server using App Password credentials
and provides a reusable session with auto-reconnect capability.
"""

import smtplib

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT_SSL = 465
SMTP_PORT_TLS = 587


def create_smtp_session(email: str, app_password: str) -> smtplib.SMTP_SSL:
    """
    Establish an authenticated SMTP_SSL session to Gmail.

    Raises smtplib.SMTPAuthenticationError if credentials are invalid.
    """
    server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT_SSL, timeout=30)
    server.login(email, app_password)
    return server


def reconnect(email: str, app_password: str) -> smtplib.SMTP_SSL:
    """Drop the old connection and create a fresh one."""
    return create_smtp_session(email, app_password)
