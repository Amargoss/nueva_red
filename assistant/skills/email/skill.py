from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage

from assistant.skills.base_skill import BaseSkill


class EmailSkill(BaseSkill):
    """SMTP email sender with enterprise-safe dry-run default."""

    def run(self, to: str = "", subject: str = "", body: str = "", from_email: str | None = None, dry_run: bool | None = None, **kwargs):
        to = to.strip()
        if not to:
            return {"error": "missing_recipient"}

        dry_run = (os.getenv("EMAIL_DRY_RUN", "true").lower() == "true") if dry_run is None else dry_run
        smtp_host = os.getenv("SMTP_HOST", "")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER", "")
        smtp_pass = os.getenv("SMTP_PASSWORD", "")
        smtp_tls = os.getenv("SMTP_TLS", "true").lower() == "true"
        sender = from_email or os.getenv("SMTP_FROM", smtp_user)

        if dry_run:
            return {
                "status": "dry_run",
                "to": to,
                "subject": subject,
                "preview": body[:120],
                "reason": "EMAIL_DRY_RUN=true",
            }

        if not all([smtp_host, smtp_user, smtp_pass, sender]):
            return {"error": "smtp_not_configured", "required": ["SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM"]}

        msg = EmailMessage()
        msg["From"] = sender
        msg["To"] = to
        msg["Subject"] = subject or "AVI08 Assistant Message"
        msg.set_content(body)

        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.ehlo()
            if smtp_tls:
                server.starttls()
                server.ehlo()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)

        return {"status": "sent", "to": to, "subject": msg["Subject"]}
