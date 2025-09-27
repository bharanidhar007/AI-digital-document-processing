# SendGrid example (simple)
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from .config import settings

def send_download_email(to_email: str, subject: str, content: str):
    if not settings.sendgrid_api_key:
        print('SENDGRID_API_KEY not configured; skipping email send.')
        return
    message = Mail(
        from_email='no-reply@yourdomain.com',
        to_emails=to_email,
        subject=subject,
        html_content=content
    )
    try:
        sg = SendGridAPIClient(settings.sendgrid_api_key)
        resp = sg.send(message)
        return resp.status_code
    except Exception as e:
        print('SendGrid error', e)
        return None
