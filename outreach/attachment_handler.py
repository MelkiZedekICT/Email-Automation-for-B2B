"""
Attachment Handler — manages the presentation file for email dispatch.

Loads the company presentation from disk, validates it, and provides
a function to attach it to MIME messages.
"""

import os
from email.mime.base import MIMEBase
from email import encoders

ALLOWED_EXTENSIONS = {".pdf", ".pptx", ".ppt", ".docx", ".doc", ".xlsx"}


def validate_attachment(path: str) -> bool:
    """Check the attachment file exists and has an allowed extension."""
    if not path or not os.path.exists(path):
        return False
    _, ext = os.path.splitext(path)
    return ext.lower() in ALLOWED_EXTENSIONS


def create_attachment(path: str) -> MIMEBase | None:
    """
    Read the file at *path* and return a MIMEBase part ready to
    be attached to an email message.

    Returns None if the file is missing or unreadable.
    """
    if not validate_attachment(path):
        return None

    filename = os.path.basename(path)

    try:
        with open(path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f'attachment; filename="{filename}"',
            )
            return part
    except Exception:
        return None
