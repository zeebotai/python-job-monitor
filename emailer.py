import smtplib
import time
from email.message import EmailMessage

from config import (
    EMAIL_FROM,
    EMAIL_TO,
    SMTP_SERVER,
    SMTP_PORT,
    SMTP_PASSWORD,
)


def send_email(subject: str, body: str, *, retries: int = 3, timeout_s: int = 30):
    """Send an email via SMTP.

    SMTP can be flaky in GitHub Actions. This function uses a small retry/backoff
    to reduce "random" failures.
    """

    msg = EmailMessage()
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO
    msg["Subject"] = subject
    msg.set_content(body)

    last_err: Exception | None = None

    for attempt in range(1, retries + 1):
        try:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=timeout_s) as server:
                server.starttls()
                server.login(EMAIL_FROM, SMTP_PASSWORD)
                server.send_message(msg)
            return
        except (TimeoutError, smtplib.SMTPException, OSError) as e:
            last_err = e
            if attempt < retries:
                # Basic exponential backoff: 2s, 4s, 8s...
                time.sleep(2 ** attempt)
                continue
            raise

    # Should be unreachable, but keeps type-checkers happy.
    if last_err:
        raise last_err
