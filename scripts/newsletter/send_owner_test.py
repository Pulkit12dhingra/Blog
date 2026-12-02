#!/usr/bin/env python3
"""Send one BSBA owner-test email and verify the exact message in Gmail Sent.

Safe by default: without --send this only validates and previews the message.
The sole recipient is GMAIL_USER from the explicitly supplied local env file.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import imaplib
import json
import re
import smtplib
import ssl
import sys
from dataclasses import dataclass
from datetime import date
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import formatdate
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

SECTIONS = (
    "What's New & Breakthroughs",
    "Worth Exploring (Open Source & Tools)",
    "Learn",
    "AI Lab Technical Watch",
    "Emerging Signals & Radar",
)
BASE_URL = "https://pulkit12dhingra.github.io/Blog/newsletter/issues/"
SUBJECT_PREFIX = "[BSBA TEST] AI/ML Daily Technical Intelligence — "


class DeliveryError(RuntimeError):
    """A fail-closed delivery or verification error."""


class DuplicateDelivery(DeliveryError):
    """A matching issue email already exists in Sent."""


class UncertainDelivery(DeliveryError):
    """SMTP outcome is uncertain; manual Sent inspection is required."""


@dataclass(frozen=True)
class Credentials:
    sender: str
    app_password: str


class Mailbox(Protocol):
    def sent_contains(self, message_id: str, subject: str, issue_date: str) -> bool: ...


class SMTPTransport(Protocol):
    def send(self, message: EmailMessage) -> None: ...


def load_credentials(env_file: Path) -> Credentials:
    try:
        from dotenv import dotenv_values
    except ImportError as exc:
        raise DeliveryError("python-dotenv is required; install requirements-newsletter.txt") from exc
    if not env_file.is_file():
        raise DeliveryError("The configured local mail environment file does not exist")
    values = dotenv_values(env_file)
    sender = (values.get("GMAIL_USER") or "").strip()
    password = (values.get("GMAIL_APP_PASSWORD") or "").strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", sender) or not password:
        raise DeliveryError("Local Gmail sender configuration is incomplete or invalid")
    return Credentials(sender, password)


def validate_issue(issue_date: str, issue_url: str, summaries: dict[str, str]) -> None:
    try:
        date.fromisoformat(issue_date)
    except ValueError as exc:
        raise DeliveryError("Issue date must be a real YYYY-MM-DD date") from exc
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", issue_date):
        raise DeliveryError("Issue date must use YYYY-MM-DD")
    parsed = urlparse(issue_url)
    expected_path = f"/Blog/newsletter/issues/{issue_date}.html"
    if parsed.scheme != "https" or parsed.netloc != "pulkit12dhingra.github.io" or parsed.path != expected_path or parsed.query or parsed.fragment:
        raise DeliveryError("Issue URL must be the canonical HTTPS URL for this issue date")
    if not isinstance(summaries, dict) or tuple(summaries.keys()) != SECTIONS:
        raise DeliveryError("Summary JSON must contain exactly the five sections in canonical order")
    if any(not isinstance(value, str) or not value.strip() for value in summaries.values()):
        raise DeliveryError("Each section summary must be non-empty text")


def deterministic_message_id(issue_date: str, recipient: str) -> str:
    fingerprint = hashlib.sha256(recipient.strip().lower().encode("utf-8")).hexdigest()
    return f"<bsba-{issue_date}-{fingerprint[:16]}@local.bsba>"


def build_message(sender: str, issue_date: str, issue_url: str, summaries: dict[str, str]) -> EmailMessage:
    validate_issue(issue_date, issue_url, summaries)
    subject = SUBJECT_PREFIX + issue_date
    message = EmailMessage()
    message["From"] = sender
    message["To"] = sender
    message["Subject"] = subject
    message["Date"] = formatdate(localtime=True)
    message["Message-ID"] = deterministic_message_id(issue_date, sender)
    message["X-BSBA-Issue-Date"] = issue_date

    plain = [f"Byte-Sized-Brilliance-AI · Daily technical intelligence\n{issue_date}\n"]
    html_sections = []
    palette = (("#e8edff", "#3b5bdb"), ("#f1f3f5", "#495057"), ("#e6faf4", "#0f766e"), ("#fff3e0", "#c2410c"), ("#f3e8ff", "#7c3aed"))
    for index, (heading, summary) in enumerate(summaries.items(), start=1):
        plain.append(f"{heading}\n{summary}")
        bg, accent = palette[index - 1]
        html_sections.append(
            '<tr><td style="padding:18px 22px;border-bottom:1px solid #e2e6ea;">'
            f'<div style="font:700 11px Arial,sans-serif;color:{accent};background:{bg};display:inline-block;padding:5px 9px;border-radius:12px;">{index:02d}</div>'
            f'<h2 style="font:700 17px Arial,sans-serif;color:#1a1d23;margin:10px 0 7px;">{html.escape(heading)}</h2>'
            f'<p style="font:14px/1.6 Arial,sans-serif;color:#343a40;margin:0;">{html.escape(summary)}</p></td></tr>'
        )
    plain.append(f"\nRead the full edition: {issue_url}\n")
    html_body = (
        '<html><body style="margin:0;background:#f4f6f9;padding:24px 8px;">'
        '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" style="max-width:640px;margin:auto;background:#fff;border:1px solid #e2e6ea;border-radius:10px;overflow:hidden;">'
        '<tr><td style="padding:24px;background:#1a1d23;color:#fff;font-family:Arial,sans-serif;">'
        f'<div style="font-size:11px;letter-spacing:1.5px;color:#b8c5ff;">DAILY DIGEST</div>'
        '<div style="font-size:21px;font-weight:700;margin-top:8px;">Byte-Sized-Brilliance-AI</div>'
        f'<div style="font-size:12px;margin-top:10px;color:#e2e8f0;">Edition: {issue_date} · Five-section overview</div>'
        '</td></tr><tr><td style="padding:13px 22px;background:#f0f2f5;font:12px Arial,sans-serif;color:#495057;">A concise technical briefing. Read the full edition for detailed analysis.</td></tr>'
        + ''.join(html_sections) +
        '<tr><td align="center" style="padding:24px;">'
        f'<a href="{html.escape(issue_url, quote=True)}" style="display:inline-block;background:#3b5bdb;color:#fff;text-decoration:none;font:700 14px Arial,sans-serif;padding:13px 22px;border-radius:7px;">Read the full edition</a>'
        '</td></tr><tr><td style="padding:17px 22px;background:#1a1d23;color:#dbe2ef;font:12px Arial,sans-serif;">Byte-Sized-Brilliance-AI · Daily technical intelligence</td></tr>'
        '</table></body></html>'
    )
    message.set_content("\n\n".join(plain))
    message.add_alternative(html_body, subtype="html")
    return message


def _ssl_context():
    try:
        import certifi
    except ImportError as exc:
        raise DeliveryError("certifi is required for trusted Gmail TLS; install requirements-newsletter.txt") from exc
    return ssl.create_default_context(cafile=certifi.where())


class GmailIMAP:
    def __init__(self, credentials: Credentials, context) -> None:
        self.credentials = credentials
        self.context = context

    def sent_contains(self, message_id: str, subject: str, issue_date: str) -> bool:
        connection = None
        try:
            connection = imaplib.IMAP4_SSL("imap.gmail.com", 993, ssl_context=self.context, timeout=20)
            connection.login(self.credentials.sender, self.credentials.app_password)
            status, _ = connection.select('"[Gmail]/Sent Mail"', readonly=True)
            if status != "OK":
                raise DeliveryError("Could not open Gmail Sent mailbox")
            status, data = connection.search(None, "HEADER", "Message-ID", message_id)
            if status != "OK":
                raise DeliveryError("Could not search Gmail Sent by deterministic Message-ID")
            ids = data[0].split() if data and data[0] else []
            for item_id in ids:
                status, parts = connection.fetch(item_id, "(BODY.PEEK[HEADER.FIELDS (TO CC BCC SUBJECT MESSAGE-ID)])")
                if status != "OK":
                    continue
                raw = b"".join(part[1] for part in parts if isinstance(part, tuple))
                headers = BytesParser(policy=policy.default).parsebytes(raw)
                if (str(headers.get("To", "")).strip() == self.credentials.sender
                        and headers.get("Cc") is None and headers.get("Bcc") is None
                        and str(headers.get("Message-ID", "")).strip() == message_id
                        and str(headers.get("Subject", "")).strip() == subject):
                    return True
            # A same-issue message with a different Message-ID also blocks another send.
            # Keep the IMAP search key ASCII-safe; decode and compare the full RFC 2047 subject locally.
            status, data = connection.search(None, "SUBJECT", '"[BSBA TEST] AI/ML Daily Technical Intelligence"', "SINCE", date.fromisoformat(issue_date).strftime("%d-%b-%Y"))
            if status == "OK":
                ids = data[0].split() if data and data[0] else []
                for item_id in ids:
                    status, parts = connection.fetch(item_id, "(BODY.PEEK[HEADER.FIELDS (TO CC BCC SUBJECT)])")
                    raw = b"".join(part[1] for part in parts if isinstance(part, tuple))
                    headers = BytesParser(policy=policy.default).parsebytes(raw)
                    if (str(headers.get("Subject", "")).strip() == subject
                            and str(headers.get("To", "")).strip() == self.credentials.sender):
                        return True
            return False
        except (imaplib.IMAP4.error, OSError, TimeoutError) as exc:
            raise DeliveryError(f"Gmail Sent preflight/verification failed ({type(exc).__name__})") from exc
        finally:
            if connection is not None:
                try:
                    connection.logout()
                except Exception:
                    pass


class GmailSMTP:
    def __init__(self, credentials: Credentials, context) -> None:
        self.credentials = credentials
        self.context = context

    def send(self, message: EmailMessage) -> None:
        connection = None
        try:
            connection = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=self.context, timeout=25)
            connection.login(self.credentials.sender, self.credentials.app_password)
            refused = connection.send_message(message)
            if refused:
                raise DeliveryError("Gmail SMTP refused the configured owner recipient")
        except DeliveryError:
            raise
        except (smtplib.SMTPException, OSError, TimeoutError) as exc:
            raise UncertainDelivery(f"SMTP outcome may be uncertain ({type(exc).__name__}); inspect Sent before any retry") from exc
        finally:
            if connection is not None:
                try:
                    connection.quit()
                except Exception:
                    pass


def deliver(message: EmailMessage, issue_date: str, recipient: str, mailbox: Mailbox, transport: SMTPTransport) -> str:
    message_id = message["Message-ID"]
    subject = message["Subject"]
    # Preflight always runs before a send. No retries are performed here.
    if mailbox.sent_contains(message_id, subject, issue_date):
        raise DuplicateDelivery("A matching owner-test email already exists in Gmail Sent; duplicate prevented")
    try:
        transport.send(message)
    except UncertainDelivery as send_error:
        # A post-error Sent lookup resolves accepted-but-disconnected SMTP outcomes.
        try:
            if mailbox.sent_contains(message_id, subject, issue_date):
                return message_id
        except DeliveryError as verify_error:
            raise UncertainDelivery("SMTP outcome is uncertain and Gmail Sent could not be checked; do not retry") from verify_error
        raise send_error
    # Require an exact Sent read-back after SMTP acceptance.
    try:
        verified = mailbox.sent_contains(message_id, subject, issue_date)
    except DeliveryError as verify_error:
        raise UncertainDelivery("SMTP accepted the message but Gmail Sent verification is unavailable; do not retry") from verify_error
    if not verified:
        raise UncertainDelivery("SMTP accepted the message, but exact Sent verification failed; do not retry automatically")
    return message_id


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issue-date", required=True)
    parser.add_argument("--issue-url", required=True)
    parser.add_argument("--summaries-json", required=True, type=Path)
    parser.add_argument("--env-file", required=True, type=Path, help="Existing local owner-test mail config; values are never printed")
    parser.add_argument("--send", action="store_true", help="Actually send; otherwise perform a safe dry-run")
    args = parser.parse_args(argv)
    try:
        summaries = json.loads(args.summaries_json.read_text(encoding="utf-8"))
        validate_issue(args.issue_date, args.issue_url, summaries)
        credentials = load_credentials(args.env_file)
        message = build_message(credentials.sender, args.issue_date, args.issue_url, summaries)
        if not args.send:
            print("DRY_RUN_OK: message validated and rendered; no network send attempted")
            print("Recipient: configured owner account (redacted)")
            print("Sections:", len(summaries))
            print("Message-ID:", message["Message-ID"])
            return 0
        context = _ssl_context()
        mailbox = GmailIMAP(credentials, context)
        transport = GmailSMTP(credentials, context)
        sent_id = deliver(message, args.issue_date, credentials.sender, mailbox, transport)
        print("SENT_AND_VERIFIED: exact Message-ID found in Gmail Sent; single To; no CC/BCC")
        print("Message-ID:", sent_id)
        print("Recipient fingerprint:", hashlib.sha256(credentials.sender.lower().encode()).hexdigest()[:16])
        return 0
    except DuplicateDelivery as exc:
        print(f"DUPLICATE_BLOCKED: {exc}", file=sys.stderr)
        return 3
    except UncertainDelivery as exc:
        print(f"DELIVERY_UNCERTAIN: {exc}", file=sys.stderr)
        return 4
    except (DeliveryError, OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"DELIVERY_BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
