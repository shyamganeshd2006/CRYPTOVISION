import logging

import httpx

from config import settings

logger = logging.getLogger("cryptovision")


def send_reset_email(to, link):
    key = settings.brevo_api_key.get_secret_value()
    if not key:
        if settings.frontend_origin.startswith("http://localhost"):  # development only
            print(f"\nPassword reset link for {to}:\n{link}\n")
        else:
            logger.error("Email is not configured")
        return
    try:
        httpx.post("https://api.brevo.com/v3/smtp/email", headers={"api-key": key}, json={
            "sender": {"email": settings.mail_from, "name": "CryptoVision"},
            "to": [{"email": to}],
            "subject": "Reset your CryptoVision password",
            "textContent": f"Reset your password within 15 minutes:\n{link}\n\n"
                           "If you didn't ask for this, ignore this email.",
        }, timeout=10).raise_for_status()
    except httpx.HTTPError as exc:
        logger.error("Reset email failed: %s", type(exc).__name__)