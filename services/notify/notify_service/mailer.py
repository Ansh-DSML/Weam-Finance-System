"""
FILE: services/notify/notify_service/mailer.py
DOES: Sends email over SMTP and posts to Slack, with one retry.
HOLDS: send_email() using smtplib, post_slack() using httpx, both wrapped in tenacity retries.
"""
import smtplib
from email.message import EmailMessage

import httpx
from tenacity import retry, stop_after_attempt, wait_fixed


@retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
def send_email(settings, to: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = settings.from_email, to, subject
    msg.set_content(body)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=8) as s:
        if settings.smtp_user:
            s.starttls()
            s.login(settings.smtp_user, settings.smtp_password)
        s.send_message(msg)


@retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
def post_slack(url: str, text: str) -> None:
    httpx.post(url, json={"text": text}, timeout=5).raise_for_status()
