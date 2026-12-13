"""
Email service — stdlib smtplib only.

Port 465  → SMTP_SSL  (implicit TLS)
Port 587  → SMTP + STARTTLS (explicit TLS)
Any other → SMTP plain

Falls back to console logging when SMTP_USER is empty (dev mode).
"""
import logging
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import settings

# ── Logging — visible in all environments ────────────────────────────────────
logger = logging.getLogger(__name__)
if not logger.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(levelname)s [%(name)s] %(message)s"))
    logger.addHandler(_h)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def _build_message(to: str, subject: str, html: str) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = settings.SMTP_FROM
    msg["To"]      = to
    msg.attach(MIMEText(html, "html"))
    return msg


def _send(to: str, subject: str, html: str) -> None:
    if not settings.SMTP_USER:
        logger.info(
            "SMTP not configured — email NOT sent to %s | Subject: %s", to, subject
        )
        return

    msg = _build_message(to, subject, html)
    logger.info("Sending email to %s via %s:%s", to, settings.SMTP_HOST, settings.SMTP_PORT)

    try:
        if settings.SMTP_PORT == 465:
            with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as srv:
                srv.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                srv.sendmail(settings.SMTP_FROM, to, msg.as_string())
        else:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=20) as srv:
                srv.ehlo()
                srv.starttls()
                srv.ehlo()
                srv.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                srv.sendmail(settings.SMTP_FROM, to, msg.as_string())

        logger.info("[OK] Email sent to %s | Subject: %s", to, subject)

    # SMTPException subclasses OSError, so the specific SMTP failures must be
    # handled before the generic network/OS branch (otherwise a rejected
    # recipient is misreported as a network error).
    except smtplib.SMTPAuthenticationError as exc:
        logger.error("[ERROR] SMTP auth failed (%s@%s): %s", settings.SMTP_USER, settings.SMTP_HOST, exc)
    except smtplib.SMTPRecipientsRefused as exc:
        logger.error("[ERROR] SMTP recipient refused for %s: %s", to, exc)
    except smtplib.SMTPConnectError as exc:
        logger.error("[ERROR] SMTP connect failed (%s:%s): %s", settings.SMTP_HOST, settings.SMTP_PORT, exc)
    except smtplib.SMTPResponseException as exc:
        logger.error("[ERROR] SMTP error sending to %s: %s %s", to, exc.smtp_code, exc.smtp_error)
    except (TimeoutError, OSError) as exc:
        logger.error("[ERROR] Network error (%s:%s): %s", settings.SMTP_HOST, settings.SMTP_PORT, exc)
    except smtplib.SMTPException as exc:
        logger.error("[ERROR] SMTP error sending to %s: %s", to, exc)
    except Exception as exc:
        logger.exception("[ERROR] Unexpected error sending to %s: %s", to, exc)


# ── Email templates ───────────────────────────────────────────────────────────

_HEADER = """
<div style="background:#4F46E5;padding:28px 32px;text-align:center">
  <h1 style="color:#ffffff;font-size:22px;margin:0;font-family:Arial,sans-serif;font-weight:600">
    ✓&nbsp;IBList
  </h1>
</div>
"""

_FOOTER = """
<div style="padding:20px 32px;background:#F9FAFB;border-top:1px solid #E5E7EB;text-align:center">
  <p style="color:#9CA3AF;font-size:11px;margin:0">
    &copy; IBList &nbsp;|&nbsp;
    You received this because you created an account or made a request on IBList.
  </p>
</div>
"""


def send_verification_email(to: str, username: str, token: str) -> None:
    url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;
                border:1px solid #E5E7EB;border-radius:8px;overflow:hidden">
      {_HEADER}
      <div style="padding:40px 32px;background:#ffffff">
        <h2 style="color:#0F172A;margin:0 0 12px">Verify your email address</h2>
        <p style="color:#6B7280;line-height:1.6;margin:0 0 24px">
          Hi <strong>{username}</strong>, thanks for signing up for IBList.
          Please verify your email address to activate your account.
        </p>
        <a href="{url}"
           style="display:inline-block;background:#4F46E5;color:#ffffff;
                  padding:14px 28px;border-radius:8px;text-decoration:none;
                  font-weight:600;font-size:15px;margin-bottom:24px">
          Verify Email Address &rarr;
        </a>
        <p style="color:#9CA3AF;font-size:12px;margin:0">
          This link expires in <strong>24 hours</strong>.
          If you did not create this account, you can safely ignore this email.
        </p>
        <p style="color:#9CA3AF;font-size:11px;margin:12px 0 0">
          Or copy this link into your browser:<br>
          <span style="color:#64748B;word-break:break-all">{url}</span>
        </p>
      </div>
      {_FOOTER}
    </div>
    """
    _send(to, "Verify your IBList account", html)


def send_password_reset_email(to: str, username: str, token: str) -> None:
    url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;
                border:1px solid #E5E7EB;border-radius:8px;overflow:hidden">
      {_HEADER}
      <div style="padding:40px 32px;background:#ffffff">
        <h2 style="color:#0F172A;margin:0 0 12px">Reset your password</h2>
        <p style="color:#6B7280;line-height:1.6;margin:0 0 24px">
          Hi <strong>{username}</strong>, we received a request to reset your
          IBList password. Click the button below to choose a new one.
        </p>
        <a href="{url}"
           style="display:inline-block;background:#0F172A;color:#ffffff;
                  padding:14px 28px;border-radius:8px;text-decoration:none;
                  font-weight:600;font-size:15px;margin-bottom:24px">
          Reset Password &rarr;
        </a>
        <p style="color:#9CA3AF;font-size:12px;margin:0">
          This link expires in <strong>2 hours</strong>.
          If you did not request this, you can safely ignore this email.
        </p>
        <p style="color:#9CA3AF;font-size:11px;margin:12px 0 0">
          Or copy this link into your browser:<br>
          <span style="color:#64748B;word-break:break-all">{url}</span>
        </p>
      </div>
      {_FOOTER}
    </div>
    """
    _send(to, "Reset your IBList password", html)
