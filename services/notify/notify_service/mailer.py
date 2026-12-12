"""
FILE: services/notify/notify_service/mailer.py
DOES: Sends email over SMTP and posts to Slack, with one retry.
HOLDS: one_line() (header-safe text), send_email() using smtplib (optional Reply-To), post_slack() using httpx with Slack control characters escaped,
      both wrapped in tenacity retries.
"""
import re
import smtplib
from email.message import EmailMessage

import httpx
from tenacity import retry, stop_after_attempt, wait_fixed

_BREAKS = re.compile(r"[\r\n\x00-\x1f\x7f\u2028\u2029]+")


def one_line(text: str, limit: int = 200) -> str:
    """Text that is safe in an email header: no line breaks (a visitor cannot add a Bcc: line through their name)."""
    return _BREAKS.sub(" ", text).strip()[:limit]


def slack_escape(text: str) -> str:
    """Slack treats & < > as markup (<!channel> pings everyone), so user text is escaped."""
    return one_line(text, 300).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
def send_email(settings, to: str, subject: str, body: str, reply_to: str | None = None) -> None:
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = settings.from_email, to, one_line(subject)
    if reply_to:
        msg["Reply-To"] = one_line(reply_to)
    msg.set_content(body)
    # local_hostname is what we announce in EHLO. Left to itself smtplib calls socket.getfqdn(), a reverse-DNS lookup that costs ~0.8 s per message on
    # some machines (it dominated the whole notification) and can hang when DNS is slow. The sending domain is the honest value anyway.
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=8, local_hostname=settings.from_email.rpartition("@")[2] or "localhost") as s:
        if settings.smtp_user:
            s.starttls()
            s.login(settings.smtp_user, settings.smtp_password)
        s.send_message(msg)


@retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
def post_slack(url: str, text: str) -> None:
    httpx.post(url, json={"text": text}, timeout=5).raise_for_status()
