"""Fail-closed policy checks for content discovery and public publication.

This module intentionally uses only the Python standard library. It is a
best-effort guardrail, not a substitute for keeping private data out of the
workflow and reviewing the provenance of every source.
"""
from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import Iterable, Mapping


class SensitiveContentError(ValueError):
    """Raised when high-confidence sensitive content is found."""


_SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("github_token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
    ("stripe_secret", re.compile(r"\bsk_(?:live|test)_[A-Za-z0-9]{16,}\b")),
    ("bearer_token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    ("credential_assignment", re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd|private[_-]?key)\b"
        r"\s*[:=]\s*[\"']?(?!\$\{|<|YOUR_|REPLACE_|CHANGEME|CHANGE_ME|EXAMPLE|PLACEHOLDER)[A-Za-z0-9_./+=:-]{8,}"
    )),
)

_EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+|00)[0-9][0-9\s().-]{7,}[0-9](?!\w)")
_CARD_CANDIDATE_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
_LABELLED_ID_RE = re.compile(
    r"(?i)\b(?:aadhaar|passport(?:\s+number)?|pan(?:\s+number)?|ssn|social\s+security\s+number|"
    r"tax\s+id|bank\s+account(?:\s+number)?|account\s+number|routing\s+number|date\s+of\s+birth|dob)\b"
    r"\s*[:#=-]\s*[A-Z0-9][A-Z0-9 -]{4,}"
)
_PLACEHOLDER_EMAIL_DOMAINS = {"example.com", "example.org", "example.net", "example.test", "test.local", "invalid"}


def repository_is_eligible(repository: str, policy_rows: Iterable[Mapping[str, object]], *, scope: str | None = None) -> bool:
    """Return True only for an exact, explicitly approved policy row.

    Missing repositories, pending rows, exclusions, and rows without both
    inspection and article-generation permission are denied by default.
    """
    key = repository.strip().casefold()
    if not key or "/" not in key:
        return False
    matches = [row for row in policy_rows if str(row.get("repo_full_name", "")).strip().casefold() == key]
    if len(matches) != 1:
        return False
    row = matches[0]
    if row.get("classification") != "approved":
        return False
    if row.get("article_generation") is not True or row.get("code_inspection") is not True:
        return False
    approved_scopes = row.get("approved_scopes")
    if not isinstance(approved_scopes, (list, tuple, set)) or not approved_scopes:
        return False
    return scope is None or scope in approved_scopes


def public_blog_path_is_allowed(path: str) -> bool:
    """Allow only article/catalogue/series/image publication destinations.

    This intentionally excludes newsletter/, private operational files,
    workflow files, scripts, migrations, environment/config files and the
    shared site stylesheets/scripts.
    """
    if not isinstance(path, str) or not path or "\\" in path:
        return False
    raw_parts = path.split("/")
    if any(part in {"", ".", ".."} for part in raw_parts):
        return False
    candidate = PurePosixPath(path)
    if candidate.is_absolute() or any(part in {"", ".", ".."} for part in candidate.parts):
        return False
    normalized = candidate.as_posix()
    if normalized.startswith("content/"):
        return len(candidate.parts) == 2 and candidate.suffix.lower() == ".html"
    if normalized == "data/blogData.json" or normalized == "data/series.json":
        return True
    if normalized.startswith("series/"):
        return len(candidate.parts) >= 2 and candidate.suffix.lower() == ".html"
    if normalized.startswith("img/"):
        return len(candidate.parts) >= 2 and candidate.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"}
    return False


def _luhn_valid(value: str) -> bool:
    digits = [int(ch) for ch in value if ch.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        if index % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def scan_public_text(text: str) -> list[dict[str, object]]:
    """Return finding codes/line numbers without returning matched values."""
    findings: list[dict[str, object]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for code, pattern in _SECRET_PATTERNS:
            if pattern.search(line):
                findings.append({"code": code, "line": line_number})
        for match in _EMAIL_RE.finditer(line):
            domain = match.group(0).rsplit("@", 1)[-1].casefold()
            if domain not in _PLACEHOLDER_EMAIL_DOMAINS:
                findings.append({"code": "email_address", "line": line_number})
        if _PHONE_RE.search(line):
            findings.append({"code": "international_phone_number", "line": line_number})
        if _LABELLED_ID_RE.search(line):
            findings.append({"code": "labelled_personal_or_financial_identifier", "line": line_number})
        for match in _CARD_CANDIDATE_RE.finditer(line):
            if _luhn_valid(match.group(0)):
                findings.append({"code": "payment_card_number", "line": line_number})
    unique: dict[tuple[str, int], dict[str, object]] = {}
    for finding in findings:
        unique[(str(finding["code"]), int(finding["line"]))] = finding
    return list(unique.values())


def require_public_text_is_safe(text: str, *, source_label: str = "public content") -> None:
    """Fail closed while reporting only non-sensitive finding codes."""
    findings = scan_public_text(text)
    if findings:
        codes = ", ".join(sorted({str(item["code"]) for item in findings}))
        raise SensitiveContentError(f"Sensitive-content scan blocked {source_label}; finding categories: {codes}.")
