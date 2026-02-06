import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable, List


def _get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Missing required env var: {name}")
    return value


def send_email(
    to_address: str,
    subject: str,
    body: str,
    attachments: Iterable[str] | None = None,
) -> None:
    host = _get_env("SMTP_HOST")
    port = int(_get_env("SMTP_PORT", "587"))
    user = _get_env("SMTP_USER")
    password = _get_env("SMTP_PASS")
    sender = _get_env("SMTP_FROM", user)

    message = EmailMessage()
    message["From"] = sender
    message["To"] = to_address
    message["Subject"] = subject
    message.set_content(body)

    attachment_paths: List[Path] = []
    if attachments:
        attachment_paths = [Path(path) for path in attachments]

    for path in attachment_paths:
        if not path.exists():
            continue
        message.add_attachment(
            path.read_bytes(),
            maintype="application",
            subtype="octet-stream",
            filename=path.name,
        )

    with smtplib.SMTP(host, port) as server:
        server.starttls()
        server.login(user, password)
        server.send_message(message)
