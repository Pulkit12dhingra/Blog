#!/usr/bin/env python3
"""Scan changed public blog text for high-confidence sensitive-data patterns.

Intended for GitHub Actions pull_request validation. It reports finding codes
and line numbers only; matched values are never printed.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.blog_engine.security import SensitiveContentError, public_blog_path_is_allowed, require_public_text_is_safe  # noqa: E402

TEXT_SUFFIXES = {".html", ".json", ".xml", ".svg", ".md", ".txt"}
MAX_TEXT_BYTES = 2 * 1024 * 1024


def changed_paths(base: str, head: str) -> list[str]:
    if not base or not head or any(ch.isspace() for ch in (base, head)):
        raise ValueError("Base and head must be non-empty Git commit identifiers")
    result = subprocess.run(
        [
            "git", "diff", "--name-only", "-z", "--diff-filter=ACMR",
            f"{base}...{head}", "--", "content", "data/blogData.json",
            "data/series.json", "series", "img",
        ],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return [part.decode("utf-8", errors="strict") for part in result.stdout.split(b"\0") if part]


def scan_paths(paths: list[str]) -> int:
    failures = 0
    for relative in paths:
        if not public_blog_path_is_allowed(relative):
            print(f"Blocked unexpected public-content path: {relative}", file=sys.stderr)
            failures += 1
            continue
        candidate = ROOT / relative
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(ROOT.resolve())
        except (OSError, ValueError):
            print(f"Blocked missing or out-of-root public-content path: {relative}", file=sys.stderr)
            failures += 1
            continue
        if not resolved.is_file() or resolved.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_TEXT_BYTES:
            print(f"Blocked oversized public text asset: {relative}", file=sys.stderr)
            failures += 1
            continue
        try:
            text = resolved.read_text(encoding="utf-8")
            require_public_text_is_safe(text, source_label=relative)
        except UnicodeDecodeError:
            print(f"Blocked non-UTF-8 public text asset: {relative}", file=sys.stderr)
            failures += 1
        except SensitiveContentError as exc:
            print(f"{relative}: {exc}", file=sys.stderr)
            failures += 1
    if failures:
        print(f"Sensitive-content scan blocked publication: {failures} finding(s)/path violation(s).", file=sys.stderr)
        return 1
    print(f"Sensitive-content scan passed for {len(paths)} changed public text path(s).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Base commit SHA (pull request base)")
    parser.add_argument("--head", help="Head commit SHA (pull request head)")
    parser.add_argument("--files-from", type=Path, help="Newline-separated changed paths")
    args = parser.parse_args()
    try:
        if args.files_from:
            paths = args.files_from.read_text(encoding="utf-8").splitlines()
        elif args.base and args.head:
            paths = changed_paths(args.base, args.head)
        else:
            parser.error("provide --base and --head, or --files-from")
        return scan_paths(paths)
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError, ValueError) as exc:
        print(f"Sensitive-content scan could not complete safely: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
