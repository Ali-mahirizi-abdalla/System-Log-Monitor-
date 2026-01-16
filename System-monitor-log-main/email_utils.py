# email_utils.py
import os
import smtplib
from email.message import EmailMessage

def send_email_alert(subject, body, to_email):
    """
    Uses environment variables:
      EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASS
    """
    host = os.environ.get("EMAIL_HOST")
    port = int(os.environ.get("EMAIL_PORT", 587))
    user = os.environ.get("EMAIL_USER")
    password = os.environ.get("EMAIL_PASS")
    from_email = user

    if not all([host, port, user, password, to_email]):
        raise RuntimeError("Email config incomplete. Set EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASS, ALERT_TO")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email
    msg.set_content(body)

    with smtplib.SMTP(host, port) as s:
        s.starttls()
        s.login(user, password)
        s.send_message(msg)
