"""
email_utils.py
---------------
Sends transactional emails (login credentials, welcome messages) using
Brevo's HTTP API (formerly Sendinblue).

Why an HTTP API instead of plain SMTP (e.g. Gmail)? Render's free tier
blocks outbound traffic to SMTP ports (25/465/587) entirely — so a
classic SMTP-based sender would work locally but silently fail once
deployed. HTTP APIs like Brevo's send over normal HTTPS, which isn't
blocked.

Configuration (set as environment variables — in .env locally, or in
Render's Environment tab in production):
    BREVO_API_KEY   - your Brevo API key (Settings -> SMTP & API -> API Keys)
    FROM_EMAIL       - the "from" address (must be a verified sender in
                         your Brevo account -- a one-click email confirmation,
                         no domain ownership required)
"""

import os
import requests

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def send_email(to_email, subject, html_body):
    """
    Sends an email. Returns (success: bool, error_message: str or None).

    If BREVO_API_KEY isn't configured, this fails gracefully instead
    of crashing the whole request — so the app still works (just without
    emailing) if you haven't set up Brevo yet.
    """
    api_key = os.environ.get("BREVO_API_KEY")
    from_email = os.environ.get("FROM_EMAIL")

    if not api_key or not from_email:
        return False, "Email is not configured (missing BREVO_API_KEY or FROM_EMAIL)."

    if not to_email:
        return False, "No recipient email address was provided."

    payload = {
        "sender": {"email": from_email},
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": html_body,
    }
    headers = {
        "api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    try:
        response = requests.post(BREVO_API_URL, json=payload, headers=headers, timeout=10)
        if 200 <= response.status_code < 300:
            return True, None
        return False, f"Brevo returned status {response.status_code}: {response.text[:200]}"
    except requests.RequestException as e:
        return False, str(e)


def send_welcome_email(to_email, name, username, password, login_url, role_label):
    """Sends a login-credentials email to a new User account."""
    subject = "Your Workforce-administration-portal login details"
    html_body = f"""
    <p>Hi {name},</p>
    <p>An account has been created for you on the <strong>Workforce-administration-portal</strong>.</p>
    <p>
        <strong>Username:</strong> {username}<br>
        <strong>Temporary Password:</strong> {password}<br>
        <strong>Access level:</strong> {role_label}
    </p>
    <p>You can log in here: <a href="{login_url}">{login_url}</a></p>
    <p>For security, please log in and change your password as soon as possible.</p>
    <p>— Workforce-administration-portal</p>
    """
    return send_email(to_email, subject, html_body)